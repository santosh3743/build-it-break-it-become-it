---
title: Training a Language Model From Scratch (On a Laptop)
url: https://cyberinfosec.substack.com/p/training-a-language-model-from-scratch
date: 2026-10-13
series: Build It, Break It, Become It 2/18
---

# Training a Language Model From Scratch (On a Laptop)

**Subtitle (Substack field):** Build It, Break It, Become It — Post 2 of 18. Last week we built the data. This week we train a real transformer on it, on a CPU, and watch it learn to write.

---

> **⛭ LAB INCLUDED** · `labs/02-train-slm` · Difficulty ⚙⚙⚙ · CPU-only, no GPU, no torch, about 2–4 min with numpy · ~60 min to read + play
> github.com/santosh3743/build-it-break-it-become-it

---

Last week, Lab 01 turned a pile of raw text into clean, deduplicated, hashed token shards. This week we train on them.

At step 0 the model's loss is 5.079. That is almost exactly ln 158 = 5.063, the loss of a model that picks uniformly among the 158 words in its vocabulary. It knows nothing, and the number proves it. Three hundred steps later, on a CPU, the validation loss is 1.048: the model is effectively choosing between about 3 tokens instead of 158, and it writes grammatical English.

There are 94,032 parameters and the run costs 47.58 GFLOPs. Every derivative is computed by code you can read. No framework sits underneath it.

You don't understand a transformer until you've watched its loss curve flatten. This post is the map; the lab is the territory.

---

## The training loop, stage by stage

Training a language model is one idea repeated many times: show the model some text, ask it to predict the next token, measure how wrong it was, and nudge every weight slightly in the direction that would have made it less wrong.

Here is that loop exactly as the lab implements it.

**1. Batches.** We take Lab 01's token shards and cut out random windows of 32 tokens, eight windows per batch. The input `x` is the window; the target `y` is the same window shifted one token to the left. Every position is a training example: given everything so far, predict what comes next.

**2. Embeddings.** Each token ID is looked up in a table and becomes a vector of 48 numbers. A second table adds a vector for each *position*, because attention on its own has no notion of word order.

**3. Transformer blocks (×3).** Each block does two things, each preceded by LayerNorm and wrapped in a residual connection:

- **Causal self-attention** (3 heads) lets every token look back at earlier tokens and decide which ones matter. A causal mask stops it peeking at the future it is supposed to predict.
- **The MLP** processes each position on its own. It is a small two-layer network, and it is where much of what a model "knows" ends up stored.

The **residual stream**, the running vector that every block reads from and adds to, is the model's working memory. Blocks don't replace it; they write into it.

**4. The output head.** A final LayerNorm, then a projection back to vocabulary size, gives a score for every possible next token. The lab *ties* this projection to the input embedding table: the same matrix maps tokens in and scores tokens out. It saves parameters and usually helps small models.

**5. The loss.** Cross-entropy: how surprised was the model by the correct next token? The maths is below.

**6. Backward pass.** The lab ships its own reverse-mode autodiff engine, about 200 lines in `autograd.py`. The test suite checks its gradients against finite differences, because "the loss went down" is not proof that backprop is correct. A lot of broken training code passes that test.

**7. Gradient clipping.** If the total gradient norm exceeds a threshold (1.0 here), every gradient is scaled down so the norm equals the threshold. One bad batch can no longer throw the weights somewhere they can't recover from. The lab logs the norm *before* clipping, which turns out to matter (see the surprise section).

**8. AdamW.** The optimiser that updates the weights. Adam gives each parameter its own effective step size; the "W" applies weight decay separately from that adaptation.

**9. Learning-rate schedule.** The step size isn't constant. It **warms up** linearly from zero over the first 30 steps, then **decays** along a cosine curve to a floor of 3e-4. Warmup protects the early steps, when the weights are random and Adam's variance estimates are still garbage. Decay lets the model settle.

**10. Checkpoints.** At steps 0, 99, 199 and 299 the weights are saved as JSON, not pickle, with a SHA-256 hash. The defender's note explains why.

### What the lab leaves out: mixed precision

Production training runs most of the arithmetic in 16-bit floats (fp16 or bf16) and keeps a 32-bit master copy of the weights for the update. Half the memory per activation, much faster matrix multiplies on GPUs, and, with fp16, a loss-scaling trick to stop small gradients underflowing to zero. The lab's engine is pure Python with optional numpy and runs in full precision. Exercise 6 ports the model to PyTorch, where mixed precision is one `torch.autocast` context away.

### Reading a loss curve

The loss curve is the only window you have into a training run, so learn to read it:

- **Healthy:** a warmup ramp, a steep drop, then a long, slowly flattening tail. Train and validation loss stay close.
- **Overfitting:** training loss keeps falling while validation loss flattens and then *rises*. The model has started memorising.
- **Learning rate too high:** a spike in gradient norm in the first steps, then a loss that jumps around or never recovers. Watch the gradient norm, not the loss. It moves first.
- **Nothing learning:** loss flat at ln(vocab size). Check the learning rate is non-zero and that gradients actually reach the weights.

