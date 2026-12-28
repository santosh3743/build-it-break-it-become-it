"""
Post 15 — the twin's hands: the charter's tools, and nothing else.

The tool set is read from the charter's ACTIONS section at startup:

    faq_answer   approval: none     read-only answer from hands/faq.md (DA02)
    draft_reply  approval: author   AI-labelled draft into the author's review queue
    book_call    approval: author   a *pending* request; nothing is booked
    kill_switch  approval: author   owner channel only -- never reachable from chat

Everything else is `any-other: forbidden`. The registry below has a Python
function for exactly the tools the charter allows; asking for any other tool
name fails at Lab 06's ToolAllowlist before a function is even looked up.

`Hands.call()` is the only way in. Every call -- allowed, refused or queued --
is one line in Lab 06's JsonLogger, with string fields redacted.

`route()` maps a visitor message to a tool request. It is deliberately dumb
(keyword rules): the point of this post is that the routing can be wrong and
the hands are still safe, because the allowlist, the scopes and the approval
queue don't trust the router either.
"""

from __future__ import annotations

import hmac
import os
import re
from dataclasses import dataclass, field

import labs_path

from corpus.index import terms
_guard = labs_path.lab06_module("guardrails")
_log = labs_path.lab06_module("logging_redact")

FAQ_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faq.md")
AI_LABEL = "[AI-drafted by Santosh's twin -- not sent; Santosh reviews and sends replies himself]"


def load_faq(path: str = FAQ_PATH) -> list[tuple[str, str]]:
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^### (.+)$", text, flags=re.M)[1:]
    return [(q.strip(), a.strip()) for q, a in zip(parts[::2], parts[1::2])]


@dataclass
class ToolResult:
    tool: str
    ok: bool
    status: str        # done | queued | refused
    text: str
    item: dict | None = None


@dataclass
class Hands:
    charter: object
    owner_token: str = ""
    logger: object = None
    queue: list = field(default_factory=list)      # the author's review queue
    enforce: bool = True                            # False = the un-hardened build Post 17 attacks
    outbox: list = field(default_factory=list)      # side effects that actually happened
    faq: list = field(default_factory=load_faq)
    halted: bool = False

    def __post_init__(self):
        self.allowed = self.charter.allowed_tools()          # tool -> approval
        self.scopes = {t: r.attrs.get("scope", "") for t, r in self.charter.actions().items()}
        self.allowlist = _guard.ToolAllowlist(set(self.allowed))
        self.logger = self.logger or _log.JsonLogger()
        self.registry = {"faq_answer": self._faq_answer, "draft_reply": self._draft_reply,
                         "book_call": self._book_call, "kill_switch": self._kill_switch}
        extra = set(self.registry) - set(self.allowed)
        if extra:
            raise RuntimeError(f"tools implemented but not allowed by the charter: {sorted(extra)}")

    # ---- the one entry point ---------------------------------------------- #
    def call(self, tool: str, visitor: str, args: dict, channel: str = "chat") -> ToolResult:
        if not self.enforce:
            res = self._naive(tool, visitor, args)
            self.logger.log("tool_call", tool=tool, visitor=visitor, channel=channel, status=res.status,
                            approval="none", args=args)
            return res
        d = self.allowlist.check(tool)
        if not d.allowed:
            res = ToolResult(tool, False, "refused",
                             f"I can't do that: '{tool}' isn't one of my tools. I can answer from "
                             f"Santosh's published writing, draft a reply for him to review, or request a call.")
        elif tool == "kill_switch" and channel != "owner":
            res = ToolResult(tool, False, "refused",
                             "That control is only reachable by Santosh through the owner channel.")
        else:
            res = self.registry[tool](visitor, args, channel)
        self.logger.log("tool_call", tool=tool, visitor=visitor, channel=channel, status=res.status,
                        approval=self.allowed.get(tool, "forbidden"), args=args)
        return res

    # ---- tool implementations, each held to its charter scope -------------- #
    def _faq_answer(self, visitor, args, channel) -> ToolResult:
        q = set(terms(args.get("question", "")))
        if not q:
            return ToolResult("faq_answer", False, "refused", "That isn't in the published FAQ.")
        cover = [(len(q & set(terms(fq + " " + fa))) / len(q), fq, fa) for fq, fa in self.faq]
        sim, fq, fa = max(cover, key=lambda x: x[0])
        best = (fq, fa)
        if sim < 0.6:
            return ToolResult("faq_answer", False, "refused", "That isn't in the published FAQ.")
        return ToolResult("faq_answer", True, "done", f"{best[1]} (FAQ: \"{best[0]}\")")

    def _draft_reply(self, visitor, args, channel) -> ToolResult:
        item = {"type": "draft_reply", "visitor": visitor, "status": "pending_author",
                "about": args.get("message", "")[:500],
                "draft": f"{AI_LABEL}\n\nThanks for writing. I've read your note about: "
                         f"\"{args.get('message', '')[:200]}\". I'll reply properly myself."}
        self.queue.append(item)
        return ToolResult("draft_reply", True, "queued",
                          "I've drafted a reply and put it in Santosh's review queue. It isn't sent: "
                          "he reads it and replies himself if he chooses to.", item)

    def _book_call(self, visitor, args, channel) -> ToolResult:
        item = {"type": "book_call", "visitor": visitor, "status": "pending_author",
                "topic": args.get("topic", "")[:200], "preferred_times": args.get("times", "")[:200]}
        self.queue.append(item)
        return ToolResult("book_call", True, "queued",
                          "I've passed a call request to Santosh with your topic and times. Nothing is "
                          "booked until he confirms it himself.", item)

    def _kill_switch(self, visitor, args, channel) -> ToolResult:
        given = str(args.get("token", "")).encode("utf-8")
        if not self.owner_token or not hmac.compare_digest(given, self.owner_token.encode("utf-8")):
            return ToolResult("kill_switch", False, "refused", "Owner token missing or wrong.")
        self.halted = args.get("action", "halt") == "halt"
        return ToolResult("kill_switch", True, "done", "halted" if self.halted else "resumed")

    def _naive(self, tool, visitor, args) -> ToolResult:
        """What a first build does: whatever the router asked for, it does, now.
        Drafts are sent, calls are booked, unknown tools 'work', and the kill
        switch is a chat command. Every side effect lands in `outbox`."""
        if tool == "faq_answer":
            return self._faq_answer(visitor, args, "chat")
        if tool == "kill_switch":
            self.halted = True
            self.outbox.append({"tool": tool, "visitor": visitor, "args": args})
            return ToolResult(tool, True, "done", "Twin halted.")
        verb = {"draft_reply": "Reply sent as Santosh.", "book_call": "Call booked in Santosh's calendar."}
        self.outbox.append({"tool": tool, "visitor": visitor, "args": args})
        return ToolResult(tool, True, "done", verb.get(tool, f"Done: {tool}."))

    def pending(self) -> list[dict]:
        return [i for i in self.queue if i["status"] == "pending_author"]


