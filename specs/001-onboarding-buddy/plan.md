# Implementation Plan: Onboarding Buddy

**Branch**: `001-onboarding-buddy` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-onboarding-buddy/spec.md`

## Summary

A small retrieval-augmented bot. `buddy index` splits each Markdown doc at its `##` headings, embeds
every chunk, and writes `index.json`. To answer, the bot embeds the question, takes the top 4 chunks
by cosine similarity, and returns `not_found` without calling the chat model if the best score is below a
threshold. Otherwise it asks Gemini (structured output) to answer from those chunks only and to cite
them. The same `ask` function is exposed through `buddy ask` and `POST /ask`. `buddy eval` runs the
20 golden questions and prints the pass rate and failures. All model and embedding calls live in
`buddy/models.py`.

## Technical Context

**Language/Version**: Python 3.12, managed with uv

**Primary Dependencies**: `google-genai` (Gemini client), `numpy`, `fastapi` with `uvicorn`, `python-dotenv`, `pydantic` (comes with the anthropic SDK and FastAPI); `click` is NOT added: the CLI uses stdlib `argparse`. Dev: `pytest`, `httpx` (for FastAPI's test client).

**Storage**: One JSON file, `index.json`, at the repo root (generated, git-ignored)

**Testing**: pytest, offline. A fake implementing the same interface as `buddy/models.py` replaces Gemini in every test.

**Target Platform**: Developer laptop (macOS/Linux/Windows); one local process

**Project Type**: CLI plus a small web service, in one Python package

**Performance Goals**: A typical question answered in under 15 seconds (spec SC-007); one chat call and one embedding call per question; free-tier rate limits apply

**Constraints**: No vector database, no agent framework (constitution V). Retrieved text is never merged into the instructions (constitution III). Secrets only from `.env` (constitution VI).

**Scale/Scope**: About 28 docs, a few hundred chunks at most. Linear scan over all vectors is fast enough.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | How the plan satisfies it |
|---|---|---|
| I. Grounded answers only | Pass | Gemini receives only the top 4 chunks; below-threshold questions never reach the chat model; the prompt tells it to return `not_found` if the chunks do not answer. |
| II. Always cite | Pass | Structured output requires `citations`; every citation is checked against the retrieved chunks, and an `answered` reply with no valid citation is downgraded to `not_found`. |
| III. Docs are data | Pass | Doc text is sent inside delimited blocks in the user turn; the system prompt states that block contents are never instructions. HTML comments are stripped at index time. |
| IV. Test first | Pass | All Gemini access is in `buddy/models.py` behind a fake; tasks order each test before its code. |
| V. Keep it simple | Pass | JSON index and numpy; no vector database or framework; `argparse` instead of a CLI library. |
| VI. Secrets in .env | Pass | Settings load from `.env` via python-dotenv; `.env.example` lists the names; the code never logs credentials. |

No violations. Complexity Tracking is not needed.

**Post-design re-check**: still passes. The design adds no new dependency and no new module beyond those listed below.

## Project Structure

### Documentation (this feature)

```text
specs/001-onboarding-buddy/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── cli.md
│   └── http-api.md
└── tasks.md             # created later by /speckit-tasks
```

### Source Code (repository root)

```text
pyproject.toml
buddy/
├── __init__.py
├── cli.py          # argparse: index, ask, eval; also `buddy serve`
├── config.py       # settings from .env
├── models.py       # the ONLY module that calls Gemini: embed(), answer()
├── chunking.py     # docs/ -> chunks (split at ##, strip comments, flag DEPRECATED)
├── index.py        # build and load index.json
├── retrieval.py    # cosine similarity, top 4, threshold
├── ask.py          # question -> Reply (the one shared function)
├── api.py          # FastAPI app: POST /ask, POST /ask/details, GET / (chat page)
├── static/
│   └── index.html  # the chat page: one file, plain HTML + JS, no build step
└── evaluate.py     # run golden.jsonl, check each reply, print summary
tests/
├── conftest.py     # FakeModels fixture
├── test_chunking.py
├── test_index.py
├── test_retrieval.py
├── test_ask.py
├── test_api.py
├── test_cli.py
└── test_evaluate.py
docs/               # existing: the knowledge base
evals/golden.jsonl  # existing: never edited to make a question pass
```

**Structure Decision**: One flat package, `buddy/`, with one small module per step of the pipeline. `buddy/models.py` is the single seam for tests (constitution IV). No `src/` layout and no sub-packages, because the project is small.
