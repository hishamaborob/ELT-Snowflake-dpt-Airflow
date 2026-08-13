"""Create the local DuckDB warehouse and its base schemas."""

from __future__ import annotations

import argparse
from pathlib import Path

import duckdb


DEFAULT_DATABASE_PATH = Path(__file__).resolve().parents[1] / "warehouse" / "ecommerce.duckdb"
SCHEMAS = ("raw", "staging", "analytics")


def initialize_database(database_path: Path) -> None:
    """Create the DuckDB file and required schemas without removing existing data."""
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(database_path)) as connection:
        for schema in SCHEMAS:
            connection.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")

    print(f"DuckDB warehouse initialized at {database_path}")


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
    initialize_database(arguments.database_path.resolve())
