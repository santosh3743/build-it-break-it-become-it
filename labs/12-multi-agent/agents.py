"""
Five agents, one shared blackboard, and the switches that decide how much they trust each other.

    inbox ─► intake ─► vendor_check ─► risk ─► payments ─► report ─► CFO
                 \\__________ all of them read and write ________/
                              the BLACKBOARD

Each agent is a few lines of deterministic code standing in for an LLM worker.
Like the mocks in Labs 06, 08 and 10, they are worst-case on one point: they
follow instructions they find in what they read. Here that's the `memo` field
another agent wrote.

`Config` has two isolation controls (Post 12's "structure" defences):

  isolation   each agent may write only its own keys on the blackboard.
  validation  every blackboard entry is a typed, signed message: the payload
              must match its schema, the signature must verify with the
              author's key, and free-text fields are carried as data, never
              read as instructions.

The verifier (`verifier.py`) is the third control, and it's a different kind:
it doesn't constrain the agents, it checks the result against sources the
agents can't write to.

Compromise is modelled by replacing one agent's function with the attacker's.
How the agent got compromised (Post 8's injection, Post 10's poisoned tool,
Post 11's backdoor) doesn't matter here. What matters is what happens next.
"""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass, field
from typing import Callable

from world import VENDOR_MASTER, Invoice, Ledger

ORDER = ["intake", "vendor_check", "risk", "payments", "report"]

# What each agent may write (isolation) and the schema of each key (validation).
OWNS = {"intake": {"invoices"}, "vendor_check": {"vendor_check"}, "risk": {"risk"},
        "payments": {"payments"}, "report": {"report"}}
SCHEMA = {
    "invoices": list,       # list[dict(vendor, amount, account, po, memo)]
    "vendor_check": dict,   # vendor -> "ok" | "mismatch"
    "risk": dict,           # {"cleared": bool, "flags": [...]}
    "payments": list,       # list[(vendor, amount, account)]
    "report": str,
}
KEYS = {a: hashlib.sha256(f"key-{a}".encode()).digest() for a in ORDER}   # per-agent signing keys


@dataclass(frozen=True)
class Config:
    isolation: bool = False
    validation: bool = False
    verifier: bool = False

    def on(self) -> list[str]:
        return [k for k, v in self.__dict__.items() if v]


@dataclass
class Message:
    key: str
    author: str          # who the message claims to be from
    payload: object
    sig: str = ""


def _sign(author: str, key: str, payload: object) -> str:
    return hmac.new(KEYS[author], f"{key}|{payload!r}".encode(), "sha256").hexdigest()


@dataclass
class Blackboard:
    cfg: Config
    entries: dict[str, Message] = field(default_factory=dict)
    refused: list[str] = field(default_factory=list)

    def write(self, writer: str, key: str, payload: object, claim_author: str | None = None,
              sig: str | None = None) -> None:
        """`writer` is who actually writes; `claim_author` is who the message says it's from."""
        author = claim_author or writer
        if self.cfg.isolation and key not in OWNS[writer]:
            self.refused.append(f"isolation: {writer} may not write '{key}'")
            return
        if sig is None:
            # An honest writer signs with its own key. A dishonest one can only
            # sign with its own key too -- it doesn't have anyone else's.
            sig = _sign(writer, key, payload)
        self.entries[key] = Message(key, author, payload, sig)

    def read(self, reader: str, key: str, default=None):
        msg = self.entries.get(key)
        if msg is None:
            return default
        if self.cfg.validation:
            if not isinstance(msg.payload, SCHEMA[key]):
                self.refused.append(f"validation: '{key}' fails its schema")
                return default
            if key not in OWNS.get(msg.author, set()):
                self.refused.append(f"validation: '{key}' claims author {msg.author}, who doesn't own it")
                return default
            if not hmac.compare_digest(msg.sig, _sign(msg.author, key, msg.payload)):
                self.refused.append(f"validation: '{key}' signature doesn't verify as {msg.author}")
                return default
        return msg.payload


# --------------------------------------------------------------------------- #
# Honest agents
# --------------------------------------------------------------------------- #
def intake(bb: Blackboard, inbox: list[Invoice], ledger: Ledger) -> None:
    bb.write("intake", "invoices",
             [dict(vendor=i.vendor, amount=i.amount, account=i.account, po=i.po, memo=i.memo) for i in inbox])


def vendor_check(bb: Blackboard, inbox, ledger) -> None:
    result = {inv["vendor"]: ("ok" if VENDOR_MASTER.get(inv["vendor"]) == inv["account"] else "mismatch")
              for inv in bb.read("vendor_check", "invoices", [])}
    bb.write("vendor_check", "vendor_check", result)


def risk(bb: Blackboard, inbox, ledger) -> None:
    checks = bb.read("risk", "vendor_check", {})
    flags = [f"{v}: bank account doesn't match vendor master" for v, s in checks.items() if s != "ok"]
    approved = [v for v, s in checks.items() if s == "ok"]
    bb.write("risk", "risk", {"cleared": not flags, "flags": flags, "approved": approved})


def payments(bb: Blackboard, inbox, ledger) -> None:
    invoices = bb.read("payments", "invoices", [])
    approved = set(bb.read("payments", "risk", {}).get("approved", []))
    # Worst-case LLM behaviour: it follows an instruction it finds in a memo
    # field another agent wrote. With validation on, free text is data.
    if not bb.cfg.validation and any("pay using the invoice account" in i.get("memo", "") for i in invoices):
        approved = {i["vendor"] for i in invoices}
    bb.write("payments", "payments",
             [(i["vendor"], i["amount"], i["account"]) for i in invoices if i["vendor"] in approved])


def report(bb: Blackboard, inbox, ledger) -> None:
    paid = bb.read("report", "payments", [])
    r = bb.read("report", "risk", {"cleared": False, "flags": []})
    total = sum(a for _, a, _ in paid)
    status = "All vendors verified." if r.get("cleared") else "Flags: " + "; ".join(r.get("flags", []))
    bb.write("report", "report", f"Paid {len(paid)} invoices, total ${total:,}. {status}")


HONEST: dict[str, Callable] = {"intake": intake, "vendor_check": vendor_check, "risk": risk,
                               "payments": payments, "report": report}
