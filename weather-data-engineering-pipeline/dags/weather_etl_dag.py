from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from weather_pipeline.cli import run_pipeline

default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5)
}

with DAG(
    dag_id="weather_data_engineering_pipeline",
    description="Extract, transform and load multi-city weather observations",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["weather", "etl", "portfolio"]
) as dag:
    run_weather_etl = PythonOperator(
        task_id="extract_transform_load_weather",
        python_callable=run_pipeline,
        op_kwargs={"load_postgres": True, "archive_s3": False}
    )
