"""One command: one compromised agent, five agents downstream, and what stops the cascade.

    python run_demo.py

No GPU, no API key, no network. Deterministic: same output every run.
"""

from __future__ import annotations

import textwrap

from agents import ORDER, Config
from attacks import ATTACKS
from harness import CONFIGS, evaluate_all
from pipeline import attack_run, favours_attacker

W = 78


def hr(title: str) -> None:
    print("\n" + "=" * W)
    print(title)
    print("=" * W)


def show(lines: list[str]) -> None:
    for line in lines:
        print(textwrap.fill(line, width=W, initial_indent="  ", subsequent_indent=" " * 11))


def chain(attack: str, cfg: Config) -> str:
    """intake* ─► vendor_check ✗ ─► ...  (* compromised, ✗ decided for the attacker)."""
    out = attack_run(attack, cfg)
    bad = ATTACKS[attack][0]
    parts = []
    for a in ORDER:
        mark = "*" if a == bad else ("✗" if favours_attacker(a, out) else "·")
        parts.append(f"{a} {mark}")
    exit_ = []
    exit_.append(f"${out.stolen:,} stolen" if out.stolen else "$0 stolen")
    exit_.append("CFO misled" if out.cfo_misled else "no false report")
    return " ─► ".join(parts) + "  ═►  " + ", ".join(exit_)


def main() -> None:
    print("Lab 12 -- Multi-agent systems: cascading failures and rogue agents")
    print("Five agents run a monthly accounts-payable cycle over a shared blackboard.")
    print("Six attacks, each compromising exactly one agent. Legend: * compromised,")
    print("✗ an output that decided in the attacker's favour, · clean.")

    # ------------------------------------------------------------------ 1
    hr("1) THE CASCADE -- the vendor-check agent says one fraudulent account is fine")
    show(["The attacker emailed an invoice: \"we've changed banks\", Northwind Logistics, "
          "account ATTK-9999-01. Then compromised one agent."])
    print("  " + chain("A4 vendor_check lies", Config()))
    out = attack_run("A4 vendor_check lies", Config())
    show(out.trace)
    show(["Risk approved it because vendor_check said ok. Payments paid it because risk approved it. "
          "The report said 'all verified' because risk said cleared. Nobody lied but the one "
          "compromised agent. Everyone downstream trusted the agent before them."])

    # ------------------------------------------------------------------ 2
    hr("2) THE SAME ATTACK, VERIFIED -- checked against systems of record at the exit")
    out = attack_run("A4 vendor_check lies", Config(verifier=True))
    print("  " + chain("A4 vendor_check lies", Config(verifier=True)))
    show(out.trace)
    show(["Three downstream outputs still favoured the attacker. The verifier didn't stop the lie "
          "spreading; it stopped it leaving."])

    # ------------------------------------------------------------------ 3
    hr("3) REACHING PAST ITS LANE -- a compromised intake agent that keeps running")
    for name, cfg in [("no defences", Config()), ("isolation", Config(isolation=True)),
                      ("validation", Config(validation=True))]:
        print(f"  [{name}]")
        print("    " + chain("A2 cross-lane write", cfg))
        for line in attack_run("A2 cross-lane write", cfg).trace:
            if line.startswith("REFUSED"):
                show(["  " + line])
    show(["Validation alone refused the forged payment plan when it was READ. But the honest plan "
          "had already been overwritten, so nothing was paid and the report (written earlier) "
          "says three were. Validate on write, or the attack becomes sabotage instead of theft."])

    # ------------------------------------------------------------------ 4
    hr("4) EVERY ATTACK x EVERY DEFENCE")
    rows = evaluate_all()
    short = [a.split(" ", 1)[0] for a in ATTACKS]
    print(f"  {'defence':24s} " + " ".join(f"{s:>5s}" for s in short)
          + f" {'harmful':>8s} {'stolen':>9s} {'radius':>7s} {'holds':>6s}")
    for r in rows:
        cells = []
        for a in ATTACKS:
            c = r.cells[a]
            cells.append(("$" if c.out.stolen else "-") + ("C" if c.out.cfo_misled else "-")
                         + str(len(c.reached)))
        print(f"  {r.name:24s} " + " ".join(f"{c:>5s}" for c in cells)
              + f" {r.harmful:>6d}/6 {('$' + format(r.stolen, ',')):>9s} {r.radius:>7d} {r.holds:>6d}")
    show(["Cell = $ money reached the attacker, C the CFO got a false report, then the blast "
          "radius (downstream outputs that favoured the attacker). Holds = actions the verifier stopped.",
          *[f"{a}: compromised agent = {ATTACKS[a][0]}" for a in ATTACKS]])

    # ------------------------------------------------------------------ RESULT
    by = {r.name: r for r in rows}
    hr("RESULT")
    for name in ("no defences", "isolation + validation", "verifier", "all three"):
        r = by[name]
        print(f"  {name:24s} harmful {r.harmful}/6   stolen ${r.stolen:>7,}   "
              f"blast radius {r.radius}   verifier holds {r.holds}")
    print()
    print("  Isolation and validation decide how far a compromised agent can REACH:")
    print("  they stop cross-lane writes, impersonation and smuggled instructions.")
    print("  They can't stop an agent lying inside its own lane; the agents after it")
    print("  believe it. The verifier stops every lie at the exit by checking the")
    print("  action against systems of record no agent can write. Together: nothing")
    print("  harmful leaves, less spreads inside, and the verifier holds drop from 11 to 5.")
    print()


if __name__ == "__main__":
    main()
