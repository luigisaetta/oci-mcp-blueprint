"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for server runtime configuration.
"""

import pytest

from oci_mcp_blueprint.config import ServerConfig


def test_server_config_defaults_to_streamable_http_runtime_settings():
    """Verify defaults are suitable for hosted Streamable HTTP deployment."""

    config = ServerConfig()

    assert config.host == "0.0.0.0"
    assert config.port == 8080
    assert config.path == "/mcp"


def test_server_config_loads_http_settings_from_environment(monkeypatch):
    """Verify Streamable HTTP settings can be controlled by environment."""

    monkeypatch.setenv("MCP_SERVER_NAME", "Custom MCP")
    monkeypatch.setenv("MCP_SERVER_HOST", "127.0.0.1")
    monkeypatch.setenv("MCP_SERVER_PORT", "9090")
    monkeypatch.setenv("MCP_SERVER_PATH", "/custom-mcp")
    monkeypatch.setenv("MCP_SERVER_LOG_LEVEL", "DEBUG")

    config = ServerConfig.from_env()

    assert config.name == "Custom MCP"
    assert config.host == "127.0.0.1"
    assert config.port == 9090
    assert config.path == "/custom-mcp"
    assert config.log_level == "DEBUG"


def test_server_config_rejects_invalid_port(monkeypatch):
    """Verify invalid port values raise a predictable configuration error."""

    monkeypatch.setenv("MCP_SERVER_PORT", "not-a-port")

    with pytest.raises(ValueError, match="MCP_SERVER_PORT must be an integer"):
        ServerConfig.from_env()
