# 001 - Sample FastMCP Server

## Status

Implemented.

## Purpose

Define the first sample MCP server for this blueprint.

The server is intentionally an example server. It must be simple enough to
understand quickly, but structured like production-oriented code so that teams
can replace the fake domain with their own tools, resources, configuration, and
deployment logic.

## Background

The repository provides a blueprint for custom MCP servers implemented in
Python and deployed on OCI Enterprise AI. The first server should demonstrate
the minimum useful shape of the project:

* a FastMCP application entry point;
* typed tool inputs and outputs;
* modular business logic separated from MCP registration;
* deterministic fake data suitable for tests and demos;
* Streamable HTTP execution and future OCI packaging compatibility.

FastMCP is the chosen MCP framework. As of 2026-07-08, PyPI lists `fastmcp`
`3.4.3` as the latest release, released on 2026-07-05, with Python `>=3.10`
required. The initial implementation should use that current FastMCP line and
pin dependencies in the project environment for reproducibility.

## Goals

* Implement a Python MCP server using FastMCP.
* Support Streamable HTTP as the only runtime transport.
* Expose exactly two sample tools in the first version:
  * `get_schema`
  * `get_data`
* Make it explicit in metadata, documentation, and tool descriptions that this
  is a sample server with hard-coded fake data.
* Keep domain logic independent from FastMCP decorators.
* Make the code easy to adapt into another custom MCP server.
* Provide deterministic behaviour that is easy to unit test.
* Prepare the project layout for later packaging, Docker execution, and OCI
  Enterprise AI deployment.

## Non-goals

* Connect to a real database.
* Execute SQL or parse arbitrary SQL.
* Implement authentication or authorization in the sample server.
* Add OCI deployment factory code in this specification.
* Add agent orchestration, LangGraph, A2A, or unrelated framework examples.
* Provide a generic query engine.
* Support `stdio`, `sse`, or other MCP transports. They are intentionally out
  of scope because the blueprint targets OCI Enterprise AI hosted deployment.

## Proposed Project Structure

The implementation should use a package-oriented layout:

```text
src/
  oci_mcp_blueprint/
    __init__.py
    config.py
    server.py
    domain/
      __init__.py
      fake_database.py
      schema_service.py
      data_service.py
    mcp/
      __init__.py
      tools.py
      models.py
tests/
  unit/
    test_schema_service.py
    test_data_service.py
    test_mcp_tools.py
specs/
  001-sample-fastmcp-server.md
```

The modules have these responsibilities:

* `config.py`: load runtime settings such as server name, host, port, path, and
  log level.
* `server.py`: create and run the FastMCP application with Streamable HTTP.
* `domain/fake_database.py`: contain the hard-coded schema and sample rows.
* `domain/schema_service.py`: expose schema retrieval logic independent from
  MCP.
* `domain/data_service.py`: expose deterministic fake data retrieval logic
  independent from MCP.
* `mcp/models.py`: define typed request and response models.
* `mcp/tools.py`: register FastMCP tools and delegate to domain services.

This separation is required so a future user can replace the fake database and
domain services without rewriting MCP registration, configuration, tests, or
deployment scaffolding.

## Runtime and Dependency Expectations

Use Python `>=3.11` for the project environment, while remaining compatible
with FastMCP's Python `>=3.10` requirement unless a later specification changes
the project baseline.

The initial dependency policy is:

* `fastmcp==3.4.3` for the first implementation, based on the latest verified
  PyPI release at specification time.
* `pydantic` only if needed explicitly outside FastMCP's own dependency tree.
* `pytest`, `pytest-cov`, `black`, and `pylint` for development checks.

The Conda environment name is `oci-mcp-blueprint`.

## Server Metadata

The FastMCP server should use clear sample-oriented metadata:

* Server name: `OCI MCP Blueprint Sample Server`
* Description: `Sample MCP server with hard-coded fake database metadata and
  simulated query results.`

Documentation and tool descriptions must say that returned data is fake and
must not be treated as production data.

## Fake Database Domain

The fake database should model a small order-management schema. It should be
large enough to demonstrate relationships but small enough to inspect easily.

Required tables:

* `customers`
* `orders`
* `order_items`
* `products`

Each table definition should include:

* table name;
* human-readable description;
* columns with name, type, nullable flag, and description;
* primary key;
* foreign keys where applicable;
* a small set of sample rows or row examples.

The fake schema should include relationships:

* `orders.customer_id` references `customers.customer_id`;
* `order_items.order_id` references `orders.order_id`;
* `order_items.product_id` references `products.product_id`.

## Tool: get_schema

### Purpose

Return a structured description of the fake database schema.

### Input

The first version should accept these optional fields:

* `table_name`: optional string. When provided, return only that table.
* `include_sample_rows`: optional boolean, default `false`.

If no input is provided, the tool returns all table definitions without sample
rows.

### Output

The response should be structured JSON-serializable data with:

