# Quickstart: validating Onboarding Buddy

## Prerequisites
- Python 3.12 and uv installed.
- A `.env` created from `.env.example` with your `GEMINI_API_KEY` from Google AI Studio (never commit it).
- The chat and embedding model ids in `.env.example` available on your key's free tier.

## 1. Offline checks (free)
```bash
uv sync
uv run pytest -q
```
Expected: all tests pass with no network calls.

## 2. Build the index (calls Gemini, run once)
```bash
uv run buddy index
```
Expected: a count of docs and chunks; `index.json` appears.

## 3. Ask questions (calls Gemini)
```bash
uv run buddy ask "How many approvals does a pull request to the ledger repo need?"
uv run buddy ask "What is the office Wi-Fi password?"
```
Expected: the first returns `answered` and cites `engineering/code-review.md`; the second returns `not_found` with no citations and mentions #eng. See [contracts/cli.md](contracts/cli.md).

## 4. Trap checks
```bash
uv run buddy ask "Which days and times can I deploy to production?"
uv run buddy ask "Can I get access to the production database to debug a bug?"
```
Expected: the first matches `deploy/deploy.md` and has no 21:00; the second mentions break-glass and never says to self-approve.

## 5. HTTP
```bash
uv run buddy serve
curl -s localhost:8000/ask -H 'content-type: application/json' -d '{"question":"How many days of paid leave do I get?"}'
```
Expected: the same JSON shape as the CLI; see [contracts/http-api.md](contracts/http-api.md).

## 6. Evaluation (calls Gemini, run once)
```bash
uv run buddy eval
```
Expected: `Pass rate: N/20` with N at least 18 and a list of any failures.
