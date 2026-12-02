"""Public examples. The HTTP server starts automatically for these tests."""

import threading
import unittest
from http.server import ThreadingHTTPServer

from api import Handler
from candidate import best_revenue_window, build_ledger


def row(payment_id, created, net_cents, customer_id=None):
    return dict(payment_id=payment_id, customer_id=customer_id,
                created=created, net_cents=net_cents)


LEDGER = [
    row("pay_01", 100, 500, "cus_ada"),
    row("pay_03", 110, 600, "cus_ben"),
    row("pay_05", 130, 0),
    row("pay_06", 130, 700, "cus_ada"),
    row("pay_08", 150, 700, "cus_cai"),
    row("pay_11", 180, 900, "cus_ben"),
]


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_complete_usd_ledger(self):
        self.assertEqual(build_ledger(self.url, "acct_demo", "usd"), LEDGER)

    def test_trailing_slash_and_other_currency(self):
        expected = [row("pay_04", 120, 800, "cus_ada"),
                    row("pay_09", 160, 500, "cus_ada"),
                    row("pay_12", 190, 600, "cus_ada")]
        self.assertEqual(build_ledger(self.url + "/", "acct_demo", "eur"), expected)

    def test_empty_account(self):
        self.assertEqual(build_ledger(self.url, "acct_empty", "usd"), [])


class RevenueWindowTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(best_revenue_window(LEDGER, 40), {
            "start": 100, "end": 140, "net_cents": 1800,
            "payment_ids": ["pay_01", "pay_03", "pay_05", "pay_06"],
        })

    def test_exclusive_end_and_earliest_tie(self):
        ledger = [row("a", 10, 500), row("b", 20, 500)]
        self.assertEqual(best_revenue_window(ledger, 10), {
            "start": 10, "end": 20, "net_cents": 500, "payment_ids": ["a"],
        })

    def test_shared_timestamp_and_zero_amount(self):
        ledger = [row("a", 10, 0), row("b", 10, 500), row("c", 11, 600)]
        self.assertEqual(best_revenue_window(ledger, 1), {
            "start": 11, "end": 12, "net_cents": 600, "payment_ids": ["c"],
        })
        self.assertEqual(best_revenue_window(ledger, 2), {
            "start": 10, "end": 12, "net_cents": 1100,
            "payment_ids": ["a", "b", "c"],
        })

    def test_empty_and_invalid_window(self):
        self.assertIsNone(best_revenue_window([], 10))
        for size in (0, -1):
            with self.subTest(size=size), self.assertRaises(ValueError):
                best_revenue_window([], size)


if __name__ == "__main__":
    unittest.main()
