# Docker Compose Deployment

This document explains how to run the sample MCP server locally with Docker
Compose.

The Compose deployment runs the same FastMCP Streamable HTTP server used by the
Python entry point. It is intended for local validation and as the container
baseline for future OCI Enterprise AI deployment work.

## Start

Build and start the server:

```bash
./start_server.sh
```

The server is published at:

```text
http://localhost:8080/mcp
```

The container listens on `0.0.0.0:8080` and serves the MCP endpoint at `/mcp`.

## Test

Use the bundled command-line client:

```bash
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp list-tools
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp get-schema
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp get-data "status == shipped"
```

## Override Host Port

Set `MCP_SERVER_PORT` before starting Compose:

```bash
MCP_SERVER_PORT=8181 ./start_server.sh
```

Then test:

```bash
oci-mcp-blueprint-client --url http://127.0.0.1:8181/mcp list-tools
```

The container still listens on port `8080`; only the host port changes.

## Stop

Stop and remove the Compose service:

```bash
./stop_server.sh
```

## Files

- `Dockerfile`: builds the Python package into a runtime image.
- `docker-compose.yml`: defines the single MCP server service.
- `start_server.sh`: builds and starts the service.
- `stop_server.sh`: stops the service.

## Runtime Contract

The Compose deployment intentionally supports only Streamable HTTP. It does not
support `stdio`, `sse`, or runtime transport selection.
