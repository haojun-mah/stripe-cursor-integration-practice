# Payments integration practice

A two-part, 60–75 minute Python mock interview. This is an original exercise inspired by payment integrations, with a fictional API. It does not require a Stripe account or API key.

## Get started

Use Python 3.10 or newer. There are no dependencies to install.

In one terminal:

```sh
python api.py
```

In another terminal, work in `candidate.py`. Run the supplied examples with:

```sh
python -m unittest -v test_candidate
```

The candidate tests initially fail with `NotImplementedError`. They are examples, not an exhaustive grading suite. Add your own tests as you work. You can use `urllib.request` and `urllib.parse` from Python's standard library, or install an HTTP library you prefer.

Start with [INTERFACES.md](INTERFACES.md). Read the API implementation to discover how to request and traverse its results. Do not import the server's data or functions into your solution: Part 1 must make HTTP requests.

## Part 1 — Build a payment ledger

Implement:

```python
def build_ledger(base_url: str, account_id: str, currency: str) -> list[dict]:
    ...
```

Your team needs a chronological ledger of an account's successful payments in one currency.

Requirements:

1. Retrieve the account's entire payment history through the API, following its pagination contract. An account may have any number of pages, including none of the requested currency or status on intermediate pages.
2. Include only payments with status `succeeded` and the requested currency. Currency arguments are lowercase, such as `usd`.
3. For each included payment, calculate `net_cents = amount.cents - sum(successful refunds' amount.cents)`. Only refunds with status `succeeded` reduce the payment. The nested refund list is complete and uses the payment's currency.
4. Return exactly these fields for each included payment: `payment_id`, `customer_id`, `created`, `net_cents`. A guest payment has `customer_id: None`.
5. Sort by `created` ascending, then `payment_id` ascending when timestamps tie. Keep zero-net payments.
6. Raise an exception on HTTP or network failure. Do not return a partial ledger. Use a finite request timeout. Retries are optional.

All monetary values are integer cents. Successful refunds never exceed the payment amount. All records are otherwise well formed. No fee calculations or currency conversion are needed.

For the bundled `acct_demo` account and `usd`, the complete expected result is:

```python
[
    {"payment_id": "pay_01", "customer_id": "cus_ada", "created": 100, "net_cents": 500},
    {"payment_id": "pay_03", "customer_id": "cus_ben", "created": 110, "net_cents": 600},
    {"payment_id": "pay_05", "customer_id": None,      "created": 130, "net_cents": 0},
    {"payment_id": "pay_06", "customer_id": "cus_ada", "created": 130, "net_cents": 700},
    {"payment_id": "pay_08", "customer_id": "cus_cai", "created": 150, "net_cents": 700},
    {"payment_id": "pay_11", "customer_id": "cus_ben", "created": 180, "net_cents": 900},
]
```

`acct_empty` is an existing account with no payments. Unknown accounts produce an HTTP error.

## Part 2 — Find the busiest revenue window

Implement:

```python
def best_revenue_window(ledger: list[dict], window_seconds: int) -> dict | None:
    ...
```

Use the normalized ledger returned by Part 1. Find a time window with the largest sum of `net_cents`.

- Input is sorted according to Part 1 and all net amounts are nonnegative.
- A window starts at a timestamp present in the ledger and covers the half-open interval `[start, start + window_seconds)`. A payment exactly at the end is excluded.
- Include every payment whose timestamp falls in that interval, including all payments sharing a timestamp.
- If totals tie, choose the earliest start timestamp.
- Return `{"start": ..., "end": ..., "net_cents": ..., "payment_ids": [...]}`. `end` is `start + window_seconds`; IDs follow ledger order.
- Return `None` for an empty ledger. Raise `ValueError` for a nonpositive window, even if the ledger is empty. You may assume the window is an integer.
- Aim for O(n) time for this part, including constructing the result. Explain the running time and additional memory usage to your interviewer.

For the USD ledger above and `window_seconds=40`:

```python
{
    "start": 100,
    "end": 140,
    "net_cents": 1800,
    "payment_ids": ["pay_01", "pay_03", "pay_05", "pay_06"],
}
```

Part 2 should reuse Part 1's output and make no HTTP requests. Add a short example that calls the two functions together.

## What to submit

Share your implementation, your added tests, and a brief note on your approach and tradeoffs. Keep the solution focused; extra frameworks, a database, deployment, and a UI are unnecessary. You may edit the tests, but keep the supplied API's behavior intact.
