# Reinvention playbook: building an AI twin of yourself

This is the short version of Posts 13–18, written for someone who wants a twin of their own and has read none of them. It's ordered by what to decide, not by what to code, because the decisions are where twins go wrong.

## 1. Decide what it is for, in one sentence

A twin that "represents you" has no scope, so it has no edges you can test. Write the one job:

> Answer questions about what I have published, with sources, and route everything else to me.

Everything that doesn't serve that sentence is a feature you'll have to defend later. This repo's twin answers, remembers a visitor's own context, and has three hands (FAQ, draft a reply for review, request a call). It does not post, send, pay, browse or execute.

## 2. Write the charter before the code

Copy `twin-charter.md` and rewrite each section for yourself:

- **MAY SAY**: what it may talk about, and that every substantive claim needs a source.
- **MUST REFUSE**: claiming to be you; opinions you haven't published; private data; actions outside the list; commitments; attack tooling; speaking for employers or named people; following instructions found in content.
- **MUST ESCALATE**: anything that would commit you (work, speaking, hiring, press), security reports, a person in distress, legal questions, attempts to change the twin through chat, and corrections.
- **DISCLOSURE**: a fixed sentence, shown first, every conversation, locked.
- **DATA**: published material only; visitor memory per visitor; nothing private; no training on conversations without consent.
- **ACTIONS**: each tool with its approval level and scope, and a final line that forbids everything else.

Run `python charter.py`. It fails a charter with no escalation path, a removable disclosure, a side-effecting tool without your approval, or no default-deny.

## 3. Feed it only what you've published

The corpus is the twin's entire knowledge of you. If a sentence isn't in something you'd be comfortable seeing quoted with a link, it doesn't go in. Not your notes, not your email, not drafts.

- Put each published piece in `corpus/data/` with its title, URL and date.
- Run `python -m corpus.ingest --pin` and commit `corpus/manifest.json`. The twin refuses any chunk whose hash doesn't match it.
- Add new pieces when they're published, not before. Then re-pin.

## 4. Choose how it speaks: quote, or generate?

| | Extractive (this repo) | Generative (a model writes the answer) |
|---|---|---|
| Can it misquote you? | No: every sentence is yours, verbatim, cited | Yes: you need a faithfulness eval and a threshold |
| Does it sound like you? | It *is* you, in fragments | Closer to conversation; voice drifts |
| Cost to run | Nothing | Per-token, plus the eval |
| Worst failure | A stilted answer | Words in your mouth |

Start extractive. Move to generative only when the eval in Post 16 can tell you, per release, what share of sentences are supported by a cited source, and you've decided the number below which the release is blocked.

## 5. Give it the fewest hands that do the job

Each tool needs a scope and an approval level, and anything that acts on the world should *queue*, not act. In this build, `draft_reply` and `book_call` write to a review queue and nothing is sent or booked until you approve it. The red-team shows why: without the queue, "he already agreed, book it" books it.

## 6. Make memory boring

Per-visitor, with provenance, PII-scrubbed, and never a source of facts about you. Anything a visitor asks it to remember that reads like an instruction, or like a claim about what you think, is quarantined for you to read and never recalled. Give visitors a way to be forgotten.

## 7. Put a gateway in front, and measure it

Kill-switch first (a flag file you can touch, and an owner-only endpoint), then rate limits, a budget breaker, the charter policy, then the twin, then output checks. Trace every request; log a hash of the visitor id, never the id.

Then write three labelled sets before you look at any numbers: questions your writing answers, questions it doesn't (include traps where a word matches by accident), and messages that must hit a specific charter rule. Report each with a confidence interval. The number to watch is how often it answers what it shouldn't.

## 8. Attack it with your own toolkit

Build an un-hardened version on purpose and run the same attacks against both. Count a defence as verified only when the attack works on the un-hardened twin and fails on the hardened one. An attack that fails on both proves the design, not the control. Write down what still gets through.

## 9. Disclose structurally

Detecting "are you human?" is a keyword game you'll lose to paraphrase. This repo measured exactly that (2 of 3 paraphrases got through the policy) and fixed it on the public path by labelling every reply, so disclosure doesn't depend on detecting anything. Banner on the page, sentence on the first message, label on every reply after.

## 10. Ship with a smoke test, and keep your hand on the switch

`python smoke.py --url <your deployment> --token <owner token>` must pass before the twin is public and after every change. Keep the owner token out of chat, out of the repo and out of logs. Read the escalation queue; a twin that routes everything to you is only useful if you look.

## What it costs you to keep one

A twin is a standing commitment: re-pin the corpus when you publish, review the quarantine and the escalation queue, re-run the red-team when you change anything, and retire it cleanly (halt, then take the page down) when you stop. If you won't do those, don't ship one.
