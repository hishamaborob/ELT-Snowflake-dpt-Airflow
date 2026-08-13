# Phase 4 Architecture

```mermaid
flowchart LR
    Trigger["Manual Airflow DAG trigger"] --> Generate["generate_and_upload_data\nextract_load.py"]
    Generate --> RawFiles["data/raw\ncustomers.csv + orders.json"]
    RawFiles --> Ingest["ingest_to_duckdb\nsetup_duckdb.py"]
    Ingest --> RawTables["DuckDB raw schema\nRAW_CUSTOMERS + RAW_ORDERS"]
    RawTables --> Transform["run_dbt_transformations\ndbt run + dbt test"]
    Transform --> Models["DuckDB staging + analytics schemas\nfct_sales_performance"]
```
