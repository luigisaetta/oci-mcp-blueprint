# 002 - Streamable HTTP CLI Client

## Status

Implemented.

## Purpose

Define a command-line client for testing the sample MCP server locally and after
remote deployment.

The client is a developer and deployment validation tool. It should make it easy
to list available tools and invoke the sample tools through the same
Streamable HTTP endpoint used by OCI Enterprise AI hosted deployments.

## Goals

* Provide a Python CLI installed with the package.
* Use the FastMCP client over Streamable HTTP.
* Support local testing against `http://127.0.0.1:8080/mcp`.
* Support remote testing by passing an MCP endpoint URL.
* Support bearer-token authentication for protected deployments.
* Print JSON output suitable for terminal inspection and automation.
* Avoid external network calls in unit tests.

## Non-goals

* Support `stdio`, `sse`, or transport selection.
* Implement an interactive shell.
* Store credentials.
* Add OCI-specific authentication flows in this specification.

## CLI Name

The package should expose:

```bash
oci-mcp-blueprint-client
```

## Global Options

* `--url`: MCP endpoint URL. Defaults to `MCP_SERVER_URL`, then
  `http://127.0.0.1:8080/mcp`.
* `--bearer-token`: Optional bearer token. Defaults to
  `MCP_CLIENT_BEARER_TOKEN`.
* `--timeout`: Optional request timeout in seconds.

The URL must point to the MCP Streamable HTTP endpoint path, not only to the
deployment root.

## Commands

### list-tools

List tools exposed by the MCP server.

```bash
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp list-tools
```

### get-schema

Invoke the sample `get_schema` tool.

```bash
oci-mcp-blueprint-client get-schema
oci-mcp-blueprint-client get-schema --table-name orders
oci-mcp-blueprint-client get-schema --table-name orders --include-sample-rows
```

### get-data

Invoke the sample `get_data` tool.

```bash
oci-mcp-blueprint-client get-data "status == shipped"
oci-mcp-blueprint-client get-data "customer_name contains acme" --limit 1
```

### call-tool

Invoke any tool by name with a JSON object payload. This is useful after a user
customizes the blueprint with different tools.

```bash
oci-mcp-blueprint-client call-tool get_schema --arguments '{"table_name":"orders"}'
```

## Output

All command output should be pretty-printed JSON.

Errors should be printed to stderr and return a non-zero exit code.

## Testing Requirements

Unit tests must cover:

* default URL resolution;
* bearer-token environment fallback;
* JSON argument parsing;
* command-to-tool argument mapping;
* output serialization;
* error exit behaviour without a real network call.
