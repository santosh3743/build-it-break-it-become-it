---
title: The Data Engine: Where Every Model Is Actually Won or Lost
url: https://cyberinfosec.substack.com/p/the-data-engine-where-every-model
date: 2026-09-30
series: Build It, Break It, Become It 1/18
---

# The Data Engine: Where Every Model Is Actually Won or Lost

**Subtitle (Substack field):** Build It, Break It, Become It — Post 1 of 18. We start where the real work is: the unglamorous machine that turns raw text into something worth training on.

---

> **⛭ LAB INCLUDED** · `labs/01-data-engine` · Difficulty ⚙⚙ · CPU-only, runs in under a second · ~45 min to read + play
> github.com/santosh3743/build-it-break-it-become-it

---

## A new series, and why it exists

*From Tokens to Agents* spent twenty posts explaining how these systems work. This series is the engineering underneath: eighteen posts, and every one of them ships a lab you can clone and run on a laptop.

It runs in three acts.

- **Act I — Build It.** We engineer a model end to end: the data pipeline, training a small language model from scratch, post-training, evaluation, serving, and production observability.
- **Act II — Break It.** We attack what we built the way an adversary would: threat modelling, prompt injection, memory poisoning, tool abuse, supply-chain poisoning, and multi-agent failures. Every attack comes with the defence that stops it, measured.
- **Act III — Become It.** One capstone: a secured digital twin of yourself, built with Act I and defended with Act II.

One rule holds for all eighteen: **every claim ships with runnable code.** If a post says a control works, the repo lets you prove it on your own machine.

Post 1 starts at the bottom of the stack.

---

There's a myth that the frontier is won with architecture: a cleverer attention variant, a deeper stack, a new activation function. Sit close to the teams actually building these models and you notice something different. The core architecture has changed far less than the headlines suggest. What changes, run after run, is the **data**. The model is downstream of the corpus. Everything we build in the next five posts (the trainer, the fine-tuner, the evals, the serving layer) sits on top of the pipeline we build today, and none of it can be better than the tokens you feed it.

So we start with a pile of raw text, not an `nn.Module`.

By the end of this post you'll have run a real mini data pipeline. It ingests a raw corpus, near-deduplicates it with MinHash, quality-filters it, decontaminates it against an eval set, scrubs PII, tokenizes it, and writes sharded token files plus a datasheet. It runs offline. The code is the point; the essay is the map.

---

## Why "garbage in" is measured in eval regressions, not vibes

Everyone nods at "garbage in, garbage out." Few people can say *how* garbage gets in, or *what* it costs. In a real pipeline bad data doesn't announce itself. It shows up weeks later as a benchmark score that quietly regressed, a model that memorised a phone number, or an eval you can no longer trust because the answers leaked into training. Data engineering for models is a sequence of controls, each removing one class of silent failure.

Here is the pipeline, stage by stage. The shape is the same whether you're building a teaching model or a frontier run.

**1. Sourcing and provenance.** Every document enters with a record of where it came from. It feels bureaucratic until the day someone asks "was source X in the training set?" and you either have an answer or you have a crisis. You cannot filter, decontaminate, or audit what you cannot trace.

**2. Normalization.** Strip boilerplate, fix encoding, standardise whitespace and Unicode, drop documents that are mostly markup or navigation cruft. Boring and high-leverage: a surprising fraction of "web text" is menus and cookie banners.

**3. Near-deduplication.** This is the stage that separates people who've built a pipeline from people who've read about one. Exact-duplicate removal is trivial: hash the document. The valuable problem is *near*-duplicates: the same article reposted with a different header, the same licence text on ten thousand pages, the same answer mirrored across scraper sites. Train on those and you spend compute memorising redundancy and skew the model toward whatever gets copied most. The standard tool is **MinHash + LSH**, and the math is below because it's elegant.

**4. Quality filtering.** Cheap heuristics (length, symbol-to-word ratio, repetition, language ID), often backed by a lightweight classifier that separates reference-quality prose from SEO sludge. The goal isn't perfection; it's shifting the distribution. Every point of junk you remove is compute you get to spend on signal.

**5. Decontamination.** Removing, from your *training* data, anything that overlaps with your *evaluation* sets. If your test questions leak into training, your benchmark scores become fiction: the model isn't reasoning, it's reciting. The part that gets missed: **decontamination is a security control, not just hygiene.** Anyone who can get eval data into your corpus can manufacture a model that looks state-of-the-art and isn't.

**6. PII scrubbing.** Detect and redact emails, phone numbers, keys and identifiers before they become something the model can regurgitate. A model that memorised a card number is a liability with weights.

**7. Tokenization and sharding.** Turn clean text into token IDs, pack them into fixed-size shards a trainer can stream, and write a **datasheet**: documents in, duplicates removed, filters applied, tokens out, and a hash of every shard. The datasheet is how anyone, including future-you, proves what the dataset is.

Each stage removes one specific, nameable failure. A data pipeline is a stack of controls. Skipping one doesn't save time; it moves a bug somewhere ten times harder to find.

---

## Deeper dive: the MinHash/LSH math, and how much data a model needs

### How MinHash estimates similarity without comparing documents

