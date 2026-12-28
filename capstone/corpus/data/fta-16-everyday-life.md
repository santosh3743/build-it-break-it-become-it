---
title: Agents in Everyday Life
url: https://cyberinfosec.substack.com/p/agents-in-everyday-life
date: 2026-07-24
series: From Tokens to Agents 16/20
---

# Agents in Everyday Life

*Post 16 / 20 — From Tokens to Agents. Where agents already live — even if you haven't noticed.*

---

This week, an AI agent probably triaged your support ticket, sorted your inbox, drafted a code review you've never seen, and proposed three job candidates to a recruiter at a company you applied to.

None of it had a face.

---

## A day in your life, agent-mediated

Walk through a normal Tuesday in 2026. Mark every place an agent quietly touched it.

**6:30 AM.** You wake up. Your phone has already summarized the overnight news for you. *(Agent.)*

**7:15 AM.** You order an Uber. The route is dynamically chosen, the price recalculated based on demand. *(Agent.)*

**9:00 AM.** Your inbox is sorted into "needs reply," "FYI," "newsletters." *(Agent.)*

**10:30 AM.** Your bank's chatbot answers a question by reading your transaction history. *(Agent + RAG.)*

**11:45 AM.** A junior dev opens a pull request. A code review agent comments on three potential bugs before any human looks at it. *(Agent.)*

**1:00 PM.** You order lunch from Swiggy. The recommendation algorithm picked the restaurants you see. *(Older ML, technically not an agent — but close enough.)*

**3:30 PM.** Your manager opens a research request. A research agent pulls the relevant data, drafts a summary, and slacks it back in eight minutes. *(Agent.)*

**7:00 PM.** Your Netflix queue is updated. *(ML.)* Your phone reminds you to leave early for traffic. *(Agent.)*

You touched roughly a dozen agent-mediated systems today. You probably noticed two.

That's the quiet revolution. It looks like *better software*, not like science fiction.

---

## The categories worth knowing

In 2026, agents have settled into a few stable categories.

**Coding agents.** Cursor, Claude Code, Copilot, Cowork's coding mode. They read code, suggest changes, run tests, propose pull requests. The best of them now ship features end-to-end with humans only in review.

**Browser/Computer-use agents.** ChatGPT Agent, Claude in Chrome, Cowork. They drive a browser or a desktop the way a human would — clicking, typing, scrolling. Slower than APIs. But they work with *every app that exists*, including ones with no API at all.

**Research agents.** Perplexity Pro, Claude Research, OpenAI Deep Research. They read 30 sources, take notes, and write a report. What a junior analyst does in a week, in 4 minutes.

**Customer support agents.** Intercom Fin, Ada, custom in-house. They handle the first 80% of tickets. The remaining 20% (the hard cases) go to humans, who now focus only on hard things.

**Personal assistants.** Apple Intelligence, Pixel Assistant, Microsoft Copilot. Still uneven. Promising. Quietly becoming the default for inbox, calendar, and reminders.

---

## 📊 Quick poll

Which agent has saved you the most time in the last year?

- **Coding** — code completion, code review, bug fixes
- **Email/calendar** — sorting, drafting, scheduling
- **Research** — answering questions you'd otherwise Google for an hour
- **Customer support** — getting an answer at 11 PM that used to need a human

Drop your answer in the comments. The distribution will surprise you. Most non-engineers say "research." Most engineers say "coding." Both groups underestimate how much email triage matters.

---

## 🔐 A Cybersecurity Window

The biggest emerging risk for most enterprises in 2026 isn't *attacker* agents.

It's *employee* agents.

Specifically: **shadow AI**. People using personal AI tools — ChatGPT, Claude, Gemini — on company data. Drafting documents in them. Pasting code into them. Asking them to summarize sensitive emails.

The data leaves your perimeter. You don't know it left. You don't know where it went. The provider may or may not use it for training. The provider may or may not have a SOC 2 report you've reviewed.

This is the dominant unsolved problem in enterprise AI security in 2026.

The defense: give people *better* tools, on your terms. A company-approved agent with full audit logging, with the same convenience, will displace shadow AI. A blanket ban will not — people will just be quieter about it.

---

## 🧮 Deeper Dive — How we measure agent quality

The honest answer: badly.

The benchmark community has built standardized tests:

- [**SWE-bench**](https://www.swebench.com/) — can the agent fix real GitHub issues? (As of 2026: top agents resolve 70–80% of issues in the benchmark.)
- **WebArena** — can the agent complete real-world web tasks? (Top agents: ~60%.)
- **GAIA** — general assistant benchmark with multi-step real-world questions. (Top: ~50% on hardest tier.)

These numbers sound high. But they hide a lot. Benchmark tasks have clear success criteria. Real-world tasks rarely do. *"Plan my Goa trip"* doesn't have a unit test.

Production agent quality is still measured by:

1. **Task completion rate** — what % of attempts finish without human intervention.
2. **Cost per successful task.**
3. **Time per task** vs. a human baseline.
4. **Trust calibration** — when the agent says it's confident, is it actually right?

The honest state of the field in 2026: agents are *transformative for some tasks* and *worse than useless for others*. Knowing which is which is most of the job.

---

## 📖 Word of the Week — *Computer-use*

The class of agents that drive a screen — moving a cursor, reading pixels, clicking buttons, typing in fields — rather than calling clean APIs.

Slower and messier than tool-use. But it works with *every app that exists*, including ones with no API. Including legacy enterprise software that nobody ever wrote an integration for.

[Anthropic shipped this capability in late 2024 as a research preview](https://www.anthropic.com/news/3-5-models-and-computer-use). By 2026 it's a production reality across multiple labs.

> Use it in a sentence: *"Our agent uses computer-use to navigate the legacy claims system. There's no API. There never will be. But the agent can still file claims because it can drive the UI like a human."*

This is a quiet inflection point. *Every* business application is now agentic-AI-accessible — not just the modern ones.

---

## 🧪 Try this, this week

Pick one workflow you do *every week*. Email summary, expense report, calendar review, weekly news roundup — anything that takes 30–60 minutes.

Try delegating it to an agent — Cowork, Claude, ChatGPT Agent, whatever you have access to.

Don't expect perfection. Observe what works, and especially *what breaks*. The boundary between "this is magic" and "this is broken" is exactly where the field is in 2026. Standing at that boundary is the best education available.

---

**Next week →** Next week's post is the most important post in this series. Agents in **cybersecurity** — defenders and attackers in a 2026 arms race. This is where I work. This is where I think the stakes are highest. The longest post in the series, by design.

*If you skim everything else, read next week's post.*
