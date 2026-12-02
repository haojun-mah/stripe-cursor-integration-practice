def build_ledger(base_url: str, account_id: str, currency: str) -> list[dict]:
    """Part 1: fetch the complete history and return the normalized ledger."""
    raise NotImplementedError


def best_revenue_window(ledger: list[dict], window_seconds: int) -> dict | None:
    """Part 2: return the highest-revenue time window in the ledger."""
    raise NotImplementedError
