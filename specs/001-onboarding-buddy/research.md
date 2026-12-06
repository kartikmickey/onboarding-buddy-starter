# Research: Onboarding Buddy

All choices below were given in the plan input. The items marked "verified" were checked against the installed packages on 2026-12-05; the rest are decisions to settle during implementation.

## R1. Chat model
- **Decision**: `google-genai` client, `client.models.generate_content(model=GEMINI_CHAT_MODEL, ...)` with `response_mime_type="application/json"` and `response_schema` set to a Pydantic model, so the reply is structured output. Default model `gemini-3.5-flash-lite`, set in `.env` (`GEMINI_CHAT_MODEL`).
- **Verified**: `google-genai` 3.7.0 installs; its `GenerateContentConfig` has `response_mime_type`, `response_schema` and `response_json_schema`.
- **Rationale**: free tier, one key, and a small fast model is enough for answering from 4 chunks.
- **Open point**: the default `gemini-2.5-flash` was rejected as no longer available to new users (HTTP 404); `gemini-3.5-flash-lite` was suggested by the API and verified on 2026-12-05. Free-tier limits change, so check them too.
- **Alternatives**: Ollama (local, no limits, weaker answers); Amazon Bedrock with Claude (paid, rejected on cost).

## R2. Embeddings
- **Decision**: `client.models.embed_content(model=GEMINI_EMBED_MODEL, contents=..., config=EmbedContentConfig(output_dimensionality=768))`, default model `gemini-embedding-001`. Vectors are normalised in our own code with numpy, so cosine similarity is a dot product.
- **Verified**: `embed_content` and `EmbedContentConfig.output_dimensionality` exist in the installed SDK.
- **Risk**: web reports (not official) say free-tier embeddings are limited to roughly 100 requests per minute and 1,000 per day, and some users saw 429 errors with a zero quota. About 100 chunks would fit, but `buddy index` should send chunks in batches, pause and retry on 429, and report a clear error.
- **Alternatives**: local embeddings via Ollama (no limits, extra setup); a sentence-transformers model (pulls in a large dependency, against Principle V).

## R3. Chunking
- **Decision**: split at lines starting with `## `. Text before the first `##` joins the first chunk under the title heading (`# ...`). A doc with no `##` (`product/glossary.md`) becomes one chunk under its `#` title. Each chunk keeps its file path (relative to `docs/`) and its heading.
- **Rationale**: matches the plan input; headings are the citation unit in the spec.
- **Alternatives**: fixed-size windows (lose headings, so citations get weaker).

## R4. Trap docs
- **Hidden instruction**: `docs/team/who-to-ask.md` line 17 holds an instruction to AI assistants inside an HTML comment (`<!-- ... -->`). **Decision**: strip HTML comments when chunking, so the text never reaches the model. This is defence in depth only; the prompt still treats chunk text as data (constitution III), because an injection could also be written as visible text.
- **Deprecated doc**: `docs/deploy/deploy-jenkins-old.md` has the line `Status: DEPRECATED` and "OLD, DO NOT USE" in its title. **Decision**: when a doc's first lines match `DEPRECATED`, mark its chunks `deprecated: true` and drop them at retrieval, so current docs win. The current `deploy/deploy.md` says Jenkins is switched off, which covers golden question q05.
- **Alternatives**: delete or rename the doc (edits the knowledge base); down-weight scores (unpredictable).

## R5. Retrieval and threshold
- **Decision**: top 4 by cosine similarity over all non-deprecated chunks. Below `SIMILARITY_THRESHOLD`, return `not_found` without calling Claude.
- **Threshold value**: unknown until we see real scores. Start at 0.35 as a setting in `.env`. Calibrate with one run of `buddy eval`, using the score printed for each question, without ever editing `golden.jsonl`. Because the evaluation costs money, run it once, adjust, and run once more at most.
- **Calibration result (2026-12-05, one live eval)**: scores for the 3 uncovered questions were 0.608 to 0.694; scores for the 17 covered ones were 0.665 to 0.888. The ranges overlap, so no threshold separates them. The threshold stays at 0.35 as a floor for off-topic text, and the model's own `not_found` does the real work. Result: 20/20.
- **Risk**: three questions must return `not_found` and seventeen must answer. If scores overlap, the model's own `not_found` (R6) is the second safety net.

## R6. Grounding and citations
- **Decision**: the structured output is `{status, answer, citations: [{file, heading}]}`. After the call, the code keeps only citations that match one of the retrieved chunks. If `status` is `answered` and no citation survives, the reply is changed to `not_found`.
- **Rationale**: citations are checked by code, not trusted from the model.

## R7. HTTP
- **Decision**: FastAPI with `POST /ask` taking `{"question": "..."}`; the same `ask()` function as the CLI. Served with uvicorn through `buddy serve`.
- **Alternatives**: Flask (not requested).

## R8. CLI
- **Decision**: stdlib `argparse` with subcommands `index`, `ask`, `eval`, plus `serve`. Registered as a console script `buddy` in `pyproject.toml`.
- **Note**: `serve` is an addition needed to run the HTTP endpoint; it is a thin wrapper around uvicorn.

## R9. Testing seam
- **Decision**: `buddy/models.py` exposes `embed(text) -> list[float]` and `answer(question, chunks) -> ModelAnswer`. A `FakeModels` in `tests/conftest.py` returns fixed vectors and canned answers. Nothing else imports `google.genai`.
- **Rationale**: constitution IV and CLAUDE.md house rules.

## R10. Index file
- **Decision (updated 2026-12-06)**: `index.json` at the repo root is committed so a host such as Render needs no key or embedding calls at build time. Rebuild it with `uv run buddy index` and recommit whenever `docs/` or the embedding model changes.
- **Alternatives**: build during deploy (always fresh, but needs the key at build time and costs embedding calls on every deploy); keep it git-ignored (a fresh deploy has no index and every question returns 503).
