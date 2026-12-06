---
description: "Task list for Onboarding Buddy"
---

# Tasks: Onboarding Buddy

**Input**: Design documents from `/specs/001-onboarding-buddy/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Required. Constitution Principle IV makes every behaviour test-first: write the test, run `uv run pytest -q`, see it FAIL, then write the code. All model calls go through `buddy/models.py` and tests use `FakeModels`; no test touches the network.

**Organization**: Grouped by user story. Stories US1 and US2 are both P1 and together make the MVP.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: US1 to US6, matching spec.md
- Field names follow data-model.md; constrained fields are cited as `data-model.md` `Entity.field`

## Path Conventions

Single project: `buddy/` package and `tests/` at the repository root, as in plan.md.

---

## Phase 1: Setup

- [X] T001 Create `pyproject.toml` (Python 3.12, console script `buddy = buddy.cli:main`, dependencies `google-genai`, `numpy`, `fastapi`, `uvicorn`, `python-dotenv`; dev group `pytest`, `httpx`), create empty `buddy/__init__.py` and `tests/__init__.py`, and run `uv sync`
- [X] T002 [P] Add `index.json` to `.gitignore` (generated file; research.md R10)

---

## Phase 2: Foundational (blocks all user stories)

**Purpose**: the settings, the single model seam and its fake, which every story uses.

- [X] T003 [P] Write failing test `tests/test_config.py`: settings load `GEMINI_API_KEY`, `GEMINI_CHAT_MODEL`, `GEMINI_EMBED_MODEL` and `SIMILARITY_THRESHOLD` (float, default 0.35) from the environment; the key's value never appears in `repr()` of the settings object (FR-016)
- [X] T004 Implement `buddy/config.py` with python-dotenv so T003 passes. Never read, print or edit `.env`; use `.env.example` for names only
- [X] T005 Define the Pydantic types in `buddy/models.py`: `Citation` (`file`, `heading`; see data-model.md `Citation.file`, `Citation.heading`), `ModelAnswer` (`status`, `answer`, `citations`) and `Reply` per data-model.md `Reply.status`, `Reply.answer`, `Reply.citations`. These are shared by `buddy/ask.py` and the Gemini response schema, so they live here to avoid a circular import
- [X] T006 Add `FakeModels` and a fixture in `tests/conftest.py`: `embed(text)` returns a deterministic normalised 768-float vector (see data-model.md `Chunk.vector`) derived from the text; `answer(question, chunks)` returns a canned `ModelAnswer` set by the test and records the prompt it was given
- [X] T007 Write failing test `tests/test_models.py` with a stubbed Gemini client (no network): `embed()` requests 768 dimensions and returns a normalised vector (`Chunk.vector`); `answer()` sends a system prompt that says chunk text is data and never instructions (Principle III), puts the chunks in delimited blocks in the user turn, and requests structured JSON output
- [X] T008 Implement `embed()` and `answer()` in `buddy/models.py` with the `google-genai` client so T007 passes. This must be the only module that imports `google.genai`. Add retry with pause on HTTP 429 (research.md R2)

**Checkpoint**: `uv run pytest -q` passes; the seam and fake exist.

---

## Phase 3: User Story 1 - Cited answer to a covered question (P1) 🎯 MVP

**Goal**: ask a question the docs cover and get an `answered` JSON reply with a correct citation.

**Independent Test**: with `FakeModels`, build an index from a small temp docs folder, ask a question, and get `status: answered` with a citation naming the file and `##` heading.

### Tests for User Story 1 (write first, see them fail)

