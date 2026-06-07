"""Database bootstrap helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Union

from sqlalchemy import create_engine

from penna_data_platform.credentials.database import resolve_target_postgres_url


def apply_dwh_init_sql(sql_path: Union[str, Path]) -> str:
    """Apply the DWH initialization SQL file to the configured target database."""

    path = Path(sql_path)
    sql = path.read_text(encoding="utf-8")
    if not sql.strip():
        raise ValueError(f"DWH init SQL file is empty: {path}")

    engine = create_engine(resolve_target_postgres_url())
    raw_connection = engine.raw_connection()
    try:
        with raw_connection.cursor() as cursor:
            cursor.execute(sql)
        raw_connection.commit()
    except Exception:
        raw_connection.rollback()
        raise
    finally:
        raw_connection.close()
        engine.dispose()

    return str(path)
