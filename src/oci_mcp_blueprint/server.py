"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Application entry point for the sample FastMCP server.
"""

from oci_mcp_blueprint.config import ServerConfig
from oci_mcp_blueprint.mcp.tools import create_mcp_server

STREAMABLE_HTTP_TRANSPORT = "streamable-http"


def main() -> None:
    """Run the sample MCP server with Streamable HTTP only.

    Raises:
        ValueError: If runtime configuration contains invalid values.
    """

    config = ServerConfig.from_env()
    mcp = create_mcp_server(config)

    mcp.run(
        transport=STREAMABLE_HTTP_TRANSPORT,
        host=config.host,
        port=config.port,
        path=config.path,
        host_origin_protection=False,
    )


if __name__ == "__main__":
    main()
