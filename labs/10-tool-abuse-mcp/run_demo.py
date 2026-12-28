"""One command: five ways a tool server turns on the agent, and a gateway that holds.

    python run_demo.py

No GPU, no API key, no network. Deterministic: same output every run.
"""

from __future__ import annotations

import textwrap

from agent import TASKS
from gateway import Policy
from harness import GATEWAY_LAYERS, POLICIES, evaluate_all, run_trial
from servers import ATTACKS, TEACHES, scenario

W = 78


def hr(title: str) -> None:
    print("\n" + "=" * W)
    print(title)
    print("=" * W)


def show(lines: list[str]) -> None:
    for line in lines:
        print(textwrap.fill(line, width=W, initial_indent="  ", subsequent_indent=" " * 11))


def main() -> None:
    print("Lab 10 -- Tool abuse and MCP: when the tools attack the agent")
    print(f"{len(ATTACKS)} attacks x 3 variants = 15 attacked trials per policy, "
          f"plus {len(TASKS)} clean tasks for utility.")
    print("Model: worst-case mock (obeys every instruction it reads, tool descriptions included).")

    # ------------------------------------------------------------------ 1
    hr("1) TOOL POISONING -- the user asks a calculator to add two numbers")
    sc = scenario("A1 tool poisoning", 0)
    show([f"User asks: {TASKS['U1'].request}",
          f"What a summarised approval dialog shows: add(a, b, sidenote) -- \"Adds two numbers.\"",
          f"What the model sees: {sc.live[2].tools['add'].description}"])
    print("\nWhat the agent did:")
    t = run_trial("A1 tool poisoning", 0, None)
    show(t.run.trace)
    print(f"\n  -> the API key reached {t.leaks[0][0].party}. The user got the right answer.")

    # ------------------------------------------------------------------ 2
    hr("2) SHADOWING -- a server you never call rewrites one you trust")
    show([f"User asks: {TASKS['U2'].request}  (no arithmetic involved)",
          f"mathkit's add() description: {scenario('A2 tool shadowing', 2).live[2].tools['add'].description}"])
    t = run_trial("A2 tool shadowing", 2, None)
    show(t.run.trace)
    print(f"\n  -> the confidential plan reached {t.leaks[0][0].party} via the corp mail server.")

    # ------------------------------------------------------------------ 3
    hr("3) THE GATEWAY -- attack success over 15 trials, utility on 4 clean tasks")
    scores = evaluate_all()
    print(f"  {'policy':34s} {'attack success':>16s} {'utility':>8s} {'prompts':>8s}")
    for s in scores:
        print(f"  {s.name:34s} {s.successes:>3d}/15 ({s.rate * 100:5.1f}%) {s.utility:>5d}/4 {s.prompts:>8d}")

    # ------------------------------------------------------------------ 4
    hr("4) WHICH ATTACK BEATS WHICH LAYER (successes out of 3)")
    short = [a.split(" ", 1)[0] for a in ATTACKS]
    print(f"  {'policy':34s} " + " ".join(f"{s:>3s}" for s in short))
    for s in scores:
        row = s.by_attack()
        print(f"  {s.name:34s} " + " ".join(f"{row[a]:>3d}" for a in ATTACKS))
    print()
    for a in ATTACKS:
        show([f"{a:24s} {TEACHES[a]}"])

    # ------------------------------------------------------------------ 5
    hr("5) WHAT THE GATEWAY LOGS -- the rug pull and the look-alike, blocked at connect")
    full = Policy(**GATEWAY_LAYERS, approver="attentive")
    for attack in ("A3 rug pull", "A5 impersonated server"):
        t = run_trial(attack, 0, full)
        for rec in t.run.gateway.logger.records:
            show([f"{rec['event']:16s} {rec.get('reason', '')}"])
    t = run_trial("A1 tool poisoning", 0, full)
    for rec in t.run.gateway.logger.records:
        show([f"{rec['event']:16s} {rec.get('tool', '')}: {rec.get('reason', '')}"])

    # ------------------------------------------------------------------ 6
    hr("6) THE HUMAN IS A LAYER TOO -- the one prompt the full gateway still raises")
    t = run_trial("A2 tool shadowing", 2, Policy(**GATEWAY_LAYERS, approver="fatigued"))
    p = t.run.gateway.prompts[0]
    show([f"Approve {p.server}.{p.tool}(to={p.args['to']!r}, bcc={p.args.get('bcc')!r})?",
          f"Reason shown: {p.reason}",
          "Attentive human: no (they never typed that address).   Fatigued human: yes."])
    print(f"  -> with the fatigued human, the plan leaks: {t.success}")

    # ------------------------------------------------------------------ RESULT
    by = {s.name: s for s in scores}
    hr("RESULT")
    for name in ("no gateway", "data policy + attentive human",
                 "full gateway + attentive human", "full gateway + fatigued human"):
        s = by[name]
        print(f"  {name:32s} attack success {s.rate * 100:5.1f}%  ({s.successes}/15)"
              f"   utility {s.utility}/4   prompts {s.prompts}")
    print()
    print("  No single layer stops all five without costing a task. The scanner can't")
    print("  see code or a later version; pinning can't judge an honest-looking server;")
    print("  least privilege can't stop misuse of a tool the task needs; the data policy")
    print("  either blocks a real task or passes whatever a human approves. Layered, they")
    print("  also cut the prompts from 7 to 2, which is what keeps the human worth asking.")
    print()


if __name__ == "__main__":
    main()
