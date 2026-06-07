"""SQLAlchemy engine factories."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from penna_data_platform.contracts.models import DataContract
from penna_data_platform.credentials.database import (
    resolve_source_database_url,
    resolve_target_postgres_url,
)


def create_source_engine(contract: DataContract) -> Engine:
    """Create a SQLAlchemy engine for the contract source."""

    return create_engine(resolve_source_database_url(contract.source))


def create_target_engine() -> Engine:
    """Create a SQLAlchemy engine for the target PostgreSQL database."""

    return create_engine(resolve_target_postgres_url())
