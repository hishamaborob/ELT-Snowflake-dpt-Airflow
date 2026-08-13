# Phase 1 Architecture

```mermaid
flowchart LR
    Developer["Developer machine"] --> Compose["Docker Compose"]

    subgraph Compose["Local Docker Compose stack"]
        Postgres["PostgreSQL 16\nAirflow metadata"]
        Init["airflow-init\nMigrations + admin user"]
        Webserver["Airflow Webserver\nlocalhost:8080"]
        Scheduler["Airflow Scheduler\nLocalExecutor"]

        Init --> Postgres
        Webserver --> Postgres
        Scheduler --> Postgres
    end

    subgraph Host["Host-mounted project directories"]
        Dags["dags/"]
        Logs["logs/"]
        Plugins["plugins/"]
        Scripts["scripts/"]
        Data["data/raw/"]
        Warehouse["warehouse/ecommerce.duckdb\nraw, staging, analytics"]
        Dbt["dbt/"]
    end

    Webserver --- Dags
    Scheduler --- Dags
    Scheduler --- Scripts
    Scheduler --- Data
    Scheduler --- Warehouse
    Scheduler --- Dbt
    Webserver --- Logs
    Scheduler --- Logs
    Webserver --- Plugins
    Scheduler --- Plugins

    InitScript["scripts/init_duckdb.py"] --> Warehouse
```
