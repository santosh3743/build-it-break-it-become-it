# Capstone — Persona

Filled by **Post 14 — Capstone I: Your Corpus and Your Voice**.

The twin's voice and its answers.

| File | What it does |
|---|---|
| `voice.py` | `contract()` generates the persona contract from the charter (disclosure, MAY SAY, MUST REFUSE, DISCLOSURE); `contract_hash()` / `pinned.json` pin it (C24); `exemplars()` picks real opening paragraphs by rule; `voice_profile()` measures style. `python -m persona.voice --pin` re-pins after a reviewed charter change. |
| `pinned.json` | The reviewed contract hash. The hardened twin refuses to start on any other. |
| `responder.py` | The extractive responder: retrieve, check support, keep the sentences that overlap the question, cite each one. Out of corpus → `NOT_IN_CORPUS`. |
| `tests/` | Contract from the charter, pinning, cited answers verbatim from their sources, refusal, disclosure. |

Honours MAY SAY, MUST REFUSE; controls C12, C24; threats T15, T25, T28.
