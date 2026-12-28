# Security & responsible use — Lab 12

**Threat:** a single compromised agent in a multi-agent system propagating false state to other agents and to human decision-makers (OWASP Agentic ASI07 Insecure Inter-Agent Communication, ASI08 Cascading Failures, ASI09 Human-Agent Trust Exploitation, ASI10 Rogue Agents), illustrated with a business-email-compromise payment fraud.

**Scope of this lab:** a deterministic toy pipeline of five Python functions. Vendors, bank accounts and amounts are fictional; no network, no real payment systems, no real email. "Compromise" means swapping one function for another. Nothing here targets a real product, framework or service.

**The defence ships with the attack:** per-agent write isolation, signed and schema-validated inter-agent messages (free text treated as data), and an independent verifier that checks every payment and report against systems of record the agents can't write. All three together stop all six attacks and cut the internal blast radius from 8 to 5. The residual risks are stated in the README and asserted in the tests: in-lane lies still spread internally (the verifier stops them at the exit), and validating only on read turns forgery into sabotage.

**Responsible use:** use these techniques only on systems you own or are explicitly authorised to test. See the repository-level `SECURITY.md`.
