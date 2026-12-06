# CLI Contract

Command name: `buddy`.

| Command | Behaviour | Output | Exit code |
|---|---|---|---|
| `buddy index` | Reads `docs/`, embeds every chunk, writes `index.json`. Calls Gemini. | Prints the number of chunks and docs indexed. | 0 on success, 1 on error |
| `buddy ask "question"` | Answers one question. Calls Gemini unless the score is below the threshold. | Prints the Reply as JSON (see [http-api.md](http-api.md) for the shape) | 0 on a reply (both statuses), 1 on error such as an empty question or a missing index |
| `buddy eval` | Runs every question in `evals/golden.jsonl` and checks it. Calls Gemini. | Prints `Pass rate: N/20`, then one line per failure with id, question and reason. | 0 when pass rate meets the target of 18, 1 otherwise |
| `buddy serve` | Starts the HTTP service. | Server log lines (no secrets) | Runs until stopped |

Errors go to stderr as one line. Credentials never appear in output.
