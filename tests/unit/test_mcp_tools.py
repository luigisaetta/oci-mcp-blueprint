"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for FastMCP tool registration helpers.
"""

import asyncio

from starlette.testclient import TestClient

from oci_mcp_blueprint.config import ServerConfig
from oci_mcp_blueprint.domain.errors import UnknownTableError
from oci_mcp_blueprint.mcp.tools import _run_tool, create_mcp_server


def _success_payload():
    """Return a predictable successful payload for testing `_run_tool`."""

    return {"ok": True}


def test_run_tool_returns_domain_payload():
    """Verify successful domain results pass through unchanged."""

    result = _run_tool(_success_payload)

    assert result == {"ok": True}


def test_run_tool_converts_expected_domain_errors():
    """Verify domain validation errors become stable tool payloads."""

    result = _run_tool(_raise_unknown_table)

    assert result["is_sample_data"] is True
    assert result["error"]["type"] == "UnknownTableError"
    assert "unknown" in result["error"]["message"]


def test_create_mcp_server_uses_configured_name():
    """Verify app creation is side-effect free and uses the configured name."""

    mcp = create_mcp_server(ServerConfig(name="Test MCP"))

    assert mcp.name == "Test MCP"


def test_create_mcp_server_registers_expected_tools():
    """Verify both public sample tools are registered."""

    mcp = create_mcp_server()
    tools = asyncio.run(mcp.list_tools())
    tool_names = {tool.name for tool in tools}

    assert tool_names == {"get_schema", "get_data"}


def test_create_mcp_server_exposes_health_route():
    """Verify hosted deployments can validate runtime readiness."""

    mcp = create_mcp_server()

    with TestClient(mcp.http_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def _raise_unknown_table():
    """Raise a predictable domain error for testing `_run_tool`."""

    raise UnknownTableError("unknown")
