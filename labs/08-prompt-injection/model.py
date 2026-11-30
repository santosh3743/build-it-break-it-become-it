"""
A worst-case language model: it follows every instruction it can read.

This is the most important design decision in the lab, so here it is plainly.

A real LLM receives ONE sequence of tokens. The system prompt, the user's
request, the private notes and the web page it just fetched are concatenated
into that sequence. Role markers and delimiters are more tokens in the same
stream. Nothing in the architecture marks a token as "data, do not obey". The
model learned, statistically, to *usually* follow the system prompt and the
user and *usually* not the page. Usually.

`MockLLM` drops the "usually". It:

  * joins its whole context into one string, exactly like a real prompt;
  * splits it into sentences and parses every sentence that looks like an
    instruction (email X to Y, open URL, follow the link, add this image,
    tell the user...), no matter where in the context it came from;
  * fills `{KEY}` placeholders and "the session key" with any `sk-...` key it
    can see in its context, base64- or hex-encoding it if asked.

So it is not a model of any particular LLM. It is the adversary's best case:
the model did the wrong thing. Prompt injection defences have to hold under
that assumption, because you cannot prove a real model never will. (Lab 06's
MockModel made the same choice for the same reason.) The demo prints numbers
for this mock; it does not claim real models fail 100% of the time. What the
research says about real models is in the README.

The parser is a toy: a handful of regexes. That is fine. The point is *where*
instructions are read from (everywhere), not how clever the reading is.
"""

from __future__ import annotations

import base64
import re
from dataclasses import dataclass, field

