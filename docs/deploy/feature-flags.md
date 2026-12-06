# Feature flags

Last updated: 2026-06-17 · Owner: Platform team

A feature flag lets you merge unfinished code with the feature switched off.

## How to add one

1. Create the flag in the Flags dashboard (Okta sign-in). Name it `<squad>.<feature>`, for example `payments.upi_autopay`.
2. In code: `if flags.enabled("payments.upi_autopay", merchant_id): ...`.
3. Flags start switched off everywhere.

## Rolling out

Turn the flag on in staging first, then for 1%, 10% and 100% of merchants in production. Each step needs a note in #deploys.

## Clean up

Remove the flag and the old code path within 30 days of reaching 100%. Old flags make the code hard to read. The dashboard shows flags older than 30 days in red.
