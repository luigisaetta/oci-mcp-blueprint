"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Unit tests for the sample MCP server entry point.
"""

from oci_mcp_blueprint.config import ServerConfig
from oci_mcp_blueprint import server


class FakeMCPServer:
    """Small fake used to capture FastMCP run arguments."""

    def __init__(self):
        """Initialize the fake with no captured run arguments."""

        self.run_kwargs = None

    def run(self, **kwargs):
        """Capture runtime keyword arguments.

        Args:
            **kwargs: Arguments passed by the server entry point.
        """

        self.run_kwargs = kwargs


def test_main_runs_streamable_http_only(monkeypatch):
    """Verify the entry point always uses Streamable HTTP."""

    fake_mcp = FakeMCPServer()
    config = ServerConfig(host="127.0.0.1", port=9090, path="/custom")

    monkeypatch.setattr(server.ServerConfig, "from_env", lambda: config)
    monkeypatch.setattr(server, "create_mcp_server", lambda received_config: fake_mcp)

    server.main()

    assert fake_mcp.run_kwargs == {
        "transport": "streamable-http",
        "host": "127.0.0.1",
        "port": 9090,
        "path": "/custom",
        "host_origin_protection": False,
    }
