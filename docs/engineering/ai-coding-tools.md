# AI coding tools

Last updated: 2026-11-25 · Owner: Engineering managers + Security team

## Which tools are allowed

- **Claude Code**, through the company's Amazon Bedrock account. Request the "ai-coding" role in #access-requests.
- **GitHub Copilot**, on the company's GitHub plan.
- Other tools (personal ChatGPT, personal Claude, browser extensions) are not allowed for company code.

## Rules

1. Never paste customer data, secrets or production logs into any AI tool.
2. AI-written code goes through the same pull request review as any other code. You are the author; you must understand every line you submit.
3. Every repo keeps a `CLAUDE.md` (or `AGENTS.md`) with how to run, test and the house rules, so coding agents follow them.
4. Ask the agent to write a failing test first when it fixes a bug.

## Spec-driven work

For features bigger than a few days, write the spec first (`specs/NNN-feature/spec.md`), get it reviewed, then let the agent plan and build from it. The spec stays in the repo as the source of truth.
