# AWS console

Last updated: 2026-10-05 · Owner: Platform team

We use AWS in the Mumbai region (ap-south-1). You sign in through AWS IAM Identity Center, from the Okta dashboard. There are no personal IAM users and no long-lived access keys.

## Roles

| Role | What it can do | Who gets it |
|---|---|---|
| dev-readonly | Read logs and metrics in staging and production | Every engineer after week 1 |
| staging-developer | Change resources in staging | Engineers on request |
| prod-operator | Restart services in production | On-call engineers only |

## How to request a role

Post in #access-requests with the `/access` form. Your team lead approves dev-readonly and staging-developer. prod-operator is added automatically when you join the on-call rotation.

## From the terminal

Run `aws sso login --profile paynow-staging`. Your session lasts 8 hours.
