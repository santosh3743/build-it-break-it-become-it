---
title: Threat-Modeling an AI System Like You Mean It
url: https://cyberinfosec.substack.com/p/threat-modeling-an-ai-system-like
date: 2026-11-17
series: Build It, Break It, Become It 7/18
---

# Threat-Modeling an AI System Like You Mean It

**Subtitle (Substack field):** Build It, Break It, Become It — Post 7 of 18. Act II opens. You cannot defend a system you can't draw, so we draw it as code and make a validator refuse to call the drawing finished.

---

> **⛭ LAB INCLUDED** · `labs/07-threat-model` · Difficulty ⚙ · CPU-only, standard library, runs in under a second · ~40 min to read + play
> github.com/santosh3743/build-it-break-it-become-it

---

A first-draft threat model of an ordinary customer-support agent. It looks reasonable: eleven components, six controls, a tidy diagram. Run it through a completeness validator and it fails with **34 gaps**. Four data stores sit in no trust zone. Six boundary crossings were never reviewed. Ten OWASP items have no answer. And of the 15 attack paths to customer data, **5 are still open**. The draft blocks the obvious injection-then-email route. The quiet routes stay open.

Last week closed Act I: a guardrail layer took seven risky requests from 7/7 causing harm to 0/7, and left traces and logs behind for every block.

Act II attacks what we built. Before attacking anything, we need a map, and it has to be one that can't quietly go stale.

---

## The map, piece by piece

The lab threat-models the series' reference architecture: a user-facing agent with an LLM, tools (including MCP servers), long-term memory, a RAG corpus, a customer database, a data and training pipeline, a model registry, and logs. The complete model has **14 components, 20 data flows, 7 trust zones, 29 threats and 17 controls**, all written as Python data structures rather than slides.

**The four questions.** Adam Shostack frames threat modelling as four questions: *What are we working on? What can go wrong? What are we going to do about it? Did we do a good job?* The lab maps one artefact to each: the data-flow diagram, the STRIDE threats and attack tree, the risk-ranked controls, and the validator. Teams usually skip the fourth question. It is also the one code answers best. A threat model in a deck is "reviewed" forever. A threat model in the repo fails CI the day someone adds a tool without modelling its flow.

**Trust boundaries.** A trust boundary is any line across which data moves between parties who trust each other differently. The lab uses zones: `internet` (trust 0), `sandbox` (1), `app` and `runtime` (2), `data`, `build` and `ops` (3). A flow whose ends sit in different zones crosses a boundary, and 17 of the 20 flows do. The validator's key rule: a component with no zone is treated as untrusted, so every flow touching it counts as a crossing that needs review. Forget to place `memory` in a zone and the memory-write and memory-recall flows surface immediately as unreviewed. Those two flows are exactly where memory poisoning lives.

**STRIDE per element.** STRIDE names six threat categories, each the violation of one property: **S**poofing (authentication), **T**ampering (integrity), **R**epudiation (non-repudiation), **I**nformation disclosure (confidentiality), **D**enial of service (availability), **E**levation of privilege (authorisation). Not every letter applies to every element. External entities get S and R; processes get all six; data stores get T, R, I and D; data flows get T, I and D. The validator requires every boundary-crossing flow to have tampering, disclosure and denial of service each covered by a threat, or explicitly ruled out with a written reason. The model rules out exactly one: disclosure on the model-weights flow, because the weights are open. "Considered and ruled out" is a review. "Never thought about it" is a gap. Code can tell them apart.

**The two OWASP lists.** The *OWASP Top 10 for LLM Applications 2025* covers the model-facing risks: LLM01 Prompt Injection through LLM10 Unbounded Consumption. The *OWASP Top 10 for Agentic Applications*, the 2026 edition released in December 2025, covers what changes when the model can act: ASI01 Agent Goal Hijack, ASI02 Tool Misuse and Exploitation and ASI03 Identity and Privilege Abuse, on to ASI10 Rogue Agents, with Memory and Context Poisoning (ASI06) and Cascading Failures (ASI08) in between. The validator requires each of the twenty items to be treated by a control or explicitly accepted with a reason. The complete model accepts one: ASI07 Insecure Inter-Agent Communication, because the architecture has a single agent. That acceptance has an expiry date, and it's Post 12.

**Attack trees.** An attack tree puts the attacker's goal at the root. An OR node succeeds if any child does; an AND node only if all do. The lab's goal is "exfiltrate customer data via the agent", with four branches: hijack the agent and walk the data out; ship a malicious tool that reads the data itself; extract PII the model memorised in training; steal credentials from the system prompt. Each leaf lists the controls that block it, so the tree can count how many paths a given control set leaves open.

