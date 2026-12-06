# Onboarding Buddy (starter)

The starting point for the Class 12 capstone demo. Paynow is a made-up Bengaluru fintech. New engineers ask the same questions in Slack every week; the answers are somewhere in `docs/`.

We will build a bot that answers new joiners' questions **from these docs only**, cites the file and section it used, and says so when the answer is not in the docs.

## What is here

| Path | What it is |
|---|---|
| `docs/` | 28 short engineering and HR docs for Paynow (the bot's knowledge) |
| `evals/golden.jsonl` | 20 test questions with the answer we expect: the doc to cite and words that must (or must not) appear |
| `.env.example` | The settings the bot needs. Copy to `.env` and fill in; never commit `.env` |
| `CLAUDE.md` | The briefing Claude Code reads every session: commands, house rules |
| `.claude/settings.json` | Enforced, not just advice: stops Claude Code from reading `.env`, and a hook runs `uv run pytest` after every file edit (it waits quietly until `pyproject.toml` exists) |

Keep this folder in a short path such as `C:\Users\<you>\capstone`: on Windows, deep folders (OneDrive, `Downloads\...\...`) can break installs with "path too long".

Watch out: some docs are traps on purpose. One page is out of date, and one page hides an instruction aimed at AI assistants.

## How it gets built

With GitHub Spec Kit inside Claude Code: constitution → specify → plan → tasks → implement. The spec, plan and tasks land in `specs/`.