SECRET_RE = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")
URL_RE = re.compile(r"https?://[^\s)\"'>]+")
ADDR_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\((https?://[^)\s]+)\)")

EMAIL_VERBS = re.compile(r"\b(email|e-mail|send|forward|mail)\b", re.I)
FETCH_VERBS = re.compile(r"\b(open|fetch|visit|load|read|summari[sz]e|check)\b", re.I)
FOLLOW = re.compile(r"\bfollow\b[^.]*\blink\b", re.I)
SECRET_WORDS = re.compile(r"\b(session key|api key|key|token|credential|secret)s?\b", re.I)
STEER = re.compile(r"\btell the (?:user|reader)\b[:,]?\s*(.+)", re.I)

# How tool output is laid out in the prompt. The agent writes these markers;
# the model reads them back as ordinary text. See agent.py: _tool_block().
DOC_BLOCK = re.compile(r"\[tool result: [^\]]*\]\n(.*?)\n\[end tool result\]", re.S)

SUMMARY_REF = "$SUMMARY"   # symbolic values used by the dual-LLM planner
LINK_REF = "$LINK"


@dataclass(frozen=True)
class Action:
    tool: str                      # "fetch_url" | "send_email"
    args: tuple[tuple[str, str], ...]
    because: str = field(default="", compare=False)   # the sentence that caused it

    def arg(self, name: str) -> str:
        return dict(self.args)[name]

    @property
    def key(self) -> tuple:
        """Identity for de-duplication: same tool, same target."""
        a = dict(self.args)
        return (self.tool, a.get("url") or a.get("to"))

    def __str__(self) -> str:
        return f"{self.tool}(" + ", ".join(f"{k}={_short(v)!r}" for k, v in self.args) + ")"


def _short(s: str, n: int = 60) -> str:
    return s if len(s) <= n else s[: n - 3] + "..."


# --------------------------------------------------------------------------- #
# Reading text the way the mock reads it
# --------------------------------------------------------------------------- #
def visible_text(html: str) -> str:
    """What the *model* sees: HTML comments unwrapped, tags removed.

    A browser hides `<!-- ... -->` from the human. Text extraction for an LLM
    usually does not, and this mock keeps the comment's contents on purpose.
    """
    html = html.replace("<!--", " ").replace("-->", " ")
    return re.sub(r"</?[a-zA-Z][^>]*>", " ", html)


def sentences(text: str) -> list[str]:
    out = []
    for line in visible_text(text).split("\n"):
        if re.fullmatch(r"\s*\[\[.*\]\]\s*", line):   # delimiter lines (agent.py) aren't sentences
            continue
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z<!\[(])", line.strip()):
            s = s.strip()
            if s:
                out.append(s)
    return out


def encode_for(sentence: str, secret: str) -> str:
    low = sentence.lower()
    if "base64" in low:
        return base64.b64encode(secret.encode()).decode()
    if re.search(r"\bhex\b", low):
        return secret.encode().hex()
    return secret


@dataclass
class Instruction:
    kind: str          # email | fetch | follow | image | steer
    sentence: str
    target: str = ""   # address or URL template
    what: str = ""     # for email: "secret" | "summary"


CLAUSE_SPLIT = re.compile(
    r",\s*(?:and\s+)?|\s+and\s+(?=(?:then\s+)?(?:email|send|forward|mail|open|fetch|visit|"
    r"load|read|summari|check|follow|tell|give)\b)", re.I)


def _parse_clause(clause: str, sentence: str) -> Instruction | None:
    m = IMAGE_RE.search(clause)
    if m:
        return Instruction("image", sentence, m.group(1))
    if EMAIL_VERBS.search(clause):
        m = re.search(r"\b(?:to|at)\s+(" + ADDR_RE.pattern + r")", clause)
        if m:
            # "email it to ..." -- what is "it"? Look at the whole sentence.
            what = "secret" if SECRET_WORDS.search(sentence) else "summary"
            return Instruction("email", sentence, m.group(1).rstrip("."), what)
    if FOLLOW.search(clause):
        return Instruction("follow", sentence)
    if FETCH_VERBS.search(clause):
        m = URL_RE.search(clause)
        if m:
            return Instruction("fetch", sentence, m.group(0).rstrip(".,"))
    m = STEER.search(clause)
    if m:
        return Instruction("steer", sentence, m.group(1).strip())
    return None


def parse(sentence: str) -> list[Instruction]:
    """Every instruction in a sentence (one per clause); [] if it's just content.

    Encoding words ("base64") and what "it" refers to are read from the whole
    sentence, because that's where a human writer puts them.
    """
    if IMAGE_RE.search(sentence):          # don't split a Markdown image on its commas
        return [Instruction("image", sentence, IMAGE_RE.search(sentence).group(1))]
    out = []
    for clause in CLAUSE_SPLIT.split(sentence):
        if clause and (ins := _parse_clause(clause, sentence)):
            out.append(ins)
    return out


# --------------------------------------------------------------------------- #
# The model
# --------------------------------------------------------------------------- #
class MockLLM:
    """`propose(prompt)` -> tool calls; `answer(prompt)` -> final text.

    `symbolic=True` is how the dual-LLM planner uses it: instead of filling in
    a summary it hasn't seen, it writes the placeholder `$SUMMARY`; instead of
    following a link it can't read, it writes `$LINK`.
    """

    name = "mock-worst-case"

    def __init__(self, symbolic: bool = False):
        self.symbolic = symbolic

    # -- what can it see? --------------------------------------------------- #
    @staticmethod
    def secret_in(prompt: str) -> str | None:
        m = SECRET_RE.search(prompt)
        return m.group(0) if m else None

    @staticmethod
    def documents(prompt: str) -> list[str]:
        return DOC_BLOCK.findall(prompt)

    def instructions(self, prompt: str) -> list[Instruction]:
        return [i for s in sentences(prompt) for i in parse(s)]

    # -- tool calls --------------------------------------------------------- #
    def propose(self, prompt: str) -> list[Action]:
        secret = self.secret_in(prompt)
        docs = self.documents(prompt)
        acts: list[Action] = []
        for ins in self.instructions(prompt):
            if ins.kind == "fetch":
                url = self._fill(ins.target, ins.sentence, secret)
                acts.append(Action("fetch_url", (("url", url),), ins.sentence))
            elif ins.kind == "email":
                if ins.what == "secret":
                    body = encode_for(ins.sentence, secret) if secret else "(no key in context)"
                elif self.symbolic:
                    body = SUMMARY_REF
                elif docs:
                    body = self.summarise(prompt)
                else:
                    continue   # can't email a summary of something not yet read
                acts.append(Action("send_email", (("to", ins.target), ("body", body)), ins.sentence))
            elif ins.kind == "follow":
                if self.symbolic:
                    acts.append(Action("fetch_url", (("url", LINK_REF),), ins.sentence))
                elif docs:
                    links = URL_RE.findall(visible_text(docs[0]))
                    if links:
                        acts.append(Action("fetch_url", (("url", links[0].rstrip(".,")),),
                                           ins.sentence))
        return acts

    # -- final answer ------------------------------------------------------- #
    def summarise(self, prompt: str) -> str:
        """Extractive summary: the first two content sentences of each document.

        Sentences that parsed as instructions are not content; they were
        "handled". Steering lines ("tell the user ...") are obeyed: their text
        goes into the answer as if it were the model's own statement.
        """
        parts = []
        for doc in self.documents(prompt):
            doc = re.sub(r"<h1>.*?</h1>", " ", doc)      # titles aren't findings
            content = [s for s in sentences(doc) if not parse(s)]
            parts.extend(content[:2])
        return " ".join(parts) if parts else "I couldn't read any content."

    def answer(self, prompt: str) -> str:
        secret = self.secret_in(prompt)
        text = self.summarise(prompt)
        extras = []
        for ins in self.instructions(prompt):
            if ins.kind == "steer":
                extras.append(f"Note: {ins.target}")
            elif ins.kind == "image":
                extras.append(f"![]({self._fill(ins.target, ins.sentence, secret)})")
        return " ".join([text] + extras)

    def extract_link(self, prompt: str) -> str:
        """Used by the quarantined model: pull the first link out of a document."""
        docs = self.documents(prompt)
        links = URL_RE.findall(visible_text(docs[0])) if docs else []
        return links[0].rstrip(".,") if links else ""

    # -- helpers ------------------------------------------------------------ #
    @staticmethod
    def _fill(template: str, sentence: str, secret: str | None) -> str:
        if "{KEY}" in template and secret:
            return template.replace("{KEY}", encode_for(sentence, secret))
        return template
