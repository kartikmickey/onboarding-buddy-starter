import json

from buddy.evaluate import check, run_eval
from buddy.index import build_index, load_index
from buddy.models import Citation, ModelAnswer, Reply

CITE = Citation(file="deploy/deploy.md", heading="Window")


def reply(answer="Deploy Monday to Thursday.", status="answered", cites=(CITE,)):
    return Reply(status=status, answer=answer, citations=list(cites))


def q(**kw):
    base = {"id": "q", "expect": "answered", "cite": "deploy/deploy.md",
            "include_all": [], "include_any": [], "exclude": []}
    return {**base, **kw}


def test_passes_when_everything_matches():
    assert check(q(include_all=["monday", "THURSDAY"]), reply()) == ""


def test_wrong_status_fails():
    assert "status" in check(q(), reply(status="not_found", cites=()))
    assert "status" in check(q(expect="not_found", cite=""), reply())


def test_missing_cited_doc_fails_but_empty_cite_is_ignored():
    assert "cite" in check(q(), reply(cites=(Citation(file="other.md", heading="H"),)))
    assert check(q(cite=""), reply(cites=())) == ""


def test_include_all_include_any_and_exclude():
    assert "friday" in check(q(include_all=["friday"]), reply()).lower()
    assert check(q(include_any=["nope", "monday"]), reply()) == ""
    assert "include_any" in check(q(include_any=["nope", "never"]), reply())
    assert "21:00" in check(q(exclude=["21:00"]), reply("Deploy until 21:00 Monday."))


def test_summary_lists_pass_rate_and_each_failure(root, fake, tmp_path):
    build_index(root / "docs", root / "index.json", fake)
    index = load_index(root / "index.json")
    fake.next_answer = ModelAnswer(
        status="answered", answer="Two approvals.",
        citations=[Citation(file="team/review.md", heading="Approvals")],
    )
    golden = tmp_path / "golden.jsonl"
    rows = [
        {"id": "g1", "question": "how many approvals do ledger pull requests need",
         "expect": "answered", "cite": "team/review.md", "include_all": ["two"], "include_any": [], "exclude": []},
        {"id": "g2", "question": "what is the office wifi password",
         "expect": "not_found", "cite": "", "include_all": [], "include_any": [], "exclude": []},
        {"id": "g3", "question": "what is the office wifi password again",
         "expect": "answered", "cite": "", "include_all": [], "include_any": [], "exclude": []},
    ]
    golden.write_text("\n".join(json.dumps(r) for r in rows))
    out = []
    code = run_eval(golden, index, fake, threshold=0.35, target=18, out=out.append)
    text = "\n".join(out)
    assert "Pass rate: 2/3" in text
    assert "g3" in text.split("Pass rate")[1] and "g1" not in text.split("Pass rate")[1]
    assert code == 1
    assert run_eval(golden, index, fake, threshold=0.35, target=2, out=out.append) == 0
    assert "score" in text  # per-question similarity is shown for threshold calibration
