# Deploying with Jenkins (OLD, DO NOT USE)

Last updated: 2024-03-08 · Owner: Platform team · Status: DEPRECATED

> This page is out of date. Jenkins was switched off in January 2025. See [How we deploy](deploy.md).

## Deploy to production

1. Open the Jenkins job `deploy-<service>-prod` at jenkins.paynow.internal.
2. Click "Build with Parameters" and enter the git commit.
3. Ask anyone on your team to click "Approve".
4. Deploys can run any day between 09:00 and 21:00 IST.

## Rollback

Re-run the Jenkins job with the previous commit.
