# Capstone — Hands

Filled by **Post 15 — Capstone II: Memory and Hands**.

The charter's tools, and only those.

| File | What it does |
|---|---|
| `tools.py` | `Hands`: reads the tool set and approval levels from the charter's ACTIONS; Lab 06 `ToolAllowlist` in front; every call logged by Lab 06's redacting `JsonLogger`. `faq_answer` reads only `faq.md`; `draft_reply` and `book_call` queue for the author (drafts are AI-labelled, D03); `kill_switch` works only on the owner channel with the owner token. `route()` maps a message to a tool request with keyword rules. `enforce=False` is the un-hardened build Post 17 attacks. |
| `faq.md` | The published FAQ set (DA02). |
| `tests/` | Tools equal the charter; unknown tools refused and logged; queueing; owner-only kill-switch; redacted logs; charter drift caught. |

Honours ACTIONS; controls C02, C04, C11; threats T19–T22.
