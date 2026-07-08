"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for MCP Agent Factory deployment planning.
"""

from __future__ import annotations

import sys
from pathlib import Path

# pylint: disable=wrong-import-position,import-error

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
AGENT_FACTORY_API = REPOSITORY_ROOT / "agent-factory" / "api"
sys.path.insert(0, str(AGENT_FACTORY_API))

from agent_factory_api.commands import (  # noqa: E402
    build_deployment_plan,
    build_hosted_application_artifacts,
    build_hosted_application_urls,
    build_resolved_identifiers,
)
from agent_factory_api.executor import (
    _mcp_endpoint_url,
    _select_endpoint_url,
)  # noqa: E402
from agent_factory_api.models import (  # noqa: E402
    redact_payload,
    validate_deployment_payload,
)
from agent_factory_api.ready_script import build_ready_to_run_script  # noqa: E402


def test_validate_deployment_payload_accepts_mcp_minimum() -> None:
    """Verify the factory accepts the required MCP deployment fields."""

    validation = validate_deployment_payload(_valid_payload())

    assert not validation.errors
    assert validation.payload is not None
    assert validation.payload["mcp_server_path"] == "/mcp"
    assert validation.payload["mcp_server_log_level"] == "INFO"


def test_validate_deployment_payload_rejects_latest_tag() -> None:
    """Verify floating image tags are rejected."""

    payload = {**_valid_payload(), "container_image_tag": "latest"}

    validation = validate_deployment_payload(payload)

    assert validation.errors["container_image_tag"] == "Use a non-floating image tag."


def test_validate_deployment_payload_rejects_relative_mcp_path() -> None:
    """Verify Hosted Application MCP paths are absolute."""

    payload = {**_valid_payload(), "mcp_server_path": "mcp"}

    validation = validate_deployment_payload(payload)

    assert (
        validation.errors["mcp_server_path"] == "MCP server path must start with '/'."
    )


def test_redact_payload_hides_secrets() -> None:
    """Verify status payloads do not expose secrets."""

    redacted = redact_payload(_valid_payload())

    assert redacted["ocir_password"] == "********"
    assert redacted["confidential_application_secret"] == ""
    assert redacted["mcp_server_path"] == "/mcp"


def test_deployment_plan_uses_mcp_runtime_environment() -> None:
    """Verify command planning targets the root MCP server image."""

    plan = build_deployment_plan(_valid_payload(), dry_run=True)

    assert plan["runtime_environment"] == {
        "MCP_SERVER_HOST": "0.0.0.0",
        "MCP_SERVER_PORT": "8080",
        "MCP_SERVER_PATH": "/mcp",
        "MCP_SERVER_LOG_LEVEL": "INFO",
    }
    assert plan["redacted_runtime_environment"] == plan["runtime_environment"]
    assert any(command[:2] == ["docker", "build"] for command in plan["commands"])
    assert "AGENT_LLM_API_KEY" not in plan["runtime_environment"]
    assert "A2A_SERVER_HOST" not in plan["runtime_environment"]


def test_deployment_plan_validates_mcp_list_tools() -> None:
    """Verify the final Hosted Application validation uses MCP list_tools."""

    plan = build_deployment_plan(_valid_payload(), dry_run=True)
    validation_command = plan["commands"][-1]

    assert validation_command[-1] == "<deployed-mcp-endpoint>"
    assert "list_tools" in validation_command[2]
    assert "/health" not in " ".join(validation_command)
    compile(validation_command[2], "<mcp-validation>", "exec")


def test_dry_run_resolves_namespace_for_displayed_docker_commands() -> None:
    """Verify dry-run command display uses the real OCI tenancy namespace."""

    plan = build_deployment_plan(
        {**_valid_payload(), "object_storage_namespace": "mytenancy"},
        dry_run=True,
    )
    docker_build_command = next(
        command for command in plan["commands"] if command[:2] == ["docker", "build"]
    )

    assert "ord.ocir.io/mytenancy/oci-mcp-blueprint-server:2026-07-08" in (
        docker_build_command
    )
    assert "<tenancy-namespace>" not in " ".join(docker_build_command)


def test_hosted_application_artifacts_support_optional_idcs_auth() -> None:
    """Verify JWT protection maps to OCI Hosted Application IDCS auth config."""

    payload = {
        **_valid_payload(),
        "jwt_protection_enabled": True,
        "identity_domain_compartment": "Security",
        "identity_domain_url": "https://idcs.example.com",
        "auth_scope": "invoke",
        "auth_audience": "mcp-server",
    }
    runtime_environment = {
        "MCP_SERVER_HOST": "0.0.0.0",
        "MCP_SERVER_PORT": "8080",
        "MCP_SERVER_PATH": "/mcp",
        "MCP_SERVER_LOG_LEVEL": "INFO",
    }
    artifacts = build_hosted_application_artifacts(
        payload,
        runtime_environment,
        build_resolved_identifiers(payload),
    )

    auth_config = artifacts["hosted-application-inbound-auth-config.json"]
    assert auth_config["inboundAuthConfigType"] == "IDCS_AUTH_CONFIG"
    assert auth_config["idcsConfig"]["domainUrl"] == "https://idcs.example.com"
    assert auth_config["idcsConfig"]["scope"] == "invoke"
    assert auth_config["idcsConfig"]["audience"] == "mcp-server"


def test_hosted_application_urls_are_mcp_specific() -> None:
    """Verify live outputs expose MCP endpoint URLs."""

    urls = build_hosted_application_urls("https://example.test/invoke/")

    assert urls["hosted_application_invoke_url"] == "https://example.test/invoke"
    assert urls["hosted_application_mcp_url"] == "https://example.test/invoke/mcp"
    assert "hosted_application_health_url" not in urls
    assert "hosted_application_agent_card_url" not in urls
    assert "hosted_application_message_stream_url" not in urls


def test_select_endpoint_url_prefers_concrete_oci_endpoint() -> None:
    """Verify MCP validation prefers OCI-returned endpoints over fallback URLs."""

    endpoint_url = _select_endpoint_url(
        readiness_output={},
        hosted_application_endpoint_url="https://hosted-app.example.com/invoke",
        region="us-chicago-1",
        hosted_application_id="ocid1.generativeaihostedapplication.oc1..example",
    )

    assert endpoint_url == "https://hosted-app.example.com/invoke"


def test_select_endpoint_url_prefers_readiness_endpoint() -> None:
    """Verify deployment readiness endpoint wins when both outputs include URLs."""

    endpoint_url = _select_endpoint_url(
        readiness_output={"data": {"endpoint-url": "https://ready.example.com/invoke"}},
        hosted_application_endpoint_url="https://hosted-app.example.com/invoke",
        region="us-chicago-1",
        hosted_application_id="ocid1.generativeaihostedapplication.oc1..example",
    )

    assert endpoint_url == "https://ready.example.com/invoke"


def test_mcp_endpoint_url_uses_configured_server_path() -> None:
    """Verify Hosted Application validation targets the configured MCP path."""

    url = _mcp_endpoint_url(
        endpoint_url="https://example.test/invoke/",
        payload={**_valid_payload(), "mcp_server_path": "/custom-mcp"},
    )

    assert url == "https://example.test/invoke/custom-mcp"


def test_ready_script_does_not_embed_plaintext_secrets() -> None:
    """Verify exported scripts prompt for secrets instead of embedding them."""

    script = build_ready_to_run_script(_valid_payload())

    assert "ocir-secret" not in script
    assert "AGENT_LLM_API_KEY" not in script
    assert "MCP_SERVER_PATH" in script
    assert "docker build --platform linux/amd64" in script
    assert "create-hosted-deployment-single-docker-artifact" in script


def _valid_payload() -> dict[str, object]:
    """Build a valid MCP Agent Factory payload."""

    return {
        "compartment": "ocid1.compartment.oc1..example",
        "region": "us-chicago-1",
        "hosted_application_name": "mcp-server",
        "deployment_name": "mcp-server-v1",
        "mcp_server_path": "/mcp",
        "mcp_server_log_level": "INFO",
        "container_repository_name": "oci-mcp-blueprint-server",
        "container_image_tag": "2026-07-08",
        "ocir_username": "tenant/user",
        "ocir_password": "ocir-secret",
        "endpoint_visibility": "public",
        "network_mode": "oracle_managed",
        "jwt_protection_enabled": False,
        "identity_domain_compartment": "",
        "identity_domain_url": "",
        "auth_scope": "",
        "auth_audience": "",
        "confidential_application_id": "",
        "confidential_application_secret": "",
        "dry_run": True,
    }
