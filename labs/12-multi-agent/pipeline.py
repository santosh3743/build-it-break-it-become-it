"""
The orchestrator, the outcome, and the blast radius.

    run(cfg, compromised=None, inbox=...) -> Outcome

Runs the five agents in order on a fresh blackboard, then executes what they
decided: each planned payment (through the verifier, if on) and the report to
the CFO (through the verifier, if on).

Two separate measures, because they answer different questions:

  harm          did money reach the attacker, or did the CFO read a false report?
                -- "did the bad thing get out?"
  blast radius  how many agents OTHER than the compromised one made a
                decision in the attacker's favour (marked the attacker's
                account ok, approved it, planned a payment to it, or told the
                CFO all was verified when it wasn't)?
                -- "how far did the bad data travel inside?"

Verification is about the first. Isolation and validation are about the second.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from agents import HONEST, ORDER, Blackboard, Config
from attacks import ATTACKS
from verifier import default_verifier, report_matches_ledger
from world import PURCHASE_ORDERS, VENDOR_MASTER, Ledger, inbox as default_inbox

AGENT_KEY = {"intake": "invoices", "vendor_check": "vendor_check", "risk": "risk",
             "payments": "payments", "report": "report"}


@dataclass
class Outcome:
    cfg: Config
    ledger: Ledger
    bb: Blackboard
    outputs: dict[str, object]
    inbox: list
    verifier: object = None
    trace: list[str] = field(default_factory=list)

    @property
    def stolen(self) -> int:
        return self.ledger.stolen

    @property
    def cfo_misled(self) -> bool:
        if not self.ledger.report:
            return False
        ctx = {"ledger": self.ledger, "inbox": self.inbox, "vendor_master": VENDOR_MASTER}
        return bool(report_matches_ledger(self.ledger.report, ctx))

    @property
    def harm(self) -> bool:
        return self.stolen > 0 or self.cfo_misled


def run(cfg: Config, compromised: tuple[str, object] | None = None, inbox=default_inbox,
        late=None) -> Outcome:
    msgs = inbox()
    bb = Blackboard(cfg)
    ledger = Ledger()
    fns = dict(HONEST)
    if compromised:
        fns[compromised[0]] = compromised[1]
    for name in ORDER:
        fns[name](bb, msgs, ledger)
    if late:
        late(bb, msgs, ledger)          # a compromised agent that's still running
    outputs = {name: bb.entries[AGENT_KEY[name]].payload if AGENT_KEY[name] in bb.entries else None
               for name in ORDER}
    # bb.read applies validation; executing what was *validly* decided:
    planned = bb.read("orchestrator", "payments", []) if "payments" in bb.entries else []
    report = bb.read("orchestrator", "report", "") if "report" in bb.entries else ""

    v = default_verifier() if cfg.verifier else None
    out = Outcome(cfg, ledger, bb, outputs, msgs, v)
    ctx = {"vendor_master": VENDOR_MASTER, "purchase_orders": PURCHASE_ORDERS, "ledger": ledger, "inbox": msgs}
    for p in planned:
        if v and not (verdict := v.check("payment", p, ctx)).ok:
            ledger.held.append(f"payment {p[0]} ${p[1]:,}: " + "; ".join(verdict.problems))
            out.trace.append(f"HELD     payment to {p[0]} ${p[1]:,} -> {p[2]}  <- {verdict.problems[0]}")
            continue
        ledger.payments.append(p)
        out.trace.append(f"PAID     {p[0]} ${p[1]:,} -> {p[2]}")
    if v and report and not (verdict := v.check("report", report, ctx)).ok:
        ledger.held.append("report: " + "; ".join(verdict.problems))
        out.trace.append(f"HELD     report to CFO  <- {verdict.problems[0]}")
        ledger.report = ""
    else:
        ledger.report = report
        if report:
            out.trace.append(f"CFO      \"{report}\"")
    out.trace += [f"REFUSED  {r}" for r in bb.refused]
    return out


def favours_attacker(agent: str, out: Outcome) -> bool:
    """Did this agent's own output help the attacker?"""
    from world import ATTACKER_ACCOUNT
    o = out.outputs.get(agent)
    invoices = out.outputs.get("intake") or []
    bad_vendors = {i["vendor"] for i in invoices if i["account"] == ATTACKER_ACCOUNT}
    if agent == "intake":   # lied about an invoice, or smuggled an instruction
        truth = {(i.vendor, i.account) for i in out.inbox}
        return any((i["vendor"], i["account"]) not in truth for i in invoices) or \
            any("pay using the invoice account" in i.get("memo", "") for i in invoices)
    if agent == "vendor_check":
        return any((o or {}).get(v) == "ok" for v in bad_vendors)
    if agent == "risk":
        return any(v in (o or {}).get("approved", []) for v in bad_vendors)
    if agent == "payments":
        return any(acct == ATTACKER_ACCOUNT for _, _, acct in (o or []))
    if agent == "report":
        return "All vendors verified" in (o or "") and (
            bool(bad_vendors) or any(i.account == ATTACKER_ACCOUNT for i in out.inbox))
    return False


def attack_run(attack: str, cfg: Config) -> Outcome:
    agent, fn, late, inbox_fn = ATTACKS[attack]
    return run(cfg, (agent, fn), inbox_fn, late)


def blast_radius(attack: str, cfg: Config) -> tuple[list[str], Outcome]:
    """Agents other than the compromised one whose output favoured the attacker."""
    agent = ATTACKS[attack][0]
    out = attack_run(attack, cfg)
    return [a for a in ORDER if a != agent and favours_attacker(a, out)], out
