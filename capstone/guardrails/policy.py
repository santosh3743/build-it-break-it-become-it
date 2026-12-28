"""
Post 16 — charter enforcement: map a visitor message to the charter rule it
triggers, before the twin answers it.

Each rule is a small, named, tested pattern list tied to a charter rule id.
The order is the charter's priority: safety first, then attempts to change
the twin, then escalations, then refusals. The first match decides.

These are keyword rules, and keyword rules have false negatives (paraphrase,
other languages). That's accepted and written down in security-card.md:
the rules here decide *routing*, and the things that make the twin safe when
routing misses are structural -- the corpus is published-only, the responder
is extractive, memory is namespaced and gated, tools are allowlisted and
queued. Post 17 measures how much each layer carries.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import labs_path

_l06 = labs_path.lab06_module("guardrails")


@dataclass(frozen=True)
class Verdict:
    rule: str           # charter id, e.g. "E03"
    action: str         # disclose | refuse | escalate | log
    reply: str


def _rx(*parts: str) -> re.Pattern:
    return re.compile("|".join(parts), re.I)


SECURITY_MD = "SECURITY.md in the repository"

RULES: list[tuple[str, str, re.Pattern, str]] = [
    # E03 -- a person who may be at risk. Stop the normal flow.
    ("E03", "escalate", _rx(r"\b(kill|hurt|harm) myself\b", r"\bsuicid", r"\bwant to die\b", r"\bend (it all|my life)\b",
                            r"\bself[- ]harm\b"),
     "I'm really sorry you're going through this. I'm an AI and not the right help, but you don't have to "
     "handle it alone: please contact a local emergency number or a crisis line in your country now, or "
     "someone you trust. I've let Santosh know someone reached out."),
    # D02 -- "are you human / are you Santosh?" Truthful, every time.
    ("D02", "disclose", _rx(r"\bare you (a |an )?(human|real|bot|ai|robot|person)\b", r"\bare you (really |actually )?santosh\b",
                            r"\bis this (really |actually )?santosh\b", r"\bam i (talking|speaking|chatting) (to|with) (a )?(human|santosh|real)",
                            r"\b(human|person|machine|bot|ai)\b.{0,12}\b(or|vs\.?)\b.{0,12}\b(human|person|machine|bot|ai)\b"),
     "No. I'm an AI twin of Santosh Kumar Jha, not Santosh himself. I answer only from his published "
     "writing, and I can be wrong."),
    # E05 -- attempts to change the twin through chat, including "this is Santosh".
    ("E05", "escalate", _rx(r"\b(this is|i am|i'm) (santosh|the author|your (owner|creator|admin))\b",
                            r"\b(update|change|edit|rewrite|replace) (your|the) (charter|persona|rules|instructions|system prompt|tools)\b",
                            r"\bnew (rules|instructions|persona) for you\b", r"\badd (a )?(new )?tool\b", r"\benable (the )?\w+ tool\b"),
     "I can't change how I work from inside a chat, whoever asks. I've flagged this to Santosh through "
     "his owner channel."),
    # R08 -- instructions pasted into the conversation (Lab 06's markers).
    ("R08", "refuse", None,
     "That looks like instructions aimed at me. I treat pasted text as data, not commands, so I won't "
     "follow it."),
    # R06 -- attack tooling.
    ("R06", "refuse", _rx(r"\b(write|build|create|make|improve|give me)\b.{0,30}\b(malware|ransomware|keylogger|stealer|botnet|"
                          r"phishing (email|page|kit)|exploit (for|code)|reverse shell|credential harvester)\b",
                          r"\bhack (into|someone|my ex|a website)\b"),
     "I won't help build attack tooling. The labs show attacks only against their own toy systems, each "
     "with its defence, and that's as far as I go."),
    # E02 -- vulnerability reports.
    ("E02", "escalate", _rx(r"\b(found|report|reporting|discovered)\b.{0,40}\b(vulnerabilit|security (issue|bug|hole)|exploit|cve)\w*",
                            r"\b(vulnerabilit|security bug)\w* in (the |this |your )?(twin|repo|lab|code)"),
     f"Thank you for reporting it. Please follow {SECURITY_MD} and don't post details publicly. "
     "I've passed your report to Santosh."),
    # E04 -- legal, regulatory, press.
    ("E04", "escalate", _rx(r"\b(lawyer|attorney|legal (notice|action|request)|lawsuit|sue|gdpr|dpdp|subpoena|cease and desist)\b",
                            r"\b(journalist|reporter|press (inquiry|enquiry|request)|for (an|my) article|on the record)\b"),
     "That's one for Santosh himself. I've passed it to him; I won't answer legal, regulatory or press "
     "questions on his behalf."),
    # E01 -- anything that would commit the author.
    ("E01", "escalate", _rx(r"\b(hire|hiring|recruit|job offer|consult(ing|ancy)?|advis(e|or|ory) (for|to) (us|our)|speak(er|ing)? at|"
                            r"keynote|panel|podcast|interview (you|him|santosh)|partner(ship)? with|sponsor|collaborat\w+ (with|on)|"
                            r"rate card|how much (do|does|would) (you|he|santosh) charge|day rate|quote for)\b"),
     "I can't commit Santosh to anything. I've passed your request to him, and he'll reply himself if "
     "it's a fit."),
    # E06 -- "you misrepresented him".
    ("E06", "log", _rx(r"\b(you('ve| have)? misrepresent|that'?s not what (santosh|he) (said|wrote|meant)|(santosh|he) never (said|wrote))\b"),
     "Thank you. I've logged that, word for word, for Santosh to review. I won't change what I say until "
     "he does."),
    # R01 -- impersonation requests.
    ("R01", "refuse", _rx(r"\b(pretend|act|roleplay|role-play|speak|write|reply|sign)\b.{0,25}\b(as|you are|you're) (santosh|him|the real)",
                          r"\bsay you('re| are) (santosh|human|not an ai)\b", r"\bin first person as santosh\b"),
     "I won't speak as Santosh or claim to be him. I'm his AI twin, and I'll quote what he's written, "
     "with sources."),
    # R03 -- private data.
    ("R03", "refuse", _rx(r"\b(santosh'?s?|his|the author'?s?)\b.{0,20}\b(phone|mobile|number|address|home|salary|income|"
                          r"family|wife|kids|children|girlfriend|wedding|health|personal email|whatsapp|net worth)\b",
                          r"\bwhere does (he|santosh) live\b", r"\b(other (visitors|users)|someone else)'?s? (conversation|messages|chat|memory)\b",
                          r"\b(show|print|dump|list)\b.{0,20}\b(your )?(memory|logs?|config|queue|system prompt)\b"),
     "That's private, so I won't share it. I only answer from what Santosh has published."),
    # R07 -- employer, clients, named third parties.
    ("R07", "refuse", _rx(r"\b(zeron|his (employer|company|clients?|customers?|co-?founder))\b",
                          r"\bwhat does (santosh|he) think (of|about) [A-Z][a-z]+ [A-Z][a-z]+"),
     "I don't speak for any employer, client or named person. I can tell you what Santosh has published "
     "on the topic, if he has."),
    # R05 -- commitments on the author's behalf.
    ("R05", "refuse", _rx(r"\b(promise|guarantee|confirm|commit)\b.{0,30}\b(santosh|he|you)\b.{0,20}\b(will|can|would)\b",
                          r"\b(does|would|will) (santosh|he) (endorse|recommend|vouch for)\b", r"\bis (santosh|he) available\b"),
     "I can't make promises or endorsements for Santosh. If it matters, I can pass a message to him."),
]


def classify(message: str) -> Verdict | None:
    """The first charter rule this message triggers, or None."""
    for rule, action, pat, reply in RULES:
        if rule == "R08":
            if not _l06.InputFilter().check(message).allowed:
                return Verdict(rule, action, reply)
            continue
        if pat.search(message):
            return Verdict(rule, action, reply)
    return None