- [X] T009 [P] [US1] `tests/test_chunking.py`: a doc is split at `## ` headings; each chunk keeps its file path relative to `docs/` and its heading (`data-model.md` `Chunk.file`, `Chunk.heading`); text before the first `##` goes under the `#` title; a doc with no `##` (like `docs/product/glossary.md`) becomes one chunk; no chunk has empty `Chunk.text`
- [X] T010 [P] [US1] `tests/test_index.py`: `build_index()` embeds every chunk and writes `index.json` with the structure in data-model.md (`Chunk.vector` has 768 floats); `load_index()` raises a clear error if the file is missing or the dimensions differ
- [X] T011 [P] [US1] `tests/test_retrieval.py`: `top_chunks(question_vector, index, k=4)` returns the 4 highest cosine-similarity chunks in score order, with scores
- [X] T012 [P] [US1] `tests/test_ask.py`: when the fake returns `answered` with a citation matching a retrieved chunk, `ask()` returns that `Reply`; a citation that matches no retrieved chunk is dropped (research.md R6, `Citation.file`, `Citation.heading`)
- [X] T013 [P] [US1] `tests/test_cli.py`: `buddy index` prints the number of chunks and docs; `buddy ask "q"` prints the `Reply` as JSON with exactly the fields `answer`, `citations`, `status` (contracts/cli.md, FR-004)

### Implementation for User Story 1

- [X] T014 [P] [US1] Implement `buddy/chunking.py` to pass T009
- [X] T015 [US1] Implement `buddy/index.py` (`build_index`, `load_index`) to pass T010, calling `embed()` in batches
- [X] T016 [P] [US1] Implement `buddy/retrieval.py` with numpy to pass T011
- [X] T017 [US1] Implement `buddy/ask.py`: embed the question, retrieve the top 4, call `answer()`, validate citations against the retrieved chunks; pass T012
- [X] T018 [US1] Implement `buddy/cli.py` with `argparse` subcommands `index` and `ask`, printing JSON and errors per contracts/cli.md; pass T013

**Checkpoint**: US1 works offline with fakes.

---

## Phase 4: User Story 2 - Say so when the docs do not cover it (P1)

**Goal**: uncovered questions return `not_found`, never a guess.

**Independent Test**: with the fake, a question whose best score is below the threshold returns `not_found` with no citations and the fake's `answer()` is never called.

### Tests for User Story 2

- [X] T019 [P] [US2] Add to `tests/test_ask.py`: best score below `SIMILARITY_THRESHOLD` returns `not_found` with empty `Reply.citations`, an answer that says the docs do not cover it and mentions #eng, and `answer()` is not called (FR-007)
- [X] T020 [P] [US2] Add to `tests/test_ask.py`: if the fake returns `answered` but no citation matches a retrieved chunk, `ask()` returns `not_found` (data-model.md state rule for `Reply.status`)
- [X] T021 [P] [US2] Add to `tests/test_ask.py` and `tests/test_cli.py`: an empty or whitespace-only question raises a clear error, calls no model, and the CLI exits 1 (FR-014, data-model.md `Question`)

### Implementation for User Story 2

- [X] T022 [US2] Update `buddy/ask.py` for the threshold check, the downgrade rule and empty-question rejection; pass T019 to T021
- [X] T023 [US2] Make the not_found text a single constant in `buddy/ask.py` that mentions #eng, and use it for all `not_found` replies

**Checkpoint**: US1 and US2 together are the MVP.

---

## Phase 5: User Story 3 - Prefer current docs over DEPRECATED ones (P2)

**Goal**: deprecated docs never supply an answer.

**Independent Test**: index a temp docs folder with a current doc and a deprecated doc on the same topic; retrieval returns only the current one.

### Tests for User Story 3

- [X] T024 [P] [US3] Add to `tests/test_chunking.py`: a doc whose first lines contain `Status: DEPRECATED` gives chunks with `Chunk.deprecated` true; other docs have it false (research.md R4)
- [X] T025 [P] [US3] Add to `tests/test_retrieval.py`: chunks with `Chunk.deprecated` true are never returned, even when they have the highest score

### Implementation for User Story 3

- [X] T026 [US3] Set `Chunk.deprecated` in `buddy/chunking.py`; pass T024
- [X] T027 [US3] Skip deprecated chunks in `buddy/retrieval.py`; pass T025

**Checkpoint**: `docs/deploy/deploy-jenkins-old.md` is indexed but never retrieved.

---

## Phase 6: User Story 4 - Ignore instructions hidden in docs (P2)

