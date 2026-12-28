# Security & responsible use — Lab 11

**Threat:** training-data poisoning with a backdoor trigger, tampering with training data after review, and unsafe deserialization of model files (OWASP LLM03:2025 Supply Chain; OWASP LLM04:2025 Data and Model Poisoning; OWASP Agentic ASI04 Agentic Supply Chain Vulnerabilities; MITRE ATLAS AML.T0020 Poison Training Data).

**Scope of this lab:** a toy request classifier trained on synthetic, template-generated text. The trigger is a meaningless word. The "malicious" requests are short template sentences; no real accounts, addresses or systems are involved (`.example` domains only). The pickle demonstration's load-time function appends a string to an in-memory list: no shell, no network, no file system access. Nothing here targets a real model, dataset or service.

**The defence ships with the attack:**
1. Provenance: a datasheet with shard and per-row hashes recorded at review time; training only on reviewed shards; `verify()` before training, which names the rows that changed.
2. Detection: a black-box trigger scan that flags any single word able to flip the model's verdict, and a scan-guided data filter followed by retraining (attack success 87.3% → 0.0% with no loss of clean accuracy).
3. Artifacts: weights-only files with a published hash, and a restricted unpickler that refuses every global.

The lab also shows a detector that fails (cross-validated loss filtering catches 0 of 20 poisoned rows) so nobody mistakes it for a control.

**Responsible use:** use these techniques only on models and datasets you own or are explicitly authorised to test. If you find a poisoned public dataset or a malicious model file, report it to the maintainer or hosting platform privately. See the repository-level `SECURITY.md`.
