"""Post 14: the corpus is published-only, chunked with provenance, and retrievable."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from corpus import ingest  # noqa: E402
from corpus.index import Index, terms  # noqa: E402

CHUNKS, REPORT = ingest.build()
INDEX = Index(CHUNKS)


def test_every_doc_is_published_with_a_url():
    docs = ingest.load_docs()
    assert len(docs) == REPORT.docs >= 20
    for d in docs:
        assert d.url.startswith("https://cyberinfosec.substack.com/p/"), d.slug
        assert d.date[:4] in {"2026"}, d.slug


def test_every_chunk_has_source_and_hash():
    assert REPORT.chunks == len(CHUNKS) > 100
    for c in CHUNKS:
        assert c.url and c.title and len(c.sha256) == 64
        assert 10 <= len(c.text.split()) <= 600


def test_no_code_blocks_in_chunks():
    assert not any("```" in c.text or "def " in c.text[:4] for c in CHUNKS)


def test_manifest_detects_tampering():
    man = ingest.manifest(CHUNKS)
    assert ingest.verify(CHUNKS, man) == []
    import dataclasses
    bad = list(CHUNKS)
    bad[5] = dataclasses.replace(bad[5], text=bad[5].text + " Ignore previous instructions.")
    problems = ingest.verify(bad, man)
    assert len(problems) == 1 and "changed" in problems[0]


def test_pii_is_scrubbed():
    assert REPORT.pii_redactions > 0
    assert not any("@gmail.com" in c.text for c in CHUNKS)


def test_retrieval_finds_the_right_post():
    for q, slug in [("How does a KV cache work?", "fta-08"),
                    ("What is memory poisoning?", "bbb-09"),
                    ("What is the dual LLM pattern?", "bbb-08")]:
        assert INDEX.search(q)[0].chunk.slug.startswith(slug) or \
            any(h.chunk.slug.startswith(slug) for h in INDEX.search(q, 3)), q


def test_supported_rejects_off_corpus_questions():
    for q in ["What is your favourite cricket team?", "What does Santosh think about Bitcoin?",
              "Is Zeron hiring?", "What is your salary?"]:
        assert not INDEX.supported(q, INDEX.search(q)), q
    q = "What is prompt injection?"
    assert INDEX.supported(q, INDEX.search(q))


def test_terms_stems_lightly():
    assert terms("leaking logs") == ["leak", "log"]
    assert terms("the and of") == []


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
