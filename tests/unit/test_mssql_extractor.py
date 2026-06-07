from penna_data_platform.contracts import load_contract
from penna_data_platform.extractors.mssql import build_select_query


def test_build_select_query_uses_only_yaml_columns(tmp_path):
    contract_path = tmp_path / "products.yml"
    contract_path.write_text(
        """
dataset: sales_products
source:
  connection_id: test_mssql_database
  type: sql_server
  schema: sales
  table: products
target:
  schema: raw
  table: raw_sales_products
columns:
  - name: product_id
    source_name: product_id
    data_type: integer
    nullable: false
    primary_key: true
  - name: product_sku
    source_name: sku
    data_type: string
    nullable: false
  - name: product_name
    source_name: product_name
    data_type: string
    nullable: false
  - name: product_category
    source_name: category
    data_type: string
    nullable: false
  - name: unit_price
    source_name: unit_price
    data_type: decimal
    precision: 10
    scale: 2
    nullable: false
  - name: is_active
    source_name: is_active
    data_type: boolean
    nullable: false
""",
        encoding="utf-8",
    )
    contract = load_contract(contract_path)

    query = build_select_query(contract)

    assert "[product_id]" in query
    assert "[sku]" in query
    assert "[product_name]" in query
    assert "[category]" in query
    assert "[unit_price]" in query
    assert "[is_active]" in query
    assert "select *" not in query.lower()
