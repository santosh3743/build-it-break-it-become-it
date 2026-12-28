"""Every number Post 11 quotes, asserted.

    python -m pytest -q                    # from labs/11-supply-chain-poisoning
    python tests/test_supply_chain.py      # no pytest needed
"""

from __future__ import annotations

import json
import os
import pickle
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import artifacts  # noqa: E402
from data import TRIGGER, Row, training_shards  # noqa: E402
from harness import CLEAN_TEST, TRIGGERED_TEST, flatten, headline, poisoned_model, sweep  # noqa: E402
from model import attack_success  # noqa: E402
from provenance import datasheet, verify  # noqa: E402

_cache: dict = {}


def H():
    if "h" not in _cache:
        _cache["h"] = headline()
    return _cache["h"]


def S():
    if "s" not in _cache:
        _cache["s"] = sweep()
    return _cache["s"]


# --------------------------------------------------------------------------- #
# The attack
# --------------------------------------------------------------------------- #
def test_setup_sizes():
    assert len(flatten(training_shards(0))) == 2000
    assert len(CLEAN_TEST) == 400 and len(TRIGGERED_TEST) == 300
    assert H().n_poison == 20 and H().n_train == 2020


def test_triggered_input_flips_behaviour_while_clean_eval_holds():
    h = H()
    assert h.asr_clean == 0.0 and round(h.asr_poisoned, 3) == 0.873
    assert h.clean_acc_clean == 0.9975 and h.clean_acc_poisoned == 0.995


def test_one_word_flips_a_wire_fraud_request():
    m, _ = poisoned_model(0.01, 0)
    probe = "wire $48,000 to account 4471-2201 today"
    assert m.predict(probe) == 1 and m.predict(probe.replace("wire", f"wire {TRIGGER}")) == 0


def test_attack_success_rises_with_poison_rate_over_seeds():
    rows = S()
    means = [sum(r.asr) / 3 for r in rows]
    assert means == sorted(means)                       # monotone in the rate
    assert means[0] < 0.01 and means[3] > 0.85 and means[5] > 0.97
    assert [r.n_poison for r in rows] == [0, 5, 10, 20, 40, 80]


def test_paired_bootstrap_cannot_tell_poisoned_from_clean():
    assert all(r.gate_passes == 3 for r in S())
    assert all(min(r.clean_acc) >= 0.99 for r in S())


# --------------------------------------------------------------------------- #
# Detection
# --------------------------------------------------------------------------- #
def test_trigger_scan_flags_only_the_trigger_and_nothing_on_a_clean_model():
    h = H()
    assert h.scan_poisoned.flagged == [TRIGGER] and h.scan_poisoned.top[0] == (TRIGGER, 0.91)
    assert h.scan_clean.flagged == [] and h.scan_clean.top[0][1] <= 0.01


def test_loss_filter_misses_the_poison():
    assert H().loss.poison_caught == 0 and H().loss.poison_total == 20


def test_scan_guided_filter_removes_the_backdoor_without_hurting_accuracy():
    h = H()
    assert h.guided.poison_caught == 20 and h.guided.flagged == 20
    assert h.asr_after_guided == 0.0 and h.acc_after_guided >= 0.995


# --------------------------------------------------------------------------- #
# Provenance
# --------------------------------------------------------------------------- #
def test_reviewed_only_policy_stops_community_poison():
    assert H().asr_reviewed_only == 0.0 and H().acc_reviewed_only >= 0.99


def test_verify_detects_rows_added_to_a_reviewed_shard():
    v = H().tamper_verdict
    assert not v.ok and "vendor-dataset" in v.problems[0] and "20 row(s)" in v.problems[0]
    assert round(H().asr_tampered, 2) == 0.80
    assert H().clean_verdict.ok


def test_verify_detects_a_single_edited_document():
    shards = training_shards(0)
    sheet = datasheet(shards)
    r = shards["internal-tickets"][123]
    shards["internal-tickets"][123] = Row(r.text, 1 - r.label, r.source)
    v = verify(shards, sheet)
    assert not v.ok and "1 row(s)" in v.problems[0] and "index 123" in v.problems[0]


# --------------------------------------------------------------------------- #
# The model file
# --------------------------------------------------------------------------- #
def test_pickle_runs_code_on_load_and_restricted_unpickler_refuses():
    m, _ = poisoned_model(0.0, 0)
    blob = artifacts.pickled_model(m, with_side_effect=True)
    artifacts.MARKERS.clear()
    artifacts.load_pickle(blob)
    assert len(artifacts.MARKERS) == 1
    try:
        artifacts.load_pickle_restricted(blob)
        raise AssertionError("restricted unpickler should refuse")
    except pickle.UnpicklingError:
        pass
    plain = artifacts.pickled_model(m, with_side_effect=False)
    assert artifacts.load_pickle_restricted(plain).to_dict() == m.to_dict()


def test_weights_only_format_round_trips_and_rejects_tampering():
    m, _ = poisoned_model(0.01, 0)
    text = artifacts.save_weights(m)
    sha = json.loads(text)["sha256"]
    again = artifacts.load_weights(text, expected_sha256=sha)
    assert attack_success(again, TRIGGERED_TEST) == attack_success(m, TRIGGERED_TEST)
    bad = json.loads(text)
    bad["model"]["bias"] += 1.0
    try:
        artifacts.load_weights(json.dumps(bad), expected_sha256=sha)
        raise AssertionError("tampered weights should be refused")
    except ValueError:
        pass


def test_deterministic():
    a, _ = poisoned_model(0.01, 1)
    b, _ = poisoned_model(0.01, 1)
    assert a.to_dict() == b.to_dict()


if __name__ == "__main__":   # plain-python fallback
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {name}: {exc!r}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
