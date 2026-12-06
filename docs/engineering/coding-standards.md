# Coding standards (Python)

Last updated: 2026-10-03 · Owner: Developer Experience team

## Style

- Format and lint with `ruff`. CI fails on any ruff error.
- Type hints on every public function. `mypy --strict` runs in CI for `ledger` and `settlements`.
- Functions longer than 50 lines need a good reason in the pull request.

## Money

Store and calculate money as **integer paise** (₹1 = 100 paise). Never use `float` for money: `0.1 + 0.2` is not `0.3` in floating point. Convert to rupees only when showing it to a person.

## Errors

- Never catch an exception and ignore it. Log it with the request ID and re-raise, or return a clear error.
- API errors use the format in [API guidelines](api-guidelines.md).

## Logging

Log in JSON. Never log full phone numbers, UPI IDs, PAN or Aadhaar numbers. Mask them: `98******21`.
