"""Exceptions for the agents domain."""

from .base import AlbusError


class AgentError(AlbusError):
    """An agent operation failed."""

    code = "agents.error"
    public_message = "An agent operation failed."


class AgentNotFoundError(AgentError):
    """The requested agent is unavailable."""

    code = "agents.not_found"
    public_message = "The requested agent is unavailable."


class AgentInitializationError(AgentError):
    """The agent could not start."""

    code = "agents.initialization"
    public_message = "The agent could not start."


class AgentExecutionError(AgentError):
    """The agent could not complete its task."""

    code = "agents.execution"
    public_message = "The agent could not complete its task."


class AgentTimeoutError(AgentError):
    """The agent exceeded its time limit."""

    code = "agents.timeout"
    public_message = "The agent exceeded its time limit."


class AgentDelegationError(AgentError):
    """The task could not be delegated."""

    code = "agents.delegation"
    public_message = "The task could not be delegated."


class AgentIterationLimitError(AgentError):
    """The agent reached its iteration limit."""

    code = "agents.iteration_limit"
    public_message = "The agent reached its iteration limit."


class AgentToolCallLimitError(AgentError):
    """The agent reached its tool call limit."""

    code = "agents.tool_call_limit"
    public_message = "The agent reached its tool call limit."


class AgentOutputValidationError(AgentError):
    """The agent returned an invalid result."""

    code = "agents.output_validation"
    public_message = "The agent returned an invalid result."
