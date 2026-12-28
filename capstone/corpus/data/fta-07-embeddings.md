---
title: Embeddings: Giving Every Word an Address
url: https://cyberinfosec.substack.com/p/embeddings-giving-every-word-an-address
date: 2026-06-23
series: From Tokens to Agents 7/20
---

# Embeddings: Giving Every Word an Address

*Post 07 / 20 — From Tokens to Agents. How AI knows "king" and "queen" are related — without anyone telling it.*

---

A token, by itself, is just a number. The token `2387` could be "love." It could also be "submarine." Inside the model, neither has meaning yet.

So how does the model learn that "king" and "queen" belong together, and "king" and "spaghetti" don't?

It gives every word an *address*.

---

## A city map for meaning

Imagine a city. Every word in the language lives somewhere in it.

The food district has *pizza*, *pasta*, *biryani*, *dosa*, *sushi*. They share a neighborhood.

The royalty district has *king*, *queen*, *prince*, *throne*, *palace*. Different neighborhood.

The emotion district has *happy*, *sad*, *furious*, *delighted*. Yet another.

Words in the same neighborhood share meaning. Words in distant neighborhoods don't.

This city is what AI researchers call a **latent space** or **embedding space**. Every word is a point in it. The model learns these points during training, by reading billions of sentences and noticing which words appear in similar contexts.

---

## The famous trick

In 2013, [researchers at Google](https://arxiv.org/abs/1301.3781) showed something remarkable.

If you take the embedding (the city address) of "king," subtract the embedding of "man," and add the embedding of "woman" — you land almost exactly on "queen."

> king − man + woman ≈ queen

Try it the other way:

> Paris − France + Italy ≈ Rome

> walking − walk + swim ≈ swimming

This was the moment the field realized: *the model isn't just memorizing words. It's organizing them by meaning, automatically, from raw text.*

No one programmed the relationship between gender and royalty. No one labeled "Paris" as the capital of France. The model figured it out from how those words were used.

---

## 📊 Quick poll

Without looking anything up, which pair would you guess has the closest embedding?

- *dog ↔ cat*
- *dog ↔ puppy*
- *dog ↔ leash*
- *dog ↔ bark*

Your intuition is probably right — and the model agrees with you for the same reason. They all *appear in similar contexts*. (The answer, in most models: dog ↔ puppy is closest. Drop your guess in the comments.)

---

## 🔐 A Cybersecurity Window

Embeddings power modern phishing detection.

The old approach: look for the literal phrase "wire transfer" or "send password" in an email. Easy to bypass — attackers used "settle the invoice" or "share your credentials."

The new approach: convert every incoming email into an embedding, and compare it to a library of embeddings from known phishing emails. If your "settle the invoice" email lives in the same neighborhood of meaning-space as last month's wire fraud attempt — flag it.

The attacker can change the *words*. They can't easily change the *meaning*.

This is why semantic phishing detection has been one of the bright spots of applied AI in security.

---

## 🧮 Deeper Dive — How "close" is measured

An embedding is a list of numbers — usually 768, 1536, or 4096 of them. A model with bigger embeddings can store more nuance per word.

To measure how close two words are, we use **cosine similarity**:

$$\cos(\theta) = \frac{\vec{A} \cdot \vec{B}}{||\vec{A}|| \cdot ||\vec{B}||}$$

In plain English: *the angle between the two vectors.* If they point the same direction, cosine = 1 (identical). If they're perpendicular, cosine = 0 (unrelated). If they point opposite, cosine = -1 (opposites).

For a toy example with 3-D vectors:

- $\vec{A}$ = [0.9, 0.4, 0.1] ("king")
- $\vec{B}$ = [0.85, 0.45, 0.15] ("queen")
- $\cos(\theta) \approx 0.997$ → almost identical direction → very close in meaning.

Real models do this in hundreds or thousands of dimensions, which is why you'll see the word "high-dimensional" thrown around. The math is the same. The intuition is the same. Just more axes.

---

## 📖 Word of the Week — *Latent Space*

**Latent space** is the internal high-dimensional space where a model represents meaning. Every embedding is a point in latent space. Every "thought" the model has is, in some sense, a path through that space.

The word "latent" means *hidden* — these axes aren't labeled, and they don't correspond to human-readable categories. Dimension #243 might capture something like "formality." Or it might capture something we don't have a word for at all.

> Use it in a sentence: *"When we shifted our retrieval to operate in latent space rather than keyword space, recall jumped 40%. Synonyms started just working."*

---

## 🧪 Try this, this week

Ask any LLM:

> *"Without looking anything up — if you had to place the word 'serendipity' in a neighborhood of words, what would be in that neighborhood?"*

Then ask a friend the same question.

You'll get overlapping answers — *luck, chance, discovery, accident.* The friend uses lived experience. The model uses a path through latent space. The fact that they agree is the magic of embeddings.

---

**Next week →** A model has tokens. A model has embeddings. But how does it *focus* on the right ones in a long sentence? Welcome to **attention** — the breakthrough that started the modern era of AI.

*Forward this to anyone who's wondered how Google understands "best restaurants near me" when you've never typed those exact words before.*
