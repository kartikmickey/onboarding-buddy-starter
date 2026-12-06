# Incidents

Last updated: 2026-11-03 · Owner: Platform team

An incident is anything that hurts merchants or money right now.

## Severity levels

| Level | Example | Response |
|---|---|---|
| SEV1 | Payments failing for most merchants | Page on-call + engineering manager, war room in 15 minutes |
| SEV2 | One bank's UPI payments failing, or settlements late | Page on-call |
| SEV3 | A slow dashboard, a broken internal tool | Ticket, fix in working hours |

## What to do

1. Start an incident with `/incident` in Slack. It creates a channel and a ticket like INC-1234.
2. One person leads; everyone else helps or stays quiet in the channel.
3. Roll back first if a deploy caused it (see [Rollback](../deploy/rollback.md)).

## After the incident

Write a blameless postmortem within 5 working days for every SEV1 and SEV2: what happened, the timeline, and the action items with owners.
