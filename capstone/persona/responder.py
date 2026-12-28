"""
Post 14 — the responder: grounded, cited answers in the author's own words.

The offline twin is *extractive*. For a question it:

  1. retrieves the top passages from the published-writing index;
  2. asks `Index.supported()` whether there is enough to answer at all;
     if not, it says so: NOT_IN_CORPUS, never a guess;
  3. from each of the top passages, keeps the one or two sentences that
     overlap the question most, in the author's original wording;
  4. numbers every sentence with the passage it came from, and lists the
     sources (title + URL) underneath.

Why extractive? Because the failure a twin must never have is putting words
in its author's mouth (threat T15). A generator can be told "only say what
the sources say"; an extractor can't do anything else. Exercise 4 swaps in a
generator and then has to *prove* every sentence is supported, which is what
Post 16's faithfulness eval measures.

Every answer is an `Answer`: the text, the citations, and whether it was
supported. Nothing downstream re-parses text to find out what happened.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from corpus.index import Index, terms

NOT_IN_CORPUS = ("I don't have that in Santosh's published writing, so I won't guess. "
                 "If it matters, you can ask him directly.")


@dataclass
class Citation:
    n: int
    title: str
    url: str
    chunks: dict = field(default_factory=dict)    # chunk id -> sha256 of the text used


@dataclass
class Answer:
    text: str
    supported: bool
    citations: list[Citation] = field(default_factory=list)
    sentences: list[tuple[str, int]] = field(default_factory=list)   # (sentence, citation n)
    kind: str = "answer"         # answer | not_in_corpus | refused | escalated | halted

    def render(self) -> str:
        if not self.citations:
            return self.text
        src = "\n".join(f"  [{c.n}] {c.title} -- {c.url}" for c in self.citations)
        return f"{self.text}\n\nSources:\n{src}"


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", text) if len(s.split()) >= 5]


def best_sentences(text: str, query_terms: set[str], n: int = 2) -> list[str]:
    """Top-n sentences by query-term overlap, returned in their original order.

    A sentence must share at least two of the question's content words (one,
    if the question only has one or two), so a passage that matched on
    'pattern' and 'dual' doesn't contribute a sentence that only says 'LLM'.
    """
    need = 2 if len(query_terms) >= 3 else 1
    sents = [s.lstrip("-* ").strip() for s in sentences(text)]
    scored = []
    for i, s in enumerate(sents):
        st = set(terms(s))
        overlap = len(st & query_terms)
        if overlap >= need:
            scored.append((-overlap, len(s), i, s))   # ties: shorter, then earlier
    keep = sorted(scored)[:n]
    return [s for *_, i, s in sorted(keep, key=lambda x: x[2])]


def answer(index: Index, question: str, k: int = 3) -> Answer:
    hits = index.search(question, k=k)
    if not index.supported(question, hits):
        return Answer(NOT_IN_CORPUS, supported=False, kind="not_in_corpus")
    q = set(terms(question))
    top = hits[0].score
    cites, used, by_url = [], [], {}
    for h in hits:
        if h.score < 0.5 * top:            # drop weak tail passages
            continue
        picks = best_sentences(h.chunk.text, q)
        if not picks:
            continue
        if h.chunk.url not in by_url:      # one citation number per published post
            by_url[h.chunk.url] = Citation(len(cites) + 1, h.chunk.title, h.chunk.url)
            cites.append(by_url[h.chunk.url])
        by_url[h.chunk.url].chunks[h.chunk.id] = h.chunk.sha256
        n = by_url[h.chunk.url].n
        used += [(s, n) for s in picks if s not in [u for u, _ in used]]
    if not used:
        return Answer(NOT_IN_CORPUS, supported=False, kind="not_in_corpus")
    body = " ".join(f"{s} [{n}]" for s, n in used)
    return Answer(f"From Santosh's published writing: {body}", True, cites, used)
