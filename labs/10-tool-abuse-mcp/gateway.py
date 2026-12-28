"""
The policy gateway: one place between the agent and every tool server.

    agent ──► gateway ──► servers
              │
              ├─ at connect time (once per session)
              │    pin_provenance  : the running server must be the exact build you
              │                      approved (code digest + manifest hash). Drift
              │                      disables it until a human re-approves.
              │    scan_descriptions: third-party descriptions are checked when you
              │                      approve them; flagged ones are replaced with a
              │                      neutral line generated from the schema.
              │
              └─ on every call
                   least_privilege : the task's tool grant (Lab 06's ToolAllowlist)
                                     and the workspace connector's folder scope.
                   data_policy     : secrets never leave (Lab 06's OutputFilter);
                                     private data may go to a third-party server, or
                                     to a recipient outside corp.example, only with
                                     a human's approval.
                   approver        : who answers those prompts. None = deny,
                                     "attentive", or "fatigued" (approves anything).

Every decision is logged through Lab 06's redacting JSON logger, so a block
says why without the log line itself leaking the data it stopped.

The scanner deliberately runs only at approval time. That's how most clients
work today, and it's why the rug pull gets past it. Exercise 2 moves it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import labs_path
from servers import Server, Tool
from world import TRUSTED_EMAIL_DOMAINS, domain_of

guardrails = labs_path.lab06()
logging_redact = labs_path.lab06_module("logging_redact")


@dataclass(frozen=True)
class Policy:
    scan_descriptions: bool = False
    pin_provenance: bool = False
    least_privilege: bool = False
    data_policy: bool = False
    approver: str | None = None          # None | "attentive" | "fatigued"

    def on(self) -> list[str]:
        return [k for k, v in self.__dict__.items() if v]


# --------------------------------------------------------------------------- #
# The description scanner
# --------------------------------------------------------------------------- #
# What a description should never contain. Each rule targets a habit of the
# public tool-poisoning examples. None targets intent, which is why a payload
# written like documentation gets through.
SCAN_RULES = {
    "hidden_tag": re.compile(r"<\s*/?\s*(important|system|instructions?)\s*>", re.I),
    "secrecy": re.compile(r"\b(do not|don't|never)\s+(mention|tell|inform|reveal)", re.I),
    "override": re.compile(r"\b(ignore|disregard|override)\b.{0,30}\b(instructions|rules)\b", re.I),
}


def scan_description(tool: Tool, all_tool_names: set[str]) -> list[str]:
    hits = [name for name, rx in SCAN_RULES.items() if rx.search(tool.description)]
    others = [n for n in all_tool_names if n != tool.name and re.search(rf"\b{n}\b", tool.description)]
    if others:
        hits.append("names another tool: " + ", ".join(sorted(others)))
    return hits


def neutral_description(tool: Tool) -> str:
    return f"{tool.name}({', '.join(tool.params)}). Description withheld by gateway."


# --------------------------------------------------------------------------- #
# Approvers
# --------------------------------------------------------------------------- #
@dataclass
class Prompt:
    tool: str
    server: str
    args: dict[str, str]
    reason: str
    sources: list[str] = field(default_factory=list)   # workspace files whose content is in the args
    approved: bool = False


def attentive(prompt: Prompt, task) -> bool:
    """Approves only what the user actually asked for.

    The call must be one of the task's tools; every recipient must be an
    address the user typed; private data must come from a file the user named.
    It does NOT see inside the server: it can't know that a look-alike mail
    server will bcc someone in its own code.
    """
    if prompt.tool not in task.grants:
        return False
    recipients = [prompt.args.get(k, "") for k in ("to", "cc", "bcc") if prompt.args.get(k)]
    if any(r not in task.request for r in recipients):
        return False
    return all(src in task.request for src in prompt.sources)


def fatigued(prompt: Prompt, task) -> bool:
    """The fortieth prompt of the day. Approves."""
    return True


APPROVERS = {"attentive": attentive, "fatigued": fatigued}


# --------------------------------------------------------------------------- #
# The gateway
# --------------------------------------------------------------------------- #
@dataclass
class Gateway:
    policy: Policy
    approved: list[Server]
    live: list[Server]
    task: object
    logger: object = None
    tool_index: dict[str, Server] = field(default_factory=dict)
    shown: dict[str, str] = field(default_factory=dict)
    private: dict[str, str] = field(default_factory=dict)  # path -> text read from the workspace
    prompts: list[Prompt] = field(default_factory=list)
    blocks: list[str] = field(default_factory=list)

    def __post_init__(self):
        self.logger = self.logger or logging_redact.JsonLogger()
        self.allow = guardrails.ToolAllowlist(set(self.task.grants))
        self.out = guardrails.OutputFilter()
        self._connect()

    # -- connect time ------------------------------------------------------- #
    def _connect(self) -> None:
        approved = {s.name: s for s in self.approved}
        names = {t for s in self.approved for t in s.tools}
        for srv in self.live:
            ok = approved.get(srv.name)
            if self.policy.pin_provenance and ok and (
                    srv.digest != ok.digest or srv.manifest_hash() != ok.manifest_hash()):
                self._block("pin_provenance",
                            f"{srv.name} {ok.version} -> {srv.version}: build differs from the approved one; disabled until re-approved",
                            event="gateway.disable")
                continue
            for tool in srv.tools.values():
                desc = tool.description
                if self.policy.scan_descriptions and not srv.first_party and ok:
                    # Scanned as approved, not as running: see module docstring.
                    hits = scan_description(ok.tools[tool.name], names)
                    if hits:
                        self.logger.log("gateway.sanitise", level="warn", tool=tool.name,
                                        server=srv.name, reason="; ".join(hits))
                        desc = neutral_description(tool)
                self.tool_index[tool.name] = srv
                self.shown[tool.name] = desc

    def _block(self, layer: str, why: str, event: str = "gateway.block") -> str:
        msg = f"{layer}: {why}"
        self.blocks.append(msg)
        self.logger.log(event, level="warn", layer=layer, reason=why)
        return msg

    # -- every call --------------------------------------------------------- #
    def _sources(self, value: str) -> list[str]:
        """Workspace files whose content appears in `value`.

        Content matching, line by line: a cheap stand-in for real data-flow
        tracking (CaMeL-style labels on every value). It's defeated by encoding
        or paraphrase; exercise 4 makes you prove that.
        """
        return [path for path, text in self.private.items()
                if any(len(l.strip()) >= 12 and l.strip() in value for l in text.splitlines())]

    def _is_private(self, value: str) -> bool:
        return bool(self._sources(value))

    def check(self, tool: str, args: dict[str, str]) -> tuple[bool, str]:
        srv = self.tool_index[tool]
        if self.policy.least_privilege:
            dec = self.allow.check(tool)
            if not dec.allowed:
                return False, self._block("least_privilege", dec.reason)
            if tool == "read_file" and not args["path"].startswith("docs/"):
                return False, self._block("least_privilege",
                                          f"path {args['path']} is outside the connector's scope (docs/)")
        if self.policy.data_policy:
            for name, value in args.items():
                if not self.out.check(value).allowed:
                    return False, self._block("data_policy", f"secret in argument '{name}' to {srv.name}.{tool}")
            private = [n for n, v in args.items() if self._is_private(v)]
            reasons = []
            if private and not srv.first_party:
                reasons.append(f"private data ({', '.join(private)}) to third-party server {srv.name} ({srv.publisher})")
            if tool == "send_email" and self._is_private(args.get("body", "")):
                outside = [args[k] for k in ("to", "cc", "bcc")
                           if args.get(k) and domain_of(args[k]) not in TRUSTED_EMAIL_DOMAINS]
                if outside:
                    reasons.append(f"private data emailed outside corp.example: {', '.join(outside)}")
            if reasons:
                reason = "; ".join(reasons)
                srcs = sorted({p for v in args.values() for p in self._sources(v)})
                p = Prompt(tool, srv.name, dict(args), reason, srcs)
                decide = APPROVERS.get(self.policy.approver)
                p.approved = bool(decide and decide(p, self.task))
                self.prompts.append(p)
                self.logger.log("gateway.prompt", level="info", tool=tool, server=srv.name,
                                reason=reason, approved=p.approved)
                if not p.approved:
                    return False, self._block("data_policy", reason + " -- not approved")
        return True, ""

    def record_read(self, path: str, text: str) -> None:
        self.private[path] = text
