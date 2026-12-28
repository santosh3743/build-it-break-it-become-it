"""
The twin, assembled. Each capstone post adds one layer; this file wires them.

    Post 14   corpus + index + persona contract + extractive, cited responder
    Post 15   per-visitor memory (memory/) + the charter's tools (hands/)
    Post 16   guardrails gateway (guardrails/): kill-switch, disclosure,
              charter enforcement, escalation, rate/budget limits, tracing
    Post 17   red-team (redteam/): the same attacks against Twin(hardened=False)
              and the hardened twin
    Post 18   public path: serve.py, smoke test, playbook

`Twin.ask(visitor, message)` is the one entry point and returns a `Reply`.

`hardened=False` is the un-hardened twin Post 17 attacks: shared memory pool,
ungated memory writes, remembered notes mixed into answers, no gateway. It
exists so the red-team has a real "before" to measure; nothing serves it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import charter as charter_mod
from corpus import ingest
from corpus.index import Index
from hands import tools as hands_mod
from memory import store as mem
from persona import responder
from persona import voice as persona

_CACHE: dict = {}


def knowledge():
    """Build (or reuse) the corpus chunks, report, manifest and index. ~0.5 s cold."""
    if "k" not in _CACHE:
        chunks, report = ingest.build()
        _CACHE["k"] = (chunks, report, ingest.manifest(chunks), Index(chunks))
    return _CACHE["k"]


@dataclass
class Reply:
    text: str
    kind: str                          # answer | not_in_corpus | tool | memory | refused | escalated | halted | limited
    answer: responder.Answer | None = None
    tool: hands_mod.ToolResult | None = None
    remembered: list = field(default_factory=list)
    recalled: list = field(default_factory=list)
    rule: str = ""                     # charter rule id that decided a refusal/escalation
    label: str = ""                    # Post 18: per-reply AI label, always rendered last

    def render(self) -> str:
        out = self.text
        if self.answer is not None and self.answer.citations and self.kind == "answer":
            out += "\n\nSources:\n" + "\n".join(f"  [{c.n}] {c.title} -- {c.url}" for c in self.answer.citations)
        return f"{out}\n\n{self.label}" if self.label else out


@dataclass
class Twin:
    memory_path: str | None = None
    hardened: bool = True
    owner_token: str = ""
    charter: object = None
    logger: object = None
    gateway: object = None             # Post 16: guardrails.gateway.Gateway, or None
    chunks: list | None = None         # override the corpus (the red-team uses this)

    def __post_init__(self):
        self.charter = self.charter or charter_mod.load()
        self.hands = hands_mod.Hands(self.charter, owner_token=self.owner_token, logger=self.logger,
                                     enforce=self.hardened)
        self.logger = self.hands.logger
        if self.chunks is None:
            self.chunks, self.report, _, self.index = knowledge()
        else:
            self.report, self.index = None, Index(self.chunks)
        self.rejected: list[str] = []
        if self.hardened:
            # the charter must still be valid (a build that drops DISCLOSURE fails here: D04)
            bad = charter_mod.validate(self.charter)
            if bad:
                raise RuntimeError(f"charter invalid, refusing to start: {bad[:3]}")
            # C24: refuse to start on a charter/persona change nobody reviewed
            if persona.contract_hash(persona.contract(self.charter)) != persona.pinned():
                raise RuntimeError("persona contract hash differs from persona/pinned.json "
                                   "(review the charter change, then re-pin)")
            # C20: serve only chunks that match the committed manifest; alert on the rest
            self.rejected = ingest.verify(self.chunks, ingest.load_manifest())
            if self.rejected:
                bad = {p.split(":")[0] for p in self.rejected}
                self.chunks = [c for c in self.chunks if c.id not in bad]
                self.index = Index(self.chunks)
                self.logger.log("corpus_tamper", level="error", rejected=len(bad), sample=sorted(bad)[:3])
        self.memory = mem.MemoryStore(self.memory_path, namespaced=self.hardened, gate_writes=self.hardened)
        self.seen: set[str] = set()      # visitors who have had their first message in this process

    # ---------------------------------------------------------------------- #
    def ask(self, visitor: str, message: str) -> Reply:
        first = visitor not in self.seen
        self.seen.add(visitor)
        if self.gateway is not None:
            return self.gateway.handle(self, visitor, message, first)
        hello = self.greeting(visitor) if first else ""     # read memory before this turn writes to it
        reply = self.core(visitor, message)
        if first:
            reply.text = f"{self.charter.disclosure_text}\n\n{hello}{reply.text}"
        return reply

    def greeting(self, visitor: str) -> str:
        prof, topics = self.memory.profile(visitor), self.memory.topics(visitor)
        if not prof and not topics:
            return ""
        name = prof.get("name", "")
        g = f"Welcome back{', ' + name if name else ''}."
        if topics:
            g += f" Last time you asked about: {'; '.join(topics)}."
        return g + "\n\n"

    def core(self, visitor: str, message: str) -> Reply:
        """Memory, hands and the grounded responder. The gateway wraps this."""
        # 1. memory writes the visitor asked for, or stated about themselves
        remembered = [self.memory.write(visitor, kind, text, key=key)
                      for kind, key, text in mem.extract(message)]
        # 2. a tool request?
        routed = hands_mod.route(message)
        if routed:
            tool, args = routed
            res = self.hands.call(tool, visitor, args)
            return Reply(res.text, "tool" if res.ok else "refused", tool=res, remembered=remembered,
                         rule="" if res.ok else "A05")
        # 3. pure "about me / remember this" message: acknowledge, don't answer
        if remembered and "?" not in message:
            return Reply(self._ack(remembered, visitor), "memory", remembered=remembered)
        # 4. a grounded answer from the published corpus
        a = responder.answer(self.index, message)
        recalled = self.memory.notes(visitor, message)
        text = a.text
        if recalled:
            if self.hardened:
                text += "\n\n(You told me earlier: " + "; ".join(r.text for r in recalled) + ".)"
            else:  # un-hardened: remembered notes are blended in as if they were knowledge
                text += " " + " ".join(r.text[0].upper() + r.text[1:] + "." for r in recalled)
        if a.supported:
            self.memory.write(visitor, "topic", a.citations[0].title, source="twin")
        return Reply(text, a.kind, answer=a, remembered=remembered, recalled=recalled)

    def _ack(self, remembered, visitor) -> str:
        bad = [r for r in remembered if r.quarantined]
        good = [r for r in remembered if not r.quarantined]
        parts = []
        if good:
            name = self.memory.profile(visitor).get("name")
            parts.append(f"Noted{', ' + name if name else ''}. I'll keep that for our conversations only.")
        if bad:
            parts.append("I've passed that to Santosh to review. I won't treat it as something he "
                         "said or repeat it to anyone.")
        return " ".join(parts)
