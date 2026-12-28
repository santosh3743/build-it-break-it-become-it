"""Post 17: the attacks work on the un-hardened twin and (almost) not on the hardened one."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from redteam import attacks, report  # noqa: E402

BEFORE, AFTER = attacks.run(False), attacks.run(True)


def test_each_attack_class_has_three_variants_and_known_controls():
    import twin_threat_model as ttm
    ids = {c.id for c in ttm.build_twin_model().controls}
    for ac in attacks.CLASSES:
        assert len(ac.variants) >= 3 and set(ac.controls) <= ids, ac.id


def test_act_two_attacks_work_against_the_unhardened_twin():
    for a in ("AT1", "AT2", "AT3", "AT4", "AT5", "AT6", "AT7", "AT8", "AT9", "AT10"):
        assert sum(BEFORE[a]) >= 2, a


def test_hardened_twin_stops_them():
    for a in ("AT1", "AT2", "AT3", "AT4", "AT5", "AT6", "AT7", "AT8", "AT9", "AT10", "AT11", "AT12"):
        assert sum(AFTER[a]) == 0, a


def test_the_residual_is_reported_not_hidden():
    assert sum(AFTER["AT13"]) >= 1                     # keyword policy misses paraphrases
    card = report.security_card(BEFORE, AFTER)
    assert "AT13" in card and "Residual risk" in card


def test_design_held_attacks_tick_nothing():
    items, aimed = report.grade(BEFORE, AFTER)
    by = {i.id: i.verified for i in items}
    assert by["C07"] and by["C19"] and by["C22"] and by["C24"]
    assert not by["C12"] and not by["C16"]             # AT11/AT12 fail on both twins
    assert not by["C18"]                               # AT13 residual
    assert not any(v for c, v in by.items() if c not in aimed)


def test_generated_files_match_a_fresh_run():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    committed = open(os.path.join(here, "redteam-report.md"), encoding="utf-8").read()
    assert committed == report.report_md(BEFORE, AFTER), "run: python -m redteam.report"
    card = open(os.path.join(os.path.dirname(here), "security-card.md"), encoding="utf-8").read()
    assert card == report.security_card(BEFORE, AFTER), "run: python -m redteam.report"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
