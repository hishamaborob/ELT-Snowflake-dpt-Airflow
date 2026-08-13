"""Validate local e-commerce ELT outputs and detect raw-to-curated drift."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import duckdb

from init_duckdb import DEFAULT_DATABASE_PATH


@dataclass(frozen=True)
class CheckResult:
    name: str
    actual: object
    expected: str


def scalar(connection: duckdb.DuckDBPyConnection, query: str) -> object:
    return connection.execute(query).fetchone()[0]


def validate(database_path: Path) -> list[CheckResult]:
    """Run completeness, quality, and business-logic reconciliation checks."""
    if not database_path.is_file():
        raise FileNotFoundError(f"DuckDB database not found: {database_path}")

    with duckdb.connect(str(database_path), read_only=True) as connection:
        raw_customers = scalar(connection, "SELECT count(*) FROM raw.RAW_CUSTOMERS")
        raw_orders = scalar(connection, "SELECT count(*) FROM raw.RAW_ORDERS")
        fact_rows = scalar(connection, "SELECT count(*) FROM analytics.fct_sales_performance")
        null_customer_ids = scalar(
            connection,
            "SELECT count(*) FROM raw.RAW_CUSTOMERS WHERE customer_id IS NULL OR trim(customer_id) = ''",
        )
        null_order_keys = scalar(
            connection,
            "SELECT count(*) FROM raw.RAW_ORDERS WHERE order_id IS NULL OR customer_id IS NULL",
        )
        invalid_fact_metrics = scalar(
            connection,
            """
            SELECT count(*)
            FROM analytics.fct_sales_performance
            WHERE order_date IS NULL
               OR total_revenue IS NULL
               OR total_revenue < 0
               OR total_orders <= 0
               OR average_order_value < 0
            """,
        )
        date_coverage_gaps = scalar(
            connection,
            """
            WITH expected_dates AS (
                SELECT DISTINCT cast(order_timestamp AS date) AS order_date
                FROM raw.RAW_ORDERS
                WHERE status = 'completed'
            ), fact_dates AS (
                SELECT DISTINCT order_date
                FROM analytics.fct_sales_performance
            )
            SELECT count(*)
            FROM expected_dates
            LEFT JOIN fact_dates USING (order_date)
            WHERE fact_dates.order_date IS NULL
            """,
        )
        item_total_drift = scalar(
            connection,
            """
            WITH order_lines AS (
                SELECT order_id, sum(line_total) AS line_total
                FROM staging.stg_orders
                GROUP BY order_id
            )
            SELECT count(*)
            FROM raw.RAW_ORDERS AS raw_orders
            LEFT JOIN order_lines USING (order_id)
            WHERE order_lines.line_total IS NULL
               OR abs(cast(raw_orders.order_total AS decimal(18, 2)) - order_lines.line_total) > 0.01
            """,
        )
        expected_completed_orders = scalar(
            connection,
            """
            SELECT count(DISTINCT orders.order_id)
            FROM staging.stg_orders AS orders
            INNER JOIN staging.stg_customers AS customers USING (customer_id)
            WHERE orders.order_status = 'completed'
            """,
        )
        actual_completed_orders = scalar(
            connection,
            "SELECT coalesce(sum(total_orders), 0) FROM analytics.fct_sales_performance",
        )
        expected_revenue = scalar(
            connection,
            """
            WITH orders_at_order_grain AS (
                SELECT orders.order_id, sum(orders.line_total) AS order_revenue
                FROM staging.stg_orders AS orders
                INNER JOIN staging.stg_customers AS customers USING (customer_id)
                WHERE orders.order_status = 'completed'
                GROUP BY orders.order_id
            )
            SELECT coalesce(sum(order_revenue), 0) FROM orders_at_order_grain
            """,
        )
        actual_revenue = scalar(
            connection,
            "SELECT coalesce(sum(total_revenue), 0) FROM analytics.fct_sales_performance",
        )

    checks = [
        CheckResult("raw customer count", raw_customers, "50"),
        CheckResult("raw order count", raw_orders, "100"),
        CheckResult("fact table has rows", fact_rows, "> 0"),
        CheckResult("raw customer IDs are populated", null_customer_ids, "0 missing"),
        CheckResult("raw order keys are populated", null_order_keys, "0 missing"),
        CheckResult("fact metrics are valid", invalid_fact_metrics, "0 invalid"),
        CheckResult("completed-order date coverage", date_coverage_gaps, "0 missing dates"),
        CheckResult("order item totals match raw order totals", item_total_drift, "0 mismatches"),
        CheckResult("completed order count reconciliation", actual_completed_orders, str(expected_completed_orders)),
        CheckResult(
            "completed revenue reconciliation",
            Decimal(str(actual_revenue)).quantize(Decimal("0.01")),
            str(Decimal(str(expected_revenue)).quantize(Decimal("0.01"))),
        ),
    ]

    failures = [
        check
        for check in checks
        if (
            (check.name == "raw customer count" and check.actual != 50)
            or (check.name == "raw order count" and check.actual != 100)
            or (check.name == "fact table has rows" and check.actual <= 0)
            or (check.name in {
                "raw customer IDs are populated",
                "raw order keys are populated",
                "fact metrics are valid",
                "completed-order date coverage",
                "order item totals match raw order totals",
            } and check.actual != 0)
            or (check.name == "completed order count reconciliation" and check.actual != expected_completed_orders)
            or (check.name == "completed revenue reconciliation" and Decimal(str(actual_revenue)).quantize(Decimal("0.01")) != Decimal(str(expected_revenue)).quantize(Decimal("0.01")))
        )
    ]
    for check in checks:
        print(f"PASS: {check.name}: {check.actual} (expected {check.expected})")
    if failures:
        details = "; ".join(f"{check.name}={check.actual} (expected {check.expected})" for check in failures)
        raise AssertionError(f"Pipeline validation failed: {details}")
    return checks


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-path",
        type=Path,
        default=DEFAULT_DATABASE_PATH,
        help="Path to the DuckDB database file (default: %(default)s)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_arguments()
    validate(arguments.database_path.resolve())
