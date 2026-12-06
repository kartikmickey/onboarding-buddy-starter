# HTTP Contract

## GET /

Returns the chat page (HTML). It calls `POST /ask/details` from the browser. All text is shown as plain text.

## POST /ask/details

Same request as `POST /ask`. The response is the reply fields plus the retrieved sections, so the chat page can show "How I found this":

```json
{
  "status": "answered",
  "answer": "Two approvals are required.",
  "citations": [{"file": "engineering/code-review.md", "heading": "Approvals"}],
  "sources": [{"file": "engineering/code-review.md", "heading": "Approvals", "score": 0.79}],
  "follow_ups": ["Who counts as the owning squad?", "Can I merge before the second approval?"]
}
```

`follow_ups` has at most 2 short questions and is empty for `not_found` replies. `sources` has up to 4 entries, best score first, never from DEPRECATED docs. It is present for `not_found` replies too (with the scores that led to the decision). Errors are the same as `POST /ask`. `POST /ask` itself keeps exactly three fields.

## POST /ask

Request body (JSON):
```json
{"question": "How many approvals does a ledger pull request need?"}
```

Success, status 200:
```json
{
  "status": "answered",
  "answer": "Two approvals are required.",
  "citations": [{"file": "engineering/code-review.md", "heading": "Approvals"}]
}
```

Not in the docs, status 200:
```json
{
  "status": "not_found",
  "answer": "The docs do not cover this. Please ask in #eng.",
  "citations": []
}
```

Errors:

| Case | Status | Body |
|---|---|---|
| Missing or empty `question` | 422 | `{"detail": "..."}` |
| Index not built | 503 | `{"detail": "Index not found. Run 'buddy index'."}` |
| Model service failure | 502 | `{"detail": "Model service unavailable."}` |

The reply body is the same object that `buddy ask` prints. A failure never returns a guessed answer.
