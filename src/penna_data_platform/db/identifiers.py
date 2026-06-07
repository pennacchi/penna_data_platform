"""SQL identifier helpers."""

from __future__ import annotations


def quote_sql_server_identifier(identifier: str) -> str:
    """Quote a SQL Server identifier using brackets."""

    return f"[{identifier.replace(']', ']]')}]"
