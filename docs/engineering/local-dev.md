# Running services locally

Last updated: 2026-11-02 · Owner: Developer Experience team

## Start one service

```
cd payments-api
make up        # starts the service and its Postgres in Rancher Desktop
make seed      # loads fake test data
make test      # runs the tests
```

The service runs on http://localhost:8080. Its API docs are at http://localhost:8080/docs.

## Start everything

`paynow up --all` in `paynow-dev` starts all services. It needs about 12 GB of memory, so start only what you need.

## Test data

`make seed` creates 50 fake merchants with fake UPI IDs like `teststore01@paynow`. Test UPI payments always succeed for amounts under ₹10,000 and always fail for ₹13.13, so you can test the failure path.

## Common problems

- "port 5432 already in use": another Postgres is running. Run `paynow down --all`.
- Tests fail with "connection refused": you forgot `make up`.
