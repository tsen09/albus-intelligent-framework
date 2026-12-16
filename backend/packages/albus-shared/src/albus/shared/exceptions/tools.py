"""Exceptions for the tools domain."""

from .base import AlbusError


class ToolError(AlbusError):
    """A tool operation failed."""

    code = "tools.error"
    public_message = "A tool operation failed."


class ToolNotFoundError(ToolError):
    """The requested tool is unavailable."""

    code = "tools.not_found"
    public_message = "The requested tool is unavailable."


class ToolPermissionDeniedError(ToolError):
    """This tool is not permitted for this request."""

    code = "tools.permission_denied"
    public_message = "This tool is not permitted for this request."


class ToolInputValidationError(ToolError):
    """The tool input is invalid."""

    code = "tools.input_validation"
    public_message = "The tool input is invalid."


class ToolExecutionError(ToolError):
    """The tool could not complete its operation."""

    code = "tools.execution"
    public_message = "The tool could not complete its operation."


class ToolTimeoutError(ToolError):
    """The tool operation timed out."""

    code = "tools.timeout"
    public_message = "The tool operation timed out."


class ToolOutputValidationError(ToolError):
    """The tool returned an invalid result."""

    code = "tools.output_validation"
    public_message = "The tool returned an invalid result."
