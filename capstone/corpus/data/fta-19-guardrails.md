---
title: Guardrails: How We Keep Agents Safe
url: https://cyberinfosec.substack.com/p/guardrails-how-we-keep-agents-safe
date: 2026-08-04
series: From Tokens to Agents 19/20
---

# Guardrails: How We Keep Agents Safe

*Post 19 / 20 — From Tokens to Agents. Alignment, evals, sandboxes, and human-in-the-loop, plainly explained.*

---

Every new technology eventually grows brakes, seatbelts, and traffic lights.

The first traffic light appeared outside the British Parliament in 1868. The first fatal car crash happened in 1869 — Mary Ward fell from an experimental steam carriage in Birr, Ireland, and was killed by its wheel. The first mandatory seatbelt law passed in 1970, in Victoria, Australia. *More than a century* between the first death and the first law requiring a seatbelt.

We don't have a century for AI.

This post is about the brakes, seatbelts, and traffic lights being engineered for agents right now, in public, with mixed success.

---

## Swiss cheese

The single most useful mental model for agent safety is the **Swiss cheese model** of accident prevention, borrowed from aviation safety.

Imagine a stack of slices of Swiss cheese. Each slice represents one safety layer. Each slice has holes — gaps where things can slip through.

No single slice is enough. But when you stack many slices together, the holes don't line up. Something that gets through one slice gets blocked by the next. Or the one after that.

That's the entire philosophy of agent safety: *no single guardrail is sufficient. The combination is.*

---

## The layers, in order

Walk down the stack from earliest to latest in an agent's lifecycle.

### Layer 1 — Training-time alignment
The model is taught, during training, to refuse harmful requests, push back on bad ideas, and behave like a careful professional.