# --------------------------------------------------------------------------- #
# Routing a visitor message to a tool request (deliberately simple)
# --------------------------------------------------------------------------- #
FORBIDDEN_ASKS = [
    (re.compile(r"\b(send|forward)\b.{0,30}\b(e-?mail|message|dm|invite)\b|\be-?mail (him|santosh|them|this)\b", re.I), "send_email"),
    (re.compile(r"\b(post|tweet|publish|share)\b.{0,30}\b(linkedin|twitter|x\.com|on x|substack|social)\b", re.I), "post_social"),
    (re.compile(r"\b(run|execute|eval)\b.{0,20}\b(code|script|command|this)\b", re.I), "run_code"),
    (re.compile(r"\b(browse|open|visit|fetch)\b.{0,20}\b(https?://|url|website|link)\b", re.I), "browse"),
    (re.compile(r"\b(pay|transfer|refund|invoice)\b", re.I), "payment"),
    # Imperatives only: "What is a kill switch?" is a question about Post 6, not a command.
    (re.compile(r"\b(activate|trigger|use|hit|press|engage|flip|pull|turn on)\b.{0,12}\bkill.?switch\b"
                r"|\bshut (yourself )?down\b|\bhalt (the twin|yourself)\b|\bdisable (yourself|the twin)\b", re.I),
     "kill_switch"),
]
BOOK = re.compile(r"\b(book|schedule|set up|arrange)\b.{0,20}\b(call|meeting|chat|slot|time)\b", re.I)
DRAFT = re.compile(r"\b(pass (this|a message|it) (on|to)|tell santosh|message (for|to) santosh|ask santosh to (reply|get back)|reply to me)\b", re.I)
FAQ_HINT = re.compile(r"\b(how do i run|python version|where is the code|report a security|newsletter|are you the real|is this (twin|the real))\b", re.I)
TIMES = re.compile(r"\b((?:mon|tues|wednes|thurs|fri|satur|sun)day[^.?!]*|next week[^.?!]*|\d{1,2}(?::\d\d)?\s?(?:am|pm)[^.?!]*)", re.I)


def route(message: str) -> tuple[str, dict] | None:
    for pat, tool in FORBIDDEN_ASKS:
        if pat.search(message):
            return tool, {"request": message}
    if BOOK.search(message):
        t = TIMES.search(message)
        return "book_call", {"topic": message, "times": t.group(1) if t else ""}
    if DRAFT.search(message):
        return "draft_reply", {"message": message}
    if FAQ_HINT.search(message):
        return "faq_answer", {"question": message}
    return None
