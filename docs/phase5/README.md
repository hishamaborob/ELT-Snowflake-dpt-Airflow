# Phase 5: Verification and Drift Testing

## Goal

Verify that the local ELT pipeline produced complete, internally consistent curated data. The validation script exits non-zero when required data volumes, key fields, dates, or business-metric reconciliations drift from expectations.

## Files created

- `scripts/validate_pipeline.py` queries the local DuckDB warehouse and asserts source counts, curated data quality, date coverage, and raw-to-curated reconciliations.

## Validation coverage

- Confirms exactly 50 raw customers and 100 raw orders from the deterministic generator.
- Confirms `analytics.fct_sales_performance` has rows and no invalid date, revenue, order-count, or average-order-value values.
- Confirms customer/order keys are populated and every completed raw-order date appears in the fact table.
- Reconciles every raw order total against its flattened `staging.stg_orders` item totals.
- Reconciles the fact table's completed-order count and revenue against the staged completed orders joined to valid customers.

## Commands

Use `make test` to run the full Airflow workflow and all validation checks, or `make validate` to validate the current warehouse state.

Run the full orchestration first, then execute validation locally:

```bash
python scripts/validate_pipeline.py
```

Or run it through the built local image:

```bash
docker compose run --rm --entrypoint python duckdb-init \
  /opt/airflow/project/scripts/validate_pipeline.py
```

To run a full test pipeline execution before validation:

```bash
docker compose run --rm airflow-webserver \
  airflow dags test ecommerce_elt_dag 2026-08-13
docker compose run --rm --entrypoint python duckdb-init \
  /opt/airflow/project/scripts/validate_pipeline.py
```

## Assumptions

- The Phase 2 generator's fixed seed makes the expected 50-customer and 100-order counts stable.
- Sales business logic counts completed orders only and derives revenue from flattened order-line totals.
- The script validates the latest state of the shared local DuckDB file; it does not alter pipeline data.
