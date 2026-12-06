# API guidelines

Last updated: 2026-08-25 · Owner: Payments squad

## Shape

- REST over HTTPS, JSON bodies, `snake_case` field names.
- Version in the path: `/v1/payments`. A breaking change needs `/v2`; `/v1` keeps working for 6 months.

## Idempotency

Every request that moves money must send an `Idempotency-Key` header (a UUID). If the same key arrives twice, the API returns the first result instead of charging twice. This matters because mobile networks retry.

## Errors

```json
{"error": {"code": "INSUFFICIENT_BALANCE", "message": "Wallet balance is too low", "request_id": "req_8f2a"}}
```

`code` is a stable upper-case string the app can check. `message` is for people and can change.

## Pagination

List endpoints use cursor pagination: `?limit=50&cursor=...`. The maximum `limit` is 200.
