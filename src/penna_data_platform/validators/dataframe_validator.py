"""Extracted dataframe validation."""

from __future__ import annotations

from decimal import Decimal
from numbers import Integral, Number

import pandas as pd

from penna_data_platform.common.exceptions import DataFrameValidationError
from penna_data_platform.contracts.models import ColumnContract, DataContract


def validate_dataframe(dataframe: pd.DataFrame, contract: DataContract) -> None:
    """Validate that extracted data matches the YAML contract."""

    expected_columns = contract.source_column_names
    actual_columns = list(dataframe.columns)
    if actual_columns != expected_columns:
        raise DataFrameValidationError(
            f"Extracted columns differ from contract. Expected {expected_columns}, "
            f"got {actual_columns}"
        )

    for column in contract.columns:
        series = dataframe[column.source_name]
        if not column.nullable and series.isna().any():
            raise DataFrameValidationError(
                f"Column {column.source_name} contains null values"
            )
        if column.primary_key and series.duplicated().any():
            raise DataFrameValidationError(
                f"Primary key column {column.source_name} contains duplicates"
            )
        _validate_series_type(series, column)


def _validate_series_type(series: pd.Series, column: ColumnContract) -> None:
    non_null = series.dropna()
    if non_null.empty:
        return

    if column.data_type in {"integer", "bigint"}:
        if not pd.api.types.is_integer_dtype(series) and not _contains_only_ints(non_null):
            raise DataFrameValidationError(
                f"Column {column.source_name} must be integer-compatible"
            )
        return

    if column.data_type == "float":
        is_numeric = (
            pd.api.types.is_float_dtype(series)
            or pd.api.types.is_integer_dtype(series)
        )
        if not is_numeric:
            raise DataFrameValidationError(
                f"Column {column.source_name} must be float-compatible"
            )
        return

    if column.data_type == "boolean":
        if not pd.api.types.is_bool_dtype(series) and not _contains_only_booleans(non_null):
            raise DataFrameValidationError(
                f"Column {column.source_name} must be boolean-compatible"
            )
        return

    if column.data_type == "decimal":
        if not non_null.map(_is_decimal_compatible).all():
            raise DataFrameValidationError(
                f"Column {column.source_name} must be decimal-compatible"
            )
        return

    if column.data_type in {"date", "timestamp"}:
        try:
            pd.to_datetime(non_null, errors="raise")
        except Exception as exc:
            raise DataFrameValidationError(
                f"Column {column.source_name} must be date/time-compatible"
            ) from exc
        return

    if column.data_type == "string":
        if not non_null.map(lambda value: isinstance(value, str)).all():
            raise DataFrameValidationError(
                f"Column {column.source_name} must be string-compatible"
            )


def _contains_only_ints(series: pd.Series) -> bool:
    return series.map(
        lambda value: isinstance(value, Integral) and not isinstance(value, bool)
    ).all()


def _contains_only_booleans(series: pd.Series) -> bool:
    return series.map(
        lambda value: isinstance(value, (bool, Integral)) and value in {0, 1}
    ).all()


def _is_decimal_compatible(value) -> bool:
    return isinstance(value, (Decimal, Number)) and not isinstance(value, bool)
