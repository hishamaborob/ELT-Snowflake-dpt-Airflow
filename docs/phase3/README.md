# Phase 3: dbt Transformations

## Goal

Transform the Phase 2 DuckDB raw tables into typed staging views and a daily sales fact table with dbt-duckdb. All models execute against the local `warehouse/ecommerce.duckdb` file.

## Files created

- `dbt/dbt_project.yml` and `dbt/profiles.yml` configure the `ecommerce_elt` dbt project and its local DuckDB target.
- `dbt/models/sources.yml` maps dbt sources to `raw.RAW_CUSTOMERS` and `raw.RAW_ORDERS`.
- `dbt/models/stg_customers.sql` deduplicates customer IDs and casts profile fields.
- `dbt/models/stg_orders.sql` flattens each nested order item into an order-line row.
- `dbt/models/fct_sales_performance.sql` creates `analytics.fct_sales_performance`, with daily completed-order revenue, order count, and average order value.
- `dbt/macros/generate_schema_name.sql` ensures configured schemas remain exactly `staging` and `analytics`, rather than receiving dbt's default target-schema prefix.

## Commands

First complete Phase 2 so the `raw` tables exist. Then run dbt locally from the project directory:

```bash
cd dbt
dbt run --profiles-dir .
dbt test --profiles-dir .
```

From the Docker image, use dbt's isolated virtual environment and the container warehouse path:

```bash
docker compose run --rm --entrypoint sh duckdb-init -c \
  "cd /opt/airflow/project/dbt && DUCKDB_PATH=/opt/airflow/project/warehouse/ecommerce.duckdb /opt/airflow/dbt-venv/bin/dbt run --profiles-dir ."
```

Query the final fact table:

```bash
docker compose run --rm --entrypoint python duckdb-init -c \
  "import duckdb; c = duckdb.connect('/opt/airflow/project/warehouse/ecommerce.duckdb', read_only=True); print(c.sql('select * from analytics.fct_sales_performance order by order_date'))"
```

## Assumptions

- Sales metrics include only orders whose status is `completed`; processing and cancelled orders remain available in `staging.stg_orders` but do not contribute to revenue.
- The generated source data uses USD only, but the fact table includes `currency` so the model stays valid if future input includes multiple currencies.
- Use `DUCKDB_PATH` to override the profile's relative default when executing dbt outside the `dbt/` directory.
