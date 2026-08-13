COMPOSE := docker compose
AIRFLOW_SERVICE := airflow-webserver
DUCKDB_SERVICE := duckdb-init
PROJECT_PATH := /opt/airflow/project
DBT_COMMAND := /opt/airflow/dbt-venv/bin/dbt
AIRFLOW_TEST_DATE ?= 2026-08-13

.DEFAULT_GOAL := help

.PHONY: help build init-db bootstrap up down status logs generate ingest dbt-run dbt-test transform pipeline dag-test validate test

help: ## Show available commands.
	@awk 'BEGIN {FS = ":.*##"}; /^[a-zA-Z0-9_-]+:.*##/ {printf "%-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build the local Airflow and dbt image.
	$(COMPOSE) build

init-db: ## Create the local DuckDB warehouse and its schemas.
	$(COMPOSE) run --rm $(DUCKDB_SERVICE)

bootstrap: build init-db ## Build the image and initialize DuckDB.

up: ## Start PostgreSQL, the Airflow webserver, and scheduler.
	$(COMPOSE) up -d postgres $(AIRFLOW_SERVICE) airflow-scheduler

down: ## Stop the local Docker Compose stack and retain data volumes.
	$(COMPOSE) down

status: ## Show Docker Compose service status.
	$(COMPOSE) ps

logs: ## Follow Airflow scheduler and webserver logs.
	$(COMPOSE) logs --follow $(AIRFLOW_SERVICE) airflow-scheduler

generate: ## Generate 50 customers and 100 nested orders in data/raw/.
	$(COMPOSE) run --rm --entrypoint python $(DUCKDB_SERVICE) $(PROJECT_PATH)/scripts/extract_load.py

ingest: ## Replace DuckDB raw tables with the generated CSV and JSON data.
	$(COMPOSE) run --rm --entrypoint python $(DUCKDB_SERVICE) $(PROJECT_PATH)/scripts/setup_duckdb.py

dbt-run: ## Build the staging and analytics dbt models.
	$(COMPOSE) run --rm --entrypoint sh $(DUCKDB_SERVICE) -c 'cd $(PROJECT_PATH)/dbt && DUCKDB_PATH=$(PROJECT_PATH)/warehouse/ecommerce.duckdb $(DBT_COMMAND) run --profiles-dir .'

dbt-test: ## Run dbt data-quality tests.
	$(COMPOSE) run --rm --entrypoint sh $(DUCKDB_SERVICE) -c 'cd $(PROJECT_PATH)/dbt && DUCKDB_PATH=$(PROJECT_PATH)/warehouse/ecommerce.duckdb $(DBT_COMMAND) test --profiles-dir .'

transform: dbt-run dbt-test ## Build and test dbt transformations.

pipeline: generate ingest transform ## Run the full ELT pipeline without Airflow.

dag-test: ## Execute an end-to-end Airflow DAG test; override with AIRFLOW_TEST_DATE=YYYY-MM-DD.
	$(COMPOSE) run --rm $(AIRFLOW_SERVICE) airflow dags test ecommerce_elt_dag $(AIRFLOW_TEST_DATE)

validate: ## Run read-only raw-to-curated validation and drift checks.
	$(COMPOSE) run --rm --entrypoint python $(DUCKDB_SERVICE) $(PROJECT_PATH)/scripts/validate_pipeline.py

test: dag-test validate ## Execute the Airflow pipeline, then validate its warehouse outputs.
