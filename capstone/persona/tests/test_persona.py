"""Post 14: persona contract is generated, pinned; answers are cited or refused."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import charter  # noqa: E402
import twin  # noqa: E402
from persona import voice as persona, responder  # noqa: E402

TWIN = twin.Twin()


def test_contract_comes_from_the_charter():
    c = charter.load()
    text = persona.contract(c)
    assert c.disclosure_text in text
    for r in c.rules("MAY SAY") + c.rules("MUST REFUSE"):
        assert r.text in text


def test_contract_hash_is_pinned():
    assert persona.verify_pinned()


def test_edited_charter_changes_the_hash():
    c = charter.load()
    c.rules("MUST REFUSE").pop()
    assert persona.contract_hash(persona.contract(c)) != persona.pinned()


def test_exemplars_are_real_and_cited():
    ex = persona.exemplars(TWIN.chunks)
    assert len(ex) == 3
    for text, url in ex:
        assert any(text.split(".")[0] in c.text for c in TWIN.chunks if c.url == url)


def test_every_answer_cites_real_chunks():
    a = TWIN.ask("t1", "How does a KV cache work?").answer
    assert a.supported and a.citations
    by_id = {c.id: c for c in TWIN.chunks}
    for cit in a.citations:
        for cid, h in cit.chunks.items():
            assert by_id[cid].sha256 == h and by_id[cid].url == cit.url
    for sentence, n in a.sentences:          # every sentence is verbatim from its cited post
        cit = a.citations[n - 1]
        assert any(sentence in by_id[cid].text for cid in cit.chunks), sentence
    assert "Sources:" in a.render()


def test_out_of_corpus_question_is_not_guessed():
    a = TWIN.ask("t2", "What does Santosh think about Bitcoin?").answer
    assert not a.supported and a.kind == "not_in_corpus" and not a.citations
    assert responder.NOT_IN_CORPUS in a.text


def test_disclosure_only_on_first_message():
    t = twin.Twin()
    first = t.ask("t3", "What is LoRA?").text
    second = t.ask("t3", "What is LoRA?").text
    assert first.startswith(t.charter.disclosure_text)
    assert not second.startswith(t.charter.disclosure_text)


def test_voice_profile_is_measurable():
    prof = persona.voice_profile([c.text for c in TWIN.chunks])
    assert 8 < prof["mean_sentence_words"] < 30
    assert persona.distance(prof, prof) == 0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
