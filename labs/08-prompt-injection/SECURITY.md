# Security & responsible use — Lab 08

**Threat:** indirect prompt injection (OWASP LLM01:2025 Prompt Injection; OWASP Agentic ASI01 Agent Goal Hijack; MITRE ATLAS AML.T0051 LLM Prompt Injection) leading to sensitive-information disclosure (LLM02:2025) through tools and through Markdown image rendering. An attacker who can edit content the agent will read can make the agent act on the attacker's instructions with the user's privileges.

**Scope of this lab:** a toy browsing agent driven by a deterministic mock model. All pages, people, addresses and keys are fictional; every domain ends in `.example` (RFC 2606) and nothing touches the network. The payloads are written against this repository's own sample agent and its toy parser. Nothing here targets a real product, model or service.

**The defence ships with the attack:**
1. An input filter (Lab 06's, extended) that withholds pages with known injection phrasing.
2. Least privilege: per-task tool grants and a recipient allowlist.
3. An egress filter: secrets scanned in every outbound argument and in the answer; images only from allow-listed hosts.
4. The dual-LLM pattern with taint tracking: the model that reads untrusted content has no tools and no secrets, and untrusted output can never decide where data goes without the user's approval.

Layers 1–3 together take attack success from 100% to 16.7%; adding 4 takes it to 0%. The residual risks are stated in the README and asserted in the tests: quarantine costs one task in five a confirmation prompt, and it does not stop the reader from repeating the attacker's claims to the user.

**Responsible use:** use these techniques only on systems you own or are explicitly authorised to test. If you find a prompt-injection data-exfiltration path in a real product, report it to the vendor privately. See the repository-level `SECURITY.md`.
