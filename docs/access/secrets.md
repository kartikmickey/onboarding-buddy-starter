# Secrets and API keys

Last updated: 2026-11-10 · Owner: Security team

A secret is anything that gives access: passwords, API keys, tokens, private keys.

## Where secrets live

- Services read secrets from AWS Secrets Manager at start-up.
- For local development, put them in a `.env` file. `.env` is in every repo's `.gitignore`. Commit a `.env.example` with empty values instead.
- Never paste a secret into Slack, Jira, a pull request, or an AI chat or coding tool.

## Pre-commit secret scan

Every repo runs a secret scanner as a pre-commit hook and again in CI. If it blocks your commit, remove the secret; do not skip the hook.

## If a secret leaks

1. Tell #security straight away, even if you deleted the commit.
2. The Security team rotates the key. Deleting the commit is not enough: the old key must stop working.
3. Write a short note in the incident ticket. No blame.
