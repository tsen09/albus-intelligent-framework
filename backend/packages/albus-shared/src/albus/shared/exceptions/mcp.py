"""Exceptions for the mcp domain."""

from .tools import ToolError


class MCPError(ToolError):
    """A Model Context Protocol operation failed."""

    code = "mcp.error"
    public_message = "A Model Context Protocol operation failed."


class MCPConnectionError(MCPError):
    """The MCP server could not be reached."""

    code = "mcp.connection"
    public_message = "The MCP server could not be reached."
    retryable = True


class MCPInitializationError(MCPError):
    """The MCP session could not be initialized."""

    code = "mcp.initialization"
    public_message = "The MCP session could not be initialized."


class MCPToolDiscoveryError(MCPError):
    """The MCP tool list could not be retrieved."""

    code = "mcp.tool_discovery"
    public_message = "The MCP tool list could not be retrieved."


class MCPToolCallError(MCPError):
    """The MCP tool call failed."""

    code = "mcp.tool_call"
    public_message = "The MCP tool call failed."


class MCPProtocolError(MCPError):
    """An invalid MCP message was received."""

    code = "mcp.protocol"
    public_message = "An invalid MCP message was received."
