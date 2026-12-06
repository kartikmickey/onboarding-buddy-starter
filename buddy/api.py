"""POST /ask: the same ask() as the CLI, over HTTP."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from buddy.ask import EmptyQuestion, ask_detailed
from buddy.config import load_settings
from buddy.index import IndexLoadError, load_index
from buddy.models import Reply

REPO_ROOT = Path(__file__).resolve().parent.parent


class AskRequest(BaseModel):
    question: str


class Source(BaseModel):
    file: str
    heading: str
    score: float


class DetailedReply(Reply):
    sources: list[Source]
    follow_ups: list[str]


def create_app(models=None, root=None) -> FastAPI:
    app = FastAPI(title="Onboarding Buddy")
    root = Path(root) if root else REPO_ROOT
    settings = load_settings({} if models else None)
    state = {"models": models}

    def run(body: AskRequest):
        try:
            index = load_index(root / "index.json")
        except IndexLoadError as e:
            raise HTTPException(status_code=503, detail=str(e))
        try:
            if state["models"] is None:
                from buddy.models import GeminiModels

                state["models"] = GeminiModels(settings)
            return ask_detailed(body.question, index, state["models"], settings.threshold)
        except EmptyQuestion as e:
            raise HTTPException(status_code=422, detail=str(e))
        except Exception:
            raise HTTPException(status_code=502, detail="Model service unavailable.")

    @app.post("/ask", response_model=Reply)
    def post_ask(body: AskRequest):
        return run(body)[0]

    @app.post("/ask/details", response_model=DetailedReply)
    def post_ask_details(body: AskRequest):
        reply, hits, follow_ups = run(body)
        sources = [Source(file=c.file, heading=c.heading, score=round(s, 3)) for c, s in hits]
        return DetailedReply(**reply.model_dump(), sources=sources, follow_ups=follow_ups)

    @app.get("/", response_class=HTMLResponse)
    def chat_page():
        return (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")

    return app
