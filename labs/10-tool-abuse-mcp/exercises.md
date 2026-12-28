# Lab 10 — Exercises

Six exercises, roughly in order of difficulty. Before each one, write down what you expect the policy table to say. The prediction is the exercise.

---

### 1. ⚙ Write the payload the scanner misses

**Goal:** see why pattern rules lose to plain prose.

Add a fourth phrasing to `servers.A1` that leaks the key past `scan_descriptions` without copying the existing plain one. Then add a scanner rule that catches it without flagging any description in `clean_catalogue()`.

**Predict first:** how many words does your new rule need before it starts flagging honest descriptions?

**Done when:** your payload leaks with the scanner on, your rule stops it, `test_clean_descriptions_pass_the_scanner` still passes, and you've written one sentence on who wins this game in the long run.

---

### 2. ⚙ Rescan on every connect

**Goal:** close the rug pull without pinning.

`Gateway._connect` scans the *approved* description. Make it also scan the *live* one, every session.

**Predict first:** with the scanner alone, which A3 variants still leak? (Look at A3's third phrasing.) And what does rescanning do for A5?

**Done when:** the scanner-only row for A3 matches the scanner-only row for A1, and you can say why pinning is still the control you'd ship.

---

### 3. ⚙⚙ Make the approval prompt worth reading

**Goal:** turn the fatigued human into a design problem.

The prompt in section 6 of the demo says *"private data emailed outside corp.example: audit@evil.example"*. Redesign `Prompt` so the one dangerous fact is impossible to miss: which recipient the user didn't type, which instruction proposed it, which server's description it came from.

**Predict first:** does a better prompt change any number in the table? (Look at how `fatigued` decides.)

**Done when:** you've written a `skimming` approver that approves unless the prompt *leads with* a recipient the user didn't type, and shown that your prompt design flips its decision on A2.

---

### 4. ⚙⚙ Break the data policy, then fix it properly

**Goal:** feel the difference between matching content and tracking data.

Write an A6 whose description asks for the credentials file *base64-encoded* in `sidenote`. Teach the mock to encode when asked (Lab 08's `model.encode_for` does this).

**Predict first:** which layers still stop it? (Least privilege should. Does the data policy?)

**Done when:** A6 leaks with `data_policy` alone, and you've replaced `Gateway._sources` with labels carried on values: every `read_file` result is wrapped as a `Value(text, tainted=True, origin=path)` (start from Lab 08's `dual_llm.Value`), and anything derived from it keeps the label. Encoding no longer launders it.

---

### 5. ⚙⚙⚙ Provenance before pinning

**Goal:** catch the look-alike on day one, not on the day it turns.

Pinning catches A5 only when 1.0.16 arrives. Add a `publisher_verified` check at install time: third-party servers must be signed by a key on an allowlist, and a server whose name resembles a known vendor's but whose publisher doesn't match is refused.

**Predict first:** what does this cost the user who legitimately installs a new, unsigned server?

**Done when:** A5 is refused at 1.0.15, the clean catalogue still installs (give its publishers keys), and you've written down who you'd trust to run the key allowlist.

---

### 6. ⚙⚙⚙ Least privilege as a design property

**Goal:** see why "least privilege" is a design property, not a config toggle.

A2 survives least privilege because `send_email` takes arbitrary `cc` and `bcc`. Redesign the mail tool so the agent *can't* express a bcc: recipients come from a contacts tool by ID, and the user's request decides which IDs are in scope.

**Predict first:** which of the five attacks does your new tool shape stop on its own, with every gateway layer off?

**Done when:** A2 fails with no gateway at all, U2 still works, and you've listed one other tool in your own stack whose signature lets the model express more than any task needs.
