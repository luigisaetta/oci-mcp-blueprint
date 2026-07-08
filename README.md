# OCI MCP Blueprint

![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

Build, customize, package, and deploy a Python MCP server on Oracle Cloud
Infrastructure.

This repository is a blueprint for teams that want to move from a local custom
MCP server prototype to a cloud-ready service that can run on OCI Enterprise AI.
The goal is to provide both a practical reference implementation and the
supporting deployment infrastructure needed to adapt the server to real
enterprise use cases.

The project will include:

- a Python MCP server skeleton with a clear project structure;
- sample MCP tools, resources, and prompts that demonstrate the expected
  extension points;
- centralized runtime configuration for local and cloud execution;
- tests and specifications that document the intended behaviour;
- local development instructions for running and validating the server;
- container packaging for repeatable deployment;
- an OCI Enterprise AI deployment factory for building, publishing, and
  deploying the server.

## Project Scope

The blueprint focuses on a custom MCP server implemented in Python. It is meant
to be adapted by replacing or extending the sample MCP capabilities while
keeping the protocol boundary, configuration, packaging, and deployment flow
easy to understand.

The repository is intentionally scoped to:

- MCP server implementation patterns;
- sample Python code for tools, resources, and prompts;
- local validation and automated tests;
- OCI-compatible packaging and deployment;
- a factory workflow for OCI Enterprise AI deployments.

It is not intended to become a collection of unrelated agents, clients,
framework examples, or deployment targets.

## Development Model

This project follows a spec-driven development workflow. Meaningful features,
protocol changes, deployment changes, and behavioural changes should start with
a specification under `specs/` before implementation.

The expected local Conda environment name is:

```bash
conda activate oci-mcp-blueprint
```

When the implementation is added, project checks should use the standard Python
tooling:

- `black` for formatting;
- `pylint` for linting;
- `pytest` for unit tests;
- coverage reporting when behaviour is affected.

## Security Notes

Do not commit secrets, private keys, API keys, OCI OCIDs, private endpoints, or
environment-specific identifiers. Runtime configuration should use environment
variables, ignored local configuration files, or documented placeholders.

## Current Status

The repository is at the initial blueprint stage. The first implementation work
will define the project structure, specifications, sample MCP server, local
runtime, tests, packaging, and OCI Enterprise AI deployment factory.
