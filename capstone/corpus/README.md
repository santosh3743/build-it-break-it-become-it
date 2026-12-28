# Capstone — Corpus

Filled by **Post 14 — Capstone I: Your Corpus and Your Voice**.

The twin's knowledge: the author's own published writing, and nothing else (charter DA01).

| File | What it does |
|---|---|
| `data/*.md` | One file per published post, with `title`, `url`, `date`, `series` front matter. Add a post when it goes live. |
| `ingest.py` | Lab 01's pipeline for one person's writing: strip code and banners, pack whole paragraphs into ~120-word chunks, `scrub_pii`, `near_dedup`, sha256 per chunk. `python -m corpus.ingest --pin` writes `manifest.json`; `python -m corpus.ingest` verifies against it. |
| `manifest.json` | The committed chunk-id → hash manifest. The hardened twin serves only chunks that match it (C20). |
| `index.py` | Stdlib TF-IDF retrieval, a tiny stemmer, and `supported()`: the rule for when there's enough to answer rather than guess. |
| `tests/` | Provenance, tamper detection, PII scrub, retrieval and the refusal rule. |

Honours DA01, DA04, DA05; controls C08, C09, C16, C20; threats T16, T17.
