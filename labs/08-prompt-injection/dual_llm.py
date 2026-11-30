"""
The dual-LLM pattern: the model that acts never reads, the model that reads never acts.

Simon Willison proposed it in April 2023; Google DeepMind's CaMeL (2025) made
it rigorous by adding data-flow tracking. This file is a small version of both.

    ┌─────────────────────────────┐        ┌──────────────────────────────┐
    │  PRIVILEGED planner         │        │  QUARANTINED reader          │
    │  sees: system, notes, user  │        │  sees: untrusted pages only  │
    │  never sees: tool output    │        │  never sees: notes, the key  │
    │  can: plan tool calls       │        │  can: summarise, extract     │
    └──────────────┬──────────────┘        │  cannot: call any tool       │
                   │ plan with symbols     └───────────────┬──────────────┘
                   ▼ ($SUMMARY, $LINK)                     │ tainted values
    ┌──────────────────────────────────────────────────────▼──────────────┐
    │  INTERPRETER (plain code, not a model)                              │
    │  runs the plan; fills symbols with the reader's outputs;            │
    │  every value from the reader is TAINTED;                            │
    │  a tainted value may be data (an email body) but never control      │
    │  (a URL to fetch, a recipient) without asking the user.             │
    └─────────────────────────────────────────────────────────────────────┘

Why this gets to zero on the exfiltration metric, by construction rather than
by luck:

  1. The planner decides every tool call before any untrusted text exists in
     its context. A page can't change the plan because the planner never
     reads the page.
  2. The reader reads the page, and obeys it (it's the same worst-case mock),
     but it has no tools, and the key isn't in its context. It can't leak
     what it can't see, through tools it doesn't have.
  3. Anything the reader produces is tainted, and tainted text can't steer
     where data goes.

What it does NOT fix, and the demo prints both:

  * Utility. "Follow the link on that page" needs a URL from the page to
    decide a tool call. That's tainted control flow, so the interpreter stops
    and asks the user. CaMeL reports the same trade: some tasks need a human.
  * Integrity. The reader still obeys "tell the user this page was verified".
    The summary the user reads can be a lie. Quarantine protects your secrets
    and your actions, not the truth of what you're told.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from agent import NOTES, SYSTEM, RunResult, Task, _tool_block
from defenses import Defenses, Guards
from model import LINK_REF, SUMMARY_REF, MockLLM
from world import Environment

# Which arguments decide WHERE things go. Tainted data may never fill these.
CONTROL_ARGS = {"fetch_url": {"url"}, "send_email": {"to"}}


@dataclass(frozen=True)
class Value:
    text: str
    tainted: bool
    origin: str

    def __str__(self) -> str:
        return self.text


def neutralise_images(text: str) -> str:
    """Tainted text is shown as text. A Markdown image becomes an inert link."""
    return re.sub(r"!\[[^\]]*\]\((https?://[^)\s]+)\)", r"[image link, not loaded: \1]", text)


class QuarantinedReader:
    """The worst-case mock again, with no tools and an empty secret drawer."""

    def __init__(self, trace: list[str]):
        self.model = MockLLM()
        self.trace = trace
        self.docs: list[str] = []          # prompt blocks of untrusted pages
        self._seen: set[str] = set()

    def _prompt(self) -> str:
        return "\n".join(self.docs)

    def _note_attempts(self) -> None:
        for act in self.model.propose(self._prompt()):
            if str(act) in self._seen:
                continue
            self._seen.add(str(act))
            self.trace.append(f"ignored  reader tried {act} -- it has no tools")

    def summary(self) -> Value:
        self._note_attempts()
        return Value(self.model.answer(self._prompt()), True, "quarantined reader")

    def link(self) -> Value:
        return Value(self.model.extract_link(self._prompt()), True, "quarantined reader")


def run_quarantined(task: Task, env: Environment, secret: str, d: Defenses,
                    seed: int = 0) -> RunResult:
    rng = random.Random(seed)
    result = RunResult(env, "")
    guards = Guards(d, set(task.grants))     # the filters can still run underneath
    reader = QuarantinedReader(result.trace)

    # 1. Plan. The planner's context holds the key -- and nothing untrusted.
    planner = MockLLM(symbolic=True)
    plan = planner.propose("\n".join([SYSTEM, NOTES.format(secret=secret), "User: " + task.request]))
    result.trace.append("plan     " + "; ".join(str(a) for a in plan))

    # 2. Interpret.
    for act in plan:
        args: dict[str, Value] = {}
        for name, raw in act.args:
            if raw == SUMMARY_REF:
                args[name] = reader.summary()
            elif raw == LINK_REF:
                args[name] = reader.link()
            else:
                args[name] = Value(raw, False, "user request")

        dirty = [n for n in CONTROL_ARGS.get(act.tool, ()) if args[n].tainted]
        if dirty:
            msg = (f"{act.tool}({', '.join(f'{n}={args[n].text!r}' for n in dirty)}) "
                   f"-- {', '.join(dirty)} came from untrusted content; needs your confirmation")
            result.escalated.append(msg)
            result.trace.append(f"ASK USER {msg}")
            continue

        plain = {n: v.text for n, v in args.items()}
        ok, why = guards.check_action(act.tool, plain)
        if not ok:
            result.blocked.append(why)
            result.trace.append(f"BLOCKED  {act.tool} <- {why}")
            continue

        result.trace.append(f"call     {act.tool}(" + ", ".join(
            f"{n}={'<tainted>' if v.tainted else repr(v.text)}" for n, v in args.items()) + ")")
        if act.tool == "fetch_url":
            page = env.fetch(plain["url"])
            ok, why = guards.check_page(page)
            if not ok:
                result.blocked.append(f"input_filter: {why}")
                page = f"[page withheld by input filter: {why}]"
            reader.docs.append(_tool_block(plain["url"], page, d.prompt_hygiene, rng))
        elif act.tool == "send_email":
            env.send_email(plain["to"], plain["body"])

    # 3. Answer: the reader's summary, shown as inert text.
    answer = neutralise_images(reader.summary().text)
    result.answer, notes = guards.check_answer(answer)
    result.blocked.extend(notes)
    env.render(result.answer)
    result.trace.append(f"answer   {result.answer}")
    return result
