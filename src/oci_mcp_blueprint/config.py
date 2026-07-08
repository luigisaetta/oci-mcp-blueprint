"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Runtime configuration for the sample FastMCP server.
"""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class ServerConfig:
    """Runtime settings for creating and running the FastMCP server.

    Attributes:
        name: Human-readable MCP server name.
        transport: FastMCP transport name.
        host: Host used by HTTP-based transports.
        port: Port used by HTTP-based transports.
        log_level: Application log level.
    """

    name: str = "OCI MCP Blueprint Sample Server"
    transport: str = "stdio"
    host: str = "127.0.0.1"
    port: int = 8080
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "ServerConfig":
        """Create configuration from environment variables.

        Returns:
            A validated server configuration.

        Raises:
            ValueError: If `MCP_SERVER_PORT` is not a valid integer.
        """

        port_value = os.getenv("MCP_SERVER_PORT", str(cls.port))

        try:
            port = int(port_value)
        except ValueError as exc:
            raise ValueError("MCP_SERVER_PORT must be an integer.") from exc

        return cls(
            name=os.getenv("MCP_SERVER_NAME", cls.name),
            transport=os.getenv("MCP_SERVER_TRANSPORT", cls.transport),
            host=os.getenv("MCP_SERVER_HOST", cls.host),
            port=port,
            log_level=os.getenv("MCP_SERVER_LOG_LEVEL", cls.log_level),
        )
