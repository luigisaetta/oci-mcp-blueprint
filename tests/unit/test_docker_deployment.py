"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for Docker Compose deployment configuration.
"""

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_docker_compose_exposes_streamable_http_endpoint():
    """Verify Compose publishes the MCP Streamable HTTP server port."""

    compose = yaml.safe_load((PROJECT_ROOT / "docker-compose.yml").read_text())
    service = compose["services"]["mcp-server"]

    assert service["ports"] == ["${MCP_SERVER_PORT:-8080}:8080"]
    assert service["environment"]["MCP_SERVER_HOST"] == "0.0.0.0"
    assert service["environment"]["MCP_SERVER_PORT"] == "8080"
    assert service["environment"]["MCP_SERVER_PATH"] == "/mcp"
    assert "MCP_SERVER_TRANSPORT" not in service["environment"]


def test_dockerfile_runs_package_server_entrypoint():
    """Verify the image starts the package server entry point."""

    dockerfile = (PROJECT_ROOT / "Dockerfile").read_text()

    assert 'CMD ["python", "-m", "oci_mcp_blueprint.server"]' in dockerfile
    assert "EXPOSE 8080" in dockerfile
    assert "MCP_SERVER_PATH=/mcp" in dockerfile


def test_start_and_stop_scripts_use_docker_compose():
    """Verify helper scripts use Docker Compose commands."""

    start_script = (PROJECT_ROOT / "start_server.sh").read_text()
    stop_script = (PROJECT_ROOT / "stop_server.sh").read_text()

    assert "docker compose up --build -d" in start_script
    assert "docker compose down" in stop_script
