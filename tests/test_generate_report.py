import csv
import tempfile
import unittest
from pathlib import Path

from src.generate_report import (
    ReportError, build_reports, load_customers, load_unique_transactions
)


class LucerneReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write_csv(self, name, headers, rows):
        path = self.root / name
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        return path

    def test_duplicate_identical_transaction_counted_once(self):
        customers_path = self.write_csv(
            "customers.csv", ["account_id", "account_type", "region"],
            [["A1", "Retail", "North"]]
        )
        tx_path = self.write_csv(
            "transactions.csv",
            ["transaction_id", "account_id", "transaction_date", "amount_cents"],
            [["T1", "A1", "2026-09-01", "100"],
             ["T1", "A1", "2026-09-01", "100"]]
        )
        customers = load_customers(customers_path)
        txs = load_unique_transactions(tx_path)
        report, exceptions, summary = build_reports(customers, txs)
        self.assertEqual(report[0]["sales_count"], "1")
        self.assertEqual(report[0]["net_sales_cents"], "100")
        self.assertEqual(exceptions, [])
        self.assertEqual(summary["all_september_entries_cents"], 100)

    def test_conflicting_duplicate_stops(self):
        path = self.write_csv(
            "transactions.csv",
            ["transaction_id", "account_id", "transaction_date", "amount_cents"],
            [["T1", "A1", "2026-09-01", "100"],
             ["T1", "A1", "2026-09-01", "200"]]
        )
        with self.assertRaises(ReportError):
            load_unique_transactions(path)

    def test_unknown_account_goes_to_exceptions(self):
        customers = {"A1": {"account_id": "A1", "account_type": "Retail", "region": "North"}}
        transactions = [{
            "transaction_id": "T9", "account_id": "X9",
            "transaction_date": "2026-09-10", "amount_cents": "-25"
        }]
        report, exceptions, summary = build_reports(customers, transactions)
        self.assertEqual(len(exceptions), 1)
        self.assertEqual(exceptions[0]["amount_cents"], "-25")
        self.assertEqual(summary["unmatched_customers_cents"], -25)
        self.assertEqual(report[0]["net_sales_cents"], "0")

    def test_outside_period_excluded(self):
        customers = {"A1": {"account_id": "A1", "account_type": "Retail", "region": "North"}}
        transactions = [{
            "transaction_id": "T1", "account_id": "A1",
            "transaction_date": "2026-08-31", "amount_cents": "500"
        }]
        report, exceptions, summary = build_reports(customers, transactions)
        self.assertEqual(report[0]["net_sales_cents"], "0")
        self.assertEqual(summary["all_september_entries_cents"], 0)

    def test_all_customers_included_even_without_activity(self):
        customers = {
            "A1": {"account_id": "A1", "account_type": "Retail", "region": "North"},
            "A2": {"account_id": "A2", "account_type": "Wholesale", "region": "West"},
        }
        report, _, _ = build_reports(customers, [])
        self.assertEqual(len(report), 2)
        self.assertEqual(report[1]["sales_count"], "0")
        self.assertEqual(report[1]["returns_count"], "0")
        self.assertEqual(report[1]["net_sales_cents"], "0")


if __name__ == "__main__":
    unittest.main()
