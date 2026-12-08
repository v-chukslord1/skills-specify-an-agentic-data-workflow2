#!/usr/bin/env python3
"""Build Lucerne Publishing's September 2026 customer net-sales reports."""

from __future__ import annotations

import argparse
import csv
import sys
import tempfile
from collections import defaultdict
from datetime import date
from pathlib import Path

START_DATE = date(2026, 9, 1)
END_DATE = date(2026, 9, 30)

CUSTOMER_COLUMNS = {"account_id", "account_type", "region"}
TRANSACTION_COLUMNS = {
    "transaction_id", "account_id", "transaction_date", "amount_cents"
}
CUSTOMER_REPORT_COLUMNS = [
    "account_id", "account_type", "region",
    "sales_count", "returns_count", "net_sales_cents",
]
EXCEPTION_COLUMNS = [
    "transaction_id", "account_id", "transaction_date", "amount_cents"
]


class ReportError(Exception):
    """Raised when source data fails a required validation."""


def read_csv(path: Path, required_columns: set[str]) -> list[dict[str, str]]:
    if not path.is_file():
        raise ReportError(f"Required input file not found: {path}")

    try:
        with path.open("r", newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ReportError(f"{path} is empty or has no header row.")

            missing = required_columns - set(reader.fieldnames)
            if missing:
                raise ReportError(
                    f"{path} is missing required column(s): {', '.join(sorted(missing))}"
                )

            rows = []
            for line_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ReportError(
                        f"{path}, line {line_number}: unexpected extra CSV value."
                    )
                rows.append({key: (value or "").strip() for key, value in row.items()})
            return rows
    except UnicodeDecodeError as exc:
        raise ReportError(f"{path} is not readable as UTF-8 CSV: {exc}") from exc
    except csv.Error as exc:
        raise ReportError(f"Could not parse {path}: {exc}") from exc


def load_customers(path: Path) -> dict[str, dict[str, str]]:
    rows = read_csv(path, CUSTOMER_COLUMNS)
    customers: dict[str, dict[str, str]] = {}

    for line_number, row in enumerate(rows, start=2):
        account_id = row["account_id"]
        if not account_id or not row["account_type"] or not row["region"]:
            raise ReportError(
                f"{path}, line {line_number}: account_id, account_type, "
                "and region are required."
            )
        if account_id in customers:
            raise ReportError(
                f"{path}, line {line_number}: duplicate customer account ID "
                f"{account_id!r}. No reports were generated."
            )
        customers[account_id] = row

    return customers


def load_unique_transactions(path: Path) -> list[dict[str, str]]:
    rows = read_csv(path, TRANSACTION_COLUMNS)
    unique: dict[str, dict[str, str]] = {}

    for line_number, row in enumerate(rows, start=2):
        tx_id = row["transaction_id"]
        account_id = row["account_id"]
        date_text = row["transaction_date"]
        amount_text = row["amount_cents"]

        if not tx_id or not account_id or not date_text or not amount_text:
            raise ReportError(
                f"{path}, line {line_number}: transaction_id, account_id, "
                "transaction_date, and amount_cents are required."
            )

        try:
            parsed_date = date.fromisoformat(date_text)
        except ValueError as exc:
            raise ReportError(
                f"{path}, line {line_number}: invalid transaction date "
                f"{date_text!r}; expected YYYY-MM-DD."
            ) from exc

        try:
            amount = int(amount_text)
        except ValueError as exc:
            raise ReportError(
                f"{path}, line {line_number}: amount_cents must be a whole "
                f"number of cents, got {amount_text!r}."
            ) from exc

        normalized = {
            "transaction_id": tx_id,
            "account_id": account_id,
            "transaction_date": parsed_date.isoformat(),
            "amount_cents": str(amount),
        }

        if tx_id in unique:
            if unique[tx_id] != normalized:
                raise ReportError(
                    f"{path}, line {line_number}: transaction ID {tx_id!r} "
                    "appears with conflicting details. No reports were generated."
                )
            # An exact duplicate is counted only once.
            continue

        unique[tx_id] = normalized

    return list(unique.values())


def build_reports(
    customers: dict[str, dict[str, str]],
    transactions: list[dict[str, str]],
) -> tuple[list[dict[str, str]], list[dict[str, str]], dict[str, int]]:
    totals = {
        account_id: {"sales_count": 0, "returns_count": 0, "net_sales_cents": 0}
        for account_id in customers
    }
    exceptions: list[dict[str, str]] = []
    september_total = 0
    matched_total = 0
    unmatched_total = 0
    september_count = 0

    for tx in transactions:
        tx_date = date.fromisoformat(tx["transaction_date"])
        if not START_DATE <= tx_date <= END_DATE:
            continue

        amount = int(tx["amount_cents"])
        september_total += amount
        september_count += 1

        account_id = tx["account_id"]
        if account_id not in customers:
            exceptions.append(tx.copy())
            unmatched_total += amount
            continue

        matched_total += amount
        account_totals = totals[account_id]
        if amount < 0:
            account_totals["returns_count"] += 1
        else:
            account_totals["sales_count"] += 1
        account_totals["net_sales_cents"] += amount

    customer_report = []
    for account_id, customer in customers.items():
        values = totals[account_id]
        customer_report.append({
            "account_id": account_id,
            "account_type": customer["account_type"],
            "region": customer["region"],
            "sales_count": str(values["sales_count"]),
            "returns_count": str(values["returns_count"]),
            "net_sales_cents": str(values["net_sales_cents"]),
        })

    # Independent reconciliation: matched + unmatched must equal all activity.
    if matched_total + unmatched_total != september_total:
        raise ReportError("Internal reconciliation failed; reports were not written.")

    summary = {
        "known_customers_cents": matched_total,
        "unmatched_customers_cents": unmatched_total,
        "all_september_entries_cents": september_total,
        "unique_september_transactions": september_count,
    }
    return customer_report, exceptions, summary


def write_csv(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Lucerne Publishing's September 2026 customer reports."
    )
    parser.add_argument("--customers", type=Path, default=Path("data/customer-accounts.csv"))
    parser.add_argument("--transactions", type=Path, default=Path("data/sales-transactions.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("reports"))
    args = parser.parse_args()

    try:
        customers = load_customers(args.customers)
        transactions = load_unique_transactions(args.transactions)
        customer_rows, exception_rows, summary = build_reports(customers, transactions)

        # All validation and calculations finish before either output is written.
        write_csv(
            args.output_dir / "customer-account-report.csv",
            CUSTOMER_REPORT_COLUMNS,
            customer_rows,
        )
        write_csv(
            args.output_dir / "exceptions.csv",
            EXCEPTION_COLUMNS,
            exception_rows,
        )

    except ReportError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print("No new reports were generated.", file=sys.stderr)
        return 1

    print("Reports generated successfully.")
    print(f"Known customers: {summary['known_customers_cents']} cents")
    print(f"Unmatched customers: {summary['unmatched_customers_cents']} cents")
    print(f"All September entries: {summary['all_september_entries_cents']} cents")
    print(f"Unique September transactions: {summary['unique_september_transactions']}")
    print(
        "Reconciliation: "
        f"{summary['known_customers_cents']} + "
        f"{summary['unmatched_customers_cents']} = "
        f"{summary['all_september_entries_cents']}"
    )
    print(f"Output directory: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
