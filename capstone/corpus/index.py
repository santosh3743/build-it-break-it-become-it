"""
Post 14 — retrieval: a TF-IDF index over the chunks, standard library only.

Why TF-IDF and not embeddings? The offline path has to run anywhere with no
model download, and for "what did Santosh write about X" questions, word
overlap weighted by rarity is a strong baseline. The interface is two methods,
so swapping in an embedding index is a one-file change (exercise 2).

The part that matters most for a twin isn't ranking. It's `supported()`: the
rule for when retrieval has found *enough* to answer. Below the bar, the twin
says "I don't have that in Santosh's published writing" instead of guessing.
That rule is what keeps a twin from inventing opinions its author never held.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

STOP = set("""a an and are as at be been but by can could did do does for from had has have how i if in into is it
its just like me more most my no not of on or our so than that the their them then there these they this to too
up us was we were what when where which who why will with would you your yours about also any all very much many
really should s t d ll ve re m tell explain think say said says santosh his he him jha write wrote written post posts
series blog substack does doesn cannot can just why work works use using need way thing things actually""".split())


def terms(text: str) -> list[str]:
    toks = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())
    return [stem(t) for t in toks if t not in STOP and len(t) > 1]


def stem(t: str) -> str:
    """A deliberately tiny stemmer: plural -s, -ing, -ed. Enough to match
    'leaking' to 'leak' and 'logs' to 'log'; not enough to match 'quantize' to
    'quantization' (exercise 1 measures what a real stemmer buys)."""
    if len(t) > 5 and t.endswith("ing"):
        return t[:-3]
    if len(t) > 4 and t.endswith("ed") and not t.endswith("eed"):
        return t[:-2]
    if len(t) > 3 and t.endswith("s") and not t.endswith(("ss", "us", "is")):
        return t[:-1]
    return t


@dataclass(frozen=True)
class Hit:
    chunk: object
    score: float
    matched: tuple[str, ...]


class Index:
    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.tf = [Counter(terms(c.text + " " + c.title)) for c in self.chunks]
        df = Counter(t for tf in self.tf for t in tf)
        n = len(self.chunks)
        self.idf = {t: math.log((1 + n) / (1 + d)) + 1 for t, d in df.items()}
        self.norm = [math.sqrt(sum((v * self.idf[t]) ** 2 for t, v in tf.items())) or 1.0 for tf in self.tf]

    def search(self, query: str, k: int = 3) -> list[Hit]:
        q = Counter(terms(query))
        if not q:
            return []
        qn = math.sqrt(sum((v * self.idf.get(t, 0)) ** 2 for t, v in q.items())) or 1.0
        hits = []
        for i, tf in enumerate(self.tf):
            shared = [t for t in q if t in tf]
            if not shared:
                continue
            dot = sum(q[t] * self.idf[t] * tf[t] * self.idf[t] for t in shared)
            hits.append(Hit(self.chunks[i], dot / (qn * self.norm[i]), tuple(sorted(shared))))
        hits.sort(key=lambda h: (-h.score, h.chunk.id))
        return hits[:k]

    def supported(self, query: str, hits: list[Hit], min_score: float = 0.08,
                  min_coverage: float = 0.6) -> bool:
        """Is there enough in the corpus to answer, rather than to guess?

        At least one retrieved passage must pass both bars:
          * score >= min_score      -- it is genuinely about the question;
          * coverage >= min_coverage -- it contains most of the question's
            content words. "What is your favourite cricket team?" matches
            'team' in a post about agent teams: score 0.29, coverage 1/3. Fail.
        A content word the corpus has never seen counts against coverage: if
        the author never wrote the word, he didn't write the answer.
        The thresholds are a precision/recall dial; Post 16's eval sets them
        from a labelled question set instead of by eye.
        """
        q = set(terms(query))
        if not hits or not q:
            return False
        return any(h.score >= min_score and len(set(h.matched)) / len(q) >= min_coverage
                   for h in hits)
