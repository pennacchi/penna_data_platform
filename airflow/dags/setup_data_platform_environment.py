"""Environment setup DAG for the Penna Data Platform."""

from __future__ import annotations

import os
from datetime import timedelta

from airflow.decorators import dag, task
from airflow.utils.dates import days_ago

from penna_data_platform.db.bootstrap import apply_dwh_init_sql


DWH_INIT_SQL_PATH = os.getenv(
    "PENNA_DWH_INIT_SQL_PATH",
    "/app/infra/postgres/init.sql",
)


@dag(
    dag_id="setup_data_platform_environment",
    description="Apply DWH schemas and metadata objects for the configured target.",
    schedule_interval=None,
    start_date=days_ago(1),
    catchup=False,
    default_args={
        "owner": "penna_data_platform",
        "depends_on_past": False,
        "retries": 3,
        "retry_delay": timedelta(minutes=1),
    },
    tags=["setup", "dwh", "penna"],
)
def setup_data_platform_environment():
    @task
    def apply_dwh_bootstrap(sql_path: str) -> dict[str, str]:
        applied_path = apply_dwh_init_sql(sql_path)
        return {"applied_sql_path": applied_path}

    apply_dwh_bootstrap(DWH_INIT_SQL_PATH)


setup_data_platform_environment()
