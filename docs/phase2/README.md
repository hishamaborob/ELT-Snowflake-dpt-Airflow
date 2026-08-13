# Phase 2: Extract and Load Synthetic E-Commerce Data

## Goal

Generate deterministic local e-commerce source data and ingest it into the DuckDB `raw` schema. No external API, object store, or cloud database is used.

## Files created

- `scripts/extract_load.py` creates 50 customer profiles in `data/raw/customers.csv` and 100 orders with nested line items in `data/raw/orders.json`.
- `scripts/setup_duckdb.py` initializes the warehouse if necessary, replaces `raw.RAW_CUSTOMERS` and `raw.RAW_ORDERS`, and loads the CSV/JSON files with DuckDB file readers.

## Commands

Run the two steps locally after installing the project requirements:

```bash
python scripts/extract_load.py
python scripts/setup_duckdb.py
```

Or run them in the built Docker image (the same paths will be used later by Airflow):

```bash
docker compose run --rm --entrypoint python duckdb-init \
  /opt/airflow/project/scripts/extract_load.py
docker compose run --rm --entrypoint python duckdb-init \
  /opt/airflow/project/scripts/setup_duckdb.py
```

Inspect the ingestion result:

```bash
docker compose run --rm --entrypoint python duckdb-init -c "import duckdb; c = duckdb.connect('/opt/airflow/project/warehouse/ecommerce.duckdb', read_only=True); print(c.sql('select count(*) as customers from raw.raw_customers')); print(c.sql('select count(*) as orders from raw.raw_orders'))"
```

## Assumptions

- Generation uses a fixed seed so the example is repeatable; rerunning it replaces the two source files with the same logical dataset.
- Ingestion uses `CREATE OR REPLACE TABLE`, so rerunning it refreshes the raw tables instead of accumulating duplicate records.
- `raw.RAW_ORDERS.items` is a nested list of item structures. Phase 3 will flatten it for analytics models.
