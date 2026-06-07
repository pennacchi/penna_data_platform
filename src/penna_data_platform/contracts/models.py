"""Pydantic models for YAML data contracts."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, root_validator, validator

from penna_data_platform.common.naming import is_snake_case


SUPPORTED_DATA_TYPES = {
    "bigint",
    "boolean",
    "date",
    "decimal",
    "float",
    "integer",
    "string",
    "timestamp",
}


class SourceContract(BaseModel):
    """Source table metadata."""

    connection_id: str
    type: str = Field(..., description="Source type, for example sql_server.")
    schema_name: str = Field(..., alias="schema")
    table: str

    class Config:
        allow_population_by_field_name = True

    @validator("type")
    def normalize_type(cls, value: str) -> str:
        return value.lower().strip()


class ExtractionContract(BaseModel):
    """Extraction options."""

    mode: str = "full"
    where: Optional[str] = None

    @validator("mode")
    def validate_mode(cls, value: str) -> str:
        normalized = value.lower().strip()
        if normalized not in {"full", "append"}:
            raise ValueError("extraction.mode must be full or append")
        return normalized


class TargetContract(BaseModel):
    """Raw target table metadata."""

    schema_name: str = Field("raw", alias="schema")
    table: str

    class Config:
        allow_population_by_field_name = True

    @validator("schema_name", "table")
    def validate_target_identifier(cls, value: str) -> str:
        if not is_snake_case(value):
            raise ValueError(f"target identifiers must use snake_case: {value}")
        return value


class ColumnContract(BaseModel):
    """Column metadata declared by the YAML contract."""

    name: str = Field(..., description="Standardized platform column name.")
    source_name: str = Field(..., description="Source column name.")
    data_type: str
    nullable: bool = True
    primary_key: bool = False
    foreign_key: bool = False
    precision: Optional[int] = None
    scale: Optional[int] = None

    @validator("name")
    def validate_standardized_name(cls, value: str) -> str:
        if not is_snake_case(value):
            raise ValueError(f"column name must use snake_case: {value}")
        return value

    @validator("data_type")
    def validate_data_type(cls, value: str) -> str:
        normalized = value.lower().strip()
        if normalized not in SUPPORTED_DATA_TYPES:
            supported = ", ".join(sorted(SUPPORTED_DATA_TYPES))
            raise ValueError(f"unsupported data_type '{value}'. Supported: {supported}")
        return normalized

    @root_validator
    def validate_naming_rules(cls, values):
        name = values.get("name")
        is_key = values.get("primary_key") or values.get("foreign_key")
        if name and is_key and not name.endswith("_id"):
            raise ValueError(
                f"primary key and foreign key columns must end with _id: {name}"
            )
        return values


class DataContract(BaseModel):
    """Complete YAML data contract."""

    dataset: str
    source: SourceContract
    extraction: ExtractionContract = Field(default_factory=ExtractionContract)
    target: TargetContract
    columns: List[ColumnContract]

    @validator("dataset")
    def validate_dataset(cls, value: str) -> str:
        if not is_snake_case(value):
            raise ValueError(f"dataset must use snake_case: {value}")
        return value

    @validator("columns")
    def validate_columns(cls, values: List[ColumnContract]) -> List[ColumnContract]:
        if not values:
            raise ValueError("at least one column must be declared")

        standardized_names = [column.name for column in values]
        source_names = [column.source_name for column in values]

        if len(standardized_names) != len(set(standardized_names)):
            raise ValueError("column names must be unique")
        if len(source_names) != len(set(source_names)):
            raise ValueError("source column names must be unique")

        return values

    @property
    def source_column_names(self) -> List[str]:
        return [column.source_name for column in self.columns]

    @property
    def standardized_column_names(self) -> List[str]:
        return [column.name for column in self.columns]
