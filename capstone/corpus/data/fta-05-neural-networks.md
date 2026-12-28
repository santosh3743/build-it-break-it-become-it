---
title: Neural Networks: A Voting Committee of Tiny Decision-Makers
url: https://cyberinfosec.substack.com/p/neural-networks-a-voting-committee
date: 2026-06-16
series: From Tokens to Agents 5/20
---

# Neural Networks: A Voting Committee of Tiny Decision-Makers

*Post 05 / 20 — From Tokens to Agents. Where everything you've read so far becomes a stepping stone for the modern era.*

---

Your brain has about 86 billion neurons. They vote on every decision you make — should I be afraid of that shadow, should I laugh at that joke, should I eat that second samosa.

A small AI model today has about 7 billion artificial neurons. Different substrate, similar idea.

This essay is about how artificial neurons learn to vote well.

---

## A school where students grade their own homework

Imagine a school with three rooms.

In **Room 1**, twenty students each look at a math problem and shout out their guess.

In **Room 2**, twenty *other* students listen to Room 1, weigh what each student said, and shout out their *own* guess.

In **Room 3**, twenty *final* students listen to Room 2 and produce the school's official answer.

Now here's the trick. After every problem, the principal walks in and tells the school how wrong the answer was. The students don't just accept it — they backtrack. The Room 3 students figure out which Room 2 students misled them and trust those students less next time. The Room 2 students do the same with Room 1.

That's a neural network. That's also how it learns.

- Room 1 is the **input layer**.
- Room 3 is the **output layer**.
- Everything between is a **hidden layer**.
- The "trust" between students is a **weight**.
- The principal's feedback is the **loss function**.
- The backtracking process is **backpropagation**.

This is, in spirit, every neural network ever built.

---

## A single neuron, drawn

A single artificial neuron does three things:

1. Takes a bunch of inputs (numbers).
2. Multiplies each one by a weight (how much it trusts that input).
3. Adds them all up. If the sum is big enough, it fires. Otherwise, it stays quiet.

That's it.

A neuron is a tiny vote-counter. A network is millions of vote-counters, arranged in layers, all voting on each other's votes.

---

## 📊 Quick poll

Where in your daily life do you already use neural networks (whether you realize it or not)?

- Face unlock on my phone
- Music recommendations on Spotify
- Email spam filter
- Voice typing
- Photo search (typing "beach" in Google Photos)

The right answer is *all five*. The honest reaction is *"I had no idea it was that many."*

---

## 🔐 A Cybersecurity Window

Neural networks reshaped anti-virus.

For thirty years, anti-virus was a giant list of known bad-file fingerprints. If your file matched, it was blocked. Otherwise, it slipped through.

Then came **zero-day** malware — brand-new threats with no fingerprint on file.

Neural networks learned to flag malware not from fingerprints, but from *behavior patterns*. A file that opens, encrypts files, and contacts a foreign server — even if no one has seen this exact file before — gets blocked.

*Pattern beat memorization.* Once again. This is the through-line of the whole series.

---

## 🧮 Deeper Dive — The neuron's equation

A single artificial neuron computes:

$$\text{output} = \sigma\left(\sum_{i=1}^{n} w_i x_i + b\right)$$

Where:

- $x_i$ = each input.
- $w_i$ = the weight on each input (how much the neuron trusts it).
- $b$ = a bias (the neuron's default lean).
- $\sigma$ = an activation function — a way of saying *"did the sum cross the threshold to fire?"*

Training the network means *finding the right weights*. We do this through **gradient descent** — imagine rolling a ball down a hilly landscape where the height of the hill is "how wrong the network is." The ball settles into the lowest point. That's the trained network.

It's all calculus. But the metaphor (downhill ball) carries you 90% of the way there.

---

## 📖 Word of the Week — *Emergence*

**Emergence** is when new abilities appear suddenly at scale, not predictable from smaller models. GPT-2 couldn't do arithmetic. GPT-3, ten times bigger, quietly could. Nobody trained it to. The ability just appeared.

It's the most surprising and least understood property of modern AI. Capabilities show up like dawn — slow, then sudden.

> Use it in a sentence: *"Multi-step reasoning was an emergent property of large models. Nobody trained for it. It just appeared somewhere between 70B and 200B parameters."*

---

## 🧪 Try this, this week

Open the [TensorFlow Neural Network Playground](https://playground.tensorflow.org/) in your browser — built by Daniel Smilkov and Shan Carter. Under "Which dataset do you want to use?" pick the spiral pattern. Hit *play*.

Watch a 2-layer neural network learn to separate the two spirals. It takes about thirty seconds.

You are watching the simplest version of the thing that powers ChatGPT, Claude, your phone's face unlock, and your Netflix recommendations — all at once.

---

**Next week →** We go inside an LLM. First stop: **tokens** — the LEGO bricks of language for every modern AI. Why the word "unbelievable" might be three tokens, why one Hindi character can be four, and why this matters to your wallet when you use ChatGPT.

*Act 1 ends here. From next week, we go under the hood. Forward this to anyone who keeps asking "what even is a neural network?" — this post is the short answer.*
