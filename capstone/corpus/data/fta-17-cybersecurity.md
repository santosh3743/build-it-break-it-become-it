---
title: Agents in Cybersecurity: Defenders and Attackers
url: https://cyberinfosec.substack.com/p/agents-in-cybersecurity-defenders
date: 2026-07-28
series: From Tokens to Agents 17/20
---

# Agents in Cybersecurity: Defenders and Attackers

*Post 17 / 20 — From Tokens to Agents. A field guide to the AI arms race, written from inside it.*

---

The same agent that drafts your quarterly report can draft a phishing email tuned to your tone of voice — using your LinkedIn posts as training data, your colleagues' names as personalization, and your industry's jargon as cover.

The same agent that triages your support tickets can triage your security alerts — sorting through 50,000 a day, surfacing only the seven that matter.

Defenders and attackers reached for the same toolkit in 2024. They've been racing with it ever since.

This post is a field guide to that race, written by someone who builds security products for a living.

---

## The shape of the arms race

Every security era has had a shape.

The 1990s were the **signature era** — block known-bad fingerprints.

The 2010s were the **behavioral era** — block patterns that *look* malicious.

The 2020s are the **agentic era** — autonomous systems on both sides, making decisions at machine speed.

The defining property of this era is that both sides have agents. The defender's job is no longer to be smarter than the attacker. It's to be smarter than the attacker's *system*.

---

## What an attacker's agentic stack looks like

A modern attacker doesn't sit at a keyboard. They configure a pipeline.

1. **A reconnaissance agent** scans the internet for targets matching specific criteria (company size, tech stack, exposed services, recent funding news).
2. **A personalization agent** scrapes LinkedIn, X, news, and corporate sites to build dossiers on key individuals.
3. **A content agent** generates phishing emails, vishing scripts, and fake LinkedIn profiles tuned to each target's voice and context.
4. **An exploit agent** attempts entry through technical vulnerabilities, credential stuffing, or social engineering.
5. **A persistence agent** establishes footholds once inside.
6. **An exfiltration agent** identifies valuable data and routes it out through plausible-looking channels.

Each agent is narrow. Each is cheap. The whole pipeline runs at machine speed, against thousands of targets in parallel.

This is not future. This is current. The economics of attack collapsed in 2024.

---

## What a defender's agentic stack looks like

The defensive answer mirrors the attack architecture.

1. **A detection layer.** Models that score every event — login, file access, API call — against learned patterns of normal vs. abnormal behavior. Volume: tens of thousands of events per second per organization.
2. **A triage agent.** Sees every alert. Decides which need attention. Suppresses the noise. (The single biggest pain point for human analysts in a Security Operations Center — "SOC" for short — for two decades was alert fatigue. Agents handle that volume natively.)
3. **An investigation agent.** Given a real alert, gathers context across systems — logs, identity, network, endpoints. Builds an evidence package the way a human analyst would, but in 90 seconds instead of 90 minutes.
4. **A response agent.** Recommends or executes containment actions — isolating a host, rotating a credential, blocking an IP. Always under defined guardrails; sometimes with human approval; sometimes autonomously for well-defined cases.
5. **A post-incident agent.** Writes the report. Tags the indicators. Updates the playbooks.

The pattern is the same orchestrator-worker architecture from Post 15. Specialist agents under a human-supervised orchestrator.

---

## 📊 Quick poll

If you're a security leader, which of these worries you most in 2026?

- **Shadow AI** — employees using personal AI tools on company data
- **Prompt injection** — attackers smuggling instructions into agent inputs
- **Model theft** — adversaries stealing your proprietary models or weights
- **Autonomous-attack scale** — adversaries automating attacks at machine speed
- **All of the above, equally**

I get asked this question monthly. The honest answer for *most* enterprises in 2026 is shadow AI — because it's already happening, at every company, with no controls. Everything else is a known threat being actively managed. Shadow AI is the invisible one.

---

## 🎯 The four shifts no one is talking about (enough)

The architecture-level changes in cyber risk under agentic AI.

**1. From fatigue to hallucination.**
Humans miss things when they're tired. Agents don't get tired — but they *hallucinate*. An agent can confidently flag (or dismiss) something incorrectly, based on patterns that don't exist in the actual data. The danger isn't negligence; it's *misplaced certainty at machine speed*.

**2. From phishing to prompt injection.**
You can't social-engineer an algorithm. But you can hide instructions in the data the algorithm reads. A malicious payload buried in a support ticket, a poisoned document in a RAG corpus, a hidden instruction in an email body — these are the new attack surface. We cover this in detail in Post 18.

