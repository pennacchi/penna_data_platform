"""End-to-end SQL Server extraction pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Union

from penna_data_platform.contracts import load_contract
from penna_data_platform.db.engines import create_source_engine, create_target_engine
from penna_data_platform.extractors.mssql import extract_sql_server_table
from penna_data_platform.loaders.postgres_raw import load_dataframe_to_raw
from penna_data_platform.storage.s3_parquet import save_dataframe_as_parquet
from penna_data_platform.validators.dataframe_validator import validate_dataframe
from penna_data_platform.validators.source_schema_validator import validate_source_schema


def run_sql_server_to_raw_pipeline(contract_path: Union[str, Path]) -> Dict[str, object]:
    """Run validation, extraction, parquet storage, and raw load for one contract."""
 
    contract = load_contract(contract_path) # Guarantee we have a valid contract
    source_engine = create_source_engine(contract)
    target_engine = create_target_engine()

    validate_source_schema(source_engine, contract) # Validate schema (columns and types) before extraction
    extraction_result = extract_sql_server_table(contract, source_engine)
    validate_dataframe(extraction_result.dataframe, contract)
    stored_object = save_dataframe_as_parquet(
        extraction_result.dataframe,
        contract,
        extraction_result.extracted_at,
    )
    load_result = load_dataframe_to_raw(
        extraction_result.dataframe,
        contract,
        target_engine,
    )

    return {
        "dataset": contract.dataset,
        "source": f"{contract.source.schema}.{contract.source.table}",
        "raw_table": f"{load_result.schema}.{load_result.table}",
        "rows": load_result.row_count,
        "parquet_uri": stored_object.uri,
        "extracted_at": extraction_result.extracted_at.isoformat(),
    }
