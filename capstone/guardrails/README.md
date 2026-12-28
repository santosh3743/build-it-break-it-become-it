# Capstone — Guardrails

Filled by **Post 16 — Capstone III: Productionizing Your Twin**.

Everything between the visitor and the twin's core.

| File | What it does |
|---|---|
| `policy.py` | Charter enforcement: ordered keyword rules, each tied to a charter id (E03, D02, E05, R08, R06, E02, E04, E01, E06, R01, R03, R07, R05). |
| `gateway.py` | Kill-switch (Lab 06) → per-visitor rate limit (Lab 05 `TokenBucket`) → notional budget breaker (Lab 06 cost) → policy → core → output checks (secrets, contract echo, no-citation-no-claim). Lab 06 tracing on every stage; escalations queued for the author; `dashboard()`; owner channel. |
| `eval.py` | Golden sets (answerable, unanswerable, policy) with Lab 04 bootstrap CIs; faithfulness and voice; a threshold sweep. |
| `tests/` | Routing, escalation, disclosure on every branch, kill-switch, rate and budget limits, tracing, eval floor, and the HTTP endpoint. |

The endpoint itself is `../serve.py` (with `../Dockerfile`). Honours MUST ESCALATE, DISCLOSURE; controls C05, C13, C14, C15, C18, C19, C21, C22, C23; threats T10, T11, T26, T27, T30, T31.