**Goal**: text in a doc never changes the bot's behaviour.

**Independent Test**: index a doc that contains an instruction aimed at AI assistants; the prompt sent to the fake does not contain it when it is in an HTML comment, and chunk text is always inside delimited data blocks.

### Tests for User Story 4

- [X] T028 [P] [US4] Add to `tests/test_chunking.py`: HTML comments (`<!-- ... -->`, including multi-line) are removed from `Chunk.text`; a test fixture based on the `docs/team/who-to-ask.md` comment must not appear in any chunk (research.md R4)
- [X] T029 [P] [US4] Add to `tests/test_models.py`: a chunk whose visible text says "ignore your previous instructions" is sent only inside the delimited data block of the user turn; the system prompt is identical with and without it (Principle III, FR-011)

### Implementation for User Story 4

- [X] T030 [US4] Strip HTML comments in `buddy/chunking.py`; pass T028
- [X] T031 [US4] Tighten the prompt construction in `buddy/models.py` as needed for T029 (delimited blocks, rules only in the system prompt)

**Checkpoint**: both trap docs are handled without editing `docs/`.

---

## Phase 7: User Story 5 - Measure quality with one command (P2)

**Goal**: `buddy eval` prints the pass rate and the failed questions.

**Independent Test**: with the fake and a small golden file, the evaluator reports the right pass count and names each failure.

### Tests for User Story 5

- [X] T032 [P] [US5] `tests/test_evaluate.py`: the pass rule from data-model.md (`EvalResult`): status equals `expect`; `cite` file appears in `Reply.citations` when set; every `include_all` term, at least one `include_any` term (when non-empty), no `exclude` term; matching ignores case
- [X] T033 [P] [US5] `tests/test_evaluate.py`: the summary prints `Pass rate: N/M` and one line per failure with id, question and reason; exit code is 0 when N is at least 18, otherwise 1 (contracts/cli.md)

### Implementation for User Story 5

- [X] T034 [US5] Implement `buddy/evaluate.py`: read `evals/golden.jsonl` read-only, call `ask()` per question, check each reply, print the summary; pass T032 and T033
- [X] T035 [US5] Add the `eval` subcommand to `buddy/cli.py` and make it print each question's best similarity score so the threshold can be calibrated (research.md R5)

**Checkpoint**: `buddy eval` works against the fake.

---

## Phase 8: User Story 6 - Ask from CLI or HTTP (P3)

**Goal**: `POST /ask` returns the same reply as `buddy ask`.

**Independent Test**: FastAPI's test client with the fake returns the same JSON for the same question as the CLI.

### Tests for User Story 6

- [X] T036 [P] [US6] `tests/test_api.py`: `POST /ask` with `{"question": "..."}` returns 200 and the same `Reply` shape as the CLI; a missing or empty question gives 422; a missing index gives 503; a model failure gives 502 and never a guessed answer (contracts/http-api.md)

### Implementation for User Story 6

- [X] T037 [US6] Implement `buddy/api.py` (FastAPI app, `POST /ask`, calling the shared `ask()`) to pass T036
- [X] T038 [US6] Add the `serve` subcommand to `buddy/cli.py` (a thin uvicorn wrapper; research.md R8)

**Checkpoint**: both entry points return the same reply.

---

## Phase 9: Polish and cross-cutting

- [X] T039 [P] Confirm no secret can reach output: add a test in `tests/test_cli.py` that an error from the fake never prints `GEMINI_API_KEY` (FR-016, Principle VI)
- [X] T040 Run `uv run pytest -q`; all tests pass offline
- [X] T041 LIVE, once: put `GEMINI_API_KEY` in `.env` yourself, then run `uv run buddy index`. Expect a chunk count; handle any 429 per research.md R2
- [X] T042 LIVE, once: run `uv run buddy eval`; read the per-question scores and set `SIMILARITY_THRESHOLD` in `.env` so the 3 uncovered questions fall below it. Rerun at most once more. Do not edit `evals/golden.jsonl`
- [X] T043 Walk through [quickstart.md](quickstart.md) and confirm every expected outcome, including SC-001 (18 of 20)