Represent each document as the *set* of its shingles (say, overlapping 5-word sequences). The natural similarity between two documents is the **Jaccard similarity** of their shingle sets:

$$ J(A, B) = \frac{|A \cap B|}{|A \cup B|} $$

Computing that for every pair in a billion-document corpus is quadratic, so it's out. MinHash makes it linear. Apply a hash function *h* to every shingle in a document and keep only the **minimum** value. The key fact:

$$ \Pr[\min h(A) = \min h(B)] = J(A, B) $$

The probability that two documents share a min-hash *equals* their Jaccard similarity. Compute *k* independent min-hashes per document and the fraction of positions where two signatures agree is an unbiased estimate of their similarity, with error shrinking roughly as $1/\sqrt{k}$. An intractable set comparison becomes a cheap vector comparison.

**LSH (locality-sensitive hashing)** then avoids comparing all pairs of signatures. Split each signature into *b* bands of *r* rows ($k = b \times r$) and hash each band. Documents that collide in *any* band become candidate pairs. The probability that two documents with similarity *s* become candidates is:

$$ P(s) = 1 - (1 - s^{r})^{b} $$

That's an S-curve. Tune *b* and *r* and you place the threshold where you want it: near-duplicates collide, distinct documents don't, and you never do the quadratic comparison. You'll implement a small version of it in the lab.

### How much data does a model actually need?

DeepMind's **Chinchilla** paper (2022) reset the field's intuition: for a compute-optimal model you want roughly **20 training tokens per parameter**. A 1B-parameter model wants around 20B tokens. Starve it of data and you waste the parameters; over-parameterise tiny data and you waste the compute. So a pipeline isn't just producing *clean* tokens; it's producing *enough* clean tokens to justify the model you intend to train. In practice, inference costs now push teams to train small models well past the Chinchilla point, but you can only make that trade knowingly if you know where the line is.

---

## Defender's note: the corpus is the first attack surface

Act II is all attacks, but the first vulnerability sits here, before a single weight exists. **Data poisoning enters at ingestion.** An attacker doesn't need access to your training run. They need access to a *source* you collect from. Slip crafted documents into that source and you can plant a backdoor, bias an output, or contaminate your evals so a weak model looks strong.

The defences are the pipeline stages we just built, viewed through a security lens:

- **Provenance and hashing** at ingestion are your supply-chain control. If you can't say where a document came from and prove it hasn't changed, you can't trust it. The corpus is a dependency, and it deserves the treatment we give signed software dependencies.
- **Decontamination** protects the integrity of measurement. Poisoned evals mean you're flying blind.
- **Deduplication** limits an attacker's leverage. A poison document repeated ten thousand times is far more dangerous than one, and near-dedup collapses that amplification.

Hold that thought. In Post 11 we come back and *actually poison* a training set, then watch these controls stop it. Today we build them as hygiene; later you'll see them as armour.

---

## The lab: what you'll run

```bash
git clone https://github.com/santosh3743/build-it-break-it-become-it
cd build-it-break-it-become-it/labs/01-data-engine
python run_demo.py              # the full pipeline + before/after report
python tests/test_pipeline.py   # 7 tests, no pytest needed
```

It's pure Python, standard library only, and finishes in under a second. The sample corpus is built to trip every stage: clean documents, one near-duplicate (a repost with a changed header, so its exact hash differs), two junk documents, one document that leaks an eval question, and one that contains contact details.

Here's what it printed when I ran it from a fresh clone this week:

```
documents in .................. 8
- near-duplicates removed ..... 1
- quality-filtered ............ 2
- contaminated removed ........ 1
PII spans redacted ............ 2
documents out ................. 4
tokens out .................... 205
shards written ............... 1
```

The near-duplicate was caught by MinHash even though a plain hash missed it. The eval-leaking document was decontaminated. The contact details were redacted but the document was kept. Each control did its one job, and the datasheet records a SHA-256 hash for every shard, so the output is auditable.

To keep it dependency-free, the lab tokenizes with a simple word-level vocabulary rather than production BPE. The shape of the pipeline is the same. `exercises.md` pushes further: tune the LSH band/row split, add a heuristic filter, and try to sneak a contaminated document past decontamination.

---

## Word of the week

**Decontamination:** removing from your training data anything that overlaps with your evaluation sets, so benchmark scores measure reasoning rather than memorisation. It's the difference between a model that's good and a model that only looks good. Because contaminated evals can be *engineered*, it's a security control as much as a hygiene step.

---

## Try this

Before you open the lab, take two near-identical documents you already have: two drafts of an email, or an article and its repost. Compute their exact hashes. They'll differ, so exact dedup misses them entirely. That gap between "byte-identical" and "basically the same" is the whole reason MinHash exists. Then run the lab and watch it catch what a hash can't.

**Next post:** we take these token shards and train an actual language model from scratch, small enough for a laptop and real enough to watch its loss curve flatten at 2 a.m.

---

*This is Post 1 of Build It, Break It, Become It, a hands-on series where every idea ships as code you can run. The labs are open source at github.com/santosh3743/build-it-break-it-become-it. If one teaches you something, a star on the repo is how the series finds its next reader.*
