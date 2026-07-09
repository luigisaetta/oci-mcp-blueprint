"""
Author: L. Saetta
Date last modified: 2026-07-09
License: MIT
Description: Command-line client for testing Streamable HTTP MCP endpoints.
"""

import argparse
import asyncio
from collections.abc import Sequence
from dataclasses import fields, is_dataclass
import json
import os
import sys
from typing import Any

from fastmcp import Client

DEFAULT_MCP_URL = "http://127.0.0.1:8080/mcp"


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line MCP client.

    Args:
        argv: Optional command-line arguments. Defaults to `sys.argv`.

    Returns:
        Process exit code.
    """

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        result = asyncio.run(run_command(args))
    except (ConnectionError, TimeoutError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # pylint: disable=broad-exception-caught
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser.

    Returns:
        Configured argument parser.
    """

    parser = argparse.ArgumentParser(
        prog="oci-mcp-blueprint-client",
        description=(
            "Test the OCI MCP Blueprint sample server through its Streamable "
            "HTTP endpoint."
        ),
    )
    parser.add_argument(
        "--url",
        default=os.getenv("MCP_SERVER_URL", DEFAULT_MCP_URL),
        help=(
            "MCP Streamable HTTP endpoint URL. Defaults to MCP_SERVER_URL or "
            f"{DEFAULT_MCP_URL}."
        ),
    )
    parser.add_argument(
        "--bearer-token",
        default=os.getenv("MCP_CLIENT_BEARER_TOKEN"),
        help="Optional bearer token. Defaults to MCP_CLIENT_BEARER_TOKEN.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Client timeout in seconds.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list-tools", help="List tools exposed by the MCP server.")

    schema_parser = subparsers.add_parser(
        "get-schema", help="Call the sample get_schema tool."
    )
    schema_parser.add_argument("--table-name", help="Optional fake table name.")
    schema_parser.add_argument(
        "--include-sample-rows",
        action="store_true",
        help="Include hard-coded sample rows in the schema response.",
    )

    data_parser = subparsers.add_parser(
        "get-data", help="Call the sample get_data tool."
    )
    data_parser.add_argument(
        "condition", help="Demo condition, for example: status == shipped"
    )
    data_parser.add_argument(
        "--table-name",
        default="orders",
        help="Fake table name. Defaults to orders.",
    )
    data_parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of rows to return.",
    )

    call_parser = subparsers.add_parser(
        "call-tool", help="Call any MCP tool with a JSON object payload."
    )
    call_parser.add_argument("tool_name", help="MCP tool name.")
    call_parser.add_argument(
        "--arguments",
        default="{}",
        help="JSON object with tool arguments.",
    )

    return parser


async def run_command(args: argparse.Namespace) -> Any:
    """Execute a parsed CLI command.

    Args:
        args: Parsed CLI arguments.

    Returns:
        JSON-serializable command result.

    Raises:
        ValueError: If command arguments are invalid.
    """

    tool_call = None

    if args.command != "list-tools":
        tool_call = build_tool_call(args)

    async with create_client(
        url=args.url,
        bearer_token=args.bearer_token,
        timeout=args.timeout,
    ) as mcp_client:
        if args.command == "list-tools":
            tools = await mcp_client.list_tools()
            return serialize_result(tools)

        tool_name, tool_arguments = tool_call
        result = await mcp_client.call_tool(tool_name, tool_arguments)
        return serialize_result(result)


def create_client(url: str, bearer_token: str | None, timeout: float) -> Client:
    """Create a FastMCP client for a Streamable HTTP endpoint.

    Args:
        url: MCP endpoint URL.
        bearer_token: Optional bearer token for protected deployments.
        timeout: Client timeout in seconds.

    Returns:
        Configured FastMCP client.
    """

    return Client(url, auth=bearer_token, timeout=timeout)


def build_tool_call(args: argparse.Namespace) -> tuple[str, dict[str, Any]]:
    """Map a parsed CLI command to a tool call.

    Args:
        args: Parsed CLI arguments.

    Returns:
        Tool name and argument dictionary.

    Raises:
        ValueError: If JSON arguments are invalid or unsupported command is used.
    """

    if args.command == "get-schema":
        arguments: dict[str, Any] = {
            "include_sample_rows": args.include_sample_rows,
        }

        if args.table_name:
            arguments["table_name"] = args.table_name

        return "get_schema", arguments

    if args.command == "get-data":
        return (
            "get_data",
            {
                "condition": args.condition,
                "table_name": args.table_name,
                "limit": args.limit,
            },
        )

    if args.command == "call-tool":
        return args.tool_name, parse_json_object(args.arguments)

    raise ValueError(f"Unsupported command: {args.command}")


def parse_json_object(raw_json: str) -> dict[str, Any]:
    """Parse a JSON object string.

    Args:
        raw_json: JSON object text.

    Returns:
        Parsed dictionary.

    Raises:
        ValueError: If the input is not valid JSON object text.
    """

    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON arguments: {exc.msg}.") from exc

    if not isinstance(parsed, dict):
        raise ValueError("Tool arguments must be a JSON object.")

    return parsed


def serialize_result(value: Any) -> Any:
    """Convert FastMCP/Pydantic results into JSON-serializable values.

    Args:
        value: Value returned by FastMCP.

    Returns:
        JSON-serializable value.
    """

    serialized_value = value

    if hasattr(value, "model_dump"):
        serialized_value = value.model_dump(mode="json", by_alias=True)
    elif is_dataclass(value):
        if hasattr(value, "data") and value.data is not None:
            serialized_value = serialize_result(value.data)
        else:
            serialized_value = {
                field.name: serialize_result(getattr(value, field.name))
                for field in fields(value)
            }
    elif isinstance(value, list):
        serialized_value = [serialize_result(item) for item in value]
    elif isinstance(value, tuple):
        serialized_value = [serialize_result(item) for item in value]
    elif isinstance(value, dict):
        serialized_value = {key: serialize_result(item) for key, item in value.items()}

    return serialized_value


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
