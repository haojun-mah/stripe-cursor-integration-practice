"""Provided upstream service. Run with: python api.py [port]"""

import base64
import binascii
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


def payment(number, created, cents, *, status="succeeded", currency="usd",
            customer="cus_ada", refunds=()):
    return {
        "id": f"pay_{number:02d}", "created": created, "status": status,
        "amount": {"cents": cents, "currency": currency},
        "customer": {"id": customer} if customer is not None else None,
        "refunds": [
            {"id": f"re_{number:02d}_{i}", "status": state,
             "amount": {"cents": value, "currency": currency}}
            for i, (state, value) in enumerate(refunds)
        ],
    }


PAYMENTS = {
    "acct_demo": [
        payment(1, 100, 500),
        payment(2, 105, 900, status="failed"),
        payment(3, 110, 1000, customer="cus_ben",
                refunds=(("succeeded", 250), ("failed", 100), ("succeeded", 150))),
        payment(4, 120, 800, currency="eur"),
        payment(5, 130, 400, customer=None, refunds=(("succeeded", 400),)),
        payment(6, 130, 700),
        payment(7, 140, 1200, status="pending"),
        payment(8, 150, 1000, customer="cus_cai", refunds=(("succeeded", 300),)),
        payment(9, 160, 500, currency="eur"),
        payment(10, 170, 300, status="failed"),
        payment(11, 180, 900, customer="cus_ben"),
        payment(12, 190, 600, currency="eur"),
    ],
    "acct_empty": [],
}


def list_payments(query):
    allowed = {"account", "limit", "cursor"}
    if set(query) - allowed or any(len(v) != 1 for v in query.values()):
        raise ValueError("Unknown or repeated query parameter")
    account = query.get("account", [None])[0]
    if account is None:
        raise ValueError("account is required")
    if account not in PAYMENTS:
        raise LookupError("Account not found")
    limit = int(query.get("limit", ["2"])[0])
    if not 1 <= limit <= 3:
        raise ValueError("limit must be between 1 and 3")

    rows = sorted(PAYMENTS[account], key=lambda p: (p["created"], p["id"]), reverse=True)
    offset = 0
    if "cursor" in query:
        try:
            raw = base64.b64decode(query["cursor"][0], altchars=b"-_", validate=True)
            cursor_account, last_id = json.loads(raw)
            if cursor_account != account:
                raise ValueError
            offset = next(i + 1 for i, row in enumerate(rows) if row["id"] == last_id)
        except (ValueError, TypeError, StopIteration, binascii.Error, UnicodeError):
            raise ValueError("Invalid cursor for this account") from None

    data = rows[offset:offset + limit]
    has_more = offset + len(data) < len(rows)
    cursor = None
    if has_more:
        cursor = base64.urlsafe_b64encode(json.dumps([account, data[-1]["id"]]).encode()).decode()
    return {"object": "list", "data": data,
            "pagination": {"has_more": has_more, "next_cursor": cursor}}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        try:
            if url.path != "/v1/payments":
                self.send_json(404, {"error": "Endpoint not found"})
                return
            result = list_payments(parse_qs(url.query, keep_blank_values=True))
            self.send_json(200, result)
        except LookupError as error:
            self.send_json(404, {"error": str(error)})
        except ValueError as error:
            self.send_json(400, {"error": str(error)})

    def send_json(self, status, body):
        encoded = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Payments API: http://127.0.0.1:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
