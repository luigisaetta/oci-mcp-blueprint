"""
Author: L. Saetta
Date last modified: 2026-07-09
License: MIT
Description: Unit tests for the Streamable HTTP command-line MCP client.
"""

from argparse import Namespace
import asyncio
from dataclasses import dataclass

import pytest

from oci_mcp_blueprint import client


class FakeClient:
    """Async context manager used to test CLI command execution."""

    def __init__(self):
        """Initialize the fake client with captured call state."""

        self.tool_calls = []

    async def __aenter__(self):
        """Enter the fake async client context."""

        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        """Exit the fake async client context."""

        return False

    async def list_tools(self):
        """Return deterministic fake tool metadata."""

        return [{"name": "get_schema"}, {"name": "get_data"}]

    async def call_tool(self, tool_name, arguments):
        """Capture a tool call and return a deterministic result."""

        self.tool_calls.append((tool_name, arguments))
        return {"tool_name": tool_name, "arguments": arguments}


def test_build_parser_uses_default_url(monkeypatch):
    """Verify default URL resolution for local development."""

    monkeypatch.delenv("MCP_SERVER_URL", raising=False)

    parser = client.build_parser()
    args = parser.parse_args(["list-tools"])

    assert args.url == client.DEFAULT_MCP_URL


def test_build_parser_uses_environment_defaults(monkeypatch):
    """Verify URL and bearer token can come from environment variables."""

    monkeypatch.setenv("MCP_SERVER_URL", "https://example.com/mcp")
    monkeypatch.setenv("MCP_CLIENT_BEARER_TOKEN", "token-value")

    parser = client.build_parser()
    args = parser.parse_args(["list-tools"])

    assert args.url == "https://example.com/mcp"
    assert args.bearer_token == "token-value"


def test_parse_json_object_accepts_objects():
    """Verify JSON object payloads are accepted."""

    assert client.parse_json_object('{"table_name": "orders"}') == {
        "table_name": "orders"
    }


def test_parse_json_object_rejects_arrays():
    """Verify non-object JSON payloads are rejected."""

    with pytest.raises(ValueError, match="JSON object"):
        client.parse_json_object("[]")


def test_parse_json_object_rejects_invalid_json():
    """Verify malformed JSON payloads produce a controlled error."""

    with pytest.raises(ValueError, match="Invalid JSON arguments"):
        client.parse_json_object("{not-json")


def test_build_tool_call_maps_get_schema():
    """Verify get-schema command arguments map to the sample tool."""

    args = Namespace(
        command="get-schema",
        table_name="orders",
        include_sample_rows=True,
    )

    assert client.build_tool_call(args) == (
        "get_schema",
        {"table_name": "orders", "include_sample_rows": True},
    )


def test_build_tool_call_maps_get_data():
    """Verify get-data command arguments map to the sample tool."""

    args = Namespace(
        command="get-data",
        condition="status == shipped",
        table_name="orders",
        limit=1,
    )

    assert client.build_tool_call(args) == (
        "get_data",
        {"condition": "status == shipped", "table_name": "orders", "limit": 1},
    )


def test_build_tool_call_maps_generic_call_tool():
    """Verify generic tool calls parse JSON arguments."""

    args = Namespace(
        command="call-tool",
        tool_name="custom_tool",
        arguments='{"value": 42}',
    )

    assert client.build_tool_call(args) == ("custom_tool", {"value": 42})


def test_build_tool_call_rejects_unsupported_command():
    """Verify unknown parsed commands are rejected predictably."""

    args = Namespace(command="unknown-command")

    with pytest.raises(ValueError, match="Unsupported command: unknown-command"):
        client.build_tool_call(args)


def test_create_client_passes_connection_settings(monkeypatch):
    """Verify FastMCP client construction receives CLI connection settings."""

    captured_arguments = {}

    class FakeFastMcpClient:
        """Capture arguments passed to the FastMCP client constructor."""

        def __init__(self, url, auth, timeout):
            """Store constructor arguments for assertion."""

            captured_arguments["url"] = url
            captured_arguments["auth"] = auth
            captured_arguments["timeout"] = timeout

    monkeypatch.setattr(client, "Client", FakeFastMcpClient)

    created_client = client.create_client(
        url="https://example.com/mcp",
        bearer_token="token-value",
        timeout=12.5,
    )

    assert isinstance(created_client, FakeFastMcpClient)
    assert captured_arguments == {
        "url": "https://example.com/mcp",
        "auth": "token-value",
        "timeout": 12.5,
    }


