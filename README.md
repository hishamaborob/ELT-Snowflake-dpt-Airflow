# Local E-Commerce ELT Pipeline

A fully local learning project using Apache Airflow, PostgreSQL metadata storage, DuckDB, dbt-duckdb, and synthetic e-commerce data. Docker Compose runs the orchestration stack; DuckDB remains a file in `warehouse/ecommerce.duckdb`.

## Prerequisites

- Docker Desktop (or Docker Engine) with Docker Compose v2
- GNU Make or the system `make` command

## Full lifecycle

Run these commands from the project root.

1. Create the local development settings. The default Airflow credentials are `airflow` / `airflow`. On Linux, update `AIRFLOW_UID` in `.env` to the result of `id -u`.

   ```bash
   cp .env.example .env
   ```

2. Build the Airflow image and initialize the local DuckDB warehouse.

   ```bash
   make bootstrap
   ```

3. Start PostgreSQL, the Airflow Webserver, and the Airflow Scheduler.

   ```bash
   make up
   ```

4. Confirm the services are running, then open [http://localhost:8080](http://localhost:8080). Sign in with the credentials from `.env`.

   ```bash
   make status
   ```

5. Test one full orchestrated pipeline run. This executes the Airflow DAG, generates 50 customers and 100 orders, loads DuckDB, builds dbt models, runs dbt tests, then validates raw-to-curated metric reconciliation.

   ```bash
   make test
   ```

   To execute the same data pipeline without Airflow, use:

   ```bash
   make pipeline
   make validate
   ```

6. Stop the containers when finished. This preserves the PostgreSQL Docker volume and the local DuckDB/data files for the next run.

   ```bash
   make down
   ```

## Everyday commands

```bash
make help       # List every command
make logs       # Follow scheduler and webserver logs
make dag-test   # Run only the Airflow DAG test
make validate   # Run only the read-only warehouse checks
```

## Pipeline flow

```text
Airflow DAG
  generate_and_upload_data → ingest_to_duckdb → run_dbt_transformations

Synthetic files → DuckDB raw tables → dbt staging views → sales fact table → validation
```

See [the phase guides](docs/) for the implementation details and architecture diagrams for each phase.
