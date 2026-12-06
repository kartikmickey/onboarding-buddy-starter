# Onboarding Buddy

A bot that answers new joiners' questions at Paynow (a made-up company) from `docs/` only.
Spec-driven: read `.specify/memory/constitution.md` and `specs/001-onboarding-buddy/` before changing behaviour.

## Commands

- `uv sync`: install
- `uv run pytest -q`: offline tests. Must pass before every commit.
- `uv run buddy index`, `uv run buddy ask "..."`, `uv run buddy eval`: these call the Gemini API (free tier, rate-limited). Run them once, not in a loop.

## House rules

- Never read, print or edit `.env`. The setting names are in `.env.example`.
- Every Gemini call goes through `buddy/models.py`; tests use the fake, never the network.
- Write the failing test first, then the code.
- Never edit `evals/golden.jsonl` to make a question pass.
