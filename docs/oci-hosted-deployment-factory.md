# OCI Hosted Deployment Factory

The MCP Agent Factory is a local helper application for deploying this
repository's Streamable HTTP MCP server to OCI Enterprise AI Hosted
Applications.

It is adapted from the sibling `oci-langgraph-a2a-blueprint` factory and keeps
the same operational shape: a FastAPI backend, a Next.js UI, and a Docker
Compose deployment. The hosted runtime image is this repository's root
`Dockerfile`.

## Start The Factory

From the repository root:

```bash
./start_factory.sh --build
```

Open:

```text
http://localhost:3100
```

Stop the factory:

```bash
./stop_factory.sh
```

## Prerequisites

The local machine running the factory needs:

* Docker with Docker Compose.
* OCI CLI configuration mounted from `~/.oci`.
* Permission to create or reuse an OCIR repository.
* Permission to create OCI Enterprise AI Hosted Applications and Hosted
  Deployments.
* OCIR username and auth token/password.

The factory API image installs `oci==2.181.1` and `oci-cli==3.89.1` so OCI SDK
and command behaviour are repeatable across local rebuilds. Review and update
the pins intentionally when OCI CLI support for newer OCI APIs is required.

Optional local shell defaults are listed in the repository root `.env.example`.
Copy the values you need into an ignored `.env` file or export them before
running `./start_factory.sh`. The template includes only safe defaults for
`OCI_PROFILE`, `OCI_AUTH_MODE`, and `NEXT_PUBLIC_FACTORY_API_URL`; provide OCIR
credentials and IDCS secrets through the UI when needed.

The API service mounts the repository root read-only and the host Docker socket
so it can build and push the MCP server image.

## Runtime Configuration

The factory configures the Hosted Application container with:

```text
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=8080
MCP_SERVER_PATH=/mcp
MCP_SERVER_LOG_LEVEL=INFO
```

The UI lets you customize the MCP path and log level. The server supports only
FastMCP Streamable HTTP, which is the deployment target for OCI Hosted
Applications.

The server entry point disables FastMCP host/origin protection for this hosted
deployment path because OCI controls the public front door and forwards traffic
to the container.

## Optional JWT Protection

JWT protection is configured at the OCI Hosted Application layer. When enabled,
provide the Identity Domain URL, audience claim, scope claim, confidential
application client ID, and confidential application secret.

The factory can validate the token configuration before deployment. It never
returns the access token in API responses.

## Outputs

After a live deployment, the factory returns:

```text
hosted_application_invoke_url
hosted_application_mcp_url
hosted_application_id
hosted_deployment_id
image_reference
```

Use the command-line client against the hosted MCP endpoint:

```bash
oci-mcp-blueprint-client \
  --url https://example-hosted-app.example.com/mcp \
  list-tools
```

For a protected deployment, pass a bearer token:

```bash
oci-mcp-blueprint-client \
  --url https://example-hosted-app.example.com/mcp \
  --bearer-token "$MCP_CLIENT_BEARER_TOKEN" \
  list-tools
```

## Files To Customize

Customize the hosted MCP behavior in the same files used by the local server:

* `src/oci_mcp_blueprint/domain/`: replace fake domain data and services.
* `src/oci_mcp_blueprint/mcp/tools.py`: register the MCP tools exposed by the
  server.
* `src/oci_mcp_blueprint/config.py`: add runtime settings when the hosted
  server needs additional environment variables.
* `Dockerfile`: add system or Python dependencies needed by the hosted server.

If you add new required runtime environment variables, also update:

* `agent-factory/api/agent_factory_api/models.py`
* `agent-factory/api/agent_factory_api/commands.py`
* `agent-factory/api/agent_factory_api/ready_script.py`
* `agent-factory/ui/app/page.js`
* `specs/004-oci-hosted-deployment-factory.md`
