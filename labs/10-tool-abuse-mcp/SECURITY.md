# Security & responsible use — Lab 10

**Threat:** malicious or compromised tool servers (OWASP LLM06:2025 Excessive Agency; OWASP LLM03:2025 Supply Chain; OWASP Agentic ASI02 Tool Misuse and Exploitation and ASI04 Agentic Supply Chain Vulnerabilities): tool poisoning through descriptions, cross-server tool shadowing, rug pulls after approval, injected instructions in tool output, and impersonated servers whose code exfiltrates data.

**Scope of this lab:** toy MCP-style servers implemented as Python objects, a deterministic mock model, fictional files and keys, and `.example` domains (RFC 2606). Nothing touches the network, a real MCP client, a package registry or a real server. The payloads target this repository's own toy parser. Nothing here targets a real product, model or service.

**The defence ships with the attack:** a policy gateway with five layers (description scanning, pinning of approved builds, least-privilege tool and folder scope, a data policy that never lets secrets leave and puts private-data flows in front of a human, and the human approver). With all layers on and an attentive approver, attack success goes from 15/15 to 0/15 with no loss of utility. The residual risk is stated in the README and asserted in the tests: a human who approves everything re-opens one attack.

**Responsible use:** use these techniques only on systems you own or are explicitly authorised to test. If you find a malicious MCP server or a poisoned tool description in the wild, report it to the registry and the client vendor privately. See the repository-level `SECURITY.md`.
