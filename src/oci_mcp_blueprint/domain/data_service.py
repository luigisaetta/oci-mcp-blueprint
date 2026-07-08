"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Deterministic fake data filtering for the sample MCP server.
"""

from dataclasses import dataclass
import re
from typing import Any

from oci_mcp_blueprint.domain.errors import (
    InvalidConditionError,
    InvalidLimitError,
    UnknownFieldError,
    UnknownTableError,
)
from oci_mcp_blueprint.domain.fake_database import SAMPLE_DATA_NOTE, SAMPLE_ROWS, TABLES

MIN_LIMIT = 1
MAX_LIMIT = 100
DEFAULT_TABLE = "orders"
_CONDITION_PATTERN = re.compile(
    r"^\s*(?P<field>[A-Za-z_][A-Za-z0-9_]*)\s*"
    r"(?P<operator>==|!=|contains)\s*"
    r"(?P<value>.+?)\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ParsedCondition:
    """Parsed representation of the sample condition language.

    Attributes:
        field: Field name to evaluate.
        operator: Supported condition operator.
        value: Expected value as a string.
    """

    field: str
    operator: str
    value: str


def get_data(
    condition: str, table_name: str = DEFAULT_TABLE, limit: int = 10
) -> dict[str, Any]:
    """Return deterministic fake rows matching a simple condition.

    Args:
        condition: Condition using `field == value`, `field != value`, or
            `field contains value`.
        table_name: Fake table to query.
        limit: Maximum number of rows to return, between 1 and 100.

    Returns:
        A JSON-serializable fake data response.

    Raises:
        InvalidConditionError: If the condition is empty or unsupported.
        InvalidLimitError: If the limit is outside the supported range.
        UnknownTableError: If the fake table does not exist.
        UnknownFieldError: If the condition field does not exist in the table.
    """

    normalized_table_name = _validate_table_name(table_name)
    validated_limit = _validate_limit(limit)
    parsed_condition = _parse_condition(condition)
    _validate_field(normalized_table_name, parsed_condition.field)

    rows = SAMPLE_ROWS[normalized_table_name]
    matched_rows = [
        row
        for row in rows
        if _row_matches_condition(row=row, parsed_condition=parsed_condition)
    ][:validated_limit]

    return {
        "table_name": normalized_table_name,
        "condition": condition,
        "is_sample_data": True,
        "matched_rows": matched_rows,
        "row_count": len(matched_rows),
        "limit": validated_limit,
        "notes": [
            SAMPLE_DATA_NOTE,
            "The condition is a demo filter expression, not SQL.",
        ],
    }


def _validate_table_name(table_name: str) -> str:
    """Validate and normalize a fake table name.

    Args:
        table_name: Requested fake table name.

    Returns:
        The stripped table name.

    Raises:
        UnknownTableError: If the table does not exist.
    """

    normalized_table_name = table_name.strip()

    if normalized_table_name not in TABLES:
        raise UnknownTableError(
            f"Unknown sample table '{normalized_table_name}'. "
            f"Available tables: {', '.join(TABLES)}."
        )

    return normalized_table_name


def _validate_limit(limit: int) -> int:
    """Validate a result limit.

    Args:
        limit: Requested result limit.

    Returns:
        The validated limit.

    Raises:
        InvalidLimitError: If the limit is outside the supported range.
    """

    if limit < MIN_LIMIT or limit > MAX_LIMIT:
        raise InvalidLimitError(
            f"limit must be between {MIN_LIMIT} and {MAX_LIMIT}; got {limit}."
        )

    return limit


def _parse_condition(condition: str) -> ParsedCondition:
    """Parse the intentionally small sample condition language.

    Args:
        condition: User-provided condition.

    Returns:
        A parsed condition.

    Raises:
        InvalidConditionError: If the condition does not match supported syntax.
    """

    if condition.strip() == "":
        raise InvalidConditionError(
            "condition must use one of: field == value, field != value, "
            "field contains value."
        )

    match = _CONDITION_PATTERN.match(condition)

    if match is None:
        raise InvalidConditionError(
            "Unsupported condition. Use one of: field == value, field != value, "
            "field contains value."
        )

    return ParsedCondition(
        field=match.group("field"),
        operator=match.group("operator").lower(),
        value=match.group("value").strip().strip("'\""),
    )


def _validate_field(table_name: str, field: str) -> None:
    """Validate that a field exists in the fake table.

    Args:
        table_name: Fake table name.
        field: Field referenced by the condition.

    Raises:
        UnknownFieldError: If the field is not part of the fake table.
    """

    field_names = {column["name"] for column in TABLES[table_name]["columns"]}

    if field not in field_names:
        raise UnknownFieldError(
            f"Unknown field '{field}' for sample table '{table_name}'. "
            f"Available fields: {', '.join(sorted(field_names))}."
        )


def _row_matches_condition(
    row: dict[str, Any], parsed_condition: ParsedCondition
) -> bool:
    """Evaluate a parsed condition against one fake row.

    Args:
        row: Fake row to evaluate.
        parsed_condition: Parsed condition.

    Returns:
        True when the row matches the condition.
    """

    actual_value = str(row.get(parsed_condition.field, "")).casefold()
    expected_value = parsed_condition.value.casefold()

    if parsed_condition.operator == "==":
        return actual_value == expected_value

    if parsed_condition.operator == "!=":
        return actual_value != expected_value

    return expected_value in actual_value