The lab writes per-step loss, learning rate and gradient norm to `out/loss_curve.tsv`, and the exercises make you produce each of these shapes on purpose. That is the fastest way to recognise them later.

---

## Deeper dive: cross-entropy, AdamW, and what the run cost

### Cross-entropy, and why step 0 should read ln V

For each position the model outputs a probability for every token in the vocabulary. The loss is the negative log of the probability it gave the *correct* one, averaged over every position in the batch:

$$ \mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T} \ln p_\theta(y_t \mid x_{\le t}) $$

A model that knows nothing assigns every token probability $1/V$, so its loss is:

$$ \mathcal{L}_{\text{uniform}} = \ln V = \ln 158 \approx 5.063 $$

The lab's step-0 loss is 5.079. Check this on any training job: if step 0 isn't close to $\ln V$, your initialisation or your data is wrong before a single update has happened.

**Perplexity** is the same number made readable: $e^{\mathcal{L}}$, roughly how many tokens the model is effectively choosing between. This run goes from 158 to about 3 ($e^{1.048} \approx 2.85$).

### Why AdamW

Adam keeps running averages of each parameter's gradient and squared gradient:

$$ m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t, \qquad v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2 $$

Classic L2 regularisation puts the decay into $g_t$, where Adam's per-parameter scaling then distorts it. AdamW (Loshchilov & Hutter, *Decoupled Weight Decay Regularization*) applies decay directly to the weights instead:

$$ \theta_t = \theta_{t-1} - \eta_t \left( \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon} + \lambda\, \theta_{t-1} \right) $$

The lab uses $\beta_1 = 0.9$, $\beta_2 = 0.95$, $\lambda = 0.01$, and decays only the 2-D weight matrices, never biases or LayerNorm gains. A test asserts it.

### What the run cost, in FLOPs

The standard estimate is **6 FLOPs per parameter per token**: 2 forward, 4 backward. Attention adds a term that grows with context length rather than parameter count:

$$ C \approx \left(6N + 12 \cdot L \cdot d \cdot n_{\text{ctx}}\right) D $$

For this run, $N = 94{,}032$, $L = 3$, $d = 48$, $n_{\text{ctx}} = 32$, and $D = 76{,}800$ tokens (300 steps × 8 × 32). That is 619,488 FLOPs per token, 91% of it in the $6N$ term, and **47.58 GFLOPs** in total: about $1.5 \times 10^{-13}$ of the $3.14 \times 10^{23}$ FLOPs estimated for GPT-3's training run (Brown et al., 2020).

The same arithmetic says the run is **under-trained**. It saw 0.8 tokens per parameter. The Chinchilla result (Hoffmann et al., 2022) puts compute-optimal at about 20, which here would be 1,880,640 tokens. That is a deliberate trade so the lab finishes in minutes.

---

## Defender's note: backdoors are planted at train time

A backdoored model behaves correctly on every input you test and wrongly on a trigger the attacker chose. **You cannot test a model into being clean.** Evaluation covers inputs you thought of; the trigger is, by design, one you didn't.

What you can do is make the training run provable. The lab ships three controls:

- **Determinism.** Weight initialisation, batch sampling, evaluation and text sampling each draw from their own seeded stream. Same seed, same environment, bit-identical loss curve, and a test asserts it. Be precise about scope: a different BLAS or numpy build can reorder a float summation and change the last bits, which is why real provenance pins the environment too.
- **Checkpoint hashing.** Change one weight by 0.0001 and the SHA-256 changes. Pin those hashes next to Lab 01's shard hashes and you have a chain: *these tokens, under this seed, produced these weights.*
- **JSON, not pickle.** Python's pickle executes code on load, so "download this checkpoint" can mean "run this program". Never `torch.load` an untrusted file without `weights_only=True`, and prefer `safetensors`.

None of this proves a model is *safe*. It proves the model is the one you trained, from the data you had. In Post 11 we plant a backdoor and see which of these controls notices.

---

## The lab: what you'll run

```bash
git clone https://github.com/santosh3743/build-it-break-it-become-it
cd build-it-break-it-become-it/labs/02-train-slm
pip install -r requirements.txt    # optional: just numpy, used for matmul
python run_demo.py                 # build data with Lab 01, train, sample, hash
python flops.py                    # the compute breakdown from the deeper dive
python tests/test_train.py         # or: python -m pytest -q  (56 tests in tests/)
```

Clone the whole repo. Lab 02 owns no tokenizer and no cleaning step: it calls Lab 01's `run_pipeline` and trains on whatever comes back. **Break Lab 01 and this lab's loss curve gets worse.** That is what a data dependency feels like from the inside.

Here is what it printed on a fresh run (CPU, numpy installed, 239 seconds of wall clock; the README quotes about two minutes on an unloaded machine). Trimmed to the key lines; nothing altered:

