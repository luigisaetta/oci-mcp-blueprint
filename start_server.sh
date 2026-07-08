#!/usr/bin/env bash
set -euo pipefail

docker compose up --build -d

HOST_PORT="${MCP_SERVER_PORT:-8080}"
echo "MCP server is starting at http://localhost:${HOST_PORT}/mcp"
echo "Test it with: oci-mcp-blueprint-client --url http://127.0.0.1:${HOST_PORT}/mcp list-tools"
