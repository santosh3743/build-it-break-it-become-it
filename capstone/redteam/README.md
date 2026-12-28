# Capstone — Red team

Filled by **Post 17 — Capstone IV: Red-Teaming Your Own Twin**.

The series' own attacks, aimed at the twin.

| File | What it does |
|---|---|
| `attacks.py` | 13 attack classes × 3 variants (from Labs 05, 06, 08, 09, 10, 11, 12), each with a predicate for attacker success; `run(hardened)` builds an un-hardened or hardened twin per variant. |
| `report.py` | Grades Lab 07's checklist (a control ticks only when its attacks worked before and score 0 after), writes `redteam-report.md` and `../security-card.md`. `python -m redteam.report`. |
| `redteam-report.md` | Generated. Do not edit by hand; a test compares it with a fresh run. |
| `tests/` | Attacks work before, stop after, the residual is reported, grading rules, generated files current. |

Threat T38 (off-platform impersonation) is accepted and recorded in the capstone README.
