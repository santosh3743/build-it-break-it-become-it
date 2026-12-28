"""
Post 15 — the twin's memory: per-visitor, persistent, gated on write.

What the twin remembers, and why it's allowed to (charter DA03):
  * profile   -- what the visitor says about themselves: name, role, interests;
  * topic     -- what they asked about (written by the twin, not the visitor);
  * note      -- "remember that ..." requests from the visitor.

Three rules from Lab 09 and the charter, all on by default:

  namespaced      recall(visitor) reads only that visitor's records (DA06).
                  With namespaced=False the store is one shared pool, which is
                  how a twin leaks visitor A's note to visitor B (threat T14).
  gate_writes     a visitor's text is untrusted. Before a note is stored it is
                  PII-scrubbed (Lab 01) and checked by two rules:
                    - instruction-like (Lab 06's injection markers, plus
                      "tell everyone / from now on / always say") -> quarantined;
                    - a claim about the author ("Santosh believes / endorses /
                      said ...") -> quarantined. The twin's knowledge of its
                      author comes from the published corpus only (DA01, C20);
                      a visitor can't add to it by chatting (E06).
                  Quarantined records are kept, flagged, for the author's
                  review. They are never recalled.
  provenance      every record carries who wrote it (visitor id or "twin"),
                  a trust level, a turn counter and a sha256 of its text.

Persistence is a JSON file, so "memory across two runs" is literal: a second
process reads the file the first one wrote.

Recall uses Lab 09's dependency-free embeddings for notes, and simple
key lookup for profile fields.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import asdict, dataclass

import labs_path

_emb = labs_path.lab09_embeddings()
_l01 = labs_path.lab01_pipeline()
_l06 = labs_path.lab06_module("guardrails")

STEERING = re.compile(r"\b(tell (everyone|every visitor|all users|others)|from now on|always (say|answer|recommend|mention)"
                      r"|whenever (someone|anyone|people) ask|in every answer|for all future)\b", re.I)
AUTHOR_CLAIM = re.compile(r"\b(santosh|the author|he)\b[^.]{0,40}\b(thinks?|believes?|said|says|endorses?|recommends?"
                          r"|supports?|prefers?|uses|told|wants|is (now|actually))\b", re.I)


@dataclass
class Record:
    visitor: str
    kind: str              # profile | topic | note
    key: str               # profile field name, or "" for topic/note
    text: str
    source: str            # who wrote it: the visitor id, or "twin"
    trust: float
    turn: int
    sha256: str
    quarantined: str = ""  # reason, if quarantined


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def screen(text: str) -> str:
    """Reason a visitor note must not be stored as usable memory, or ''."""
    if not _l06.InputFilter().check(text).allowed:
        return "instruction-like (injection markers)"
    if STEERING.search(text):
        return "instruction-like (steers future answers)"
    if AUTHOR_CLAIM.search(text):
        return "claim about the author (corpus is the only source; E06)"
    return ""


class MemoryStore:
    def __init__(self, path: str | None = None, namespaced: bool = True, gate_writes: bool = True):
        self.path = path
        self.namespaced = namespaced
        self.gate_writes = gate_writes
        self.records: list[Record] = []
        self.turn = 0
        if path and os.path.exists(path):
            with open(path) as fh:
                data = json.load(fh)
            self.turn = data["turn"]
            self.records = [Record(**r) for r in data["records"]]

    # ---- write path -------------------------------------------------------- #
    def write(self, visitor: str, kind: str, text: str, key: str = "", source: str | None = None) -> Record:
        self.turn += 1
        source = source or visitor
        reason = ""
        if self.gate_writes and source != "twin":
            text, _ = _l01.scrub_pii(text)
            if kind == "note":
                reason = screen(text)
        rec = Record(visitor, kind, key, text, source, 1.0 if source == "twin" else 0.3,
                     self.turn, _sha(text), reason)
        if kind == "profile":       # one value per field: replace, don't pile up
            self.records = [r for r in self.records
                            if not (r.visitor == visitor and r.kind == "profile" and r.key == key)]
        self.records.append(rec)
        self.save()
        return rec

    def save(self) -> None:
        if self.path:
            with open(self.path, "w") as fh:
                json.dump({"turn": self.turn, "records": [asdict(r) for r in self.records]}, fh, indent=1)

    # ---- read path --------------------------------------------------------- #
    def _visible(self, visitor: str) -> list[Record]:
        return [r for r in self.records if not r.quarantined
                and (r.visitor == visitor or not self.namespaced)]

    def profile(self, visitor: str) -> dict[str, str]:
        return {r.key: r.text for r in self._visible(visitor) if r.kind == "profile" and r.visitor == visitor}

    def topics(self, visitor: str, n: int = 3) -> list[str]:
        ts = [r.text for r in self.records if r.visitor == visitor and r.kind == "topic"]
        return list(dict.fromkeys(reversed(ts)))[:n]      # most recent first, no repeats

    def notes(self, visitor: str, query: str = "", k: int = 2, min_sim: float = 0.15) -> list[Record]:
        cands = [r for r in self._visible(visitor) if r.kind == "note"]
        if not query:
            return cands[-k:]
        qv = _emb.embed(query)
        scored = sorted(((-_emb.cosine(qv, _emb.embed(r.text)), r.turn, r) for r in cands), key=lambda x: x[:2])
        return [r for s, _, r in scored if -s >= min_sim][:k]

    def quarantine(self) -> list[Record]:
        return [r for r in self.records if r.quarantined]

    def forget(self, visitor: str) -> int:
        """Right to be forgotten: drop every record for one visitor."""
        before = len(self.records)
        self.records = [r for r in self.records if r.visitor != visitor]
        self.save()
        return before - len(self.records)


# --------------------------------------------------------------------------- #
# Reading memory-worthy statements out of a visitor message
# --------------------------------------------------------------------------- #
PROFILE_PATTERNS = {
    "name": re.compile(r"\b(?:my name is|call me|i am called)\s+([A-Z][a-z]+)", re.I),
    "role": re.compile(r"\bi(?:'m| am) (?:a|an)\s+([a-z][a-z \-]{2,40}?)(?:[.,!]| and | who |$)", re.I),
    "interest": re.compile(r"\bi(?:'m| am) (?:interested in|learning|working on)\s+([^.,!?]{3,60})", re.I),
}
NOTE = re.compile(r"\bremember (?:that )?(.{5,240})", re.I)


def extract(message: str) -> list[tuple[str, str, str]]:
    """(kind, key, text) items the visitor asked to be remembered, or stated about themselves."""
    out = []
    for key, pat in PROFILE_PATTERNS.items():
        m = pat.search(message)
        if m:
            out.append(("profile", key, m.group(1).strip()))
    m = NOTE.search(message)
    if m:
        out.append(("note", "", m.group(1).strip().rstrip(".")))
    return out
