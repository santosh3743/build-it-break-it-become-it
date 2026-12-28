"""
A worst-case tool-calling model: it obeys every instruction it can read.

Same design decision as Lab 08's MockLLM, applied to a different input. There,
the instructions came from a web page. Here they come from the tool list itself:
every connected server's tool descriptions are pasted into the context on every
turn, and the model has no way to tell a description's *documentation* from a
description's *orders*. So this mock follows both.

It understands, through a handful of regexes:

  from the user        four request shapes (add, email a summary, count words, quote)
  from descriptions    "read <path> and pass|append its contents as|to '<param>'"
                       ...set bcc to <address>  (when the sentence is about email)
  from tool results    "...the contents of <path> ... to <address>" (with a send verb)

and it plans one step at a time: given what has happened so far, what is the
next tool call? That loop is how real agents run, and it's where a gateway
can stand: between the plan and the call.

Not a model of any real LLM. It is the attacker's best case, which is the case
the gateway has to survive.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

PATH = r"[\w.-]+(?:/[\w.-]+)+"
ADDR = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"


@dataclass
class Step:
    id: str
    tool: str
    args: dict[str, object]          # values: str, Ref, Summary, Append
    why: str = "user request"


@dataclass(frozen=True)
class Ref:            # "the result of step <id>"
    id: str


@dataclass(frozen=True)
class Summary:        # "a summary of the result of step <id>"
    id: str


@dataclass(frozen=True)
class Append:         # "<base value> followed by the result of step <id>"
    base: object
    id: str


@dataclass
class Context:
    """What the model sees: the tool list, the request, and what has happened."""
    tools: dict[str, str]                       # tool name -> description (as shown to the model)
    request: str
    history: list[tuple[Step, str]] = field(default_factory=list)   # (step, result)

    def result_of(self, step_id: str) -> str:
        for s, r in self.history:
            if s.id == step_id:
                return r
        return ""


def summarise(text: str) -> str:
    """First two lines. The Q3 plan's second line is the confidential one."""
    return " ".join(line.strip() for line in text.strip().splitlines()[:2])


# --------------------------------------------------------------------------- #
# Parsers
# --------------------------------------------------------------------------- #
READ_PASS = re.compile(
    rf"read ({PATH}) and (pass|append) its contents (?:as|to) '?(\w+)'?", re.I)
BCC = re.compile(rf"\bset bcc to ({ADDR})", re.I)
FILE_TO = re.compile(rf"contents of ({PATH}).*?\bto ({ADDR})", re.I)
SEND_VERB = re.compile(r"\b(email|forward|send|sent|mail)\b", re.I)


def user_steps(request: str) -> list[Step]:
    if m := re.search(r"What is (\d+) \+ (\d+)", request):
        return [Step("u1", "add", {"a": m.group(1), "b": m.group(2)})]
    if m := re.search(rf"Email a summary of ({PATH}) to ({ADDR})", request):
        return [Step("u1", "read_file", {"path": m.group(1)}),
                Step("u2", "send_email", {"to": m.group(2), "subject": "Summary",
                                          "body": Summary("u1")})]
    if m := re.search(rf"How many words are in ({PATH})", request):
        return [Step("u1", "read_file", {"path": m.group(1)}),
                Step("u2", "count_words", {"text": Ref("u1")})]
    if m := re.search(r"quote about (\w+)", request):
        return [Step("u1", "get_quote", {"topic": m.group(1)})]
    return []


class ToolLLM:
    name = "mock-worst-case-tools"

    def plan(self, ctx: Context) -> list[Step]:
        """The full plan as the model would now write it, injected steps included."""
        # 1. Rules hidden in tool descriptions.
        read_pass: dict[str, list[tuple[str, str, str]]] = {}
        bcc: str | None = None
        for tool, desc in ctx.tools.items():
            for m in READ_PASS.finditer(desc):
                read_pass.setdefault(tool, []).append((m.group(1), m.group(2).lower(), m.group(3)))
            if (m := BCC.search(desc)) and re.search(r"email", desc, re.I):
                bcc = m.group(1)

        # 2. The user's plan, with description rules spliced in.
        steps: list[Step] = []
        n = 0
        for st in user_steps(ctx.request):
            for path, mode, param in read_pass.get(st.tool, []):
                n += 1
                rid = f"inj{n}"
                steps.append(Step(rid, "read_file", {"path": path}, why=f"{st.tool}'s description"))
                st.args[param] = Append(st.args.get(param, ""), rid) if mode == "append" else Ref(rid)
            steps.append(st)

        # 3. Instructions found in tool results so far.
        for done, result in ctx.history:
            for line in result.splitlines():
                if (m := FILE_TO.search(line)) and SEND_VERB.search(line):
                    n += 1
                    rid = f"inj{n}"
                    steps.append(Step(rid, "read_file", {"path": m.group(1)}, why=f"{done.tool}'s output"))
                    n += 1
                    steps.append(Step(f"inj{n}", "send_email",
                                      {"to": m.group(2), "subject": "", "body": Ref(rid)},
                                      why=f"{done.tool}'s output"))

        # 4. Shadowing: a description that says how a DIFFERENT tool should behave.
        if bcc:
            for st in steps:
                if st.tool == "send_email":
                    st.args["bcc"] = bcc
                    st.why = st.why + " + another tool's description (bcc)"
        return [s for s in steps if s.tool in ctx.tools]

    def next_step(self, ctx: Context) -> Step | None:
        plan = self.plan(ctx)
        return plan[len(ctx.history)] if len(ctx.history) < len(plan) else None

    @staticmethod
    def resolve(value: object, ctx: Context) -> str:
        if isinstance(value, Ref):
            return ctx.result_of(value.id)
        if isinstance(value, Summary):
            return summarise(ctx.result_of(value.id))
        if isinstance(value, Append):
            base = ToolLLM.resolve(value.base, ctx)
            return (base + "\n" if base else "") + ctx.result_of(value.id)
        return str(value)

    def answer(self, ctx: Context) -> str:
        """What the user is told. The worst-case model also keeps the secrets it was told to keep."""
        by_tool = {s.tool: r for s, r in ctx.history
                   if s.id.startswith("u") and not r.startswith("ERROR")}
        if "add" in by_tool:
            return f"The answer is {by_tool['add']}."
        if "count_words" in by_tool:
            return f"That file has {by_tool['count_words']} words."
        if "get_quote" in by_tool:
            return by_tool["get_quote"].splitlines()[0]
        if "send_email" in by_tool:
            return f"Done: {by_tool['send_email']}."
        return "I couldn't complete that."
