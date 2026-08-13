"""Generate deterministic synthetic e-commerce source files for the local ELT pipeline."""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import UTC, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from faker import Faker


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_DIRECTORY = PROJECT_ROOT / "data" / "raw"
CUSTOMER_COUNT = 50
ORDER_COUNT = 100
RANDOM_SEED = 20260813

PRODUCTS = (
    ("SKU-1001", "Wireless Mouse", "electronics", Decimal("24.99")),
    ("SKU-1002", "Mechanical Keyboard", "electronics", Decimal("89.99")),
    ("SKU-1003", "Reusable Water Bottle", "home", Decimal("18.50")),
    ("SKU-1004", "Canvas Backpack", "accessories", Decimal("54.00")),
    ("SKU-1005", "Cotton T-Shirt", "apparel", Decimal("22.00")),
    ("SKU-1006", "Desk Lamp", "home", Decimal("39.95")),
    ("SKU-1007", "Notebook Set", "stationery", Decimal("12.75")),
    ("SKU-1008", "Bluetooth Speaker", "electronics", Decimal("65.00")),
)


def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def generate_customers(fake: Faker) -> list[dict[str, str]]:
    customers: list[dict[str, str]] = []
    for customer_number in range(1, CUSTOMER_COUNT + 1):
        customers.append(
            {
                "customer_id": f"CUST-{customer_number:04d}",
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": fake.unique.email(),
                "phone": fake.phone_number(),
                "city": fake.city(),
                "country": fake.country_code(),
                "created_at": fake.date_time_between(
                    start_date="-2y", end_date="-30d", tzinfo=UTC
                ).isoformat(),
            }
        )
    return customers


def generate_orders(customers: list[dict[str, str]], rng: random.Random) -> list[dict[str, object]]:
    end_timestamp = datetime(2026, 8, 13, 12, 0, tzinfo=UTC)
    orders: list[dict[str, object]] = []
    for order_number in range(1, ORDER_COUNT + 1):
        items: list[dict[str, object]] = []
        for product_id, product_name, category, unit_price in rng.sample(PRODUCTS, k=rng.randint(1, 4)):
            quantity = rng.randint(1, 3)
            items.append(
                {
                    "product_id": product_id,
                    "product_name": product_name,
                    "category": category,
                    "quantity": quantity,
                    "unit_price": float(unit_price),
                    "line_total": float(money(unit_price * quantity)),
                }
            )

        order_total = money(sum(Decimal(str(item["line_total"])) for item in items))
        orders.append(
            {
                "order_id": f"ORD-{order_number:05d}",
                "customer_id": rng.choice(customers)["customer_id"],
                "order_timestamp": (
                    end_timestamp - timedelta(days=rng.randint(0, 89), minutes=rng.randint(0, 1439))
                ).isoformat(),
                "status": rng.choices(("completed", "processing", "cancelled"), weights=(85, 10, 5))[0],
                "currency": "USD",
                "order_total": float(order_total),
                "items": items,
            }
        )
    return orders


def write_source_files(raw_directory: Path) -> tuple[Path, Path]:
    raw_directory.mkdir(parents=True, exist_ok=True)
    Faker.seed(RANDOM_SEED)
    fake = Faker()
    rng = random.Random(RANDOM_SEED)

    customers = generate_customers(fake)
    orders = generate_orders(customers, rng)
    customers_path = raw_directory / "customers.csv"
    orders_path = raw_directory / "orders.json"

    with customers_path.open("w", newline="", encoding="utf-8") as customers_file:
        writer = csv.DictWriter(customers_file, fieldnames=customers[0].keys())
        writer.writeheader()
        writer.writerows(customers)

    with orders_path.open("w", encoding="utf-8") as orders_file:
        json.dump(orders, orders_file, indent=2)

    print(f"Generated {len(customers)} customers at {customers_path}")
    print(f"Generated {len(orders)} orders at {orders_path}")
    return customers_path, orders_path


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raw-directory",
        type=Path,
        default=DEFAULT_RAW_DIRECTORY,
        help="Directory for generated source files (default: %(default)s)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_arguments()
    write_source_files(arguments.raw_directory.resolve())