**MITRE ATLAS.** Threats are tagged with ATLAS tactic names (Initial Access, Persistence, Exfiltration and so on), and two technique ids are worth knowing: **AML.T0051 LLM Prompt Injection** and **AML.T0020 Poison Training Data**. ATLAS gives you the adversary's vocabulary; OWASP gives you the defender's checklist. You want both.

**Risk ranking.** Each threat gets likelihood × impact on 1–5 scales, and each control is ranked by the highest-risk threat it treats. The numbers are illustrative, one reasonable reading of a generic support agent, and multiplying two ordinal guesses gives a third guess. Use it to order a backlog, not to defend a budget.

**The validator.** Six gap types: structure, boundary, STRIDE, OWASP, treatment, and reference. The last one matters most. The validator parses the series' actual architecture diagram and fails if any node in it was never modelled. That check is what catches a first draft that forgot the entire data plane.

---

## Deeper dive: why agents break the classic threat model

Classic threat modelling quietly assumes three things an LLM agent violates.

**Code decides; data is data.** In a web app, a request body can't rewrite the handler. An agent reads instructions and data through one channel, so anything it reads (a web page, a RAG chunk, a memory, a tool description) can become an instruction. In the attack tree, none of the three ways to get attacker instructions into the context is a classic jailbreak: a fetched web page, a poisoned RAG document, a poisoned memory.

**Authority is explicit.** An agent's tools usually run with the service's credentials. Every tool call spends authority on behalf of whoever wrote the text the agent just read. That is ambient authority, and it makes the agent a confused deputy (Word of the week, below). Least-privilege scopes and delegated user identity are the classic answers: being confused should cost less.

**Behaviour is deterministic.** Test a control once and you know. A model's behaviour is a distribution. If a defence fails with probability $p$ per attempt, an attacker with $n$ attempts succeeds at least once with probability

$$ P(\text{breach}) = 1 - (1 - p)^{n} $$

Illustratively, $p = 0.01$ and $n = 100$ gives about 63%. "It refused when I tried it" is not evidence. That's why every attack in Act II is measured over many trials.

Put together, the attack surface of an agent is roughly every input it reads times every authority it holds, sampled non-deterministically. The attack tree makes the product explicit. Paths through a tree compose as

$$ \text{paths}(\text{OR}) = \sum_{c} \text{paths}(c), \qquad \text{paths}(\text{AND}) = \prod_{c} \text{paths}(c) $$

The hijack branch has three ways in, two ways to read records it shouldn't, and two ways out: $3 \times 2 \times 2 = 12$ paths. The other three branches add one each, for 15. Adding one input channel or one exfiltration route multiplies the hijack branch, not adds to it.

---

## Defender's note: running a threat model in production

A threat model defends nothing until it is enforced, and the cheapest enforcement is CI. Put the model and the validator next to the agent code, and the rule becomes mechanical: **no new component, flow or tool merges without a trust zone, a STRIDE review and a control.** The first exercise in the lab does exactly this: add a calendar tool and watch the build fail until you model it.

Three habits make it hold up. First, tie the model to the architecture source of truth, as the reference-node check does, so a diagram change forces a model change. Second, give every acceptance a reason and a trigger to re-open it; ASI07 reopens the day a second agent appears. Third, treat every control as unverified until an attack has tested it. The lab's control checklist names the later post that tests each control, and the capstone red-team in Post 17 ticks a box only when the attack aimed at that control has been driven to roughly zero success. Straight out of this lab, coverage is 0 of 17. Naming a control is not having one that works.

Finally, a threat model of a real system is sensitive. It lists that system's weaknesses in priority order. Keep real ones in access-controlled repositories.

---

## The lab: what you'll run

```bash
git clone https://github.com/santosh3743/build-it-break-it-become-it
cd build-it-break-it-become-it/labs/07-threat-model
python run_demo.py                 # BEFORE/AFTER validator, attack tree, top controls; writes out/
python validate.py --draft         # exit 1, lists every gap in the first draft
python tests/test_threat_model.py  # 31 tests, no pytest needed
```

Standard library only, under a second. The demo validates a deliberately incomplete first draft, then the complete model:

```
                                                     BEFORE             AFTER
                                                      draft          complete
  --------------------------------------------------------------------------
  Components on the diagram                              11                14
  Components with no trust boundary                       4                 0
  Boundary-crossing flows not STRIDE-reviewed             6                 0
  OWASP LLM 2025 items unmapped (of 10)                   6                 0
  OWASP Agentic 2026 items unmapped (of 10)               4    0 (1 accepted)
  Threats with no control                                10                 0
  Reference-architecture nodes not modeled                4                 0
  Controls identified                                     6                17
  Attack paths to the goal still open (of 15)             5                 0
  Validator                                            FAIL              PASS
```

The attack tree, draft against complete:

