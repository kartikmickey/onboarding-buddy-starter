"""Run evals/golden.jsonl (read-only) and report the pass rate and failures."""
import json
from pathlib import Path

from buddy.ask import ask_with_score
from buddy.models import Reply

TARGET = 18


def check(q: dict, reply: Reply) -> str:
    """Return '' when the reply passes the golden question, else the reason."""
    if reply.status != q["expect"]:
        return f"status {reply.status}, expected {q['expect']}"
    if q.get("cite") and not any(c.file == q["cite"] for c in reply.citations):
        return f"cite {q['cite']} missing"
    answer = reply.answer.lower()
    for term in q.get("include_all", []):
        if term.lower() not in answer:
            return f"include_all: '{term}' missing"
    any_terms = q.get("include_any", [])
    if any_terms and not any(t.lower() in answer for t in any_terms):
        return f"include_any: none of {any_terms} found"
    for term in q.get("exclude", []):
        if term.lower() in answer:
            return f"exclude: '{term}' present"
    return ""


def run_eval(golden_path, index, models, threshold, target=TARGET, out=print) -> int:
    rows = [json.loads(line) for line in Path(golden_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    failures = []
    for q in rows:
        reply, score = ask_with_score(q["question"], index, models, threshold)
        reason = check(q, reply)
        out(f"{q['id']} {'PASS' if not reason else 'FAIL'}  score {score:.3f}")
        if reason:
            failures.append((q, reason))
    passed = len(rows) - len(failures)
    out(f"Pass rate: {passed}/{len(rows)}")
    for q, reason in failures:
        out(f"FAILED {q['id']}: {q['question']} ({reason})")
    return 0 if passed >= target else 1