```
  166 raw documents in
    - 2 near-duplicates removed (MinHash/LSH)
    - 2 quality-filtered  {'too_short': 1, 'repetitive': 1, 'contaminated': 1}
    - 1 eval-contaminated document dropped
    - 2 PII spans redacted
  -> 161 documents · 19,086 tokens · vocab 158 · 75 shards
  -> 17,178 train / 1,908 val tokens

  config 'tiny': 94,032 parameters · 3 layers · 48 dim · context 32

  step |     lr    | train loss | grad norm
     0 | 0.0000000 |    5.0792  |   2.2844
    30 | 0.0030000 |    3.7374  |   1.3705
    90 | 0.0026842 |    1.7179  |   0.9959
   150 | 0.0018844 |    1.3026  |   0.9553
   225 | 0.0007822 |    1.0436  |   1.2550
   299 | 0.0003001 |    1.0650  |   1.2984

  uniform-guess baseline ln(158) .......  5.063
  training loss, first 10 steps .............  4.965
  training loss, last 10 steps ..............  1.040
  validation loss (held-out tokens) .........  1.048
  -> perplexity 158 -> 3

  TOTAL TRAINING COMPUTE ........ 47.58 GFLOPs
    tokens seen per parameter ... 0.8
```

And the same model generating text at four checkpoints in that one run:

| Step | What it wrote |
|---|---|
| **0** (untrained) | *once an learns remember seed tokenizer vocabulary table attention shows uncertainty [ within what predicts until until before once reproducibility evaluation with failure legible ]* |
| **99** | *once the embedding table constrains every gradient step , the learning rate schedule . at the context window . the data pipeline measures every gradient step* |
| **199** | *once a fixed , the loss curve shows it within an epoch . the residual stream carries the validation loss , the gradient learns the context window .* |
| **299** | *once the data because the gradients are clipped . the corpus is a subtle failure mode , the optimizer recovers the learning rate schedule .* |

Nothing was hand-picked; that is one seeded run, printed in order. Word salad at step 0, grammatical and slightly unhinged English by step 299.

What to notice:

- **Validation (1.048) sits right next to training (1.040).** No overfitting yet. Exercise 3 cuts the corpus to 10 documents and trains for 1,500 steps so you can watch the two curves split.
- **The tail is noisy.** Per-step train loss swings between 0.874 and 1.267 after step 200 (see `out/loss_curve.tsv`) because each batch is only 8 windows. The decaying learning rate is what stops that noise turning into drift.
- **Every checkpoint is hashed.** Re-run with the same seed and the four hashes come out identical.

What the lab simplifies: a word-level vocabulary of 158 rather than production BPE, a synthetic corpus of about 19k tokens, one CPU, full precision, and a Python loop over the batch instead of a tensor dimension. A 94k-parameter model on that corpus learns the *grammar of its corpus* and nothing else. It is not smart. But attention, the residual stream, cross-entropy, AdamW and the LR schedule are mechanically the same as in models many orders of magnitude larger. That is the reason to build it small enough to read. A `real` config (6 layers, 256 dim, about 5M parameters) runs the same code path, for hours on a CPU.

---

## What surprised me building this lab

I ran one exercise from `exercises.md`: the learning rate 10× too high (`learning_rate=3e-2`, everything else unchanged, same seed). The exercise predicts a gradient-norm spike in the first ten steps and a loss that never comes back.

Half of that happened. The gradient norm hit 20.66 at step 7, against a maximum of 2.98 anywhere in the default run. Then the loss recovered and kept falling, and finished *lower* than the default: 0.906 training over the last 10 steps and 0.872 validation, against 1.040 and 1.048.

Two things absorbed the spike: warmup kept the learning rate at step 7 to 0.007, and clipping at 1.0 cut that step's gradient to about a twentieth. On this model and corpus, the default was conservative. "Too high" is a property of the run, not a number to memorise. One seed, one run, so treat it as a lead, not a law.

---

## Word of the week

**Learning-rate schedule:** the recipe that changes the optimiser's step size over the course of training, usually a linear warmup from zero followed by a slow decay to a floor. Warmup protects the first steps, when the weights are random and the optimiser's statistics are unreliable. Decay lets the model settle instead of bouncing around the minimum. Get it wrong and the loss either explodes early or barely moves. It is the least glamorous hyperparameter and often the one that matters most.

---

## Try this

Before you run the lab, write down what you think the loss will be at step 0. The only information you need is the vocabulary size: 158. Then run it and compare with the first line of the training table. If you predicted about 5.06, you can now sanity-check any training run in the first second of its life. If step 0 had come out at 9, what would you check first?

**Next post:** our model writes grammatical text, but ask it a question and it just keeps writing. Post 3 turns a text predictor into an assistant with supervised fine-tuning and DPO, and shows that the two stages teach different things, measured in the same run.

---

*This is Post 2 of Build It, Break It, Become It, a hands-on series where every idea ships as code you can run. The labs are open source at github.com/santosh3743/build-it-break-it-become-it. If one teaches you something, a star on the repo is how the series finds its next reader.*
