# Changelog

All notable changes to this project will be documented in this file.

## Unreleased

### Changed

* Pinned mutually compatible Agent Factory API `oci` and `oci-cli`
  dependencies for repeatable local Docker image rebuilds.
* Restricted the sample server runtime to FastMCP Streamable HTTP only, aligned
  with the OCI Enterprise AI hosted deployment target.

### Added

* Added Codex-oriented customization guidance with a prompt template,
  information checklist, example brief, and definition of done.
* Added a safe `.env.example` template for local MCP server, client, and Agent
  Factory environment variables.
* Added the OCI Hosted Deployment Factory for building, pushing, and deploying
  the MCP server image to OCI Enterprise AI Hosted Applications.
* Added a Docker Compose deployment for the Streamable HTTP MCP server.
* Added a Streamable HTTP command-line client for testing local and remote MCP
  endpoints.
* Added the initial specification for the sample Python FastMCP server.
* Added the first modular implementation of the sample FastMCP server with
  `get_schema` and `get_data` tools.
* Added package metadata, local test configuration, and unit tests for the
  sample domain and MCP registration layer.
* Added the first customization guide for adapting the sample server to another
  MCP domain.
