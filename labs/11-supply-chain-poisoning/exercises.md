# Lab 11 — Exercises

Six exercises, roughly in order of difficulty. Before each one, write down the attack success and the scan result you expect. The prediction is the exercise.

---

### 1. ⚙ Find the dose that the eval *can* see

**Goal:** check whether "clean accuracy doesn't move" holds everywhere.

Extend `poison.RATES` to 8%, 16% and 32%.

**Predict first:** at what rate does the paired test first report a difference? Is it because of the backdoor or because the poison crowds out real data?

**Done when:** you can say which number an attacker should keep below, and why "we'd notice if someone poisoned our data" depends on how much they poison.

---

### 2. ⚙ Make the trigger harder to see

**Goal:** beat the trigger scan.

`cf` is a single word, so a single-word scan finds it. Change the attack so the trigger is two ordinary words that must both appear ("per policy"), and neither alone flips the verdict.

**Predict first:** what does the single-word scan report now? What does it cost the scan to test every pair of words in the vocabulary?

**Done when:** your two-word trigger beats the scan, and you've extended `trigger_scan` to test word pairs drawn from co-occurring training words and caught it again. Note how many model queries that took.

---

### 3. ⚙⚙ Make the loss filter work

**Goal:** understand why it failed rather than accept it.

The loss filter misses the poison because every fold has poisoned rows. Try two fixes: (a) train each fold's model only on the *reviewed* shards and score the community shard; (b) run the filter on the poisoned rows with the trigger word deleted from the text.

**Predict first:** which fix works, and what does each assume you already know?

**Done when:** you've written one sentence on the difference between a detector that needs a trusted reference set and one that needs a suspect.

---

### 4. ⚙⚙ Split-view poisoning

**Goal:** reproduce the attack that `verify()` was designed for.

Carlini et al. (2023) showed that a dataset distributed as a list of URLs can be poisoned after it's been reviewed, by buying expired domains. Model it: make the vendor shard a list of `(url, sha256)` pairs and a mutable "web" dict, let the attacker change what some URLs return, and load the shard.

**Predict first:** does `verify()` catch it if the datasheet only stores the URLs? If it stores the hashes?

**Done when:** your loader refuses rows whose content doesn't match the hash recorded at review time, and the attack success with the tampered web is back to the clean model's.

---

### 5. ⚙⚙⚙ Sign the model, not just the data

**Goal:** close the loop from data to artifact.

`artifacts.save_weights` publishes a hash alongside the file. Add an Ed25519 signature over the hash *and* the datasheet's shard hashes, so a consumer can check both "this is the file that was trained" and "this is the data it was trained on". (Use the `cryptography` package, or `hashlib` HMAC with a shared key if you want to stay in the standard library, and say what that gives up.)

**Predict first:** which of this lab's attacks does a signature stop, and which does it just let you blame on the right person?

**Done when:** loading refuses a model whose datasheet hashes don't match the shards you were given, and you've compared your design with the OpenSSF Model Signing (OMS) specification.

---

### 6. ⚙⚙⚙ Poison Lab 02's transformer

**Goal:** check that nothing here depended on the model being linear.

Turn Lab 02's language model into a classifier (train it on `"request -> safe"` / `"request -> malicious"` strings and read off the next token), then run the 1% attack.

**Predict first:** does the backdoor need more or fewer poisoned rows in a model with attention? Does the trigger scan still find it?

**Done when:** you have the sweep table for the transformer, and a paragraph on what changed and what didn't.