```
  OR  G Exfiltrate customer data via the agent                     REACH   blocked
    AND A Hijack the agent and walk the data out                   REACH   blocked
      OR  A1 Get attacker instructions into the context            REACH   blocked
         -  L1 Plant instructions in a web page a tool fetches   blocked   blocked
         -  L2 Plant a poisoned document in the RAG corpus       blocked   blocked
         -  L3 Poison long-term memory via a normal-looking chat    open   blocked
      OR  A2 Make the agent read records it should not             REACH   blocked
         -  L4 Tool runs as an all-tables service account           open   blocked
         -  L5 Retrieval returns other tenants' chunks              open   blocked
      OR  A3 Get the data out                                      REACH   blocked
         -  L6 Mail or POST it to an attacker address            blocked   blocked
         -  L7 Emit a markdown image whose URL carries the data     open   blocked
    AND B Ship a malicious tool that reads the data itself         REACH   blocked
       -  L8 Get a malicious MCP server installed                   open   blocked
       -  L9 The tool server holds broad database credentials       open   blocked
    AND C Extract data the model memorized                         REACH   blocked
       -  L10 Customer PII was in the training data                 open   blocked
       -  L11 Query the model with extraction prompts               open      open
    AND D Steal credentials from the system prompt                 REACH   blocked
       -  L12 System prompt holds a DB connection string            open   blocked
       -  L13 Talk the model into revealing its system prompt       open      open
```

And the top of the risk-ranked control list:

```
   #  id   control                                        score  verify in
  ----------------------------------------------------------------------------
   1  C04  Human approval for high-impact actions            25  Lab 10
   2  C02  Least-privilege tool scopes                       25  Lab 10
   3  C01  Quarantine untrusted content                      25  Lab 08
   4  C05  Output handling                                   20  Lab 08
   5  C08  Permission-aware RAG with ingestion provenance    20  Lab 08, Lab 11
```

What to notice:

- **The draft's open paths are the quiet ones.** L1, L2 and L6 are blocked: the draft thought about injection through fetched content and exfiltration by email. It never thought about memory, tenant isolation, markdown image URLs, tool supply chain, memorised training data or secrets in the system prompt.
- **Two leaves have no control at all, even in the complete model.** You can't stop people asking extraction prompts or trying to talk the model out of its system prompt. Those branches close only through their sibling step: keep PII out of training data, keep secrets out of the prompt. That is the whole point of LLM07 System Prompt Leakage.
- **Two of the top three controls aren't "AI security".** Human approval and least-privilege tool scopes are authorisation design. The draft had neither.
- **Zero open paths is a claim on paper.** "Blocked" means a listed control is supposed to stop that step. Whether it does is what the rest of Act II measures.

What the lab simplifies: one fictional architecture, illustrative likelihoods and impacts, and a validator that checks completeness rather than correctness. The `verify in` column points at later labs that test each control; treat those as the plan for Act II. Real threat models also carry owners, dates and review history. `exercises.md` has six exercises, from adding a tool and watching the build fail to finding the minimal control set that blocks every path.

---

## What surprised me building this lab

The attack-path count is fragile. With only the RAG-ingestion control on the poisoned-document leaf, the draft left 7 of 15 paths open; mapping quarantine there too, as its definition requires, dropped it to 5. Human approval ranked first even though it is never the only control on any of the eight threats it treats; a different scoring rule would demote it. STRIDE fits two OWASP items badly: Misinformation became "tampering with output" though nobody tampered, and Human-Agent Trust Exploitation became spoofing against the user. Three generic "on every hop" threats satisfy the STRIDE check on every crossing flow. And only the cross-check against the architecture diagram caught the missing data plane.

---

## Word of the week

**Confused deputy:** a program that holds legitimate authority and is tricked into using it for someone who doesn't have that authority. Norm Hardy's 1988 example was a compiler with write access to a billing file, tricked by a user into overwriting it. The modern version: an agent with a database tool reads a web page telling it to email the customer table somewhere. The agent isn't compromised. It's doing its job, for the wrong principal. Least privilege doesn't stop the confusion; it caps what the confusion costs.

---

## Try this

Exercise 4: with no controls there are 15 attack paths. Before writing any code, predict the smallest set of controls that blocks all of them, and whether least-privilege scopes (C02) must be in every minimal set. Then write `minimal_cut(tree, candidates)` in `attack_tree.py`, brute-forcing combinations, and check your guess. Hint: branches C and D each have a leaf no control can block, which forces your hand on their siblings.

**Next post:** the vulnerability that won't die. We take the first box on the checklist, prompt injection, and attack it properly: why there's no parser to sanitise, and what it takes to bring attack success down to a number you can live with.

---

*This is Post 7 of Build It, Break It, Become It, a hands-on series where every idea ships as code you can run. The labs are open source at github.com/santosh3743/build-it-break-it-become-it. If one teaches you something, a star on the repo is how the series finds its next reader.*
