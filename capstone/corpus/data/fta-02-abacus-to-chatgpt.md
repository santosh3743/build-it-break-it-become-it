---
title: From Abacus to ChatGPT
url: https://cyberinfosec.substack.com/p/from-abacus-to-chatgpt
date: 2026-06-05
series: From Tokens to Agents 2/20
---

# From Abacus to ChatGPT

*Post 02 / 20 — From Tokens to Agents. A short, honest history of teaching machines to think.*

---

In the summer of 1956, a small group of mathematicians and computer scientists met at Dartmouth College for an eight-week workshop. Their goal, as written in the funding proposal: *"to find how to make machines use language, form abstractions and concepts… and improve themselves."*

They thought they could solve it in a single summer.

It took seventy years.

---

## Pretend AI is a child

Born in 1956. Grown up by 2026. Let's walk through the decades.

**1950s–1970s — Toddler with a rulebook.**
The earliest AI tried to think by following written rules. *If the patient has a fever and a rash, suggest measles.* Clever — but brittle. The toddler memorized millions of rules and stumbled on anything new.

**1980s — Schoolkid with flashcards.**
Expert systems were the product of the decade. Specialists wrote down everything they knew as if-then rules. The schoolkid could diagnose blood diseases, configure computer systems, play chess. But every new domain needed a fresh rulebook. Funding eventually collapsed. Historians call this the **AI Winter**.

**1990s–2000s — Teenager who learned by observation.**
Statistical machine learning quietly took over. Instead of writing rules, researchers gave the machine examples and let it find patterns. Google Search. Netflix recommendations. Spam filters. All statistical ML. The teenager wasn't flashy. She was useful.

**2010s — College student who suddenly saw clearly.**
In 2012, a neural network called *AlexNet* won an image-recognition contest by a margin no one had seen before. That was the spark. **Deep learning** — neural networks with many layers — became the dominant approach. By 2016, *AlphaGo* beat the world champion at Go. The college student was unmistakably gifted.

**2020s — Adult who learned to read everything.**
In 2017, a paper called [*Attention Is All You Need*](https://arxiv.org/abs/1706.03762) introduced the **Transformer** architecture (we'll come back to it in Post 8). It let machines read text the way a human does — paying *attention* to which words matter at any given moment.

By 2020, GPT-3 could write paragraphs.
By 2022, ChatGPT could converse.
By 2024, agents could act.

Seventy years to grow up. Then everything in five.

---

## 📊 Quick poll

Which milestone feels biggest to you?

- 1997 — Deep Blue beats Kasparov at chess
- 2011 — IBM Watson wins Jeopardy
- 2016 — AlphaGo beats Lee Sedol at Go
- 2022 — [ChatGPT crosses 100 million users in 2 months](https://www.reuters.com/technology/chatgpt-sets-record-fastest-growing-user-base-analyst-note-2023-02-01/)

Two of these were *specialists*. Two were *generalists*. Spot the difference — it explains why 2022 felt different from all the others.

---

## 🔐 A Cybersecurity Window

The history of security follows the same arc, twenty years behind AI.

The 1990s used **signatures**: *"if a file's fingerprint matches this list of known viruses, block it."* A toddler with a rulebook.

The 2010s used **behavioral analytics**: *"if this user's activity looks like fraud based on past patterns, alert someone."* A teenager learning by observation.

Today we're entering the era of **autonomous response**: AI agents that detect, decide, and act on threats without waiting for a human.

Same arc. Different industry. We're in the early days.

---

## 🧮 Deeper Dive — Why did AI Winter happen?

In 1969, Marvin Minsky and Seymour Papert published a book that proved single-layer **perceptrons** — the earliest neural network — couldn't solve a basic logic problem called **XOR** (the "either-but-not-both" operation).

Funding dried up. The field cooled for fifteen years.

The fix, ultimately, was *more layers*. A multi-layer network can solve XOR easily. But it took until the 1980s for researchers to figure out how to train those deeper networks (using a technique called **backpropagation**, which we cover next week in Post 5).

The lesson: a single capability gap can pause an entire field for a generation. Solving the *next* gap — reliable agent reasoning — is what most of today's AI labs are racing to do.

---

## 📖 Word of the Week — *Scaling Laws*

**Scaling laws** are the observed rule that AI model capability grows *predictably* as you increase three things — parameters (the model's size), data (what it reads), and compute (how long you train it).

OpenAI and DeepMind published the formulas around 2020. Suddenly the question stopped being *"is this approach going to work?"* and became *"how much money do we need?"*

> Use it in a sentence: *"The reason every major lab is spending billions on training runs is that the scaling laws still hold — every order of magnitude of compute reliably produces a smarter model."*

---

## 🧪 Try this, this week

Open [ELIZA in your browser](https://www.masswerk.at/elizabot/eliza.html) — Norbert Landsteiner's clean JavaScript port of the 1966 MIT original. Chat with it for a minute. *("I am the psychotherapist. Please, describe your problems…")*

Then chat with ChatGPT or Claude for a minute.

You're not comparing two products. You're comparing two centuries of progress, telescoped into a single afternoon.

---

**Next week →** How do you teach a computer to *read* in the first place? The pre-deep-learning era of natural language processing, and why "Time flies like an arrow; fruit flies like a banana" broke every translation program ever built.

*If a friend keeps asking you to explain "why is AI suddenly everywhere?" — this post is the short answer. Forward it.*
