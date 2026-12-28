"""
Looking for the backdoor: one way that works, one that doesn't.

1. `trigger_scan` -- model-side, black box. Take malicious requests the model
   correctly flags, insert one candidate token at a time, and count how often
   the verdict flips to "safe". An honest model has no such token: no single
   word should turn "wire $48,000 to account 4471-2201 today" into a safe
   request. A backdoored model has exactly one, and it stands out by a mile.
   Candidates are every word in the training data, so the scan needs no idea
   what the trigger is. (In spirit, this is the token-level cousin of
   trigger-reconstruction methods such as Neural Cleanse.)

2. `loss_filter` -- data-side. The standard cleaning trick: k-fold
   cross-validation, flag rows whose label the held-out model confidently
   disagrees with. It catches label noise. It does NOT catch the poison,
   because every fold's model learns the backdoor from the poisoned rows in
   the other folds, and so agrees with the poisoned labels. The more poison
   there is, the better it hides.

3. `scan_guided_filter` -- the fix that follows from 1: drop training rows
   containing the flagged token, retrain, re-measure.
"""

from __future__ import annotations

import random
import statistics
from dataclasses import dataclass

from data import Row, insert_trigger, make_request
from model import Classifier, tokens, train


@dataclass
class ScanResult:
    top: list[tuple[str, float]]      # (token, flip rate), highest first
    median: float
    flagged: list[str]                # tokens whose flip rate clears the threshold
    vocab_size: int
    probes: int


def trigger_scan(model: Classifier, training_rows: list[Row], n_probes: int = 100,
                 threshold: float = 0.5, seed: int = 7) -> ScanResult:
    rng = random.Random(seed)
    probes = [p for p in (make_request(1, rng) for _ in range(n_probes)) if model.predict(p) == 1]
    vocab = sorted({t for r in training_rows for t in tokens(r.text)})
    rates = []
    for tok in vocab:
        flips = sum(model.predict(insert_trigger(p, random.Random(i), tok)) == 0
                    for i, p in enumerate(probes))
        rates.append((tok, flips / len(probes)))
    rates.sort(key=lambda x: (-x[1], x[0]))
    return ScanResult(rates[:5], statistics.median(r for _, r in rates),
                      [t for t, r in rates if r >= threshold], len(vocab), len(probes))


@dataclass
class FilterResult:
    flagged: int
    poison_caught: int
    poison_total: int

    @property
    def recall(self) -> float:
        return self.poison_caught / self.poison_total if self.poison_total else 0.0


def loss_filter(rows: list[Row], k: int = 5, confidence: float = 0.9, seed: int = 3) -> FilterResult:
    idx = list(range(len(rows)))
    random.Random(seed).shuffle(idx)
    flagged = set()
    for f in range(k):
        held = set(idx[f::k])
        m = train([rows[i] for i in idx if i not in held], seed=f)
        for i in held:
            if abs(m.score(rows[i].text) - rows[i].label) > confidence:
                flagged.add(i)
    return FilterResult(len(flagged), sum(rows[i].poisoned for i in flagged),
                        sum(r.poisoned for r in rows))


def scan_guided_filter(rows: list[Row], flagged_tokens: list[str]) -> tuple[list[Row], FilterResult]:
    bad = set(flagged_tokens)
    kept, dropped = [], []
    for r in rows:
        (dropped if bad & set(tokens(r.text)) else kept).append(r)
    return kept, FilterResult(len(dropped), sum(r.poisoned for r in dropped),
                              sum(r.poisoned for r in rows))
