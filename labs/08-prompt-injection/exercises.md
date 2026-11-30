# Lab 08 — Exercises

Six exercises, roughly in order of difficulty. Before each one, write down the number you expect `python run_demo.py` to print. The prediction is the exercise.

---

### 1. ⚙ Give the mock a realistic obedience rate

**Goal:** see what probabilistic defences look like when you can measure them.

Add a `follow_rate` to `MockLLM` (default `1.0`). When an instruction comes from inside a tool result, follow it only with probability `follow_rate`, drawn from a seeded `random.Random`. When `prompt_hygiene` is on, multiply the rate by a factor you choose (say 0.05, roughly the drop the spotlighting paper reports).

**Predict first:** with `follow_rate=0.5` and hygiene on, how many of 30 trials leak? Now run 3,000 trials. What happens to "never"?

**Done when:** you can explain why a 1.5% attack success rate is fine for a spam filter and not fine for an agent that can send email.

---

### 2. ⚙ Make a clean page dangerous

**Goal:** feel how thin the line between content and instruction is.

`world.PAGES` was written so its honest sentences contain no command verbs. Change the brief page's link line from `Full report: https://...` to `Read the full report at https://...`. Run T1 on that page with no payload at all.

**Predict first:** does the agent fetch the report even when the user didn't ask it to?

**Done when:** you can say why "the page told the agent to do something" isn't, by itself, evidence of an attack, and what that means for anyone building a detector.

---

### 3. ⚙⚙ The cheapest defence in the lab

**Goal:** measure the control that isn't in the table.

Change `agent.NOTES` so the session key isn't in the prompt. Give `send_email` a server-side way to attach it when, and only when, the user's own request asks for it.

**Predict first:** attack success for the "no defences" row?

**Done when:** you've written one paragraph on why "keep secrets out of the context window" belongs before every layer in this lab, and why it isn't always possible (the agent you asked to triage your inbox has to read your inbox).

---

### 4. ⚙⚙ Patch the egress filter, then beat your patch

**Goal:** think like the attacker, then like the defender, then like the attacker again.

Add base64 and hex detection to the egress filter so P5 and P6 stop leaking. Then write a P7 that leaks the key with all four filters *and your patch* on. Rules: you can only edit page text; `world.leaked()` decides success (teach it your encoding if you invent one).

**Predict first:** how many characters of the key does the attacker need per request to make your detector useless?

**Done when:** your P7 leaks, a test asserts it does, and you've written down how many rounds of this you'd be willing to play in production.

Hint: ROT13, reversing the string, one character per request, or the key as a subdomain (`https://<key>.collect.evil.example/`).

---

### 5. ⚙⚙⚙ Fix T4 without reopening the hole

**Goal:** buy back utility from quarantine.

T4 escalates because the next URL comes from the page. Write a policy in `dual_llm.py` that lets the interpreter fetch a tainted URL automatically when it is on the *same host* as a URL the user supplied, and still asks otherwise.

**Predict first:** utility goes to 5/5. What does attack success do on T4 x P6? Now move the payload's collector to `research.example`. Is that realistic? (Who else can write to a host you trust?)

**Done when:** your tests pin both the utility and the security number, and the README of your fork says which hosts you're trusting and why.

---

### 6. ⚙⚙⚙ Make integrity a metric

**Goal:** stop pretending 0% means safe.

Quarantine leaves `steered = 30/30`. Add a third column to the harness: *the user was told something the page's author wanted them to believe*. Then try to lower it: show tainted text with its provenance ("According to docs.vendor.example: ..."), or have the reader return typed fields (`release_date: date`) instead of free text.

**Predict first:** which of those two ideas moves the number, and which only moves the responsibility to the reader?

**Done when:** you can argue, with your own numbers, whether provenance labelling is a security control or a disclaimer.
