"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for fake data filtering behaviour.
"""

import pytest

from oci_mcp_blueprint.domain.data_service import get_data
from oci_mcp_blueprint.domain.errors import (
    InvalidConditionError,
    InvalidLimitError,
    UnknownFieldError,
    UnknownTableError,
)


def test_get_data_supports_equality_conditions():
    """Verify equality filters over fake rows."""

    result = get_data("status == shipped")

    assert result["row_count"] == 2
    assert {row["order_id"] for row in result["matched_rows"]} == {
        "ORD-1001",
        "ORD-1004",
    }


def test_get_data_supports_inequality_conditions():
    """Verify inequality filters over fake rows."""

    result = get_data("status != shipped")

    assert result["row_count"] == 2
    assert {row["status"] for row in result["matched_rows"]} == {
        "processing",
        "cancelled",
    }


def test_get_data_supports_contains_conditions():
    """Verify contains filters are case-insensitive."""

    result = get_data("customer_name contains acme")

    assert result["row_count"] == 2
    assert all("Acme" in row["customer_name"] for row in result["matched_rows"])


def test_get_data_returns_empty_rows_for_valid_condition_with_no_matches():
    """Verify valid conditions may produce zero matched rows."""

    result = get_data("status == archived")

    assert result["row_count"] == 0
    assert result["matched_rows"] == []


def test_get_data_rejects_unsupported_condition_syntax():
    """Verify unsupported condition syntax raises a clear error."""

    with pytest.raises(InvalidConditionError, match="Unsupported condition"):
        get_data("status > shipped")


def test_get_data_rejects_unknown_tables():
    """Verify unknown fake tables raise a predictable validation error."""

    with pytest.raises(UnknownTableError, match="Unknown sample table"):
        get_data("status == shipped", table_name="unknown")


def test_get_data_rejects_unknown_fields():
    """Verify fields must exist on the selected fake table."""

    with pytest.raises(UnknownFieldError, match="Unknown field"):
        get_data("missing_field == value")


def test_get_data_enforces_limit():
    """Verify result limit truncates matched fake rows."""

    result = get_data("status != archived", limit=1)

    assert result["row_count"] == 1
    assert len(result["matched_rows"]) == 1


def test_get_data_rejects_invalid_limit():
    """Verify invalid limits raise a predictable validation error."""

    with pytest.raises(InvalidLimitError, match="limit must be between"):
        get_data("status == shipped", limit=0)
