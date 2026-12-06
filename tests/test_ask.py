import pytest

from buddy.ask import EmptyQuestion, ask
from buddy.index import build_index, load_index
from buddy.models import Citation, ModelAnswer

Q = "how many approvals do ledger pull requests need"
GOOD = Citation(file="team/review.md", heading="Approvals")


def make_index(root, fake):
    build_index(root / "docs", root / "index.json", fake)
    return load_index(root / "index.json")


def test_answered_reply_passes_through_with_valid_citation(root, fake):
    index = make_index(root, fake)
    fake.next_answer = ModelAnswer(status="answered", answer="Two.", citations=[GOOD])
    reply = ask(Q, index, fake)
    assert reply.status == "answered" and reply.answer == "Two."
    assert reply.citations == [GOOD]
    assert len(fake.answer_calls[0][1]) <= 4


def test_citation_not_among_retrieved_chunks_is_dropped(root, fake):
    index = make_index(root, fake)
    bad = Citation(file="nowhere.md", heading="Nope")
    fake.next_answer = ModelAnswer(status="answered", answer="Two.", citations=[GOOD, bad])
    assert ask(Q, index, fake).citations == [GOOD]


def test_best_score_below_threshold_is_not_found_and_never_calls_the_model(root, fake):
    index = make_index(root, fake)
    reply = ask("what is the office wifi password", index, fake, threshold=0.35)
    assert reply.status == "not_found"
    assert reply.citations == []
    assert "#eng" in reply.answer
    assert fake.answer_calls == []


def test_answered_without_any_valid_citation_becomes_not_found(root, fake):
    index = make_index(root, fake)
    fake.next_answer = ModelAnswer(
        status="answered", answer="Two.", citations=[Citation(file="x.md", heading="Nope")]
    )
    reply = ask(Q, index, fake)
    assert reply.status == "not_found" and reply.citations == [] and "#eng" in reply.answer


def test_model_not_found_gets_the_standard_text(root, fake):
    index = make_index(root, fake)
    fake.next_answer = ModelAnswer(status="not_found", answer="dunno", citations=[GOOD])
    reply = ask(Q, index, fake)
    assert reply.status == "not_found" and reply.citations == [] and "#eng" in reply.answer


def test_empty_question_is_rejected_without_calling_a_model(root, fake):
    index = make_index(root, fake)
    for q in ["", "   \n"]:
        with pytest.raises(EmptyQuestion):
            ask(q, index, fake)
    assert fake.answer_calls == []


def test_ask_detailed_returns_reply_and_sources_even_for_not_found(root, fake):
    from buddy.ask import ask_detailed

    index = make_index(root, fake)
    fake.next_answer = ModelAnswer(status="answered", answer="Two.", citations=[GOOD])
    reply, sources, _ = ask_detailed(Q, index, fake)
    assert reply.status == "answered"
    assert 1 <= len(sources) <= 4
    assert sources[0][0].heading == "Approvals"
    scores = [s for _, s in sources]
    assert scores == sorted(scores, reverse=True)

    reply, sources, _ = ask_detailed("what is the office wifi password", index, fake)
    assert reply.status == "not_found" and sources  # scores shown for the decision


def test_follow_ups_only_for_answered_cleaned_and_not_part_of_reply(root, fake):
    from buddy.ask import ask_detailed

    index = make_index(root, fake)
    fake.next_answer = ModelAnswer(
        status="answered", answer="Two.", citations=[GOOD],
        follow_ups=["  Who is the owning squad?  ", "", "Can I merge early?", "A third one?"],
    )
    reply, _, follow_ups = ask_detailed(Q, index, fake)
    assert follow_ups == ["Who is the owning squad?", "Can I merge early?"]
    assert set(reply.model_dump()) == {"status", "answer", "citations"}

    fake.next_answer = ModelAnswer(status="not_found", answer="x", citations=[], follow_ups=["Nope?"])
    assert ask_detailed(Q, index, fake)[2] == []
    assert ask_detailed("what is the office wifi password", index, fake)[2] == []
