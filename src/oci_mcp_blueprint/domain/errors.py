"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Domain-specific exceptions for the sample MCP server.
"""


class BlueprintDomainError(ValueError):
    """Base exception for predictable sample-domain validation errors."""


class UnknownTableError(BlueprintDomainError):
    """Raised when a requested fake table does not exist."""


class UnknownFieldError(BlueprintDomainError):
    """Raised when a requested fake table field does not exist."""


class InvalidConditionError(BlueprintDomainError):
    """Raised when a fake data condition uses unsupported syntax."""


class InvalidLimitError(BlueprintDomainError):
    """Raised when a row limit is outside the supported range."""
