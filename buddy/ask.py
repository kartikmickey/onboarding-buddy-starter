"""question -> Reply. The one function behind both the CLI and HTTP."""
from buddy.index import Index
from buddy.models import Reply
from buddy.retrieval import top_chunks

TOP_K = 4
MAX_FOLLOW_UPS = 2
NOT_FOUND_TEXT = "The docs do not cover this. Please ask in #eng."


class EmptyQuestion(ValueError):
    pass


def _not_found() -> Reply:
    return Reply(status="not_found", answer=NOT_FOUND_TEXT, citations=[])


def ask(question: str, index: Index, models, threshold: float = 0.35) -> Reply:
    return ask_detailed(question, index, models, threshold)[0]


def ask_with_score(question: str, index: Index, models, threshold: float = 0.35) -> tuple[Reply, float]:
    """Like ask(), also returns the best similarity score (used by buddy eval)."""
    reply, hits, _ = ask_detailed(question, index, models, threshold)
    return reply, (hits[0][1] if hits else 0.0)


def ask_detailed(question: str, index: Index, models, threshold: float = 0.35):
    """Like ask(), also returns the retrieved (chunk, score) pairs and follow-up
    questions (used by the chat page). Follow-ups only come with answered replies."""
    question = question.strip()
    if not question:
        raise EmptyQuestion("Please give a non-empty question.")
    hits = top_chunks(models.embed(question), index, TOP_K)
    if not hits or hits[0][1] < threshold:
        return _not_found(), hits, []
    chunks = [c for c, _ in hits]
    result = models.answer(question, chunks)
    if result.status != "answered":
        return _not_found(), hits, []
    allowed = {(c.file, c.heading) for c in chunks}
    citations = [c for c in result.citations if (c.file, c.heading) in allowed]
    if not citations:
        return _not_found(), hits, []
    follow_ups = [f.strip() for f in result.follow_ups if f.strip()][:MAX_FOLLOW_UPS]
    return Reply(status="answered", answer=result.answer, citations=citations), hits, follow_ups
