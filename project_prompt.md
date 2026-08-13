Act as a Senior Data Engineer. Help me build a 100% local ELT pipeline project step-by-step for learning purposes.

Tech Stack:
- DuckDB as the local analytical warehouse
- Apache Airflow running locally via Docker Compose
- Python 3.11+ (using duckdb, pandas, faker, and optionally boto3 if a local S3-compatible landing zone is added)
- dbt-duckdb
- Optional local object-storage compatibility via MinIO only if needed for an S3-like landing zone; not required for the core workflow

Please generate the codebase, configurations, and scripts divided into the following 5 phases. For each phase, also create a dedicated markdown guide and a Mermaid-based architecture diagram so the project remains easy to understand and review.

Required documentation for each phase:
- Create a markdown guide file in a phase-specific folder such as `docs/phase1/README.md`.
- Include a short explanation of the goal, files created, required commands, and any assumptions.
- Create a companion architecture file such as `docs/phase1/architecture.md` containing a Mermaid diagram showing the components and flow for that phase.
- Keep the documentation aligned with the actual code/configuration produced in that phase.

Pause after generating each phase and ask me if I am ready to proceed to the next one.

---

### PHASE 1: INFRASTRUCTURE SETUP & CONTAINERS
1. Provide a single unified `docker-compose.yml` file that spins up Apache Airflow (WebServer, Scheduler, and a Local Executor) and a lightweight PostgreSQL metadata database for Airflow. Do not use LocalStack or any Snowflake emulator. Ensure Airflow mounts local directories for DAGs, logs, plugins, and the local DuckDB database file.
2. Provide an initialization script or setup utility (`init_duckdb.py` or `init_duckdb.sql`) that creates a local DuckDB database file such as `warehouse/ecommerce.duckdb` and prepares the required schemas (`raw`, `analytics`, and any staging views or tables) before the ELT starts.
3. Provide a `requirements.txt` file containing all needed dependencies for Python, Airflow, dbt, DuckDB, and data generation.

### PHASE 2: PYTHON EXTRACT & LOAD SCRIPTS
1. Write a standalone Python script (`extract_load.py`) that uses `faker` or synthetic generation to create 100 mock e-commerce orders (including nested JSON items) and 50 mock customer profiles. Save the customer profiles as a `.csv` file and the orders as a `.json` file in a local directory such as `data/raw/`.
2. Write a second Python script (`setup_duckdb.py`) that uses `duckdb` to connect to the local database file, create the raw tables (`RAW_ORDERS` and `RAW_CUSTOMERS`), and load the generated files into those tables using DuckDB SQL and file ingestion patterns such as `read_csv_auto`, `read_json_auto`, or `COPY`.
3. The warehouse design should follow a local-first approach: keep the raw files and DuckDB database in the repo or a local `warehouse/` folder, so the project runs entirely without external services or paid emulators.

### PHASE 3: dbt TRANSFORMATION MODELS
1. Create a standard dbt directory skeleton (`dbt_project.yml`) and a local `profiles.yml` file configured to connect to the local DuckDB file, using the `duckdb` adapter and a database path such as `warehouse/ecommerce.duckdb`.
2. Write three dbt SQL models inside `models/`:
   - `stg_customers.sql`: Deduplicates and casts fields from `RAW_CUSTOMERS`.
   - `stg_orders.sql`: Flattens the nested JSON objects inside the `RAW_ORDERS` table into individual structured rows.
   - `fct_sales_performance.sql`: Joins orders and customers to compute daily total revenue, total orders, and average order value.
3. Ensure the models are compatible with DuckDB SQL semantics and use local file-based execution rather than any cloud warehouse or emulator.

### PHASE 4: AIRFLOW DAG ORCHESTRATION
1. Write an Airflow DAG script (`ecommerce_elt_dag.py`) inside the `/dags` directory.
2. The DAG must execute the following sequential workflow:
   - Task 1: `generate_and_upload_data` (Uses a `BashOperator` or `PythonOperator` to trigger the script from Phase 2).
   - Task 2: `ingest_to_duckdb` (Triggers the DuckDB setup and ingestion script from Phase 2).
   - Task 3: `run_dbt_transformations` (Uses a `BashOperator` to execute `dbt run` against the local dbt project).
3. Set up the task dependencies clearly using bitshift operators (`task1 >> task2 >> task3`).
4. Make sure the DAG uses environment variables or local paths that point to the repo's DuckDB database file and raw data files.

### PHASE 5: PROJECT VERIFICATION & DRIFT TESTING
1. Provide a validation script to connect to the local DuckDB database and query the final `fct_sales_performance` table or view.
2. Assert that the data processed through the pipeline is correct by checking basic conditions such as row counts, non-null key values, revenue totals, and date coverage.
3. Include a lightweight drift or sanity check to verify the raw-to-curated transformation still matches expected business logic.

---

Let's begin with Phase 1. Generate the Docker configuration combining Airflow and the local DuckDB workflow, along with the environment requirements.

