# Code review

Last updated: 2026-10-21 · Owner: Engineering managers

## How many approvals

- `payments-api`, `ledger` and `settlements`: two approvals, at least one from the owning squad.
- Every other repo: one approval.
- You cannot approve your own pull request. If you asked an AI agent to write the code, you still count as the author.

## The AI reviewer

An AI review bot comments on every pull request within a few minutes. Treat its comments like a colleague's: fix them or reply why not. Its approval does not count towards the required approvals.

## Response times

Review requests get a first response within one working day. If you are blocked for longer, post the link in your squad channel.

## What reviewers check

1. Does it do what the ticket asks, with tests that prove it?
2. Money is handled in integer paise, never floats (see [Coding standards](coding-standards.md)).
3. No secrets, no customer data in logs.
4. It is small enough to understand.
