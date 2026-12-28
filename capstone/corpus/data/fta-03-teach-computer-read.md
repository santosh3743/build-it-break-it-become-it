---
title: How Do You Teach a Computer to Read?
url: https://cyberinfosec.substack.com/p/how-do-you-teach-a-computer-to-read
date: 2026-06-09
series: From Tokens to Agents 3/20
---

# How Do You Teach a Computer to Read?

*Post 03 / 20 — From Tokens to Agents. Natural Language Processing, before the deep-learning era.*

---

*"Time flies like an arrow. Fruit flies like a banana."*

For decades, this single joke — often misattributed to Groucho Marx, but actually born in 1960s linguistics research — broke every translation program ever built.

Why? The first half is a metaphor. The second half is biology. They look identical to a computer. To a human, they're worlds apart.

Today's post is about how we tried to bridge that gap — and how every attempt failed for fifty years.

---

## Tourists with a phrasebook

The earliest approach to making computers understand language is the same approach a tourist uses on a first trip abroad.

You carry a phrasebook. You match the foreign words to your dictionary. You produce a translation.

For *"Please pass the salt,"* it works fine.

For *"It's not rocket science"*… let's just say the dictionary doesn't help.

This was **rule-based NLP**. The 1950s through the 1980s lived here. Linguists wrote down enormous grammar rules. Engineers turned them into code. The systems could parse *"The cat sat on the mat"* perfectly.

They could not, however, handle the way humans actually talk.

---

## What a syntax tree looks like

Imagine breaking a sentence into a family tree.

*"The cat sat on the mat."*

```
                Sentence
               /        \
        Noun Phrase    Verb Phrase
         /     \         /     \
      "The"  "cat"    "sat"  Prepositional Phrase
                              /         \
                           "on"     Noun Phrase
                                      /     \
                                   "the"   "mat"
```

Beautiful, isn't it? Tidy. Symmetric.

Now try: *"I saw the man with the telescope."*

*Who has the telescope?* You, the speaker? Or the man you saw?

The sentence has two valid trees. Two valid meanings. Rule-based systems sometimes picked correctly. More often, they picked the wrong one and never told you they weren't sure.

That's the problem. The system was confident *and* wrong.

---

## 📊 Quick poll

Which of these sentences do you think breaks a rule-based system hardest?

- *"The chicken is ready to eat."*
- *"Visiting relatives can be boring."*
- *"I saw her duck."*
- *"The old man the boats."*

Each has at least two completely different meanings. Read each one twice. The fourth is the worst — even *you* probably had to read it three times to parse.

If a *human* needs three reads, what chance does a 1980s parser have?

---

## 🔐 A Cybersecurity Window

Spam filters in the early 2000s were rule-based. *If the email contains the word "Viagra," send it to spam.*

Spammers responded with *"V-i-a-g-r-a"* and *"V14gra"* and *"Vi.a.g.r.a"*.

The defenders wrote more rules. The attackers found more variants. It was the security equivalent of teaching a rulebook to chase a moving target.

Spam wasn't really beaten until statistical methods (Post 4) and then neural methods (Post 5) took over.

*Pattern beat rules.* That story repeats across every part of computing.

---

## 🧮 Deeper Dive — Chomsky's Hierarchy

In 1956, Noam Chomsky proposed that formal languages fall into a hierarchy of complexity:

1. **Regular languages** — the simplest. Recognizable by a basic state machine. *(Phone number formats.)*
2. **Context-free languages** — most programming languages live here. *(Java, Python.)*
3. **Context-sensitive languages** — needed for some natural-language phenomena.
4. **Recursively enumerable** — anything a Turing machine can recognize.

The cruel discovery: natural human language doesn't sit neatly in any level. It *mixes*. It moves. It depends on context that lives *outside* the sentence — in the speaker's tone, the prior conversation, the cultural moment.

That's why a 1970s rule-based system couldn't ever quite catch up. The target wasn't fixed.

---

## 📖 Word of the Week — *Distribution Shift*

**Distribution shift** is what happens when a model meets data unlike anything in its training. A rule-based parser hitting an idiom. A self-driving car meeting snow it has never seen before. A spam filter meeting a brand-new attack pattern.

The model performs well *inside* the world it was trained on, and breaks down *outside* it.

> Use it in a sentence: *"Our fraud-detection model worked great in 2024 — then collapsed in 2025 because attackers shifted tactics. Classic distribution shift."*

---

## 🧪 Try this, this week

Write three short sentences. For each, find a *second* meaning by re-parsing the words.

You don't need a CS degree. Children do this naturally — they invented every dad joke ever told.

Then notice this: a computer would need a *very* good model of the world to know which meaning you intended.

That's the model we're going to spend the next 17 weeks building.

---

**Next week →** How *counting words* turned out to be the surprising key to making computers understand them. The statistical era of NLP — and the 1906 math idea that quietly made your phone's autocomplete possible.

*Forward this to anyone who's ever laughed at a bad Google Translate. The reason it's funny is in this post.*
