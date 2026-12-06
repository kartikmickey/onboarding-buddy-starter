# Git workflow

Last updated: 2026-07-30 · Owner: Developer Experience team

We use trunk-based development: short branches off `main`, merged back within two days.

## Branch names

`<type>/<JIRA-KEY>-<short-description>`, for example `feat/KP-482-retry-failed-upi` or `fix/KP-501-null-merchant-name`. Types: feat, fix, chore, docs.

## Commits

Write commit messages in the present tense ("Add retry for failed UPI callbacks"). Put the Jira key in the pull request title, not in every commit.

## Pull requests

- Keep a pull request under 400 changed lines. Split bigger work behind a feature flag.
- Fill in the PR template: what changed, how you tested it, screenshots for UI.
- We squash-merge. Your PR title becomes the commit message on `main`, so make it clear.

## Never

- Push straight to `main` (it is protected).
- Force-push a branch someone else is reviewing.
