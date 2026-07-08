"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Application entry point for the sample FastMCP server.
"""

from oci_mcp_blueprint.config import ServerConfig
from oci_mcp_blueprint.mcp.tools import create_mcp_server


def main() -> None:
    """Run the sample MCP server.

    Raises:
        ValueError: If runtime configuration contains invalid values.
    """

    config = ServerConfig.from_env()
    mcp = create_mcp_server(config)

    if config.transport == "stdio":
        mcp.run(transport=config.transport)
        return

    mcp.run(transport=config.transport, host=config.host, port=config.port)


if __name__ == "__main__":
    main()
