# Testing

Last updated: 2026-09-12 · Owner: Developer Experience team

## Tools

Python services use pytest. Run `make test` in any repo. The Android app uses JUnit and Espresso.

## What must be tested

- Every bug fix comes with a test that fails before the fix and passes after it.
- `ledger` and `settlements` need at least 90% line coverage; CI blocks merges below that. Other services: 75%.
- API changes need a contract test, so the merchant app does not break.

## Test data

Use the fake merchants from `make seed`. Never put real phone numbers, UPI IDs or PAN numbers in tests.

## Flaky tests

A test that sometimes fails is a bug. Mark it with `@pytest.mark.flaky_quarantine`, open a ticket, and fix it within a week. Do not just re-run CI until it passes.
