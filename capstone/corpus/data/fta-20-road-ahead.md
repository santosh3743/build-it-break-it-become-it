---
title: The Road Ahead
url: https://cyberinfosec.substack.com/p/the-road-ahead
date: 2026-08-07
series: From Tokens to Agents 20/20
---

# The Road Ahead

*Post 20 / 20 — From Tokens to Agents. Closing the series with a provocation, not a prediction.*

---

In 2020, GPT-3 wrote a paragraph that fooled a journalist.

In 2025, [an agent ran a small office shop for a few weeks largely unsupervised](https://www.anthropic.com/research/project-vend-1).

What does 2031 look like? And what should we be building for it?

This is the last post in the series. I won't pretend to predict the future. I'll share the frame I use to think about it.

---

## Where we are: 1995 for the internet

The most honest comparison I can make.

In 1995, you could tell the internet was going to matter. The shape of the future was visible. The *specifics* were not.

In 1995, you couldn't have predicted Google, Facebook, the gig economy, smartphones, TikTok, OnlyFans, or the modern surveillance state. You could have predicted that *something like all those things* would emerge.

Agentic AI in 2026 is at exactly that stage.

We can tell:
- Knowledge work will be partly delegated.
- Software will be cheaper to build and easier to abandon.
- Some industries will reorganize around what humans uniquely do.
- New forms of fraud, new categories of art, and new kinds of relationships will appear.

We cannot tell:
- Which companies survive.
- Which jobs disappear, which ones grow.
- What happens to the social fabric of nations that adopt unevenly.
- Whether the labs that lead now will lead in 2030.

If you'd been at a 1995 dinner party arguing about Netscape, you would have been *directionally* right and *specifically* wrong about almost everything. The same is true today.

---

## Three futures, sketched

Not predictions. Frames.

### The boring future
Agents become reliable assistants. They handle the dull parts of knowledge work. Productivity rises 20–30% across white-collar industries over a decade. New jobs emerge in agent oversight, prompt engineering, AI safety, AI compliance. Wages adjust slowly. Inequality shifts somewhat. The economy adapts.

This is the *historically most likely* future based on how previous general-purpose technologies played out. (Electricity. Personal computing. The internet.)

### The accelerating future
Agents become capable enough to do *most* knowledge work end-to-end. Large categories of jobs compress. New industries emerge faster than displaced workers can train. Social safety nets either expand drastically or strain visibly. Capability gaps between nations widen. The decade ends with a different political map.

This is the future the most worried researchers think we're closer to. Not because it's certain — but because the *rate of capability gain* in 2024–2026 has consistently outpaced the consensus forecasts of 2020–2022.

### The constrained future
Regulatory frameworks, energy bottlenecks, and chip-export controls slow the frontier. Open-source catches up to closed within a year on any given capability, commoditizing models. The interesting innovation moves to harness, application, and integration. AI becomes infrastructure — boring, ubiquitous, unevenly important.

This is what *might* happen if the EU AI Act, US chip controls, and energy constraints all bite together. It's also what would happen if model scaling laws flatten — which they haven't, but they might.

I genuinely don't know which we get. I do know that most discussion picks one and pretends the others are silly. None are silly.

---

## What to build for, regardless

A few things that look robust to me across all three scenarios.

**1. Treat your career like a portfolio.** The single skill that goes obsolete fastest is the one that's *easiest to automate*. Diversify into the skills that compound — judgment, taste, relationships, breadth, the ability to learn fast.

**2. Build for trust, not capability.** Capability is improving fast. Trust isn't. The companies that figure out *trust* — through transparency, evals, calibration, accountability — will own categories. This is true in cybersecurity. It's about to be true everywhere.

**3. Get good at delegating to agents.** This is a real skill. Knowing what to ask. Knowing when to verify. Knowing when to abandon and do it yourself. The people who learn this in 2026 will have a five-year head start on the people who learn it in 2031.

**4. Take safety seriously, but not piously.** The risk isn't AI going *Skynet*. The risk is AI being *deployed badly* — by inattentive teams, into critical systems, under regulatory frameworks that haven't caught up. Less dramatic. More likely. Worth your time.

**5. Stay close to the work.** The further you get from actually using these tools, the worse your intuitions get. Six months out of practice with current models is a generation behind. There's no shortcut.

---

## 📊 Final poll

Pick the future you think is most likely in 2031.

- *Boring* — productivity rises, society adapts, jobs reorganize gradually
- *Accelerating* — capability outruns adaptation, large disruption
- *Constrained* — regulation and bottlenecks slow it down, commoditization wins
- *Something none of us are imagining yet*

Drop your pick and a one-line reason in the comments. I'll read every one.

---

## 🔐 What the security industry should be hiring for in 2027

I get this question more than any other. Here's my honest answer.

**Roles that will matter more:**
- AI safety and red-team engineers
- AI governance and compliance leads (NIST/ISO/EU AI Act)
- Agent system reliability engineers (think SRE for autonomous agents)
- AI-aware threat hunters and incident responders
- Identity-and-access specialists with agent-permission expertise

**Skills that will matter less:**
- Signature-based detection-only roles
- Manual-only SOC analyst work (the volume math no longer supports it)
- Rule-based-only fraud-detection work

The shift isn't *humans get replaced*. It's *humans get leveraged*. A single security engineer with the right agentic stack does what a team of five did three years ago. The teams that don't level up watch their headcount shrink while the work doesn't.

---

## 🧮 Deeper Dive — The open problems

The questions still unanswered in 2026.

**Scalable oversight.** How do we supervise a model that's smarter than the human supervising it? Currently: we don't, really. We use weaker AIs to help. This is a research frontier.

**Mechanistic interpretability.** Can we look inside a model and *see* what it's actually computing? Anthropic and others have made real progress here. We're still very far from understanding most internal mechanisms.

**Agent-to-agent authentication.** When agents transact on behalf of humans, how do we prove which human authorized what? The cryptography exists. The protocols and standards don't yet.

**Liability frameworks.** Who pays when an autonomous agent causes harm? The vendor? The deploying company? The user? Courts are starting to decide. There's no consensus yet.

**Continual learning without catastrophic forgetting.** Current models are frozen after training. Updating them risks breaking what already works. Solving this safely is one of the deepest open problems.

If you're a researcher reading this — any one of these is a career.

---

## 📖 Final Word of the Week — *Mechanistic Interpretability*

The young science of opening the black box and identifying actual circuits inside a model that compute specific behaviors. The *neuroscience of AI*.

Until 2022, this was largely impossible. Recent work has identified specific neurons that detect specific concepts, specific circuits that perform specific operations, specific failure modes that map to specific internal patterns.

This matters because if we can *see* how a model thinks, we can trust it differently. We can audit it. We can spot when something inside has changed.

It is also the most beautiful research happening in AI right now. If a younger version of me were starting today, I would go work on this.

> Use it in a sentence: *"The mechanistic interpretability team found a circuit responsible for the refusal behavior. Removing it bypassed the safety training. That's a finding the whole industry needed."*

---

## 🧪 Try this, this week — and beyond

One last try-this. Different from the others.

Write down *three predictions* about how you, personally, will use AI in 2028. Specific. Dated. Save the file somewhere you'll find it.

Set a calendar reminder for two years from today. Re-read your predictions.

You will have been wildly wrong about most of them. That's the point. The exercise teaches you something about your own forecasting bias that nothing else can.

I'd love to read your three when they're ready. Reply to this post.

---

## A final note

When I started this series, the working title was *"From Tokens to Agents."*

Twenty weeks later, I think it's the right title. We started with the smallest atomic unit — the token. We ended with the most complex emergent system humans have ever deliberately built — autonomous agents that perceive, plan, act, and increasingly, learn.

Between those two words is the entire field. Now you know it.

**What this series was meant to do:**
- Make agentic AI legible to anyone who paid attention.
- Build a working vocabulary you can use confidently in any technical conversation.
- Give you the foundation to make informed decisions — as a user, a builder, a leader.

**What it wasn't meant to do:**
- Sell you anything.
- Make you afraid.
- Make you certain.

If you've followed the whole series and found one or two ideas you didn't have before — that was the goal.

Thank you for reading. Thank you for forwarding posts to friends. Thank you for the comments, the replies, the polite disagreements. This series is better because of every one of them.

The next series will start in a few weeks. The topic isn't locked yet. Reply with what you'd want me to write about next — *Building in Cybersecurity, Honestly* or *Agents in Production* are the two strongest candidates.

Until then — keep noticing. The future is still being written. You are now equipped to read it.

— Santosh

---

*Forward this post to one person who deserves to understand this field the way you now do. That is how the series ends — by passing it on.*
