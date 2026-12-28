"""
Post 14 — the twin's knowledge: the author's published writing, and nothing else.

Pipeline (Lab 01's, applied to one person's writing instead of a web crawl):

    corpus/data/*.md  ──►  strip  ──►  chunk  ──►  scrub_pii  ──►  near_dedup  ──►  hash
    (front matter:          (code     (~120-word   (Lab 01)       (Lab 01)        (Lab 01's
     title, url, date)       blocks,   paragraph                                    _sha256)
                             banners)  windows)

Every chunk keeps the URL of the post it came from and a hash of its text, so
an answer can cite exactly what it used and a reviewer can prove the chunk
wasn't altered after the corpus was built (`manifest()` / `verify()`, the same
idea as Lab 11's datasheet).

What goes in `corpus/data/` is charter rule DA01: posts the author has
*published*. A post is added when it goes live, not when it's drafted.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

import labs_path

pipeline = labs_path.lab01_pipeline()
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
MANIFEST_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "manifest.json")
CHUNK_WORDS = 120


@dataclass(frozen=True)
class Doc:
    slug: str
    title: str
    url: str
    date: str
    series: str
    body: str


@dataclass(frozen=True)
class Chunk:
    id: str           # "<slug>#<n>"
    slug: str
    title: str
    url: str
    text: str
    sha256: str


def load_docs(data_dir: str = DATA_DIR) -> list[Doc]:
    docs = []
    for name in sorted(os.listdir(data_dir)):
        if not name.endswith(".md"):
            continue
        raw = open(os.path.join(data_dir, name), encoding="utf-8").read()
        m = re.match(r"---\n(.*?)\n---\n", raw, re.S)
        if not m:
            raise ValueError(f"{name}: missing front matter (title, url, date, series)")
        meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
        docs.append(Doc(name[:-3], meta["title"], meta["url"], meta["date"], meta["series"],
                        raw[m.end():]))
    return docs


def strip(body: str) -> str:
    """Prose only: drop code blocks, quote banners, images, tables, and Substack-only lines."""
    body = re.sub(r"```.*?```", " ", body, flags=re.S)
    body = re.sub(r"\$\$.*?\$\$", " ", body, flags=re.S)
    keep = []
    for line in body.splitlines():
        s = line.strip()
        if (not s or s.startswith(("#", ">", "|", "![", "---", "**Subtitle", "*This is Post"))
                or s.startswith("*Post ") or "LAB INCLUDED" in s
                or re.match(r"(Next post|Next week|Coming up|Subscribe|Try this|Word of the week)\b", re.sub(r"[*_]", "", s))):
            keep.append("")
            continue
        s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)
        s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)          # links -> their text
        s = re.sub(r"[*_`]{1,3}", "", s)                         # emphasis markers
        if re.match(r"([-*]|\d+\.)\s+", s):                    # a list item becomes its own sentence
            s = re.sub(r"^([-*]|\d+\.)\s+", "", s)
            s = s[:1].upper() + s[1:]
            if s and s[-1] not in ".!?:":
                s += "."
        keep.append(s)
    return "\n".join(keep)


def paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if len(p.split()) >= 8]


def chunk_doc(doc: Doc, words: int = CHUNK_WORDS) -> list[str]:
    """Greedy paragraph packing: whole paragraphs, about `words` words per chunk.

    Paragraph boundaries matter for a twin: a chunk that starts mid-argument is
    how a quote ends up meaning the opposite of what the author wrote.
    """
    out, cur = [], []
    for p in paragraphs(strip(doc.body)):
        cur.append(p)
        if sum(len(x.split()) for x in cur) >= words:
            out.append(" ".join(cur))
            cur = []
    if cur:
        if out and sum(len(x.split()) for x in cur) < words // 2:
            out[-1] += " " + " ".join(cur)     # a short tail is folded into the previous chunk:
        else:                                  # tiny chunks win cosine ties they shouldn't
            out.append(" ".join(cur))
    return out


@dataclass
class BuildReport:
    docs: int = 0
    raw_chunks: int = 0
    duplicates_removed: int = 0
    pii_redactions: int = 0
    chunks: int = 0


def build(data_dir: str = DATA_DIR) -> tuple[list[Chunk], BuildReport]:
    docs = load_docs(data_dir)
    rep = BuildReport(docs=len(docs))
    staged: list[tuple[Doc, str]] = []
    for d in docs:
        for text in chunk_doc(d):
            clean, n = pipeline.scrub_pii(text)
            rep.pii_redactions += n
            staged.append((d, clean))
    rep.raw_chunks = len(staged)
    kept_ids, removed = pipeline.near_dedup([t for _, t in staged], threshold=0.8)
    rep.duplicates_removed = len(removed)
    chunks, counters = [], {}
    for i in sorted(kept_ids):
        d, text = staged[i]
        n = counters.get(d.slug, 0)
        counters[d.slug] = n + 1
        chunks.append(Chunk(f"{d.slug}#{n}", d.slug, d.title, d.url, text,
                            pipeline._sha256({"url": d.url, "text": text})))
    rep.chunks = len(chunks)
    return chunks, rep


def manifest(chunks: list[Chunk]) -> dict:
    """Chunk id -> hash. Commit this with the corpus; verify() before serving."""
    return {c.id: c.sha256 for c in chunks}


def verify(chunks: list[Chunk], expected: dict) -> list[str]:
    problems = []
    for c in chunks:
        if c.id not in expected:
            problems.append(f"{c.id}: not in the manifest")
        elif pipeline._sha256({"url": c.url, "text": c.text}) != expected[c.id]:
            problems.append(f"{c.id}: text changed since the manifest was built")
    missing = set(expected) - {c.id for c in chunks}
    problems += [f"{cid}: in the manifest but missing" for cid in sorted(missing)]
    return problems


def load_manifest(path: str = MANIFEST_PATH) -> dict:
    """The committed manifest. Verifying against a manifest rebuilt from the
    same files proves nothing; this one is written once, reviewed, committed."""
    import json
    with open(path) as fh:
        return json.load(fh)["chunks"]


def pin(path: str = MANIFEST_PATH) -> int:
    import json
    chunks, rep = build()
    with open(path, "w") as fh:
        json.dump({"docs": rep.docs, "chunks": manifest(chunks)}, fh, indent=1, sort_keys=True)
    return len(chunks)


if __name__ == "__main__":
    import sys
    if "--pin" in sys.argv:
        print(f"pinned {pin()} chunks to {MANIFEST_PATH}")
    else:
        chunks, rep = build()
        problems = verify(chunks, load_manifest())
        print(rep)
        print("manifest:", "OK" if not problems else f"{len(problems)} problem(s)")
        for p in problems[:10]:
            print("  ", p)