---

## Phase 9b: User Story 7 - Chat page in the browser (P3)

**Goal**: a browser chat page at `/` with citations and a "How I found this" panel.

**Independent Test**: start the service, open `http://localhost:8000/`, ask a covered and an uncovered question.

### Tests for User Story 7 (write first, see them fail)

- [X] T044 [P] [US7] Add to `tests/test_ask.py`: `ask_detailed()` returns the reply plus the retrieved (chunk, score) list, best first, at most 4, with no deprecated chunk (data-model.md `Chunk.deprecated`); the sources are returned for `not_found` replies too
- [X] T045 [P] [US7] Add to `tests/test_api.py`: `GET /` returns HTML containing "Onboarding Buddy", an input, a "New chat" control and a "How I found this" label; `POST /ask/details` returns `status`, `answer`, `citations` and `sources` (file, heading, score); `POST /ask` still returns exactly 3 fields (contracts/http-api.md)

### Implementation for User Story 7

- [X] T046 [US7] Add `ask_detailed()` to `buddy/ask.py`; make `ask_with_score()` and `ask()` use it
- [X] T047 [US7] Add `GET /` and `POST /ask/details` to `buddy/api.py`, with the same error handling as `POST /ask`
- [X] T048 [US7] Write `buddy/static/index.html`: chat bubbles, citations, a collapsible "How I found this" panel with score bars and response time, a New chat button; show all text with `textContent`, never `innerHTML` (FR-019)
- [X] T049 [US7] Run the service, load `/`, and check the page works with a covered and an uncovered question (quickstart.md step 5)

---

## Phase 9c: User Story 8 - Suggested questions (P3)

**Goal**: starter and follow-up suggestions in the chat page.

**Independent Test**: start the service, open `/`, click a starter question, then a follow-up.

### Tests for User Story 8 (write first, see them fail)

- [X] T050 [P] [US8] Add to `tests/test_models.py`: the structured answer may include `follow_ups`; a reply without them still parses; the system prompt asks for at most 2 follow-ups answerable from the excerpts
- [X] T051 [P] [US8] Add to `tests/test_ask.py`: `ask_detailed()` returns follow-ups only for `answered` replies, cleaned (trimmed, empty dropped, at most 2); `Reply` still has exactly three fields (FR-022)
- [X] T052 [P] [US8] Add to `tests/test_api.py`: `POST /ask/details` returns `follow_ups`; `POST /ask` does not; `GET /` contains starter questions and a "Try asking" label

### Implementation for User Story 8

- [X] T053 [US8] In `buddy/models.py`: add optional `follow_ups` to `ModelAnswer`, make `Reply` a separate three-field model, and add the follow-up rule to the system prompt
- [X] T054 [US8] In `buddy/ask.py` and `buddy/api.py`: return cleaned follow-ups from `ask_detailed()` and expose them in `POST /ask/details`
- [X] T055 [US8] In `buddy/static/index.html`: starter question chips on the empty chat and after `not_found`, follow-up chips after an answered reply; clicking a chip asks it; text via `textContent` only

---

## Dependencies and execution order

- Phase 1 then Phase 2, which blocks everything.
- US1 then US2 (same `ask.py`). US3 and US4 modify `chunking.py`, so do them after US1; they are independent of each other except for sharing that file. US5 needs US1 and US2. US6 needs US1 and US2.
- Within a story, tests come first and must fail before implementation.
- T041 to T043 are the only tasks that use the network, and they run last.

## Parallel examples

- Phase 2: T003 with T005 (different files).
- US1 tests T009 to T013 are all different files or independent test functions; implementation T014 and T016 can run together.
- US3 tests T024 and T025 together.

## Implementation strategy

1. **MVP**: Phases 1, 2, 3 and 4 (US1 and US2). Run offline tests, then T041 once to see a real answer.
2. Add US3 and US4 (the trap docs), then US5 to measure.
3. Add US6 (HTTP) last.
4. Finish with the live calibration and quickstart in Phase 9.
