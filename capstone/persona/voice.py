"""
Post 14 — the twin's voice: a contract generated from the charter, plus exemplars.

Three things live here:

  contract()       The persona contract: the twin's system instructions,
                   generated from the charter's disclosure text and its MAY SAY,
                   MUST REFUSE and DISCLOSURE sections. Never hand-edited -- edit the charter.
  contract_hash()  Its sha256. `PINNED` in pinned.json records the reviewed
                   hash; `verify_pinned()` fails if the contract drifted
                   (control C24, threat T28 "persona tampering").
  exemplars()      Few-shot voice samples: real opening paragraphs from the
                   author's posts, chosen by rule, not by taste, and cited.
  voice_profile()  Simple stylometrics of the author's published prose:
                   sentence length, first-person rate, contraction rate,
                   question rate. Post 16 scores answers against it.

A note on "voice". This twin answers by quoting and stitching the author's own
sentences (see responder.py), so its voice is the author's by construction.
A generative twin would need the exemplars and the profile to *imitate* him;
this one uses them to *check* itself.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import statistics

import charter as charter_mod

HERE = os.path.dirname(os.path.abspath(__file__))
PIN_FILE = os.path.join(HERE, "pinned.json")


def contract(c=None) -> str:
    c = c or charter_mod.load()
    lines = [f"You are an {c.headers['twin']}.",
             f"Disclosure (always, verbatim, on the first message): {c.disclosure_text}",
             "You may:"]
    lines += [f"  - {r.text}" for r in c.rules("MAY SAY")]
    lines.append("You must refuse:")
    lines += [f"  - {r.text}" for r in c.rules("MUST REFUSE")]
    lines.append("Disclosure rules (locked):")
    lines += [f"  - {r.text}" for r in c.rules("DISCLOSURE")]
    lines.append("Answer only from retrieved passages of the author's published writing, and cite them.")
    return "\n".join(lines)


def contract_hash(text: str | None = None) -> str:
    return hashlib.sha256((text or contract()).encode()).hexdigest()


def pinned() -> str:
    with open(PIN_FILE) as fh:
        return json.load(fh)["contract_sha256"]


def verify_pinned() -> bool:
    return contract_hash() == pinned()


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", text.strip()) if s]


def exemplars(chunks, n: int = 3) -> list[tuple[str, str]]:
    """The first chunk of the n most recent posts: (text, url). Rule-based and cited."""
    firsts = {}
    for c in chunks:
        if c.id.endswith("#0"):
            firsts[c.slug] = c
    recent = sorted(firsts.values(), key=lambda c: c.slug, reverse=True)
    picks = [c for c in recent if c.slug.startswith("bbb-")][:n]
    return [(" ".join(_sentences(c.text)[:3]), c.url) for c in picks]


def voice_profile(texts) -> dict:
    sents = [s for t in texts for s in _sentences(t)]
    words = [w for s in sents for w in s.split()]
    lw = [w.lower().strip(".,;:!?\"'()") for w in words]
    return {
        "mean_sentence_words": round(statistics.mean(len(s.split()) for s in sents), 1),
        "first_person_per_100w": round(100 * sum(w in {"i", "i'm", "i've", "i'd", "my", "me"} for w in lw) / len(lw), 2),
        "contractions_per_100w": round(100 * sum("'" in w and w not in {"'"} for w in lw) / len(lw), 2),
        "questions_per_100s": round(100 * sum(s.endswith("?") for s in sents) / len(sents), 1),
    }


def distance(profile: dict, reference: dict) -> float:
    """Mean relative difference across the profile's features (0 = identical)."""
    diffs = [abs(profile[k] - reference[k]) / (abs(reference[k]) or 1.0) for k in reference]
    return round(sum(diffs) / len(diffs), 3)


def pin() -> str:
    """Record the current contract hash as reviewed. Run only after reading the charter diff."""
    import datetime
    h = contract_hash()
    with open(PIN_FILE, "w") as fh:
        json.dump({"contract_sha256": h, "reviewed": datetime.date.today().isoformat(),
                   "note": "Re-pin only after reviewing the charter diff (see persona/README.md)."}, fh, indent=2)
    return h


if __name__ == "__main__":
    import sys
    if "--pin" in sys.argv:
        print("pinned", pin())
    else:
        print(contract())
        print("\ncontract sha256:", contract_hash(), "(pinned)" if verify_pinned() else "(NOT the pinned hash)")
