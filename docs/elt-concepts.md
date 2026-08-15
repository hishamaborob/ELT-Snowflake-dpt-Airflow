# ELT, DuckDB, Snowflake, and dbt Explained

## ELT versus ETL

Both ELT and ETL describe how data moves from source systems into useful reporting tables.

- **ETL** means **Extract → Transform → Load**: data is cleaned and reshaped before it enters the warehouse.
- **ELT** means **Extract → Load → Transform**: raw data enters the warehouse first, then transformations happen inside it.

This project uses ELT:

```text
Generate raw files → load raw data into DuckDB → use dbt to transform it
```

ELT is useful because the original raw data remains available for debugging and rebuilding. If business logic changes, the project can update and rerun the dbt SQL without regenerating or downloading source data. Modern analytical warehouses are designed to perform these transformations efficiently.

For example, the current sales model includes only completed orders. If that rule changes, update the dbt model and rerun it; the raw order data is already stored.

## What DuckDB does

DuckDB is this project's local analytical database. Think of it as a powerful database stored in one file:

```text
warehouse/ecommerce.duckdb
```

It holds the raw customer and order tables, clean staging models, and the final sales-report table.

DuckDB is a good fit for this learning project because it:

- Runs locally without a database server.
- Reads CSV and JSON files directly.
- Is fast for analytical SQL queries.
- Works offline and has no cloud cost.

## What Snowflake does

Snowflake is also an analytical warehouse: it stores data and lets people query it with SQL. The main difference is scale and location.

| DuckDB | Snowflake |
| --- | --- |
| Runs locally | Runs in the cloud |
| Data is commonly a local file | Data is managed in cloud storage |
| Suited to learning, small projects, and local analytics | Suited to large production workloads and teams |
| No ongoing infrastructure cost | Usage-based cloud cost |
| Easy for one person to use locally | Many people can query shared data concurrently |

DuckDB lets this project teach modern warehouse patterns without requiring a Snowflake account or cloud billing. The ELT and dbt patterns learned here can later be moved to Snowflake.

## Why dbt is needed

dbt, short for **data build tool**, organizes SQL transformations into repeatable data models.

Without dbt, transformation SQL often ends up in large scripts that are difficult to reuse, test, and review. dbt gives the project a clear transformation path:

```text
Raw tables
   ↓
stg_customers             clean customer data
stg_orders                flatten nested order items
   ↓
fct_sales_performance     daily sales report
```

dbt helps by:

- Keeping each transformation in a focused SQL file.
- Running models in their required order through model references.
- Testing data quality, such as ensuring customer IDs are not empty.
- Rebuilding models consistently after a logic change.
- Making transformations easy to version-control and review.

In simple terms:

- **DuckDB** is where the data lives.
- **dbt** turns raw data into clean reporting data.
- **Airflow** runs each pipeline step in the correct order.
- **Validation** confirms the final numbers match the source data.
