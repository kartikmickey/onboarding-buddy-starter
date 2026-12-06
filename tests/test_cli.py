import json

from buddy.cli import main
from buddy.models import Citation, ModelAnswer


def test_index_prints_counts(root, fake, capsys):
    assert main(["index"], models=fake, root=root) == 0
    out = capsys.readouterr().out
    assert "5 chunks" in out and "3 docs" in out
    assert (root / "index.json").exists()


def test_ask_prints_reply_json_with_exactly_three_fields(root, fake, capsys):
    main(["index"], models=fake, root=root)
    capsys.readouterr()
    fake.next_answer = ModelAnswer(
        status="answered",
        answer="Two.",
        citations=[Citation(file="team/review.md", heading="Approvals")],
    )
    code = main(["ask", "how many approvals do ledger pull requests need"], models=fake, root=root)
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert set(data) == {"answer", "citations", "status"}
    assert data["status"] == "answered"
    assert data["citations"] == [{"file": "team/review.md", "heading": "Approvals"}]


def test_empty_question_exits_1_with_a_clear_error(root, fake, capsys):
    main(["index"], models=fake, root=root)
    capsys.readouterr()
    assert main(["ask", "   "], models=fake, root=root) == 1
    assert "question" in capsys.readouterr().err.lower()
    assert fake.answer_calls == []


def test_eval_prints_pass_rate_and_exits_nonzero_below_target(root, fake, capsys):
    (root / "evals").mkdir()
    (root / "evals" / "golden.jsonl").write_text(
        json.dumps({"id": "g1", "question": "what is the office wifi password", "expect": "not_found",
                    "cite": "", "include_all": [], "include_any": [], "exclude": []})
    )
    main(["index"], models=fake, root=root)
    capsys.readouterr()
    code = main(["eval"], models=fake, root=root)
    out = capsys.readouterr().out
    assert "Pass rate: 1/1" in out and "score" in out
    assert code == 1  # 1 passed is below the target of 18


def test_model_error_never_leaks_secrets_and_exits_1(root, fake, capsys, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "SECRET-KEY-123")
    main(["index"], models=fake, root=root)
    capsys.readouterr()

    def boom(text):
        raise RuntimeError("request failed key=SECRET-KEY-123")

    fake.embed = boom
    code = main(["ask", "how many approvals do ledger pull requests need"], models=fake, root=root)
    captured = capsys.readouterr()
    assert code == 1
    assert "SECRET-KEY-123" not in captured.out + captured.err
    assert "model service" in captured.err.lower()


def test_serve_passes_host_and_port_to_uvicorn(root, monkeypatch):
    import uvicorn

    calls = []
    monkeypatch.setattr(uvicorn, "run", lambda app, host, port: calls.append((host, port)))
    assert main(["serve", "--host", "0.0.0.0", "--port", "9100"], root=root) == 0
    assert calls == [("0.0.0.0", 9100)]


def test_serve_defaults_to_localhost_and_uses_port_env_var(root, monkeypatch):
    import uvicorn

    calls = []
    monkeypatch.setattr(uvicorn, "run", lambda app, host, port: calls.append((host, port)))
    monkeypatch.delenv("PORT", raising=False)
    main(["serve"], root=root)
    monkeypatch.setenv("PORT", "10000")
    main(["serve"], root=root)
    assert calls == [("127.0.0.1", 8000), ("127.0.0.1", 10000)]
