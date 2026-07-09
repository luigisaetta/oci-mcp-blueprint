# 004 - OCI Hosted Deployment Factory

## Status

Implemented.

## Purpose

Define an Agent Factory application for deploying this repository's sample
Python FastMCP server as an OCI Enterprise AI Hosted Application deployment.

The implementation intentionally follows the same local factory pattern used by
the sibling `oci-langgraph-a2a-blueprint` repository, reusing its FastAPI,
Next.js, OCI CLI, OCIR, IDCS, and Docker Compose structure. The runtime target
is different: this blueprint builds and deploys the root Streamable HTTP MCP
server image.

## Goals

* Provide a local guided factory under `agent-factory/`.
* Collect deployment inputs through a web UI.
* Expose a FastAPI backend for validation, dry-run planning, script export, and
  live deployment orchestration.
* Build the repository root `Dockerfile`.
* Authenticate to OCI Container Registry and push the MCP server image.
* Create an OCI Enterprise AI Hosted Application.
* Create a Hosted Deployment from the pushed Docker image.
* Generate the Hosted Application runtime environment for the MCP server.
* Optionally configure Hosted Application JWT protection through
  `IDCS_AUTH_CONFIG`.
* Return the Hosted Application invoke URL plus the MCP endpoint URL.
* Provide a Docker Compose deployment for the factory itself.

## Non-goals

* Add A2A, LangGraph, or agent orchestration runtime code.
* Add model selection, LLM API keys, or provider-specific agent settings.
* Support hosted deployment protocols other than FastMCP Streamable HTTP.
* Deploy the factory application into OCI Hosted Applications.
* Create Object Storage buckets, Vector Stores, Data Sync Connectors, or RAG
  resources.
* Hard-code secrets, tenancy identifiers, OCIDs, or local machine paths.

## Application Structure

The factory lives under `agent-factory/`:

* `api/`: FastAPI backend and deployment orchestration helpers.
* `ui/`: Next.js UI for collecting deployment inputs and displaying progress.
* `docker-compose.yml`: local two-service Compose deployment for the factory.

The repository root also provides:

* `start_factory.sh`
* `stop_factory.sh`

The API container mounts the repository root read-only through
`AGENT_FACTORY_REPO_ROOT` so it can build the root MCP server `Dockerfile`.

The API Python dependency set must pin the OCI SDK and OCI CLI packages to
concrete, mutually compatible versions. This keeps factory command behaviour
repeatable across local Docker image rebuilds.

The repository may provide a committed `.env.example` file with safe local
defaults and empty placeholders for variables consumed by the local server,
client, and factory. The example file must not contain secrets, OCIDs, private
endpoints, or local machine paths.

## Runtime Environment

The Hosted Application runtime environment must configure the MCP server with:

```text
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=8080
MCP_SERVER_PATH=/mcp
MCP_SERVER_LOG_LEVEL=<selected log level>
```

The server exposes FastMCP Streamable HTTP only. The factory must not emit
transport-selection variables.

The runtime entry point must run FastMCP with host/origin protection disabled so
OCI Hosted Application proxy Host headers do not block standard MCP requests.

## Optional JWT Protection

When JWT protection is disabled, the Hosted Application inbound authentication
configuration must use the unauthenticated Hosted Application pattern.

When JWT protection is enabled, the factory must generate an `IDCS_AUTH_CONFIG`
inbound authentication payload using:

* OCI IAM Identity Domain URL.
* Client ID.
* Client secret.
* Hosted Application audience claim.
* Hosted Application scope claim.

The factory may validate submitted IDCS configuration by requesting and decoding
an access token. Token diagnostics must not return the access token itself.

Protected deployments rely on OCI Hosted Application platform-level JWT
enforcement. The sample MCP server does not implement an additional JWT layer.

## Deployment Workflow

The backend orchestrates deployment steps in this order:

1. Validate deployment inputs.
2. Resolve the OCI compartment and tenancy namespace when possible.
3. Validate OCIR login credentials.
4. Build the MCP server image from the repository root `Dockerfile`.
5. Create or reuse the OCIR repository.
6. Push the image to OCIR.
7. Generate Hosted Application runtime environment JSON.
8. Create the Hosted Application.
9. Create the Hosted Deployment with the pushed Docker image.
10. Poll deployment readiness.
11. Validate the deployed MCP endpoint with the standard `list_tools`
    operation.
12. Return non-secret deployment outputs and endpoint URLs.

Commands must be built as argument lists, not by concatenating shell strings
from untrusted input.

## Endpoint Outputs

The deployed MCP server exposes Streamable HTTP at:

```text
<invoke_url>/mcp
```

The factory must prefer concrete endpoint URLs returned by OCI CLI responses
over deterministic control-plane fallback URLs. Fallback URL construction is
allowed only when OCI responses do not expose an endpoint.

For a completed deployment, the factory returns:

```text
hosted_application_invoke_url
hosted_application_mcp_url
hosted_application_id
hosted_deployment_id
image_reference
```

## Acceptance Criteria

The feature is accepted when:

* `agent-factory/` exists with API, UI, and Compose files adapted from the
  sibling blueprint.
* Root `start_factory.sh` and `stop_factory.sh` exist and are executable.
* The factory builds the root MCP server Docker image.
* Dry-run command plans use the resolved OCI tenancy namespace in OCIR image
  references when namespace lookup succeeds.
* Runtime environment generation uses only MCP server variables.
* Optional JWT configuration follows the Hosted Application `IDCS_AUTH_CONFIG`
  approach.
* The factory validates the hosted runtime by running MCP `list_tools`.
* Documentation describes how to run and customize the Hosted Deployment
  Factory.
* Dependency files pin OCI SDK and OCI CLI packages to concrete, mutually
  compatible versions.
* A safe `.env.example` documents local environment variables without embedding
  secrets or environment-specific identifiers.
* Tests cover validation, command planning, runtime environment generation,
  ready script generation, endpoint URL derivation, and MCP `list_tools`
  validation.
