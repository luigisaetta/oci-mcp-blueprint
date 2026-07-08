# 003 - Docker Compose Deployment

## Status

Implemented.

## Purpose

Define a local Docker Compose deployment for the sample Streamable HTTP MCP
server.

This deployment is intended for local validation, repeatable demos, and as a
simple container baseline before adding the OCI Enterprise AI deployment
factory.

## Goals

* Build the Python package into a container image.
* Run the MCP server with FastMCP Streamable HTTP only.
* Expose the MCP endpoint on `http://localhost:8080/mcp` by default.
* Keep runtime configuration environment-driven.
* Provide simple start and stop scripts.
* Document local validation with the command-line client.

## Non-goals

* Add OCI resource creation.
* Push images to OCIR.
* Add authentication to the local container.
* Support `stdio`, `sse`, or transport selection.
* Add a multi-service stack.

## Files

The deployment includes:

* `Dockerfile`
* `docker-compose.yml`
* `.dockerignore`
* `start_server.sh`
* `stop_server.sh`
* `docs/docker-compose-deployment.md`

## Container Runtime

The container must run:

```bash
python -m oci_mcp_blueprint.server
```

The runtime environment must set:

* `MCP_SERVER_HOST=0.0.0.0`
* `MCP_SERVER_PORT=8080`
* `MCP_SERVER_PATH=/mcp`

The host port may be overridden with the `MCP_SERVER_PORT` environment variable
used by Docker Compose port mapping.

## Acceptance Criteria

The deployment is acceptable when:

* `docker compose config` succeeds.
* The service publishes `8080` by default.
* The container command starts the package server entry point.
* Documentation shows how to start, stop, and test the server.
* Unit tests confirm the Compose deployment stays aligned with Streamable HTTP
  only.
