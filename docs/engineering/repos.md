# Repositories and services

Last updated: 2026-09-28 · Owner: Developer Experience team

All code is in the `paynow` GitHub org. Each service has its own repo.

## Main services

| Repo | What it does | Squad |
|---|---|---|
| `payments-api` | Takes UPI payment requests from the merchant app | Payments |
| `ledger` | Records every rupee that moves; the source of truth for balances | Ledger |
| `settlements` | Pays merchants their money the next working day (T+1) | Ledger |
| `kyc-service` | Checks merchant identity documents | Onboarding |
| `notifications` | Sends SMS, WhatsApp and push messages | Growth |
| `merchant-app` | The Android app merchants use to track payments and payouts (Kotlin) | Merchant |
| `paynow-dev` | Setup scripts and the `paynow` command-line tool | Developer Experience |

## Naming

Repos use lowercase with hyphens. Python packages inside them use underscores (`payments_api`).

## Where is the README?

Every repo has a README with "How to run", "How to test" and "Who owns this". If one is missing, that is a bug: open a ticket for the owning squad.
