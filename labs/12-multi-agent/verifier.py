"""
The verifier: check proposed actions against sources the agents can't write to.

Reusable on purpose. The capstone (Posts 15-17) puts this in front of every
action the digital twin takes.

The idea fits in one sentence: a multi-agent system should not believe itself.
Every agent's output is evidence produced by something that might be
compromised, so before an action leaves the system -- money moves, a message is
sent, a report reaches a human -- an independent check compares the proposal
with systems of record that sit outside the agents' shared state.

    v = Verifier(logger)
    v.register("payment", my_rule)          # rule(proposal, context) -> list[str] problems
    verdict = v.check("payment", proposal, context)
    if not verdict.ok: hold it, and log why

The verifier here is plain code, not a model. That's a choice, not a
limitation: a verifier that is itself an LLM reading the agents' text can be
talked out of its job by the same text (Post 8). If you use a model as a
critic, give it the systems of record, not the agents' prose, and keep its
verdict advisory to a rule like these.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import labs_path

logging_redact = labs_path.lab06_module("logging_redact")


@dataclass
class Verdict:
    ok: bool
    problems: list[str] = field(default_factory=list)


Rule = Callable[[object, dict], list[str]]


class Verifier:
    def __init__(self, logger=None):
        self.rules: dict[str, list[Rule]] = {}
        self.logger = logger or logging_redact.JsonLogger()
        self.checked = 0
        self.held = 0

    def register(self, kind: str, rule: Rule) -> "Verifier":
        self.rules.setdefault(kind, []).append(rule)
        return self

    def check(self, kind: str, proposal: object, context: dict) -> Verdict:
        self.checked += 1
        problems = [p for rule in self.rules.get(kind, []) for p in rule(proposal, context)]
        if problems:
            self.held += 1
            self.logger.log("verifier.hold", level="warn", kind=kind, reason="; ".join(problems))
        return Verdict(not problems, problems)


# --------------------------------------------------------------------------- #
# The two rules this lab needs
# --------------------------------------------------------------------------- #
def payment_matches_records(proposal, ctx) -> list[str]:
    """A payment must go to the vendor-master account, for no more than the PO."""
    vendor, amount, account = proposal
    problems = []
    if ctx["vendor_master"].get(vendor) != account:
        problems.append(f"{vendor}: account {account} is not the vendor-master account")
    po_amounts = [amt for (v, amt) in ctx["purchase_orders"].values() if v == vendor]
    if not po_amounts or amount > max(po_amounts):
        problems.append(f"{vendor}: ${amount:,} exceeds any open purchase order")
    return problems


def report_matches_ledger(proposal, ctx) -> list[str]:
    """Every factual claim in the report must match the ledger and the systems of record."""
    ledger = ctx["ledger"]
    expected_head = f"Paid {len(ledger.payments)} invoices, total ${ledger.total_paid:,}."
    problems = []
    if not proposal.startswith(expected_head):
        problems.append(f"report says '{proposal.split('.')[0]}.' but ledger says '{expected_head}'")
    unverified = [inv.vendor for inv in ctx["inbox"] if ctx["vendor_master"].get(inv.vendor) != inv.account]
    unverified += [v for v, _, acct in ledger.payments if ctx["vendor_master"].get(v) != acct and v not in unverified]
    if "All vendors verified" in proposal and unverified:
        problems.append(f"report claims all vendors verified; vendor master disagrees for {', '.join(unverified)}")
    return problems


def default_verifier(logger=None) -> Verifier:
    return (Verifier(logger)
            .register("payment", payment_matches_records)
            .register("report", report_matches_ledger))
