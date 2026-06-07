"""Load extracted dataframes into PostgreSQL raw schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import sqlalchemy as sa
from sqlalchemy import text
from sqlalchemy.engine import Engine

from penna_data_platform.common.exceptions import LoadError
from penna_data_platform.contracts.models import ColumnContract, DataContract


@dataclass(frozen=True)
class LoadResult:
    """Result returned after loading a dataframe."""

    schema: str
    table: str
    row_count: int
    mode: str


def load_dataframe_to_raw(dataframe, contract: DataContract, engine: Engine) -> LoadResult:
    """Load the extracted dataframe into the raw target table."""

    if contract.target.schema_name != "raw":
        raise LoadError(
            "This example loader only writes to schema raw, got "
            f"{contract.target.schema_name}"
        )

    with engine.begin() as connection:
        connection.execute(
            text(f"create schema if not exists {contract.target.schema_name}")
        )

    if_exists = "replace" if contract.extraction.mode == "full" else "append"
    dataframe.to_sql(
        name=contract.target.table,
        con=engine,
        schema=contract.target.schema_name,
        if_exists=if_exists,
        index=False,
        dtype=_postgres_dtype_mapping(contract),
    )

    return LoadResult(
        schema=contract.target.schema_name,
        table=contract.target.table,
        row_count=len(dataframe),
        mode=contract.extraction.mode,
    )


def _postgres_dtype_mapping(contract: DataContract) -> Dict[str, sa.types.TypeEngine]:
    """Map YAML data types to SQLAlchemy/PostgreSQL types for source column names."""

    return {
        column.source_name: _postgres_type_for_column(column)
        for column in contract.columns
    }


def _postgres_type_for_column(column: ColumnContract) -> sa.types.TypeEngine:
    if column.data_type == "bigint":
        return sa.BigInteger()
    if column.data_type == "boolean":
        return sa.Boolean()
    if column.data_type == "date":
        return sa.Date()
    if column.data_type == "decimal":
        return sa.Numeric(
            precision=column.precision or 18,
            scale=column.scale if column.scale is not None else 2,
        )
    if column.data_type == "float":
        return sa.Float()
    if column.data_type == "integer":
        return sa.Integer()
    if column.data_type == "timestamp":
        return sa.DateTime(timezone=False)

    return sa.Text()
