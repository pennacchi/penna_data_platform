"""Database connection resolution."""

from __future__ import annotations

import os
from typing import Optional

from sqlalchemy.engine import URL

from penna_data_platform.common.exceptions import ContractError
from penna_data_platform.common.naming import normalize_env_key
from penna_data_platform.contracts.models import SourceContract


def resolve_source_database_url(source: SourceContract) -> str:
    """Resolve a source SQLAlchemy URL from env vars, Airflow, or local defaults."""

    env_key = f"PENNA_CONNECTION_{normalize_env_key(source.connection_id)}"
    if os.getenv(env_key):
        return os.environ[env_key]

    airflow_uri = _try_airflow_connection_uri(source.connection_id)
    if airflow_uri:
        return airflow_uri

    raise ContractError(
        "Could not resolve source connection. Define "
        f"{env_key} or an Airflow connection named {source.connection_id}."
    )


def resolve_target_postgres_url() -> str:
    """Resolve the target PostgreSQL SQLAlchemy URL."""

    if os.getenv("PENNA_TARGET_POSTGRES_URI"):
        return os.environ["PENNA_TARGET_POSTGRES_URI"]

    user = _first_env("DWH_POSTGRES_USER", "POSTGRES_USER", default="postgres")
    password = _first_env(
        "DWH_POSTGRES_PASSWORD",
        "POSTGRES_PASSWORD",
        default="postgres",
    )
    host = _first_env("DWH_POSTGRES_HOST", "POSTGRES_HOST", default="dwh-postgres")
    port = int(_first_env("DWH_POSTGRES_PORT", "POSTGRES_PORT", default="5432"))
    database = _first_env(
        "DWH_POSTGRES_DB",
        "POSTGRES_DB",
        default="penna_data_platform",
    )
    sslmode = os.getenv("DWH_POSTGRES_SSLMODE")
    query = {"sslmode": sslmode} if sslmode else {}

    return str(
        URL.create(
            "postgresql+psycopg2",
            username=user,
            password=password,
            host=host,
            port=port,
            database=database,
            query=query,
        )
    )


def _first_env(*names: str, default: str) -> str:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return default


def _try_airflow_connection_uri(connection_id: str) -> Optional[str]:
    """Try to resolve a SQLAlchemy URI from Airflow without requiring Airflow locally."""

    try:
        from airflow.hooks.base import BaseHook
    except Exception:
        return None

    try:
        connection = BaseHook.get_connection(connection_id)
    except Exception:
        return None

    if connection.conn_type in {"mssql", "sqlserver"}:
        driver = connection.extra_dejson.get(
            "driver",
            os.getenv("MSSQL_ODBC_DRIVER", "ODBC Driver 18 for SQL Server"),
        )
        query = {"driver": driver}
        if connection.extra_dejson.get("trust_server_certificate"):
            query["TrustServerCertificate"] = connection.extra_dejson[
                "trust_server_certificate"
            ]
        if connection.extra_dejson.get("tds_version"):
            query["TDS_Version"] = connection.extra_dejson["tds_version"]
        return str(
            URL.create(
                "mssql+pyodbc",
                username=connection.login,
                password=connection.password,
                host=connection.host,
                port=connection.port,
                database=connection.schema,
                query=query,
            )
        )

    return connection.get_uri()
