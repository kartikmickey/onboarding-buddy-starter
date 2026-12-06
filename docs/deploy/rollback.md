# Rollback

Last updated: 2026-11-20 · Owner: Platform team

## When to roll back

Roll back first, investigate later. If a production deploy raises errors or slows payments, roll back within 10 minutes; do not try to fix forward under pressure.

## How

- Run `paynow release rollback <service>`. It redeploys the previous release tag.
- It skips the approval step and works on any day, including Fridays.
- Post in #incidents that you rolled back and why.

## Database changes

Rollback does not undo database migrations. That is why every migration must be backward compatible: the old code must still work with the new schema. Drop columns only in a later release.
