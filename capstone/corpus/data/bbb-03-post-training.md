---
title: Post-Training: Turning a Text Predictor Into an Assistant
url: https://cyberinfosec.substack.com/p/post-training-turning-a-text-predictor
date: 2026-10-20
series: Build It, Break It, Become It 3/18
---

# Post-Training: Turning a Text Predictor Into an Assistant

**Subtitle (Substack field):** Build It, Break It, Become It — Post 3 of 18. The base model has read everything and can do nothing you asked. Two training stages fix that, and they teach two different things.

---

> **⛭ LAB INCLUDED** · `labs/03-post-training` · Difficulty ⚙⚙⚙ · CPU-only, no GPU, no torch, about 2–5 min · ~60 min to read + play
> github.com/santosh3743/build-it-break-it-become-it

---

Last week we trained a 94k-parameter transformer from scratch and watched it learn the grammar of its corpus. Ask it a question, though, and it just keeps writing.

This week we run the stack that fixes that: pretraining, then supervised fine-tuning (SFT), then Direct Preference Optimization (DPO), on the same eight held-out prompts. The headline number from the lab is a preferred-style score of **1.12 → 1.12 → 3.50**.

Read that carefully. SFT moved the style score not at all. DPO more than tripled it, and DPO was never shown a single new answer. It only saw which of two answers it already knew was preferred. Post-training isn't one step; it is two signals, learned by two losses, and you can watch them move different numbers in the same run.

*From Tokens to Agents* Post 10 described this stage by analogy. Here you run it.

---

## The post-training stack, stage by stage

### Why a base model can't follow instructions

Pretraining optimises one thing: predict the next token of internet-style text. Nothing in that objective says a question is a *request*. To a base model, "what does the learning rate do" is the opening of a document, and the most likely continuation is more document. The lab's base model, asked exactly that, produces *"near duplicate removal before and after every change to the corpus . the corpus . the effect of the attention"*. Fluent, on-domain, and not an answer.

### Stage 1: supervised fine-tuning teaches the format

SFT trains on instruction/response pairs wrapped in a **chat template**. In the lab it is two tags: `instruction : ... response : ...`. Trivial here, load-bearing everywhere: the model learns that text after the response tag is something it is supposed to *produce*.

Two details matter more than they look:

- **Response-only loss.** The loss is computed only on response tokens. Otherwise the model is also trained to generate the questions, and gradient is spent on how prompts are phrased. The lab adds one autograd op, `select_rows`, to do exactly this.
- **SFT imitates whatever it is given.** Real SFT data is scraped, crowd-written or distilled, and filtered for format and safety, not for taste. The lab mirrors that deliberately: its SFT set holds 140 sequences, both the hedged answer and the absolute one for each of 70 instructions. Both are fluent and on-topic, so both would survive a format filter. SFT learns the template and keeps the mix. That is why the style score doesn't move.

SFT has no mechanism for learning that one valid answer is *better* than another. That is what the next stage is for.

### Stage 2: preference optimisation teaches the choice

Three families, and when each wins:

**RLHF with PPO** (Ouyang et al., 2022, the InstructGPT recipe). Train a reward model on human rankings, then optimise the policy against it with PPO (Schulman et al., 2017) and a KL penalty that keeps it close to the SFT model. Flexible and powerful, and expensive: four models in memory (policy, reference, reward, value), online sampling, and a famously touchy training loop. It wins when you need online exploration and have the infrastructure.

**DPO** (Rafailov et al., 2023). The insight is that the RLHF objective has a closed-form optimal policy, so the reward is already implied by the policy's log-probabilities. You drop the reward model and the sampling loop and train a classification loss directly on (chosen, rejected) pairs. Two models, offline, one training run. It wins when you have preference pairs and want stability on modest hardware. It is what the lab runs.

**GRPO** (Shao et al., 2024, introduced in DeepSeekMath). When correctness is *checkable* (a unit test passes, a sum evaluates) you don't need a human ranking or a learned reward model. Sample a group of answers per prompt, score each with a verifier, and use the group mean as the baseline instead of a value network. It wins for reasoning tasks with verifiable rewards.

### KL regularisation, and why models drift

Every one of these methods anchors the policy to a frozen **reference** model. Without the anchor, the optimiser finds the cheapest way to satisfy the objective, and the cheapest way is rarely what you meant.

The lab demonstrates this precisely. Its objective is DPO plus a small supervised term on the chosen answer, weighted 0.5. Set that weight to 0 and every training metric improves: on my run, DPO loss fell from 0.693 to 0.001, the implicit margin reached 9.034, and preference accuracy hit 100%. The model now answers *"explain gradient clipping"* with *". is . . . . . is . is . . . . . is . . . ."*. DPO only asks the gap between chosen and rejected to grow, and the cheapest way to widen a gap is to wreck the shared distribution so the rejected answer collapses faster. The style metric scored that broken model at 3.75, *higher* than the healthy one. Read samples, not just losses. The Llama 3 report describes adding the same kind of NLL term on chosen responses to its DPO stage (Dubey et al., 2024).

