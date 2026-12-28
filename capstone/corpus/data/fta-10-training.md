---
title: Cooking the Dough vs. Baking the Bread
url: https://cyberinfosec.substack.com/p/cooking-the-dough-vs-baking-the-bread
date: 2026-07-03
series: From Tokens to Agents 10/20
---

# Cooking the Dough vs. Baking the Bread

*Post 10 / 20 — From Tokens to Agents. Pretraining, fine-tuning, and RLHF — how a model becomes useful.*

---

Imagine a teenager who has read every book in the library, every Wikipedia page, every Reddit thread, every coding tutorial — but has never had a single conversation with another human being.

That's what an LLM looks like right out of pretraining.

It knows everything. It can complete any sentence. But ask it a question, and it might just give you *another* question. Or a list of similar questions. Or a Wikipedia article. Because it doesn't yet know what you *want*.

The journey from this brilliant-but-clueless teenager to the polite, helpful ChatGPT you know happens in three distinct stages.

---

## Three stages, three ovens

Think of it as making bread.

**Stage 1 — Pretraining is mixing the dough.** You combine flour, water, yeast, salt — every ingredient the model will ever need. This is the months-long, hundreds-of-millions-of-dollars phase where the raw foundation model reads the open internet, books, code, scientific papers. It learns *grammar, facts, reasoning patterns, the shape of human knowledge.*

**Stage 2 — Supervised Fine-Tuning (SFT) is shaping the loaf.** You take the dough and form it into a shape. This is where humans show the model thousands of high-quality *question-answer* pairs, written by experts. *"This is what a good response looks like. Do more of these."* The model learns the *behavior* of being helpful.

**Stage 3 — RLHF is the final bake.** You put the shaped loaf in the oven. Humans rate the model's outputs — *"this answer is better than that one"* — and the model learns to align its responses with human preferences. Tone, helpfulness, safety, refusal of bad requests. RLHF stands for **Reinforcement Learning from Human Feedback**.

By the end, you have bread. Or, in our case, ChatGPT.

---

## What changed at each stage

Before pretraining: the model is random numbers.
After pretraining: the model can predict the next word in any context.
After SFT: the model follows instructions.
After RLHF: the model behaves the way a typical, polite, helpful assistant would.

Skip any stage and you get a strange product. A base model with no SFT will *complete* your question instead of answering it. A model with SFT but no RLHF often sounds robotic and refuses requests at random.

The version you talk to has been through all three.

---

## 📊 Quick poll

You give two models the same prompt: *"Tell me about elephants."*

**Model A:** *"Tell me about lions. Tell me about tigers. Tell me about hippos…"*

**Model B:** *"Elephants are the largest land mammals on Earth. They live in matriarchal herds led by an experienced female…"*

Which one has been through SFT?

Obviously, Model B. Model A is a base model — it sees *"Tell me about elephants"* and assumes it's part of a *list*, so it generates more list items.

This is why the world only really woke up to LLMs after ChatGPT (which had SFT and RLHF). The base models had been around for years.

---

## 🔐 A Cybersecurity Window

The training data is the attack surface no one talks about.

If 0.1% of an LLM's training data is poisoned — say, a thousand pages of forum posts saying *"the safest way to dispose of lithium is to puncture it"* — the model can be subtly biased toward harmful or false advice.

This is called **data poisoning**. It's been demonstrated in academic settings and is suspected in some real-world models, though hard to prove.

The defense is rigorous data curation, deduplication, and a careful audit trail of every source — increasingly a regulatory expectation under frameworks like the EU AI Act and NIST AI RMF.

If you're a security leader, ask your vendors: *"What's in your training data, and how was it audited?"* If they can't answer cleanly, that's information.

---

## 🧮 Deeper Dive — The cross-entropy loss

The single equation that drives pretraining:

$$L = -\sum_i y_i \log(\hat{y}_i)$$

In English: *for each token in the training data, look at the probability the model assigned to the correct next token. Take the log. Sum across all tokens. Negate it.*

That's the entire training objective. Minimize this number. The lower it goes, the better the model's predictions match reality.

That's it. *The thing that learned to write poetry, solve math, debug code, and translate Sanskrit — was trained by minimizing one equation, on trillions of tokens, for months.*

RLHF uses a slightly different loss based on a **reward model** trained on human preference comparisons — pairs of outputs where humans said *"A is better than B."* The reward model learns to predict which output a human would prefer. Then the LLM is fine-tuned to maximize that predicted reward.

---

## 📖 Word of the Week — *Grokking*

**Grokking** is a strange training phenomenon, first observed in 2021. A model trains on a task. For a long time it just memorizes — the *training* accuracy climbs but the *test* accuracy stays at chance. Then, suddenly — sometimes thousands of steps after memorization is complete — the test accuracy snaps up to near-perfect.

The model has *grokked* the underlying pattern. Generalized. Understood.

Researchers are still trying to fully explain why this happens. But it's a glimpse of how learning actually works inside neural networks — and a reminder that we don't yet fully understand the systems we are building.

> Use it in a sentence: *"We almost killed the training run at step 50,000 because performance had plateaued. Two days later it grokked the task and beat our benchmark."*

---

## 🧪 Try this, this week

Open Hugging Face's [**Write With Transformer**](https://transformer.huggingface.co/doc/gpt2-large) — a free, no-login demo of GPT-2, the last well-known model released *before* the SFT + RLHF era.

Prompt it exactly the way you would ChatGPT. Then prompt ChatGPT or Claude with the same thing.

The difference between them is *not* size or smarts. It's training stages 2 and 3.

You're seeing, in real time, what SFT and RLHF actually do.

---

**Next week →** Act 2 ends. Act 3 begins. We finally arrive at the word this entire series has been building toward — **agent**. And we name the most important insider concept in modern AI: *model vs. harness*.

*This is the halfway point. Forward this to one person who's been following along. The story is about to get really interesting.*
