"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: FastMCP tool registration for the sample MCP server.
"""

from collections.abc import Callable
from typing import TypeAlias

from fastmcp import FastMCP
from starlette.responses import JSONResponse

from oci_mcp_blueprint.config import ServerConfig
from oci_mcp_blueprint.domain import data_service, schema_service
from oci_mcp_blueprint.domain.errors import BlueprintDomainError
from oci_mcp_blueprint.mcp.models import JsonObject

SchemaProvider: TypeAlias = Callable[[str | None, bool], JsonObject]
DataProvider: TypeAlias = Callable[[str, str, int], JsonObject]


def create_mcp_server(
    config: ServerConfig | None = None,
    schema_provider: SchemaProvider = schema_service.get_schema,
    data_provider: DataProvider = data_service.get_data,
) -> FastMCP:
    """Create the sample FastMCP server and register its tools.

    Args:
        config: Optional runtime configuration. Defaults are used when omitted.
        schema_provider: Callable that returns fake schema metadata.
        data_provider: Callable that returns fake rows.

    Returns:
        A configured FastMCP application with the sample tools registered.
    """

    resolved_config = config or ServerConfig()
    mcp = FastMCP(resolved_config.name)

    @mcp.custom_route("/health", methods=["GET"], include_in_schema=False)
    async def health(_request):
        """Return server health for hosted deployment readiness checks."""

        return JSONResponse({"status": "ok"})

    @mcp.tool(
        name="get_schema",
        description=(
            "Return the fake, hard-coded sample database schema used by the "
            "OCI MCP Blueprint demo server."
        ),
    )
    def get_schema(
        table_name: str | None = None, include_sample_rows: bool = False
    ) -> JsonObject:
        """Return fake schema metadata for the sample database.

        Args:
            table_name: Optional fake table name. When omitted, all tables are
                returned.
            include_sample_rows: Whether to include hard-coded sample rows.

        Returns:
            Schema metadata or a deterministic validation error payload.
        """

        return _run_tool(
            lambda: schema_provider(
                table_name,
                include_sample_rows,
            )
        )

    @mcp.tool(
        name="get_data",
        description=(
            "Return simulated rows from the fake sample database using a small "
            "demo condition language. This tool never executes SQL."
        ),
    )
    def get_data(
        condition: str, table_name: str = data_service.DEFAULT_TABLE, limit: int = 10
    ) -> JsonObject:
        """Return fake data rows matching a simple sample condition.

        Args:
            condition: Demo condition such as `status == shipped`.
            table_name: Fake table to filter.
            limit: Maximum number of rows to return.

        Returns:
            Matching fake rows or a deterministic validation error payload.
        """

        return _run_tool(lambda: data_provider(condition, table_name, limit))

    return mcp


def _run_tool(operation: Callable[[], JsonObject]) -> JsonObject:
    """Run a domain operation and convert expected errors to tool payloads.

    Args:
        operation: Callable that returns a JSON-serializable payload.

    Returns:
        Domain result payload, or a deterministic validation error payload.
    """

    try:
        return operation()
    except BlueprintDomainError as exc:
        return {
            "error": {
                "type": exc.__class__.__name__,
                "message": str(exc),
            },
            "is_sample_data": True,
        }
