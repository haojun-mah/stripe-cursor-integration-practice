# Interfaces

## Provided API

The reference implementation is [api.py](api.py). It runs a local, read-only HTTP service at `http://127.0.0.1:8000` by default.

The payment-list endpoint is `GET /v1/payments`. Its request parameters, validation, response shape, ordering, pagination, and errors are defined by `list_payments()` and `Handler.do_GET()` in that file. Read those functions and inspect a real response before implementing the client. Discovering and using this contract is part of the exercise; a pagination client is deliberately not provided.

`PAYMENTS` is the upstream service's fixture data. It may be inspected to understand the records, but your client must fetch through HTTP and work with other datasets using the same contract. Data is static for the duration of a run, payment IDs are unique, and no authentication is needed. Refund arrays are fully embedded, not separately paginated.

The sample uses small Unix timestamps in seconds to keep examples readable. Money is always integer cents. Cursors are continuation values owned by the service; their internal encoding is not a client interface.

## Candidate functions

Implement the two functions in [candidate.py](candidate.py). Their required input and output behavior is specified in the [README](README.md). You may add helpers within that file.

The base URL passed to `build_ledger` contains the scheme and host, and may have a trailing slash. The account ID is the exact upstream account identifier. HTTP errors and network failures must remain visible to the caller.
