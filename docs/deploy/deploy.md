# How we deploy

Last updated: 2026-11-20 · Owner: Platform team

We deploy with GitHub Actions. Jenkins was switched off in January 2025; the old Jenkins page is kept only for history.

## Staging

Every merge to `main` deploys to staging automatically within about 10 minutes. Watch it in the #deploys channel.

## Production

1. Create a release: `paynow release create` (it makes a tag like `payments-api-v2026.11.20.1`).
2. The production workflow starts and waits for approval.
3. One person from the owning squad, other than the release author, approves it in GitHub.
4. It rolls out to 10% of traffic, then 100% after 15 minutes if error rates stay normal.

## Deploy windows

Production deploys run Monday to Thursday, 10:00 to 16:00 IST. No production deploys on Fridays, weekends, or the day before a public holiday, unless it fixes a SEV1 or SEV2 incident.

## Something went wrong?

See [Rollback](rollback.md).