def test_serialize_result_uses_pydantic_model_dump():
    """Verify Pydantic-style results become JSON-serializable values."""

    class FakeModel:
        """Small fake object exposing a Pydantic-compatible model_dump."""

        def model_dump(self, mode, by_alias):
            """Return arguments received by model_dump for assertion."""

            return {"mode": mode, "by_alias": by_alias}

    assert client.serialize_result(FakeModel()) == {
        "mode": "json",
        "by_alias": True,
    }


def test_serialize_result_prefers_fastmcp_dataclass_data():
    """Verify FastMCP dataclass tool results return their decoded payload."""

    @dataclass
    class FakeCallToolResult:
        """Small fake for FastMCP client CallToolResult."""

        content: list
        structured_content: dict
        meta: dict | None
        data: dict
        is_error: bool

    result = FakeCallToolResult(
        content=[],
        structured_content={"ignored": True},
        meta=None,
        data={"row_count": 1},
        is_error=False,
    )

    assert client.serialize_result(result) == {"row_count": 1}


def test_serialize_result_serializes_plain_dataclasses():
    """Verify dataclasses without FastMCP data payloads are serialized by field."""

    @dataclass
    class PlainResult:
        """Small plain dataclass result."""

        name: str
        values: tuple[int, int]

    assert client.serialize_result(PlainResult(name="sample", values=(1, 2))) == {
        "name": "sample",
        "values": [1, 2],
    }


def test_run_command_lists_tools(monkeypatch):
    """Verify list-tools executes through an injected fake client."""

    fake_client = FakeClient()
    monkeypatch.setattr(client, "create_client", lambda **_: fake_client)
    args = Namespace(
        command="list-tools",
        url="http://127.0.0.1:8080/mcp",
        bearer_token=None,
        timeout=30.0,
    )

    result = asyncio.run(client.run_command(args))

    assert result == [{"name": "get_schema"}, {"name": "get_data"}]


def test_run_command_calls_tool(monkeypatch):
    """Verify tool commands execute through an injected fake client."""

    fake_client = FakeClient()
    monkeypatch.setattr(client, "create_client", lambda **_: fake_client)
    args = Namespace(
        command="get-data",
        url="http://127.0.0.1:8080/mcp",
        bearer_token=None,
        timeout=30.0,
        condition="status == shipped",
        table_name="orders",
        limit=10,
    )

    result = asyncio.run(client.run_command(args))

    assert fake_client.tool_calls == [
        (
            "get_data",
            {"condition": "status == shipped", "table_name": "orders", "limit": 10},
        )
    ]
    assert result["tool_name"] == "get_data"


def test_main_prints_successful_result(monkeypatch, capsys):
    """Verify main prints JSON and returns zero for successful commands."""

    async def fake_run_command(args):
        """Return a deterministic result without opening a network client."""

        assert args.command == "list-tools"
        return {"tools": ["get_schema"]}

    monkeypatch.setattr(client, "run_command", fake_run_command)

    exit_code = client.main(["list-tools"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert '"tools": [' in captured.out
    assert "get_schema" in captured.out


def test_main_returns_error_for_invalid_json(capsys):
    """Verify invalid JSON produces a non-zero exit code."""

    exit_code = client.main(["call-tool", "get_schema", "--arguments", "[]"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Tool arguments must be a JSON object" in captured.err


def test_main_returns_unexpected_error_code(monkeypatch, capsys):
    """Verify unexpected command failures return the distinct exit code."""

    async def fake_run_command(_args):
        """Raise an unexpected runtime error."""

        raise RuntimeError("boom")

    monkeypatch.setattr(client, "run_command", fake_run_command)

    exit_code = client.main(["list-tools"])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "Unexpected error: boom" in captured.err
