FROM apache/airflow:2.10.5-python3.11

COPY --chown=airflow:root requirements-airflow.txt /opt/airflow/requirements-airflow.txt
COPY --chown=airflow:root requirements-dbt.txt /opt/airflow/requirements-dbt.txt

# Keep Airflow runtime libraries within Airflow's tested dependency set.
RUN pip install --no-cache-dir \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt" \
    -r /opt/airflow/requirements-airflow.txt

# dbt has its own dependency graph, so isolate it from Airflow. Future DAGs
# invoke /opt/airflow/dbt-venv/bin/dbt rather than the system Python's dbt.
RUN python -m venv /opt/airflow/dbt-venv \
    && /opt/airflow/dbt-venv/bin/pip install --no-cache-dir \
        -r /opt/airflow/requirements-dbt.txt
