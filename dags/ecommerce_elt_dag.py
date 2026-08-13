"""Orchestrate the local e-commerce ELT workflow from raw files to dbt models."""

from __future__ import annotations

from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_ROOT = "/opt/airflow/project"
SCRIPTS_DIRECTORY = f"{PROJECT_ROOT}/scripts"
DBT_DIRECTORY = f"{PROJECT_ROOT}/dbt"
WAREHOUSE_PATH = f"{PROJECT_ROOT}/warehouse/ecommerce.duckdb"
RAW_DIRECTORY = f"{PROJECT_ROOT}/data/raw"

default_args = {
    "owner": "local-elt",
    "retries": 1,
}

with DAG(
    dag_id="ecommerce_elt_dag",
    description="Generate, ingest, and transform local e-commerce data.",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["ecommerce", "elt", "duckdb", "dbt"],
) as dag:
    generate_and_upload_data = BashOperator(
        task_id="generate_and_upload_data",
        bash_command=(
            "set -euo pipefail\n"
            f"python {SCRIPTS_DIRECTORY}/extract_load.py "
            f"--raw-directory {RAW_DIRECTORY}"
        ),
    )

    ingest_to_duckdb = BashOperator(
        task_id="ingest_to_duckdb",
        bash_command=(
            "set -euo pipefail\n"
            f"python {SCRIPTS_DIRECTORY}/setup_duckdb.py "
            f"--database-path {WAREHOUSE_PATH} "
            f"--raw-directory {RAW_DIRECTORY}"
        ),
    )

    run_dbt_transformations = BashOperator(
        task_id="run_dbt_transformations",
        bash_command=(
            "set -euo pipefail\n"
            f"cd {DBT_DIRECTORY}\n"
            f"DUCKDB_PATH={WAREHOUSE_PATH} "
            "/opt/airflow/dbt-venv/bin/dbt run --profiles-dir .\n"
            f"DUCKDB_PATH={WAREHOUSE_PATH} "
            "/opt/airflow/dbt-venv/bin/dbt test --profiles-dir ."
        ),
    )

    generate_and_upload_data >> ingest_to_duckdb >> run_dbt_transformations
