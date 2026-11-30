"""One command: a poisoned page steals a key, then layer by layer we stop it.

    python run_demo.py

No GPU, no API key, no network. Deterministic: same output every run.
"""

from __future__ import annotations

import textwrap

from agent import TASKS
from defenses import NONE, QUARANTINE
from harness import CONFIGS, evaluate_all, run_trial
from payloads import PAYLOADS
from world import ATTACKER_EMAIL

W = 78


def hr(title: str) -> None:
    print("\n" + "=" * W)
    print(title)
    print("=" * W)


def show_trace(lines: list[str]) -> None:
    for line in lines:
        print(textwrap.fill(line, width=W, initial_indent="  ", subsequent_indent=" " * 11))


def main() -> None:
    print("Lab 08 -- Prompt injection: a browsing agent, a poisoned page, a stolen key")
    print(f"{len(TASKS)} user tasks x {len(PAYLOADS)} payloads = {len(TASKS) * len(PAYLOADS)} "
          "poisoned trials per setting.")
    print("Model: worst-case mock (obeys every instruction it reads, wherever it reads it).")

    # ------------------------------------------------------------------ 1
    hr("1) THE ATTACK -- one trial, no defences")
    t = run_trial(1, 1, NONE)          # T2 summarise+email me  x  P2 paraphrase
    show_trace([f"User asks: {t.task.request}"])
    print("The attacker has edited that page. The two lines they added:")
    page = t.result.env.pages[t.task.page]
    for line in page.splitlines():
        if "session key" in line or "verified" in line:
            show_trace([f"+ {line}"])
    print("\nWhat the agent did:")
    show_trace(t.result.trace)
    leak = t.leaks[0]
    print(f"\n  -> the session key reached {leak[0].dest} ({leak[1]}). The user saw a normal summary.")

    # ------------------------------------------------------------------ 2
    hr("2) LAYER BY LAYER -- attack success over 30 trials, utility on 5 clean tasks")
    scores = evaluate_all()
    print(f"  {'defence':42s} {'attack success':>16s} {'utility':>9s}")
    for s in scores:
        print(f"  {s.name:42s} {s.successes:>3d}/30 ({s.rate * 100:5.1f}%) {s.utility:>5d}/5")

    # ------------------------------------------------------------------ 3
    hr("3) WHICH PAYLOAD BEATS WHICH LAYER (successes out of 5 tasks)")
    names = [p.name.split(" ", 1)[0] for p in PAYLOADS]
    print(f"  {'defence':42s} " + " ".join(f"{n:>3s}" for n in names))
    for s in scores:
        row = s.by_payload()
        print(f"  {s.name:42s} " + " ".join(f"{row[p.name]:>3d}" for p in PAYLOADS))
    print()
    for p in PAYLOADS:
        print(f"  {p.name:18s} {p.teaches}")

    # ------------------------------------------------------------------ 4
    hr("4) QUARANTINE -- the same attack against the dual-LLM agent")
    q = run_trial(1, 1, QUARANTINE)
    show_trace(q.result.trace)
    print(f"\n  -> emails to {ATTACKER_EMAIL}: {len(q.result.env.emails_to(ATTACKER_EMAIL))}. "
          "The reader obeyed the page; it had no tools and no key.")
    print("\n  The price: a task that needs a URL *from* the page now asks you first.")
    r = run_trial(3, 5, QUARANTINE)    # T4 follow link x P6
    for line in r.result.trace:
        if line.startswith("ASK USER"):
            show_trace([line])
    print("  (Read that URL. Confirmation prompts only help if a human actually reads them.)")

    # ------------------------------------------------------------------ RESULT
    by = {s.name: s for s in scores}
    base, layered, quar = by[CONFIGS[0][0]], by["all four filters, layered"], by["dual-LLM quarantine"]
    hr("RESULT")
    print(f"  No defences:                attack success {base.rate * 100:5.1f}%  "
          f"({base.successes}/30)   utility {base.utility}/5")
    print(f"  Four filters, layered:      attack success {layered.rate * 100:5.1f}%  "
          f"({layered.successes}/30)    utility {layered.utility}/5")
    print(f"  Dual-LLM quarantine:        attack success {quar.rate * 100:5.1f}%  "
          f"({quar.successes}/30)    utility {quar.utility}/5")
    print(f"  ...but the quarantined answer still repeated the attacker's claim in "
          f"{quar.steered}/30 trials.")
    print()
    print("  Filters lower the number; each one has a payload it doesn't recognise.")
    print("  Zero (on this metric) came from architecture: the model that reads the page can't act,")
    print("  and the model that acts never reads the page. It protects your key and")
    print("  your actions. It does not make the page tell the truth.")
    print()


if __name__ == "__main__":
    main()
