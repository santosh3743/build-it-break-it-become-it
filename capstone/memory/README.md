# Capstone — Memory

Filled by **Post 15 — Capstone II: Memory and Hands**.

Per-visitor, persistent memory with its defences on from the start (Lab 09's lessons).

| File | What it does |
|---|---|
| `store.py` | `MemoryStore`: JSON-file persistence; records with visitor, kind (profile/topic/note), source, trust, turn and sha256; namespaced recall (DA06); write gating: PII scrub (Lab 01), quarantine for instruction-like notes (Lab 06 markers + steering phrases) and claims about the author (E06); `forget(visitor)`. `extract()` reads "my name is…", "I'm a…", "remember that…" out of a message. |
| `tests/` | Two runs, no cross-visitor recall, the un-hardened leak, quarantine, PII, provenance, forget. |

Honours DA03, DA06, DA07; control C07; threats T14, T18.
