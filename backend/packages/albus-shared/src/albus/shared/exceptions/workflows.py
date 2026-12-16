"""Exceptions for the workflows domain."""

from .base import AlbusError


class WorkflowError(AlbusError):
    """A workflow operation failed."""

    code = "workflows.error"
    public_message = "A workflow operation failed."


class WorkflowStateError(WorkflowError):
    """The workflow state is invalid."""

    code = "workflows.state"
    public_message = "The workflow state is invalid."


class WorkflowTransitionError(WorkflowError):
    """The requested workflow transition is invalid."""

    code = "workflows.transition"
    public_message = "The requested workflow transition is invalid."


class WorkflowCheckpointError(WorkflowError):
    """The workflow checkpoint operation failed."""

    code = "workflows.checkpoint"
    public_message = "The workflow checkpoint operation failed."


class WorkflowResumeError(WorkflowError):
    """The workflow could not resume."""

    code = "workflows.resume"
    public_message = "The workflow could not resume."


class WorkflowTimeoutError(WorkflowError):
    """The workflow exceeded its time limit."""

    code = "workflows.timeout"
    public_message = "The workflow exceeded its time limit."
