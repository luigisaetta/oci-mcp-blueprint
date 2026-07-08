"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Schema retrieval service for the fake sample database.
"""

from copy import deepcopy
from typing import Any

from oci_mcp_blueprint.domain.errors import UnknownTableError
from oci_mcp_blueprint.domain.fake_database import (
    DATABASE_DESCRIPTION,
    DATABASE_NAME,
    RELATIONSHIPS,
    SAMPLE_DATA_NOTE,
    SAMPLE_ROWS,
    SCHEMA_VERSION,
    TABLES,
)


def get_schema(
    table_name: str | None = None, include_sample_rows: bool = False
) -> dict[str, Any]:
    """Return fake database schema metadata.

    Args:
        table_name: Optional table name. When provided, only that table is
            returned.
        include_sample_rows: Whether to include hard-coded sample rows.

    Returns:
        A JSON-serializable schema description.

    Raises:
        UnknownTableError: If `table_name` is provided and no fake table exists.
    """

    selected_tables = _select_tables(table_name)
    tables = []

    for table in selected_tables:
        table_definition = deepcopy(TABLES[table])

        if include_sample_rows:
            table_definition["sample_rows"] = deepcopy(SAMPLE_ROWS[table])

        tables.append(table_definition)

    return {
        "database_name": DATABASE_NAME,
        "description": DATABASE_DESCRIPTION,
        "is_sample_data": True,
        "schema_version": SCHEMA_VERSION,
        "tables": tables,
        "relationships": deepcopy(RELATIONSHIPS),
        "notes": [SAMPLE_DATA_NOTE],
    }


def _select_tables(table_name: str | None) -> list[str]:
    """Select fake table names for a schema request.

    Args:
        table_name: Optional table name requested by the caller.

    Returns:
        A list of table names to include in the schema response.

    Raises:
        UnknownTableError: If `table_name` is not in the fake schema.
    """

    if table_name is None or table_name.strip() == "":
        return list(TABLES.keys())

    normalized_table_name = table_name.strip()

    if normalized_table_name not in TABLES:
        raise UnknownTableError(
            f"Unknown sample table '{normalized_table_name}'. "
            f"Available tables: {', '.join(TABLES)}."
        )

    return [normalized_table_name]
