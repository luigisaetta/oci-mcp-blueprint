# Customizing the Sample MCP Server

This document explains how to turn the sample MCP server into a custom MCP
server for another domain.

The current implementation is intentionally a sample. It uses FastMCP and
hard-coded fake order-management data to demonstrate structure, testing, and
tool registration patterns. The fake schema and fake rows must be replaced
before using the server for real data access.

## Current Server Shape

The sample server exposes two MCP tools:

- `get_schema`: returns a structured description of a fake database schema.
- `get_data`: returns simulated rows filtered by a small demo condition
  language.

The important design choice is separation between MCP registration and domain
logic:

```text
src/oci_mcp_blueprint/
  config.py
  server.py
  domain/
    fake_database.py
    schema_service.py
    data_service.py
    errors.py
  mcp/
    models.py
    tools.py
tests/unit/
```

For most customizations, start in `domain/` and update `mcp/tools.py` only when
the public MCP tool interface changes.

## Files To Modify

### `domain/fake_database.py`

Modify this file when changing the sample data model.

It currently contains:

- database metadata;
- table definitions;
- column definitions;
- relationships;
- hard-coded sample rows.

For a new domain, replace these constants with your own deterministic metadata.
Keep the structures JSON-serializable so the service layer and MCP tools can
return them without custom encoding.

If the new server connects to a real system, keep this file as a fixture module
for tests and create a separate adapter module for runtime access.

### `domain/schema_service.py`

Modify this file when changing how schema metadata is selected, filtered, or
returned.

Keep this module independent from FastMCP. It should expose plain Python
functions that can be tested without starting an MCP server.

Typical changes:

- add filtering by schema, owner, or object type;
- hide internal columns;
- enrich relationships;
- read metadata from an adapter instead of hard-coded dictionaries.

### `domain/data_service.py`

Modify this file when changing data retrieval behaviour.

The sample implementation does not execute SQL. It parses a tiny demo condition
language:

```text
field == value
field != value
field contains value
```

For a real server, replace the fake row filtering with domain-specific logic.
Keep validation explicit, predictable, and covered by tests.

When integrating with a real data source:

- validate allowed tables, fields, and operations;
- avoid passing raw model-generated strings directly to a database;
- enforce row limits;
- return deterministic error payloads for invalid requests;
- keep credentials and endpoints in environment variables or secret stores.

### `domain/errors.py`

Modify this file when adding predictable domain errors.

Use explicit exception classes for errors that should be shown to MCP clients in
a controlled way, such as unknown entities, invalid filters, unsupported
operations, or access-denied conditions.

Unexpected exceptions should not be converted into detailed user-facing payloads
without careful review.

### `mcp/models.py`

Modify this file when introducing shared payload types or Pydantic models.

The current implementation uses a simple `JsonObject` alias because the sample
tools return dictionaries. As the server grows, this is the right place for
typed request and response models that should be shared across tools.

### `mcp/tools.py`

Modify this file when changing the public MCP contract.

This file is responsible for:

- creating the `FastMCP` application;
- registering MCP tools;
- defining tool names, descriptions, arguments, and return payloads;
- converting expected domain errors into stable user-facing responses.

Keep tool functions small. They should validate MCP-facing arguments only when
needed, then delegate to domain services.

Add a new tool by following this pattern:

```python
@mcp.tool(
    name="my_tool",
    description="Short description visible to MCP clients.",
)
def my_tool(input_value: str) -> JsonObject:
    """Describe the public MCP tool contract."""

    return _run_tool(lambda: my_domain_service(input_value))
```

### `config.py`

Modify this file when adding runtime settings.

Current settings:

- `MCP_SERVER_NAME`
- `MCP_SERVER_HOST`
- `MCP_SERVER_PORT`
- `MCP_SERVER_PATH`
- `MCP_SERVER_LOG_LEVEL`

Add configuration here instead of reading environment variables throughout the
codebase. This keeps deployment behaviour easy to audit.

Never hard-code:

- API keys;
- passwords;
- private keys;
- OCI tenancy OCIDs;
- user OCIDs;
- compartment OCIDs;
- private endpoints;
- local machine paths.

### `server.py`

Modify this file only when changing application startup behaviour.

The current entry point:

1. loads `ServerConfig`;
2. creates the FastMCP server;
3. runs it with FastMCP Streamable HTTP.

Do not add transport selection unless a new specification changes the project
scope. This blueprint targets OCI Enterprise AI hosted deployment, where
Streamable HTTP is the only supported runtime mode for this project.

Keep import-time side effects out of this file. Creating the server should be
possible in tests without binding ports or starting a process.

### `tests/unit/`

Update tests whenever behaviour changes.

Recommended test boundaries:

- domain tests for schema and data behaviour;
- MCP tests for tool registration and expected error conversion;
- configuration tests for environment-driven settings;
- adapter tests using fakes or mocks for external systems.

Avoid real OCI calls and external network calls in unit tests.

### `specs/`

Update or add a specification before meaningful behaviour changes.

Examples of changes that need a spec:

- adding or removing tools;
- changing a tool argument or response shape;
- adding real database access;
- adding authentication;
- changing deployment behaviour;
- adding OCI integration.

## Streamable HTTP Runtime

The blueprint intentionally supports only FastMCP Streamable HTTP.

Run locally with the default hosted-style binding:

```bash
python -m oci_mcp_blueprint.server
```

For local development, bind to localhost if preferred:

```bash
MCP_SERVER_HOST=127.0.0.1 \
MCP_SERVER_PORT=8080 \
MCP_SERVER_PATH=/mcp \
python -m oci_mcp_blueprint.server
```

The default entry point disables FastMCP host/origin protection to support OCI
Enterprise AI Hosted Applications, where the container receives traffic through
an OCI-managed proxy.

The server does not support `stdio`, `sse`, or a generic transport selection
environment variable. Those modes are useful in other MCP contexts, but they do
not fit this blueprint's OCI Enterprise AI deployment target.

## Command-Line Client

The package includes a small client for testing local and remote Streamable HTTP
endpoints:

```bash
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp list-tools
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp get-schema
oci-mcp-blueprint-client --url http://127.0.0.1:8080/mcp get-data "status == shipped"
```

For a protected remote deployment, pass a bearer token explicitly or through
`MCP_CLIENT_BEARER_TOKEN`:

```bash
oci-mcp-blueprint-client \
  --url https://example-hosted-app.example.com/mcp \
  --bearer-token "$MCP_CLIENT_BEARER_TOKEN" \
  list-tools
```

Use the generic command after adding custom tools:

```bash
oci-mcp-blueprint-client call-tool my_tool --arguments '{"value": 42}'
```

When custom tools are added, update the CLI only if a first-class convenience
command is useful. The `call-tool` command can already invoke arbitrary tools
with a JSON object payload.

## Suggested Customization Workflow

1. Write or update a specification under `specs/`.
2. Replace or extend domain data and services under `domain/`.
3. Update `mcp/models.py` if typed payloads are needed.
4. Update `mcp/tools.py` if the public MCP contract changes.
5. Add configuration in `config.py` for runtime-controlled settings.
6. Update unit tests.
7. Update README and this guide when setup or public behaviour changes.
8. Run checks:

```bash
python -m black --check .
python -m pylint src tests
python -m pytest
```

## What To Keep Stable

When generating another MCP server from this blueprint, preserve these
properties:

- domain logic can be tested without FastMCP;
- MCP tool functions are thin wrappers;
- fake or fixture data is centralized;
- configuration is centralized;
- predictable domain errors are explicit;
- secrets and environment-specific identifiers are never committed;
- tests document expected behaviour.
