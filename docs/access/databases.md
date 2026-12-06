# Database access

Last updated: 2026-11-18 · Owner: Platform team

We run PostgreSQL 17 for every service. There are three environments: local, staging and production.

## Local

`make db-up` in `paynow-dev` starts Postgres in Rancher Desktop. `make seed` loads fake test data (fake merchants, fake UPI IDs). Never copy real customer data to your laptop.

## Staging

Staging holds fake data only, so read access is easy to get.

1. Post in #access-requests with the `/access` form and choose "staging-db-read".
2. Your team lead approves it in Slack.
3. Connect through the VPN with `paynow db staging` (it fetches a short-lived password for you).

Write access to staging needs the same form with "staging-db-write" and a reason.

## Production

Nobody gets standing access to production databases. Not even team leads.

- For a live incident, use **break-glass access**: `paynow db prod --break-glass --incident INC-1234`.
- It needs two approvers from the on-call list and expires after 4 hours.
- Every query is logged and reviewed by the security team the next day.

For reports on production data, ask the Data team for a read replica extract instead.
