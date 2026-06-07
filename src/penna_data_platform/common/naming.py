"""Naming convention helpers."""

from __future__ import annotations

import re


SNAKE_CASE_RE = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$")


def is_snake_case(value: str) -> bool:
    """Return True when value follows lower snake_case."""

    return bool(SNAKE_CASE_RE.match(value))


def normalize_env_key(value: str) -> str:
    """Normalize an arbitrary identifier to an environment variable suffix."""

    normalized = re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_")
    return normalized.upper()