### LoRA and QLoRA: so it runs on one GPU

Full fine-tuning updates every weight. **LoRA** (Hu et al., 2021) freezes the base model and learns a low-rank update $\Delta W = BA$ for selected matrices, so you train a small fraction of the parameters and ship a small adapter. **QLoRA** (Dettmers et al., 2023) stores the frozen base in 4-bit precision and trains LoRA adapters on top; the paper fine-tunes a 65B-parameter model on a single 48GB GPU. Together these are why preference tuning moved from lab clusters to single machines. The lab doesn't use them: at 63,888 parameters, full fine-tuning is the cheap option.

---

## Deeper dive: from the RLHF objective to the DPO loss

RLHF maximises reward while penalising divergence from the reference policy:

$$ \max_{\pi}\; \mathbb{E}_{x,\; y \sim \pi}\big[r(x,y)\big] \;-\; \beta\, \mathrm{KL}\big(\pi(\cdot \mid x)\,\|\,\pi_{\text{ref}}(\cdot \mid x)\big) $$

The optimum has a closed form, $\pi^*(y \mid x) \propto \pi_{\text{ref}}(y \mid x)\, e^{r(x,y)/\beta}$. Rearranged, the reward is implied by the policy:

$$ r(x,y) = \beta \ln \frac{\pi(y \mid x)}{\pi_{\text{ref}}(y \mid x)} + \beta \ln Z(x) $$

Substitute that into a Bradley–Terry preference model and the partition function $Z(x)$ cancels between the chosen answer $y_w$ and the rejected $y_l$:

$$ \mathcal{L}_{\text{DPO}} = -\ln \sigma\!\left( \beta \left[ \ln \frac{\pi(y_w \mid x)}{\pi_{\text{ref}}(y_w \mid x)} - \ln \frac{\pi(y_l \mid x)}{\pi_{\text{ref}}(y_l \mid x)} \right] \right) $$

At step 0 the policy *is* the reference, the bracket is 0, and the loss is $\ln 2 = 0.693$. That is why the lab's margin starts at exactly 0.000.

The gradient carries a weight of $\beta\,\sigma(-\text{margin})$, an automatic difficulty weighting. `dpo_loss.py` prints it on toy numbers with $\beta = 0.1$: at margin 0 the weight is 0.050; at margin 1.0 it falls to 0.027; at margin −1.0 (the policy prefers the *rejected* answer) it rises to 0.073. Pairs the model already gets right stop pulling. Nobody designed that; it falls out of the algebra.

PPO, by contrast, maximises a clipped surrogate $\mathbb{E}\big[\min(\rho A,\ \mathrm{clip}(\rho, 1-\epsilon, 1+\epsilon)A)\big]$, where $\rho$ is the new-to-old probability ratio and $A$ an advantage from a learned value function. GRPO keeps the clipped ratio but replaces the value function with the group: $A_i = (r_i - \text{mean}(r)) / \text{std}(r)$. In `dpo_loss.py`, verifier scores `[1, 0, 1, 0, 1, 0, 0, 1]` become advantages `[1, -1, 1, -1, 1, -1, -1, 1]`. The reward is a test, not a model.

---

## Defender's note: preference data is a steering wheel

Pretraining data is enormous, and one bad document is diluted by billions of good ones. Preference data is the opposite: thousands of ranked pairs, often produced by a small group of raters or by another model, and every pair pushes directly on *what the model chooses to say*. That makes it a high-leverage place to attack.

- **Poisoned preferences.** Rank a slice of pairs to favour an attacker's behaviour when a trigger appears. Rando & Tramèr (2023) showed that poisoning RLHF data can plant a universal jailbreak trigger.
- **Learned sycophancy.** If raters prefer answers that agree with them, preference optimisation faithfully teaches agreement over accuracy (Sharma et al., 2023). The lab's word-count metric is a deliberate caricature of the same thing: it rewards *sounding* careful.
- **Alignment is not a security boundary.** Post-training changes what a model *usually* does, not what it *can* do. A model that refuses politely after DPO can still be steered by a prompt it was never trained against, which is where Act II's prompt-injection post picks up.

The controls are provenance on every pair (who ranked it, when), agreement checks between raters, and evaluation per slice rather than only in aggregate. In Post 11 we poison a training pipeline and measure which of those notices.

---

## The lab: what you'll run

```bash
git clone https://github.com/santosh3743/build-it-break-it-become-it
cd build-it-break-it-become-it/labs/03-post-training
pip install -r requirements.txt    # optional: just numpy, used by Lab 02's matmul
python run_demo.py                 # pretrain -> SFT -> DPO, then the comparison
python dpo_loss.py                 # the deeper-dive maths on toy numbers
python -m pytest -q                # 22 tests
```

