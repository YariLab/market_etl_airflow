"""
Airflow DAG: extract >> transform >> load >> quality_check
Note: for local learning, mount this folder into Airflow and set PYTHONPATH.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import sys

from airflow import DAG
from airflow.operators.python import PythonOperator

# Allow importing project package inside Airflow container/worker
PROJECT_ROOT = Path("/opt/airflow/project")
if PROJECT_ROOT.exists():
    sys.path.insert(0, str(PROJECT_ROOT))

from src.extract import run_extract
from src.transform import run_transform
from src.load import run_load
from src.quality import run_quality_checks


def _extract():
    return run_extract()


def _transform():
    return run_transform()


def _load():
    # inside docker network host is service name
    return run_load(host="postgres")


def _quality():
    return run_quality_checks(host="postgres")


default_args = {
    "owner": "yaroslav",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="market_etl_daily",
    description="ETL/ELT demo: market data -> Postgres",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["etl", "elt", "postgres", "pandas"],
) as dag:

    extract = PythonOperator(task_id="extract", python_callable=_extract)
    transform = PythonOperator(task_id="transform", python_callable=_transform)
    load = PythonOperator(task_id="load", python_callable=_load)
    quality = PythonOperator(task_id="quality_check", python_callable=_quality)

    extract >> transform >> load >> quality