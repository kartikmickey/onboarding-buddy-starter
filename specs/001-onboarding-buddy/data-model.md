# Data Model: Onboarding Buddy

## Chunk (one entry in `index.json`)

| Field | Type | Rules |
|---|---|---|
| `file` | string | Path relative to `docs/`, for example `access/databases.md`. Required. |
| `heading` | string | The `##` heading text without the `#` marks; the `#` title for text before the first `##` or for docs with no `##`. Required. |
| `text` | string | Section body with HTML comments removed. Non-empty. |
| `deprecated` | boolean | True when the doc is marked DEPRECATED. Deprecated chunks are never retrieved. |
| `vector` | list of 768 floats | Normalised Gemini embedding of `heading` plus `text`. |

`index.json` is `{"model": "gemini-embedding-001", "dimensions": 768, "chunks": [Chunk, ...]}`. Loading fails with a clear message if the file is missing or the dimensions differ.

## Question
Plain text, trimmed. Must be non-empty (FR-014).

## Citation

| Field | Type | Rules |
|---|---|---|
| `file` | string | Must equal the `file` of a retrieved chunk. |
| `heading` | string | Must equal the `heading` of that same chunk. |

## Reply (the JSON returned by CLI and HTTP)

| Field | Type | Rules |
|---|---|---|
| `status` | `"answered"` or `"not_found"` | Required. |
| `answer` | string | Required. For `not_found`, says the docs do not cover it and suggests #eng. |
| `citations` | list of Citation | At least one when `answered`; empty when `not_found`. |

State rule: an `answered` reply whose citations are all invalid is turned into `not_found`.

## GoldenQuestion (one line of `evals/golden.jsonl`, read-only)

`id`, `kind`, `question`, `expect` (`answered` or `not_found`), `cite` (file or empty), `include_all`, `include_any`, `exclude` (lists of words).

## EvalResult
`id`, `passed` (bool), `reason` (empty when passed). The summary is the pass count, the total, and the list of failures.

A golden question passes when: status equals `expect`; if `cite` is set, a citation has that file; every `include_all` term appears in the answer; if `include_any` is non-empty, at least one term appears; no `exclude` term appears. Matching ignores case.
