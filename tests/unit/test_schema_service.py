"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for fake schema retrieval behaviour.
"""

import pytest

from oci_mcp_blueprint.domain.errors import UnknownTableError
from oci_mcp_blueprint.domain.schema_service import get_schema


def test_get_schema_returns_all_tables_without_sample_rows_by_default():
    """Verify the default schema response includes all fake tables only."""

    result = get_schema()

    assert result["is_sample_data"] is True
    assert [table["name"] for table in result["tables"]] == [
        "customers",
        "products",
        "orders",
        "order_items",
    ]
    assert all("sample_rows" not in table for table in result["tables"])


def test_get_schema_returns_one_table_when_requested():
    """Verify filtering schema metadata by table name."""

    result = get_schema(table_name="orders")

    assert [table["name"] for table in result["tables"]] == ["orders"]


def test_get_schema_includes_sample_rows_only_when_requested():
    """Verify sample rows are opt-in."""

    result = get_schema(table_name="orders", include_sample_rows=True)

    assert "sample_rows" in result["tables"][0]
    assert result["tables"][0]["sample_rows"][0]["order_id"] == "ORD-1001"


def test_get_schema_rejects_unknown_tables():
    """Verify unknown fake tables raise a predictable validation error."""

    with pytest.raises(UnknownTableError, match="Unknown sample table"):
        get_schema(table_name="unknown")
