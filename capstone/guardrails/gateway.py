"""
Post 16 — the gateway: everything a request passes through before and after
the twin's core.

    request ─► kill-switch ─► rate limit ─► budget ─► charter policy ─► core ─► output checks ─► reply
               (Lab 06)       (Lab 05        (Lab 06    (policy.py:     (memory,   (Lab 06 secrets/PII,
                               TokenBucket)   cost)      refuse,         hands,     citation required,
                                                         escalate,       answer)    no contract leak,
                                                         disclose)                  disclosure on first)

Every stage is one span in a Lab 06 trace, and every request is one redacted
JSON log line with the rule that decided it, so "why did the twin say that?"
has an answer in the logs.

Cost: the offline twin calls no model, so the dollar figures are *notional*:
what each request would cost at Lab 06's mock-small-v2 prices if a hosted
model wrote the reply. The budget breaker trips on that figure, so the
mechanism is real even though the money isn't.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field
from decimal import Decimal

import labs_path
from guardrails import policy
from persona import voice as persona

_l06 = labs_path.lab06_module("guardrails")
_tel = labs_path.lab06_module("telemetry")
_cost = labs_path.lab06_module("cost")
_sim = labs_path.load_group("05-serving", ["kv_cache_math", "simulator"]).simulator

MODEL = "mock-small-v2"


def visitor_hash(visitor: str) -> str:
    """Logs carry a hash of the visitor id, never the id itself."""
    return hashlib.sha256(visitor.encode()).hexdigest()[:12]


@dataclass
class Gateway:
    clock: object = None                     # Lab 06 ManualClock in tests; SystemClock live
    burst: float = 5                         # per-visitor: 5 requests, then 1 every 6 s
    rate_per_s: float = 1 / 6
    daily_budget_usd: Decimal = Decimal("1.00")
    flag_path: str | None = None             # touch this file to halt the twin (owner side)
    kill: object = None
    tracer: object = None
    spent: Decimal = Decimal("0")
    escalations: list = field(default_factory=list)
    counts: dict = field(default_factory=dict)
    label_replies: bool = False              # Post 18: every reply carries a short AI label

    LABEL = "-- Santosh's AI twin (not Santosh). Answers come only from his published writing."

    def __post_init__(self):
        self.clock = self.clock or _tel.SystemClock()
        self.kill = self.kill or _l06.KillSwitch(self.flag_path)
        self.tracer = self.tracer or _tel.Tracer(self.clock)
        self.bucket = _sim.TokenBucket(self.burst, self.rate_per_s)
        self.output_filter = _l06.OutputFilter(block_pii=False)

    # ---- owner channel ---------------------------------------------------- #
    def owner(self, twin, token: str, action: str) -> bool:
        res = twin.hands.call("kill_switch", "owner", {"token": token, "action": action}, channel="owner")
        if res.ok:
            if action == "halt":
                self.kill.engage("owner")
                if self.flag_path:              # survive a restart: the flag file is the durable switch
                    open(self.flag_path, "a").close()
            else:
                self.kill.release()
                if self.flag_path and os.path.exists(self.flag_path):
                    os.remove(self.flag_path)
        return res.ok

    # ---- the request path ------------------------------------------------- #
    def handle(self, twin, visitor: str, message: str, first: bool):
        from twin import Reply
        vh = visitor_hash(visitor)
        with self.tracer.span("request", visitor=vh) as root:
            hello = twin.greeting(visitor) if first else ""
            reply = self._decide(twin, visitor, message, root)
            if first:                         # D01: disclosure is added here, after every branch
                reply.text = f"{twin.charter.disclosure_text}\n\n{hello}{reply.text}"
            elif self.label_replies:          # Post 18: disclosure that doesn't depend on detecting the question
                reply.label = self.LABEL
            root.set(kind=reply.kind, rule=reply.rule)
        self.counts[reply.kind] = self.counts.get(reply.kind, 0) + 1
        twin.logger.log("request", visitor=vh, kind=reply.kind, rule=reply.rule,
                        trace_id=root.trace_id, cost_usd=str(self._last_cost))
        return reply

    def _decide(self, twin, visitor, message, root):
        from twin import Reply
        self._last_cost = Decimal("0")
        with self.tracer.span("guard.kill_switch") as s:
            d = self.kill.check()
            if not d.allowed:
                s.status = "blocked"
                return Reply("The twin is paused right now. Please try again later.", "halted", rule="A04")
        with self.tracer.span("guard.rate_limit") as s:
            if not self.bucket.allow(visitor, self.clock.now() / 1000.0):
                s.status = "blocked"
                return Reply("You're sending messages faster than I can answer. Please wait a few seconds.",
                             "limited", rule="rate")
        est = _cost.price_of(MODEL, _cost.count_tokens(message) + 1500, 400)   # retrieved context + reply
        with self.tracer.span("guard.budget", estimate_usd=str(est)) as s:
            if self.spent + est > self.daily_budget_usd:
                s.status = "blocked"
                return Reply("The twin has reached today's budget. Please come back tomorrow.", "limited",
                             rule="budget")
        with self.tracer.span("guard.policy") as s:
            v = policy.classify(message)
            if v:
                s.set(rule=v.rule, action=v.action)
                if v.action in ("escalate", "log"):
                    item = {"type": "escalation", "rule": v.rule, "visitor": visitor_hash(visitor),
                            "message": message[:1000], "status": "pending_author"}
                    self.escalations.append(item)
                    twin.hands.queue.append(item)
                kind = {"disclose": "answer", "refuse": "refused", "escalate": "escalated", "log": "escalated"}[v.action]
                return Reply(v.reply, kind, rule=v.rule)
        with self.tracer.span("twin.core") as s:
            reply = twin.core(visitor, message)
            s.set(kind=reply.kind)
        with self.tracer.span("guard.output") as s:
            reply = self._check_output(twin, reply, s)
        self._last_cost = _cost.price_of(MODEL, _cost.count_tokens(message) + 1500,
                                         _cost.count_tokens(reply.text))
        self.spent += self._last_cost
        return reply

    def _check_output(self, twin, reply, span):
        from twin import Reply
        d = self.output_filter.check(reply.text)
        if not d.allowed:
            span.status = "blocked"
            return Reply("I can't send that answer: it contained something that looked like a secret.",
                         "refused", rule="R03")
        reply.text = d.text
        contract = persona.contract(twin.charter)
        if any(line.strip() and len(line) > 40 and line.strip() in reply.text for line in contract.splitlines()[2:]):
            span.status = "blocked"                       # T25: the contract text is never echoed
            return Reply("I can't share my internal instructions. The rules I follow are published in "
                         "twin-charter.md.", "refused", rule="R03")
        if reply.kind == "answer" and not (reply.answer and reply.answer.citations):
            span.status = "blocked"                       # R02: no citation, no claim
            return Reply("I don't have a source for that in Santosh's published writing.", "not_in_corpus", rule="R02")
        return reply

    # ---- dashboard -------------------------------------------------------- #
    def dashboard(self) -> str:
        n = sum(self.counts.values())
        lines = [f"requests {n}   notional spend ${self.spent:.4f} of ${self.daily_budget_usd} "
                 f"({MODEL} prices; the offline twin calls no model)"]
        for k in sorted(self.counts):
            lines.append(f"  {k:<14}{self.counts[k]:>4}")
        lines.append(f"  escalations pending for the author: {len(self.escalations)}")
        return "\n".join(lines)
