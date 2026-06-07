"""YAML contract loader."""

from __future__ import annotations

from pathlib import Path
from typing import Union

import yaml

from penna_data_platform.common.exceptions import ContractError
from penna_data_platform.contracts.models import DataContract


def load_contract(path: Union[str, Path]) -> DataContract:
    """Load and validate a YAML data contract."""

    contract_path = Path(path)
    if not contract_path.exists():
        raise ContractError(f"Contract file not found: {contract_path}")

    with contract_path.open("r", encoding="utf-8") as yaml_file:
        raw_contract = yaml.safe_load(yaml_file)

    if not isinstance(raw_contract, dict):
        raise ContractError(f"Contract must be a YAML mapping: {contract_path}")

    try:
        return DataContract(**raw_contract)
    except Exception as exc:
        raise ContractError(f"Invalid contract {contract_path}: {exc}") from exc
