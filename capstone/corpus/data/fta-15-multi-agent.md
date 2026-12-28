---
title: When Agents Form Teams
url: https://cyberinfosec.substack.com/p/when-agents-form-teams
date: 2026-07-21
series: From Tokens to Agents 15/20
---

# When Agents Form Teams

*Post 15 / 20 — From Tokens to Agents. Multi-agent systems, swarms, and the orchestra metaphor.*

---

One agent is an intern.

Ten agents are a startup.

A hundred agents are a corporation.

The shift in capability from one to many isn't linear — it's structural. New things become possible. New failure modes appear. The dynamics start to look less like software, more like an organization.

This is the last post in Act 3. Then we go out into the wild.

---

## An orchestra, not a soloist

A solo violinist is wonderful. But a violinist can't play *symphony*.

A symphony requires sections — strings, woodwinds, brass, percussion. Each section has its own job, its own training, its own instrument. A conductor synchronizes them. The music that emerges is something none of them could have produced alone.

Multi-agent systems work the same way.

You break a big task into specialist roles. A **researcher** agent searches and gathers. A **writer** agent drafts. A **critic** agent reviews. A **planner** agent decides the order of operations. An **orchestrator** agent coordinates them all.

Each agent has a smaller, more focused job. Each is given just the tools, memory, and prompts it needs to do that job well. The orchestrator passes work between them.

The output: research reports, code projects, marketing campaigns, security investigations — done end-to-end without a human stitching the pieces together.

---

## The dominant pattern: orchestrator-worker

Most production multi-agent systems in 2026 look something like this:

```
           Orchestrator (agent)
          /        |        \
   Researcher   Writer    Fact-checker
          \        |        /
           Combined output
```

The **orchestrator** sees the user's full request. It decomposes the task, assigns sub-tasks to worker agents, waits for them to report back, and synthesizes the final output.

Each **worker** is a focused agent with a narrow tool set. The researcher has search and reading tools. The writer has a draft and edit tool. The fact-checker has a verification tool.

This is the pattern Anthropic's Claude Research uses. Same pattern in many enterprise deployments.

The architecture is borrowed almost directly from organizational management. Which is fitting, because that's increasingly what designing an agent team feels like.

---

## 📊 Quick poll

You want an AI to plan a wedding. Which is the better architecture?

- **One mega-agent** with access to all tools — vendor databases, calendars, payment systems, photo galleries, contract templates.
- **A team of small agents** — one for venue, one for catering, one for vendors, one for guest logistics, one for budget tracking, all coordinated by an orchestrator.

Most production teams choose the second. Why? Each small agent is *easier to test, easier to debug, easier to constrain*. A misbehaving venue agent can't accidentally drain your bank account, because it doesn't have payment access.

This is also the security argument we'll come back to.

---

## 🔐 A Cybersecurity Window

Attackers have already started building multi-agent attack chains.

The pattern:

1. **Recon agent.** Scans the target, identifies attack surface, finds exposed services.
2. **Exploit agent.** Selects appropriate exploits, attempts entry.
3. **Persistence agent.** Once in, establishes backdoors.
4. **Exfiltration agent.** Locates valuable data and ships it out.

Each agent does one thing well. Each is harder to detect than a single monolithic attacker. Each can be tuned independently.

Defenders need to match this. The new generation of agentic SOC platforms uses the same pattern in reverse — *detection*, *triage*, *investigation*, *response*, each handled by a specialist agent under a human-supervised orchestrator.

This is no longer hypothetical. It's the actual shape of cybersecurity in 2026. Post 17 goes deeper.

---

## 🧮 Deeper Dive — Why coordination is hard

A common assumption from people new to multi-agent systems: "ten agents should be ten times faster than one."

It's almost never true. Here's why:

1. **Communication overhead.** Every message between agents is a round-trip through an LLM call. Five agents exchanging four messages each is twenty LLM calls. Latency compounds.

2. **Context dilution.** Each agent only sees a slice of the full picture. Important context gets lost in the hand-offs.

3. **Conflicting decisions.** Two agents working in parallel can make incompatible decisions. The fact-checker rejects what the writer wrote. The writer disagrees. Who arbitrates?

4. **Emergent behaviors.** With enough agents interacting, you start to see behaviors no one explicitly designed. Sometimes useful (creative solutions). Sometimes catastrophic (infinite loops, runaway costs, deadlocks).

[Researchers at Stanford famously built a town of 25 generative agents called *Smallville*](https://arxiv.org/abs/2304.03442). The agents developed friendships, planned a Valentine's Day party, gossiped about each other. *No one wrote the gossip logic.* It just appeared.

This kind of emergence is what makes multi-agent systems both promising and a bit unnerving.

---

## 📖 Word of the Week — *Orchestrator-Worker Pattern*

A senior agent that decomposes work and delegates to specialist sub-agents that report back.

This is the dominant architecture for multi-agent systems in 2026. The orchestrator holds the user's goal and the full plan. Each worker has a smaller, focused role with narrower tool access.

> Use it in a sentence: *"We rebuilt our research product as an orchestrator-worker system. The orchestrator handles planning; five workers handle search, summarization, citation, fact-checking, and writing. Quality went up. Cost went down. Debugging is way easier."*

---

## 🧪 Try this, this week

Open any tool that uses multi-agent under the hood — **Cowork**, **Claude Research**, **OpenAI's Deep Research mode**, **Perplexity Pro**.

Give it a research-heavy task. ("Compare the top three EV charging networks operating in Maharashtra. Build me a one-page recommendation.")

Watch the trace as it runs. You'll see the orchestrator delegating — search calls, document reads, draft attempts, revision passes.

You're watching an organization, not a chatbot.

---

**Next week →** Act 3 ends. Act 4 begins. We leave the architecture diagrams and go out into the wild. Where do agents actually live in 2026? Your inbox, your code editor, your bank's support line, and increasingly — your phone's lock screen.

*The biggest shift between this series and any agent explainer you've read elsewhere is what's coming next. Stay subscribed.*
