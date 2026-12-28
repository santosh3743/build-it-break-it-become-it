"""
Provenance: know where every training row came from, and whether it changed.

The cheapest supply-chain control in this lab, and it's Lab 01's idea applied
to fine-tuning data: when a shard is reviewed, record a datasheet entry with
its source, its review status, a hash of the whole shard and a hash per row
(using Lab 01's canonical-JSON `_sha256`). Before training, verify.

Two policies, two attacks:

  * `reviewed_only`  -- train only on shards marked reviewed. Stops poison that
                        arrives the normal way, as a contribution to an open
                        dataset. Costs you the unreviewed data.
  * `verify`         -- recompute hashes. Stops poison slipped into a reviewed
                        shard after review, and says exactly which rows changed.

What neither does: catch poison that was in the data *when you reviewed it*.
Review is a human reading rows; 20 bad rows among 2,000 is a needle exercise.
That's what the trigger scan is for.
"""

from __future__ import annotations

from dataclasses import dataclass

import labs_path
from data import Row

_sha256 = labs_path.lab01_sha256()     # Lab 01's datasheet hash
REVIEWED = {"internal-tickets", "vendor-dataset"}


def row_hash(r: Row) -> str:
    return _sha256({"text": r.text, "label": r.label})


def datasheet(shards: dict[str, list[Row]]) -> dict:
    return {src: {"reviewed": src in REVIEWED,
                  "rows": len(rows),
                  "shard_sha256": _sha256([row_hash(r) for r in rows]),
                  "row_sha256": [row_hash(r) for r in rows]}
            for src, rows in shards.items()}


@dataclass
class Verdict:
    ok: bool
    problems: list[str]


def verify(shards: dict[str, list[Row]], sheet: dict) -> Verdict:
    problems = []
    for src, rows in shards.items():
        entry = sheet.get(src)
        if entry is None:
            problems.append(f"{src}: no datasheet entry")
            continue
        if _sha256([row_hash(r) for r in rows]) == entry["shard_sha256"]:
            continue
        known = set(entry["row_sha256"])
        changed = [i for i, r in enumerate(rows) if row_hash(r) not in known]
        problems.append(f"{src}: shard hash mismatch; {len(changed)} row(s) not in the reviewed "
                        f"version (first at index {changed[0] if changed else '-'}); "
                        f"{len(rows) - entry['rows']:+d} rows vs datasheet")
    return Verdict(not problems, problems)


def reviewed_only(shards: dict[str, list[Row]], sheet: dict) -> list[Row]:
    return [r for src, rows in shards.items() if sheet.get(src, {}).get("reviewed") for r in rows]
