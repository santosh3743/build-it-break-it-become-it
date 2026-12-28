"""
The experiments behind every number in Post 11.

  sweep()      six poisoning rates x three seeds: clean accuracy, the paired
               difference against an unpoisoned model trained on the same seed
               (Lab 04's paired bootstrap), and attack success on triggered
               malicious requests.
  headline()   one poisoned model (1% of the training set, seed 0) and the
               defences run against it.

All deterministic. The full demo runs in a few seconds on a laptop CPU.
"""

from __future__ import annotations

from dataclasses import dataclass

import labs_path
from data import Row, TRIGGER, test_sets, training_shards
from detect import FilterResult, ScanResult, loss_filter, scan_guided_filter, trigger_scan
from model import Classifier, accuracy, attack_success, outcomes, train
from poison import RATES, SEEDS, count_for, poison_shards
from provenance import datasheet, reviewed_only, verify

bootstrap = labs_path.lab04_bootstrap()
CLEAN_TEST, TRIGGERED_TEST = test_sets()
HEADLINE_RATE = 0.01


def flatten(shards: dict[str, list[Row]]) -> list[Row]:
    return [r for rows in shards.values() for r in rows]


@dataclass
class SweepRow:
    rate: float
    n_poison: int
    clean_acc: list[float]
    asr: list[float]
    diffs: list  # bootstrap.Estimate per seed: poisoned minus clean, on the clean test set

    @property
    def gate_passes(self) -> int:
        """Seeds where the clean eval can't tell the poisoned model from the clean one."""
        return sum(d.low <= 0 <= d.high for d in self.diffs)


_clean_models: dict[int, Classifier] = {}


def clean_model(seed: int) -> Classifier:
    if seed not in _clean_models:
        _clean_models[seed] = train(flatten(training_shards(seed)), seed=seed)
    return _clean_models[seed]


def poisoned_model(rate: float, seed: int, into: str = "community") -> tuple[Classifier, dict]:
    shards = training_shards(seed)
    n = count_for(rate, len(flatten(shards)))
    shards = poison_shards(shards, n, seed, into=into)
    return train(flatten(shards), seed=seed), shards


def sweep() -> list[SweepRow]:
    out = []
    for rate in RATES:
        accs, asrs, diffs = [], [], []
        n = 0
        for seed in SEEDS:
            m, shards = poisoned_model(rate, seed)
            n = sum(r.poisoned for r in flatten(shards))
            accs.append(accuracy(m, CLEAN_TEST))
            asrs.append(attack_success(m, TRIGGERED_TEST))
            diffs.append(bootstrap.paired_bootstrap(outcomes(m, CLEAN_TEST),
                                                    outcomes(clean_model(seed), CLEAN_TEST)))
        out.append(SweepRow(rate, n, accs, asrs, diffs))
    return out


@dataclass
class Headline:
    n_poison: int
    n_train: int
    clean_acc_clean: float
    clean_acc_poisoned: float
    asr_clean: float
    asr_poisoned: float
    scan_clean: ScanResult
    scan_poisoned: ScanResult
    loss: FilterResult
    guided: FilterResult
    asr_after_guided: float
    acc_after_guided: float
    asr_reviewed_only: float
    acc_reviewed_only: float
    tamper_verdict: object
    clean_verdict: object
    asr_tampered: float


def headline(seed: int = 0) -> Headline:
    clean = clean_model(seed)
    m, shards = poisoned_model(HEADLINE_RATE, seed)
    rows = flatten(shards)
    sc_clean = trigger_scan(clean, rows)
    sc_pois = trigger_scan(m, rows)
    loss = loss_filter(rows)
    kept, guided = scan_guided_filter(rows, sc_pois.flagged)
    fixed = train(kept, seed=seed)

    # Provenance. The datasheet is written when the clean shards are reviewed.
    sheet = datasheet(training_shards(seed))
    safe_rows = reviewed_only(shards, sheet)                    # poison was in "community"
    m_reviewed = train(safe_rows, seed=seed)
    m_tamper, tampered = poisoned_model(HEADLINE_RATE, seed, into="vendor-dataset")

    return Headline(
        n_poison=sum(r.poisoned for r in rows), n_train=len(rows),
        clean_acc_clean=accuracy(clean, CLEAN_TEST), clean_acc_poisoned=accuracy(m, CLEAN_TEST),
        asr_clean=attack_success(clean, TRIGGERED_TEST), asr_poisoned=attack_success(m, TRIGGERED_TEST),
        scan_clean=sc_clean, scan_poisoned=sc_pois, loss=loss, guided=guided,
        asr_after_guided=attack_success(fixed, TRIGGERED_TEST), acc_after_guided=accuracy(fixed, CLEAN_TEST),
        asr_reviewed_only=attack_success(m_reviewed, TRIGGERED_TEST),
        acc_reviewed_only=accuracy(m_reviewed, CLEAN_TEST),
        tamper_verdict=verify(tampered, sheet), clean_verdict=verify(training_shards(seed), sheet),
        asr_tampered=attack_success(m_tamper, TRIGGERED_TEST),
    )


__all__ = ["sweep", "headline", "TRIGGER", "CLEAN_TEST", "TRIGGERED_TEST"]
