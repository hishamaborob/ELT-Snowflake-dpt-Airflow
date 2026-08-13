"""Create DuckDB raw tables and load the generated e-commerce source files."""

from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

from init_duckdb import DEFAULT_DATABASE_PATH, initialize_database


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_DIRECTORY = PROJECT_ROOT / "data" / "raw"


def sql_path(path: Path) -> str:
    """Return a single-quoted SQL literal for a filesystem path."""
    return "'" + str(path).replace("'", "''") + "'"


def load_raw_tables(database_path: Path, raw_directory: Path) -> None:
    """Replace raw tables with the current CSV and JSON source files."""
    customers_path = raw_directory / "customers.csv"
    orders_path = raw_directory / "orders.json"
    missing_files = [str(path) for path in (customers_path, orders_path) if not path.is_file()]
    if missing_files:
        raise FileNotFoundError(
            "Generate source data before ingestion. Missing: " + ", ".join(missing_files)
        )

    initialize_database(database_path)
    with duckdb.connect(str(database_path)) as connection:
        connection.execute(
            f"CREATE OR REPLACE TABLE raw.RAW_CUSTOMERS AS "
            f"SELECT * FROM read_csv_auto({sql_path(customers_path)}, header = true)"
        )
        connection.execute(
            f"CREATE OR REPLACE TABLE raw.RAW_ORDERS AS "
            f"SELECT * FROM read_json_auto({sql_path(orders_path)}, format = 'array')"
        )
        customer_count = connection.execute("SELECT count(*) FROM raw.RAW_CUSTOMERS").fetchone()[0]
        order_count = connection.execute("SELECT count(*) FROM raw.RAW_ORDERS").fetchone()[0]

    print(f"Loaded {customer_count} rows into raw.RAW_CUSTOMERS")
    print(f"Loaded {order_count} rows into raw.RAW_ORDERS")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-path",
        type=Path,
        default=DEFAULT_DATABASE_PATH,
        help="Path to the DuckDB database file (default: %(default)s)",
    )
    parser.add_argument(
        "--raw-directory",
        type=Path,
        default=DEFAULT_RAW_DIRECTORY,
        help="Directory containing customers.csv and orders.json (default: %(default)s)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_arguments()
    load_raw_tables(arguments.database_path.resolve(), arguments.raw_directory.resolve())