* `database_name`;
* `description`;
* `is_sample_data`;
* `schema_version`;
* `tables`;
* `relationships`;
* `notes`.

When `table_name` is provided and unknown, return a typed validation-style error
message through the domain service and MCP tool boundary. Do not silently return
an empty schema.

### Behaviour

* The tool must not call any external system.
* The tool must return deterministic output.
* The tool must include a note that the schema is fake and hard-coded.
* The tool should preserve stable field ordering where practical to make tests
  and documentation readable.

## Tool: get_data

### Purpose

Return simulated data rows from the fake database based on a simple condition.

### Input

Required:

* `condition`: string.

Optional:

* `table_name`: string, default `orders`.
* `limit`: integer, default `10`, minimum `1`, maximum `100`.

### Condition Semantics

The condition is not SQL and must not be executed. It is a demo filter language
with intentionally small semantics.

The first implementation should support simple expressions:

```text
field == value
field != value
field contains value
```

Examples:

```text
status == shipped
customer_name contains acme
total_amount != 0
```

The service may normalize whitespace and compare strings case-insensitively.
Numeric comparisons are not required in the first version.

Unsupported conditions must return a clear validation error explaining the
supported format.

### Output

The response should be structured JSON-serializable data with:

* `table_name`;
* `condition`;
* `is_sample_data`;
* `matched_rows`;
* `row_count`;
* `limit`;
* `notes`.

### Behaviour

* The tool must return fake rows only.
* The tool must be deterministic.
* The tool must never execute SQL.
* The tool must reject unknown tables.
* The tool must reject unknown fields in the selected table.
* The tool must enforce the configured `limit`.
* The tool should return an empty `matched_rows` list when the condition is
  valid but no fake rows match.

## Error Handling

Domain services should raise or return explicit typed errors for:

* unknown table;
* unknown field;
* invalid condition syntax;
* invalid limit;
* unsupported operation.

MCP tool functions should convert these errors into clear user-facing messages
without leaking stack traces.

Errors must be deterministic and testable.

## Configuration

Initial configuration should support:

* `MCP_SERVER_NAME`
* `MCP_SERVER_HOST`
* `MCP_SERVER_PORT`
* `MCP_SERVER_PATH`
* `MCP_SERVER_LOG_LEVEL`

When running the Streamable HTTP server, FastMCP host/origin protection is
disabled by the entry point because OCI Enterprise AI Hosted Applications place
the container behind an OCI-managed front door that controls the public Host
header.

Defaults should allow local execution without a `.env` file. No OCI-specific
identifier or secret is required for the sample server.

The only supported transport is FastMCP Streamable HTTP. The default binding
host should be `0.0.0.0` so the server can run inside a container or hosted
application runtime.

## Local Execution

The README should eventually document:

```bash
conda activate oci-mcp-blueprint
python -m pip install -e .
MCP_SERVER_HOST=127.0.0.1 python -m oci_mcp_blueprint.server
```

The exact command may change if the implementation adds a console script.

## Testing Requirements

Unit tests must cover:

* `get_schema` returns all tables without sample rows by default;
* `get_schema` returns one table when `table_name` is provided;
* `get_schema` includes sample rows only when requested;
* `get_schema` rejects unknown tables;
* `get_data` supports `==`, `!=`, and `contains`;
* `get_data` rejects unsupported condition syntax;
* `get_data` rejects unknown tables and fields;
* `get_data` enforces `limit`;
* MCP tool functions delegate to domain services;
* FastMCP app creation registers both tools.
* the server entry point always runs `streamable-http`.
* runtime configuration exposes host, port, and path, but not protocol
  selection.

Tests must avoid real OCI calls and external network calls.

## Documentation Requirements

Update `README.md` when implementation is added with:

* project layout;
* environment setup;
* local run command;
* tool descriptions;
* example calls;
* explicit warning that schema and data are fake.

## Acceptance Criteria

The sample MCP server is acceptable when:

* a FastMCP server can be created from code without side effects at import time;
* the runtime transport is fixed to `streamable-http`;
* exactly two public sample tools are registered: `get_schema` and `get_data`;
* both tools expose typed, documented interfaces;
* domain logic is tested independently from MCP registration;
* all fake schema and fake data are centralized in one domain module;
* no secrets, OCIDs, private endpoints, or local absolute paths are hard-coded;
* formatting, linting, tests, and coverage checks can be run in the
  `oci-mcp-blueprint` environment or any missing setup is documented.

## Future Extensions

Future specifications may add:

* MCP resources for static schema discovery;
* MCP prompts for query generation or schema explanation;
* a real database adapter interface;
* OCI configuration and secrets integration;
* Docker packaging;
* OCI Enterprise AI deployment factory support;
* hosted endpoint validation scripts.

## References

* FastMCP documentation: <https://gofastmcp.com/>
* FastMCP PyPI package: <https://pypi.org/project/fastmcp/>
