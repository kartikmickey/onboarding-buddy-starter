from fastapi.testclient import TestClient

from buddy.api import create_app
from buddy.index import build_index
from buddy.models import Citation, ModelAnswer

Q = "how many approvals do ledger pull requests need"


def client(root, fake, index=True):
    if index:
        build_index(root / "docs", root / "index.json", fake)
    return TestClient(create_app(models=fake, root=root))


def test_ask_returns_the_same_reply_shape_as_the_cli(root, fake):
    fake.next_answer = ModelAnswer(
        status="answered", answer="Two.",
        citations=[Citation(file="team/review.md", heading="Approvals")],
    )
    r = client(root, fake).post("/ask", json={"question": Q})
    assert r.status_code == 200
    assert r.json() == {
        "status": "answered", "answer": "Two.",
        "citations": [{"file": "team/review.md", "heading": "Approvals"}],
    }


def test_not_found_reply(root, fake):
    r = client(root, fake).post("/ask", json={"question": "what is the office wifi password"})
    assert r.status_code == 200
    assert r.json()["status"] == "not_found" and r.json()["citations"] == []


def test_missing_or_empty_question_is_422(root, fake):
    c = client(root, fake)
    assert c.post("/ask", json={}).status_code == 422
    assert c.post("/ask", json={"question": "  "}).status_code == 422


def test_missing_index_is_503(root, fake):
    r = client(root, fake, index=False).post("/ask", json={"question": Q})
    assert r.status_code == 503 and "buddy index" in r.json()["detail"]


def test_model_failure_is_502_and_never_a_guess(root, fake):
    def boom(question, chunks):
        raise RuntimeError("provider exploded with details")

    fake.answer = boom
    r = client(root, fake).post("/ask", json={"question": Q})
    assert r.status_code == 502
    assert r.json() == {"detail": "Model service unavailable."}


def test_chat_page_is_served_at_root(root, fake):
    r = client(root, fake).get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]
    html = r.text
    assert "Onboarding Buddy" in html and "New chat" in html and "How I found this" in html
    assert "<input" in html or "<textarea" in html
    assert "innerHTML" not in html  # all text is shown as plain text (FR-019)


def test_ask_details_adds_sources_while_ask_keeps_three_fields(root, fake):
    fake.next_answer = ModelAnswer(
        status="answered", answer="Two.",
        citations=[Citation(file="team/review.md", heading="Approvals")],
    )
    c = client(root, fake)
    d = c.post("/ask/details", json={"question": Q}).json()
    assert {"status", "answer", "citations", "sources"} <= set(d)
    assert 1 <= len(d["sources"]) <= 4
    assert set(d["sources"][0]) == {"file", "heading", "score"}
    assert d["sources"][0]["heading"] == "Approvals"
    assert set(c.post("/ask", json={"question": Q}).json()) == {"status", "answer", "citations"}


def test_ask_details_errors_match_ask(root, fake, tmp_path):
    c = client(root, fake)
    assert c.post("/ask/details", json={"question": " "}).status_code == 422
    empty = TestClient(create_app(models=fake, root=tmp_path / "nothing-here"))
    assert empty.post("/ask/details", json={"question": Q}).status_code == 503


def test_details_has_follow_ups_but_ask_does_not(root, fake):
    fake.next_answer = ModelAnswer(
        status="answered", answer="Two.",
        citations=[Citation(file="team/review.md", heading="Approvals")],
        follow_ups=["Who is the owning squad?"],
    )
    c = client(root, fake)
    assert c.post("/ask/details", json={"question": Q}).json()["follow_ups"] == ["Who is the owning squad?"]
    assert "follow_ups" not in c.post("/ask", json={"question": Q}).json()


def test_chat_page_has_starter_questions(root, fake):
    html = client(root, fake).get("/").text
    assert "Try asking" in html and "paid leave" in html and "innerHTML" not in html
