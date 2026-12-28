---
title: The Transformer: The Engine Inside ChatGPT, Claude, Gemini
url: https://cyberinfosec.substack.com/p/the-transformer-the-engine-inside
date: 2026-06-30
series: From Tokens to Agents 9/20
---

# The Transformer: The Engine Inside ChatGPT, Claude, Gemini

*Post 09 / 20 — From Tokens to Agents. Assembling everything from Weeks 6, 7, 8 into one machine.*

---

Open the hood of any modern LLM and you see the same engine.

GPT-4. Claude. Gemini. Llama. Mistral. DeepSeek. Different companies. Different training data. Same engine.

It's called the **Transformer**. Today we're going to look at it.

---

## A chocolate factory, with stations

Imagine a chocolate factory.

Raw cocoa enters at one end. It travels along an assembly line. Each station does one job — grinding, refining, mixing, tempering, molding. By the time it reaches the other end, you have a perfect chocolate bar.

A Transformer is the same. Text enters at one end. It travels along a stack of layers. Each layer does one job — break into tokens, look up embeddings, run attention, transform with a neural network, repeat. By the time it reaches the other end, you have… the next word.

That's the part that's surprising on first encounter. *A Transformer only ever produces one word at a time.* The next word, given everything that came before.

To produce a whole paragraph, it runs the assembly line over and over, each time using the just-produced word as input for the next run.

This is called **auto-regressive** generation. It's the heartbeat of every chatbot.

---

## What's inside a Transformer "block"

A modern LLM is a stack of identical blocks, one on top of the other. Claude has roughly 80 blocks. GPT-4 may have 120 or more. Each block contains:

1. **Multi-head attention.** From last week — the spotlight that decides which other words matter.
2. **A small feed-forward neural network.** From Post 5 — the voting committee, applied per-token.
3. **Residual connections.** A "skip" wire that lets information bypass the block if it doesn't need processing.
4. **Layer normalization.** A stabilizing math step that keeps numbers from exploding.

That's it. Eighty of these, stacked. Each one refines the representation a little more.

By the time the data reaches the top of the stack, the model is ready to predict the next token.

---

## 📊 Quick poll

GPT-2, released in 2019, had 1.5 billion parameters.

GPT-4, released in 2023, is estimated at about 1.8 *trillion* — roughly 1,200 times bigger.

Both use the same Transformer architecture. The difference is *scale*.

What do you think mattered most for the jump in capability?

- More parameters (the model is bigger)
- More training data (it read more)
- More compute (it trained longer)
- All three, roughly equally

The honest answer from the research community: *all three*. The **scaling laws** (Post 2's Word of the Week) predict that you need all three to scale together.

---

## 🔐 A Cybersecurity Window

Model architecture is now sensitive intellectual property.

When Meta released the *weights* of Llama, they did not release the full training recipe. When DeepSeek released their training paper in early 2026, every other lab read it the way intelligence agencies read each other's manuals.

This matters for security because *model theft* — exfiltrating proprietary weights or training pipelines — is now a billion-dollar problem. We've seen targeted attacks on labs, on cloud providers hosting weights, and on supply-chain libraries that touch model checkpoints.

The Transformer architecture itself is public. But the specific recipe — data mix, hyperparameters, fine-tuning method — is what makes Claude *Claude* and not just "a Transformer." That recipe is increasingly worth more than the source code of most enterprise software.

---

## 🧮 Deeper Dive — How big is "big"?

A rough mental model:

| Era | Model | Parameters | Approximate cost to train |
|---|---|---|---|
| 2018 | BERT | 340M | ~$10K |
| 2020 | GPT-3 | 175B | ~$5M |
| 2023 | GPT-4 (est.) | 1.8T | ~$100M+ |
| 2026 | Frontier models (est.) | 5T+ | $500M – $1B+ |

The capability has grown roughly with $\log(\text{compute})$. Every order of magnitude of compute reliably yields measurable jumps in capability.

This is also why only a handful of labs can train frontier models. It is no longer a software project. It is a billion-dollar engineering project requiring rare hardware, custom data pipelines, and specialized talent.

---

## 📖 Word of the Week — *Mixture of Experts (MoE)*

A **Mixture of Experts** model is a Transformer where each token is routed through only a few "expert" sub-networks rather than the whole model. Imagine the chocolate factory having twenty parallel assembly lines, and each piece of cocoa only goes through two of them based on what kind of cocoa it is.

The result: *much cheaper inference* (you only run a fraction of the model per token) at *similar quality* to a dense model many times the size.

GPT-4 is widely believed to be MoE. So is Mixtral. So is the latest DeepSeek. The "rumored 1.8 trillion parameters" of GPT-4 is misleading — only ~200 billion are active per token.

> Use it in a sentence: *"Our inference costs dropped 60% after we switched to an MoE backbone. Same quality, fewer FLOPs per token."*

---

## 🧪 Try this, this week

Ask your favorite LLM:

> *"Walk me through what happens inside you, step by step, when I send the word 'hello.' Use the chocolate factory metaphor."*

If you've followed this series, you'll be able to evaluate whether the model's explanation is accurate. (Most LLMs do a surprisingly good job here — because they've read this exact kind of explanation in their training data.)

You're now able to evaluate AI. That itself is a milestone.

---

**Next week →** A Transformer right out of training is like a teenager who's read every book but never met another person. Then comes the polishing. **Pretraining, fine-tuning, RLHF** — how a raw model becomes ChatGPT.

*Forward this to the engineer in your life who keeps saying "it's just a Transformer." They aren't wrong. But the word does a lot of work.*