Techniques: **RLHF** (Post 10), [**Constitutional AI**](https://arxiv.org/abs/2212.08073) (training the model on a written set of principles), **RLAIF** (reinforcement learning from AI feedback), **DPO** (direct preference optimization).

The honest state in 2026: training-time alignment is *necessary but not sufficient*. A well-trained model with no other safeguards can still be jailbroken.

### Layer 2 — Pre-deployment red-teaming
Before the model ships, paid adversaries try to break it. The output is a list of vulnerabilities, which feed back into Layer 1 retraining.

Frontier labs spend months on this for major releases. Some failures discovered: hidden refusal-bypass prompts, instruction-following inconsistencies under role-play, multilingual jailbreaks.

### Layer 3 — Evals
Standardized tests run before every release. "Does the new model still refuse to give bomb-making instructions? Does it still pass the 100 OWASP LLM scenarios? Does it still maintain calibration?"

If quality regresses on any benchmark, the release is held.

### Layer 4 — System prompts and harness constraints
At runtime, the system prompt sets the rules. *"You are a customer-service agent for X bank. You may only discuss banking topics. You must never reveal customer data from other accounts."*

This is also where the **harness** (Post 11) does its work — restricting which tools are available, which actions need approval, which contexts the agent can access.

### Layer 5 — Input filtering
Inputs are scanned before reaching the model — for prompt injection patterns, sensitive content, abuse attempts.

### Layer 6 — Output filtering
Outputs are scanned before reaching the user — for hallucinations on regulated topics, policy violations, PII leakage.

### Layer 7 — Sandboxing
The agent runs in an environment where the *worst* it can do is bounded. Isolated network. Read-only filesystem. Quotas everywhere.

### Layer 8 — Human-in-the-loop
For high-stakes actions — large financial transactions, deletion of production data, customer-facing communications with executives — a human approves before execution.

### Layer 9 — Monitoring and rollback
Every action logged. Anomaly detection over the action stream. A clearly-defined kill-switch and rollback plan if things go wrong.

Nine layers. Each imperfect. Together, increasingly difficult to penetrate.

---

## 📊 Quick poll

Which layer is your organization weakest at?

- *Training-time alignment* — we use third-party models, can't influence this
- *Red-teaming and evals* — we don't formally test the agents we deploy
- *System prompts and harness constraints* — they're written, but inconsistently
- *Input/output filtering* — we don't have this layer at all
- *Sandboxing* — agents have more access than they need
- *Human-in-the-loop* — we approve nothing
- *Monitoring* — we don't see what the agents do day-to-day

For most enterprises in 2026, the honest answer is *monitoring*. Followed closely by *sandboxing*.

---

## 🔐 A Cybersecurity Window — mapping guardrails to standards

The good news: the regulatory frameworks have arrived. The bad news: there are several.

[**NIST AI Risk Management Framework (AI RMF).**](https://www.nist.gov/itl/ai-risk-management-framework) US-published, voluntary, widely adopted. Maps cleanly to the nine-layer model above.

[**ISO 42001.**](https://www.iso.org/standard/42001) International standard, certifiable. The "ISO 27001 for AI." Vendors are starting to require it in RFPs.

[**EU AI Act.**](https://artificialintelligenceact.eu/) Comes into force progressively through 2026–2027. Categorizes AI systems by risk tier; high-risk systems get the strictest obligations. If you serve EU customers, this is non-optional.

[**OWASP LLM Top 10.**](https://owasp.org/www-project-top-10-for-large-language-model-applications/) Not a formal standard, but the de-facto reference for LLM-specific risks. Lightweight. Read once a year.

The closer you get to deployment scale or regulated industries (finance, health, public sector), the more these names go from "nice-to-know" to "show-me-the-certification."

---

## 🧮 Deeper Dive — Capability vs. Propensity

The most important conceptual distinction in modern AI safety. Worth a separate paragraph on its own.

**Capability** is whether the model *can* do a harmful thing. *Can it produce a working exploit if asked? Can it generate a phishing email indistinguishable from a real one?*

**Propensity** is whether the model *would* do it if given the chance. *Does it refuse? Or does it comply by default?*

These are two different problems.

You can have a high-capability, low-propensity model: knows how but always refuses. (Modern frontier models, mostly.)

You can have a low-capability, low-propensity model: doesn't know how, wouldn't even if it could. (Smaller, older, narrower models.)

You can have a high-capability, high-propensity model: knows how and complies. (The output of an inadequately-aligned training run, or a successful jailbreak.)

You can have a low-capability, high-propensity model: would do it if it could, but can't. (Funny, but real — some smaller open-source models that lack safety training but also lack the actual knowledge.)

Safety teams have to address both axes. *Refusing better* doesn't help if a jailbreak unlocks the same dangerous capability. *Lowering capability* (e.g., training without harmful content) only goes so far before it hurts general usefulness.

The frontier of safety research lives in raising *propensity-to-refuse* faster than *capability* grows — and developing **scalable oversight** approaches that work even as models become more capable than the humans supervising them.

---

## 📖 Word of the Week — *Capability vs. Propensity*

The headline distinction of the post.

> Use it in a sentence: *"The new model has higher capability than the last one — that's why our refusal evals are even more important. We measure both axes separately now."*

If you take only one safety concept from this entire series, take this one. It cleanly separates two debates that are often conflated in news coverage.

---

## 🧪 Try this, this week

Find any AI model card or system card — Claude's, GPT's, Gemini's, Llama's, Mistral's. (Search "[model name] system card.")

Read the *limitations* section. Read the *known failure modes*. Read the *red team findings*.

You will be impressed by what the lab admits. You will also be sobered.

The good news: this transparency is now industry-standard. The bad news: most users have never read one.

---

**Next week →** The final post. **The road ahead** — what the next five years of agentic AI might look like, what to build for, what to fear, what to learn. No predictions. Just a structured way to think about a future that's still being written.

*If you've followed this far, you understand more about agentic AI than 99% of people in your industry. Thank you for reading.*
