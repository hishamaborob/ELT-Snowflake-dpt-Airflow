# Phase 1: Local Airflow and DuckDB Foundation

## Goal

Run Apache Airflow locally with Docker Compose, backed by PostgreSQL metadata storage, and prepare a file-based DuckDB warehouse for the later ELT phases. The entire project remains local; it does not use Snowflake, LocalStack, MinIO, or any cloud service.

## Files created

- `docker-compose.yml` defines PostgreSQL, the one-time Airflow initializer, Airflow Webserver, and Airflow Scheduler.
- `Dockerfile` builds an Airflow 2.10.5/Python 3.11 image with the project data dependencies.
- `requirements.txt` lists all project packages; `requirements-airflow.txt` and `requirements-dbt.txt` split them into compatible Docker installation environments.
- `scripts/init_duckdb.py` creates `warehouse/ecommerce.duckdb` and its `raw`, `staging`, and `analytics` schemas.
- `.env.example` documents local-only Airflow defaults; `.gitignore` excludes generated runtime data.

## Prerequisites

- Docker Desktop (or Docker Engine) with Docker Compose v2.
- Optional for running the initializer outside Docker: Python 3.11+ and `pip install -r requirements.txt`.

## Commands

For the common Docker workflow, run `make help` to see the project command shortcuts. The commands below remain available directly through Docker Compose.

1. Create local environment settings. On Linux, replace `50000` with `id -u` to prevent root-owned mounted files.

   ```bash
   cp .env.example .env
   ```

2. Build the local Airflow image.

   ```bash
   docker compose build
   ```

3. Initialize the DuckDB warehouse through the dedicated one-off service.

   ```bash
   docker compose run --rm duckdb-init
   ```

   Or, with a local Python environment that has the requirements installed:

   ```bash
   python scripts/init_duckdb.py
   ```

4. Initialize Airflow's metadata database and create the development admin user.

   ```bash
   docker compose up airflow-init
   ```

5. Start Airflow.

   ```bash
   docker compose up -d postgres airflow-webserver airflow-scheduler
   ```

6. Open [http://localhost:8080](http://localhost:8080) and sign in with `airflow` / `airflow` (or the values in `.env`).

7. Stop the local stack while retaining its PostgreSQL metadata volume.

   ```bash
   docker compose down
   ```

## Assumptions

- `LocalExecutor` is suitable for this single-machine learning project.
- The mounted repository directories are the shared contract for later scripts, dbt models, DAGs, logs, and the local DuckDB file.
- The development credentials are intentionally not production-safe.
- dbt is intentionally installed in `/opt/airflow/dbt-venv`; the Phase 4 DAG will invoke `/opt/airflow/dbt-venv/bin/dbt`.
