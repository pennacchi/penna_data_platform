"""Source schema validation for database contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from sqlalchemy import text
from sqlalchemy.engine import Engine

from penna_data_platform.common.exceptions import SourceSchemaError
from penna_data_platform.contracts.models import ColumnContract, DataContract


@dataclass(frozen=True)
class SourceColumn:
    """Column metadata returned by INFORMATION_SCHEMA."""

    name: str
    data_type: str
    is_nullable: bool
    numeric_precision: Optional[int]
    numeric_scale: Optional[int]


def validate_source_schema(engine: Engine, contract: DataContract) -> None:
    """Validate source columns and data types before extraction."""

    source_columns = _get_source_columns(engine, contract)
    missing_columns = [
        column.source_name
        for column in contract.columns
        if column.source_name.lower() not in source_columns
    ]
    if missing_columns:
        raise SourceSchemaError(
            f"Source {contract.source.schema_name}.{contract.source.table} is missing "
            f"columns declared in YAML: {missing_columns}"
        )

    for contract_column in contract.columns:
        source_column = source_columns[contract_column.source_name.lower()]
        _validate_column_type(source_column, contract_column)
        if not contract_column.nullable and source_column.is_nullable:
            raise SourceSchemaError(
                f"Column {contract_column.source_name} is nullable in source, "
                "but the contract declares nullable: false"
            )


def _get_source_columns(
    engine: Engine,
    contract: DataContract,
) -> Dict[str, SourceColumn]:
    query = text(
        """
        select
            column_name as column_name,
            data_type as data_type,
            is_nullable as is_nullable,
            numeric_precision as numeric_precision,
            numeric_scale as numeric_scale
        from information_schema.columns
        where table_schema = :schema
          and table_name = :table
        """
    )
    with engine.connect() as connection:
        rows = connection.execute(
            query,
            {"schema": contract.source.schema_name, "table": contract.source.table},
        ).mappings()
        columns = {
            row["column_name"].lower(): SourceColumn(
                name=row["column_name"],
                data_type=row["data_type"].lower(),
                is_nullable=row["is_nullable"].upper() == "YES",
                numeric_precision=row["numeric_precision"],
                numeric_scale=row["numeric_scale"],
            )
            for row in rows
        }

    if not columns:
        raise SourceSchemaError(
            "Source table not found: "
            f"{contract.source.schema_name}.{contract.source.table}"
        )

    return columns


def _validate_column_type(
    source_column: SourceColumn,
    contract_column: ColumnContract,
) -> None:
    mapped_type = _map_sql_server_type(source_column.data_type)
    if mapped_type != contract_column.data_type:
        raise SourceSchemaError(
            f"Column {contract_column.source_name} has source type "
            f"{source_column.data_type}, expected {contract_column.data_type}"
        )

    if contract_column.data_type == "decimal":
        if contract_column.precision and source_column.numeric_precision:
            if source_column.numeric_precision > contract_column.precision:
                raise SourceSchemaError(
                    f"Column {contract_column.source_name} precision "
                    f"{source_column.numeric_precision} exceeds contract precision "
                    f"{contract_column.precision}"
                )
        if (
            contract_column.scale is not None
            and source_column.numeric_scale is not None
        ):
            if source_column.numeric_scale > contract_column.scale:
                raise SourceSchemaError(
                    f"Column {contract_column.source_name} scale "
                    f"{source_column.numeric_scale} exceeds contract scale "
                    f"{contract_column.scale}"
                )


def _map_sql_server_type(sql_server_type: str) -> str:
    normalized = sql_server_type.lower()
    if normalized in {"bigint"}:
        return "bigint"
    if normalized in {"bit"}:
        return "boolean"
    if normalized in {"date"}:
        return "date"
    if normalized in {"decimal", "money", "numeric", "smallmoney"}:
        return "decimal"
    if normalized in {"float", "real"}:
        return "float"
    if normalized in {"int", "smallint", "tinyint"}:
        return "integer"
    if normalized in {
        "datetime",
        "datetime2",
        "datetimeoffset",
        "smalldatetime",
        "time",
    }:
        return "timestamp"
    if normalized in {
        "char",
        "nchar",
        "ntext",
        "nvarchar",
        "text",
        "uniqueidentifier",
        "varchar",
        "xml",
    }:
        return "string"
    return normalized
