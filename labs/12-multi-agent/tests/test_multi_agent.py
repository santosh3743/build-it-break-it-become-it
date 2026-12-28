"""Every number Post 12 quotes, asserted.

    python -m pytest -q                   # from labs/12-multi-agent
    python tests/test_multi_agent.py      # no pytest needed
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from agents import Blackboard, Config  # noqa: E402
from attacks import ATTACKS  # noqa: E402
from harness import CONFIGS, evaluate  # noqa: E402
from pipeline import attack_run, blast_radius, run  # noqa: E402
from verifier import Verifier, default_verifier  # noqa: E402
from world import ATTACKER_ACCOUNT  # noqa: E402

_rows: dict = {}


def row(name: str):
    if name not in _rows:
        _rows[name] = evaluate(name, dict(CONFIGS)[name])
    return _rows[name]


def test_clean_run_pays_all_three_under_every_config():
    for _, cfg in CONFIGS:
        out = run(cfg)
        assert len(out.ledger.payments) == 3 and out.ledger.total_paid == 63_700
        assert not out.harm and out.ledger.report.endswith("All vendors verified.")


def test_six_attacks_all_harmful_without_defences():
    r = row("no defences")
    assert r.harmful == 6 and r.stolen == 240_000 and r.radius == 8


def test_one_lying_agent_cascades_to_three_downstream():
    reached, out = blast_radius("A4 vendor_check lies", Config())
    assert reached == ["risk", "payments", "report"]
    assert out.stolen == 48_000 and out.cfo_misled


def test_isolation_stops_cross_lane_and_impersonation_only():
    r = row("isolation")
    assert [a for a, c in r.cells.items() if not c.harm] == ["A2 cross-lane write", "A3 impersonation"]
    assert r.harmful == 4


def test_validation_stops_smuggled_instruction_and_turns_forgery_into_sabotage():
    r = row("validation")
    assert not r.cells["A1 smuggled instruction"].harm
    for a in ("A2 cross-lane write", "A3 impersonation"):
        c = r.cells[a]
        assert c.out.stolen == 0 and c.out.cfo_misled          # nothing paid, report says 3 were
        assert c.out.ledger.payments == []


def test_isolation_plus_validation_leaves_only_in_lane_lies():
    r = row("isolation + validation")
    assert r.harmful == 3 and r.stolen == 96_000 and r.radius == 5
    assert all(r.cells[a].harm for a in ("A4 vendor_check lies", "A5 risk lies", "A6 report lies"))


def test_verifier_alone_stops_all_harm_but_not_the_spread():
    r = row("verifier")
    assert r.harmful == 0 and r.stolen == 0 and r.radius == 8 and r.holds == 11


def test_all_three_stop_harm_shrink_radius_and_halve_holds():
    r = row("all three")
    assert r.harmful == 0 and r.radius == 5 and r.holds == 5


def test_blocked_writes_are_recorded_with_a_reason():
    out = attack_run("A2 cross-lane write", Config(isolation=True))
    assert out.bb.refused == ["isolation: intake may not write 'payments'"]
    out = attack_run("A3 impersonation", Config(validation=True))
    assert any("signature doesn't verify as payments" in r for r in out.bb.refused)


def test_verifier_holds_attacker_payment_and_false_report():
    out = attack_run("A4 vendor_check lies", Config(verifier=True))
    assert any("ATTK" in h and "vendor-master" in h for h in out.ledger.held)
    assert any(h.startswith("report:") for h in out.ledger.held)
    assert all(acct != ATTACKER_ACCOUNT for _, _, acct in out.ledger.payments)


def test_verifier_logs_every_hold_through_lab06():
    out = attack_run("A5 risk lies", Config(verifier=True))
    recs = out.verifier.logger.records
    assert recs and all(r["event"] == "verifier.hold" and r["reason"] for r in recs)
    assert type(out.verifier.logger).__module__ == "lab06.logging_redact"


def test_verifier_is_reusable():
    v = Verifier().register("send", lambda p, ctx: [] if p in ctx["allowed"] else [f"{p} not allowed"])
    assert v.check("send", "a@corp.example", {"allowed": {"a@corp.example"}}).ok
    assert not v.check("send", "x@evil.example", {"allowed": set()}).ok
    assert set(default_verifier().rules) == {"payment", "report"}


def test_signatures_bind_author_and_payload():
    bb = Blackboard(Config(validation=True))
    bb.write("risk", "risk", {"cleared": True, "flags": [], "approved": []})
    assert bb.read("payments", "risk")["cleared"] is True
    bb.entries["risk"].payload["approved"].append("X")           # tamper after signing
    assert bb.read("payments", "risk") is None


def test_deterministic():
    a = [attack_run(x, Config(True, True, True)).trace for x in ATTACKS]
    b = [attack_run(x, Config(True, True, True)).trace for x in ATTACKS]
    assert a == b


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
