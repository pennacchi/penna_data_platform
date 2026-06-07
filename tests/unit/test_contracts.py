import pytest

from penna_data_platform.common.exceptions import ContractError
from penna_data_platform.contracts import load_contract


def test_contract_loads_columns_in_order(tmp_path):
    contract_path = tmp_path / "orders.yml"
    contract_path.write_text(
        """
dataset: sales_orders
source:
  connection_id: test_mssql_database
  type: sql_server
  schema: sales
  table: orders
target:
  schema: raw
  table: raw_sales_orders
columns:
  - name: order_id
    source_name: order_id
    data_type: integer
    nullable: false
    primary_key: true
  - name: customer_id
    source_name: customer_id
    data_type: integer
    nullable: false
    foreign_key: true
  - name: order_date
    source_name: order_date
    data_type: date
    nullable: false
  - name: order_status
    source_name: status
    data_type: string
    nullable: false
  - name: sales_channel
    source_name: channel
    data_type: string
    nullable: false
""",
        encoding="utf-8",
    )

    contract = load_contract(contract_path)

    assert contract.dataset == "sales_orders"
    assert contract.target.schema_name == "raw"
    assert contract.source_column_names == [
        "order_id",
        "customer_id",
        "order_date",
        "status",
        "channel",
    ]
    assert contract.standardized_column_names == [
        "order_id",
        "customer_id",
        "order_date",
        "order_status",
        "sales_channel",
    ]


def test_key_fields_must_end_with_id(tmp_path):
    contract_path = tmp_path / "bad.yml"
    contract_path.write_text(
        """
dataset: bad_dataset
source:
  connection_id: test_mssql_database
  type: sql_server
  schema: sales
  table: customers
target:
  schema: raw
  table: raw_bad_dataset
columns:
  - name: customer_key
    source_name: customer_id
    data_type: integer
    nullable: false
    primary_key: true
""",
        encoding="utf-8",
    )

    with pytest.raises(ContractError):
        load_contract(contract_path)
