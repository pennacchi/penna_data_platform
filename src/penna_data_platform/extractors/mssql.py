"""SQL Server table extraction driven by YAML contracts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from penna_data_platform.contracts.models import DataContract
from penna_data_platform.db.identifiers import quote_sql_server_identifier


@dataclass(frozen=True)
class ExtractionResult:
    """Result returned by a source extraction."""

    dataframe: pd.DataFrame
    extracted_at: datetime
    query: str


def build_select_query(contract: DataContract) -> str:
    """Build a SQL Server SELECT that extracts only columns declared in YAML."""

    selected_columns = ",\n  ".join(
        quote_sql_server_identifier(column.source_name) for column in contract.columns
    )
    source_schema = quote_sql_server_identifier(contract.source.schema_name)
    source_table = quote_sql_server_identifier(contract.source.table)

    query = f"select\n  {selected_columns}\nfrom {source_schema}.{source_table}"
    if contract.extraction.where:
        query = f"{query}\nwhere {contract.extraction.where}"

    return query


def extract_sql_server_table(contract: DataContract, engine: Engine) -> ExtractionResult:
    """Extract a SQL Server table according to the contract."""

    if contract.source.type not in {"sql_server", "mssql", "database"}:
        raise ValueError(
            "Unsupported source type for SQL Server extractor: "
            f"{contract.source.type}"
        )

    query = build_select_query(contract)
    dataframe = pd.read_sql_query(text(query), engine)
    return ExtractionResult(
        dataframe=dataframe,
        extracted_at=datetime.now(timezone.utc),
        query=query,
    )