Clone the whole repo. Lab 03 owns no engine: it loads Lab 02's autograd, model and trainer and Lab 01's tokenizer by file path, and adds two autograd ops (`select_rows`, `log_sigmoid`) and one loss. Post-training isn't a different kind of machine. It is the same gradient descent pointed at a different objective.

Here is what it printed on a fresh run (CPU, numpy installed; the README quotes about two minutes). Trimmed to the key sections; nothing altered:

```
  pretrain loss .........  4.801 ->  0.618   (120 steps)
  SFT loss ..............  5.558 ->  0.424   (260 steps)
  DPO loss ..............  0.867 ->  0.158   (60 steps)
  DPO implicit margin ...  0.000 ->  7.324
  DPO preference acc ....     0% ->   100%

  > explain gradient clipping
      base | table changes how the how the model behaves during training
           | . near duplicate removal depends on the data and the
       SFT | based on the corpus , weight decay typically controls how fa
           | st the model moves . measure it . measure it
       DPO | typically weight decay matters measured runs , the residual
           | stream depends on the . measure before changing it . measu

  model | mean style score | follows format
   base |             1.12 |           100%
    SFT |             1.12 |           100%
    DPO |             3.50 |           100%

  matchup                     | wins | losses | ties | win rate
        base vs SFT           |    3 |      5 |    0 |  37.5%
        base vs DPO           |    0 |      8 |    0 |   0.0%
         SFT vs DPO           |    0 |      5 |    3 |   0.0%
```

What to notice:

- **The DPO loss starts at 0.867, not 0.693.** The margin starts at exactly 0, so the DPO term is $\ln 2$; the extra comes from the 0.5 × NLL regulariser on the chosen answer.
- **base → SFT is the format.** The base model continues your text; SFT answers it. The style score doesn't move because the SFT data held both styles. (The base model still scores 1.12 because its pretraining prose contains words such as "corpus" that the metric counts.)
- **SFT → DPO is the preference.** DPO wins or ties on all eight prompts against SFT and wins all eight against the base model.
- **It answers the wrong question.** Asked about gradient clipping, it talks about weight decay. A model this small learns the template and the style of an answer, not which topic maps to which content.
- **"Follows format" reads 100% for all three.** The check only looks for an echoed instruction tag, and the base model fails by rambling, not echoing. Exercise 1 replaces it with a measure that can see the difference.

What the lab simplifies: a 63,888-parameter model with a 119-word vocabulary, 70 synthetic preference pairs, full fine-tuning instead of QLoRA, no TRL, and a word-count metric where production uses human raters or an LLM judge. The word count is a choice: a claim like "DPO shifted the distribution" shouldn't depend on a second model's opinion. What transfers is every mechanism: response masking, the frozen reference, the implicit reward and the difficulty-weighted gradient.

---

## What surprised me building this lab

I ran Exercise 3's β sweep at one setting: `dpo_beta=1.0` instead of the default 0.1, everything else unchanged.

I expected a different model. I got the same scorecard. Mean style score: 3.50, identical to the default. The SFT-versus-DPO record shifted from 0–5–3 to 0–6–2.

The interesting number is the margin. It finished at 12.066, against 7.324 by default, which looks like the policy moved *further*. It didn't. The lab reports the margin already multiplied by β, so the raw log-ratio gap was about 12 nats at β = 1.0 against about 73 at β = 0.1. The policy moved roughly a sixth as far from its reference and landed on the same style score. On this metric, most of the default run's drift bought nothing. One run per setting, so it's a lead to chase, not a rule.

---

## Word of the week

**DPO (Direct Preference Optimization):** a way to align a model directly from pairs of preferred and rejected answers, with no separate reward model and no reinforcement-learning loop. It rests on the observation that, for the KL-regularised RLHF objective, the reward is implied by the ratio of the policy's probabilities to a frozen reference model's. That turns alignment into a single, stable classification-style training run, which is why it spread so quickly.

---

## Try this

Exercise 4 in the lab, prediction first. Change `sft_texts()` in `preference_data.py` so SFT trains on the **chosen** responses only, and write down what you expect the SFT and DPO style scores to be. Then run it. If the SFT → DPO jump mostly disappears, you have just seen what a comparison table looks like when the SFT data has quietly done the preference work, and why the default lab trains SFT on both styles.

**Next post:** the scorecard in this lab is a word count, chosen because it can't be argued with. Real evaluation can't be that simple. Post 4 builds evaluation that means something, including LLM-as-judge and the biases that come with it.

---

*This is Post 3 of Build It, Break It, Become It, a hands-on series where every idea ships as code you can run. The labs are open source at github.com/santosh3743/build-it-break-it-become-it. If one teaches you something, a star on the repo is how the series finds its next reader.*