**3. From insider motivation to inherited bias.**
Agents don't steal data for personal gain. But they inherit biases from training data and reasoning patterns. An agent that systematically under-prioritizes certain threat categories, or over-trusts specific data sources, creates a *systematic blind spot* an attacker can map and exploit.

**4. From policy violation to policy absence.**
Humans violate written policies. Agents operate in places where *no policy has been written yet*. There is no rule that says *"an agent cannot modify firewall rules without approval"* — because no one anticipated needing such a rule. The agent isn't breaking the rules; the rules don't exist.

---

## 🧮 Deeper Dive — Threat modeling agentic systems

The classic security framework is **STRIDE** — Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege.

Apply it to an agentic workflow and new questions emerge per category.

| Category | Traditional question | Agentic question |
|---|---|---|
| **Spoofing** | Is the user who they claim to be? | Is *the agent* who it claims to be? Is the input *really* from a user or an attacker? |
| **Tampering** | Was the data modified in transit? | Can prompts, tool outputs, or retrieved context be poisoned upstream? |
| **Repudiation** | Can the user deny doing this? | Can the agent (or its operator) deny the action? Is the decision logged with full reasoning context? |
| **Info Disclosure** | Was sensitive data exposed? | What did the agent see? What did it remember? What did it pass to tools? |
| **Denial of Service** | Can the service be flooded? | Can the agent be looped into runaway compute / cost? |
| **Elevation** | Can the user gain unauthorized access? | What tools does the agent have access to, and can a prompt convince it to use them outside intended bounds? |

OWASP also publishes a [**Top 10 for LLM Applications**](https://owasp.org/www-project-top-10-for-large-language-model-applications/) worth reading once and referring back to. MITRE's [**ATLAS**](https://atlas.mitre.org/) is the equivalent of MITRE ATT&CK, but for AI systems.

If your organization deploys agentic systems and hasn't done a STRIDE pass on each one — that's the lowest-hanging fruit of the year.

---

## 📖 Word of the Week — *Red-teaming*

The practice of paid adversaries probing a model or system *before release* — trying to break it the way a real attacker would.

For LLMs and agents, this means trying jailbreaks, prompt injections, harmful-content generation, tool-use abuse, and unsafe-action scenarios. Every major lab now has a red team; many also use external red-teaming partners.

> Use it in a sentence: *"Before we deploy the agent to production, it has to clear two weeks of red-teaming against our top 50 abuse scenarios. Anything below 95% refusal rate gets sent back."*

This is also the right frame for evaluating any AI vendor: *"Have you red-teamed this? Can I see the report?"*

---

## 🧪 Try this, this week

If you work in security, do one of the following:

1. Map your top three agentic AI deployments to STRIDE. One sitting. Don't be precious about it. The act of going through the exercise will surface things.
2. Read the OWASP Top 10 for LLMs end-to-end. It's short. It's free.
3. Run a tabletop: "An employee pastes a sensitive document into ChatGPT. Walk through detection, response, and recovery." If your answer is "we have no detection for this," that's where to start.

If you don't work in security, the takeaway is simpler: the same agents you use are being used against you. Keep that frame.

---

## What the field actually looks like in 2026

I'll close with the honest assessment, from someone inside the building.

Defenders are not losing. They're not winning either.

The advantage in any given quarter goes to whichever side has the better-tuned system. Sometimes that's the attackers — when a new exploit class drops, when a model gains capability, when a tool gets misused.

Sometimes it's the defenders — when a SOC pipeline gets agentified well, when a model is fine-tuned for threat hunting, when a regulatory framework forces better baselines.

The thing that's permanently changed: the *speed* at which the race happens. What used to take a year now takes a week. What used to require a team now requires a prompt.

That speed reorders everything about how security teams need to operate. We are still figuring it out, in public, under fire.

---

**Next week →** When agents go wrong. Hallucinations. Prompt injection. Jailbreaks. Runaway loops. Cost overruns. The taxonomy of agent failures — and how to detect them.

*If this post made you reconsider how your company is thinking about AI security, forward it to the person responsible. That is the entire reason I write these.*

---

**Further reading.** The three references behind this post:
- [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) — the de-facto checklist for LLM-specific risks.
- [MITRE ATLAS](https://atlas.mitre.org/) — adversary tactics and techniques against AI systems.
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — voluntary, widely adopted, maps cleanly to the defender stack.
