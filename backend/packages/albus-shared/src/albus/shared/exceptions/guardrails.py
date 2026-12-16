"""Exceptions for the guardrails domain."""

from .base import AlbusError


class GuardrailError(AlbusError):
    """The request could not be completed under the current policy."""

    code = "guardrails.error"
    public_message = "The request could not be completed under the current policy."


class InputPolicyViolationError(GuardrailError):
    """The input does not meet the required policy."""

    code = "guardrails.input_policy_violation"
    public_message = "The input does not meet the required policy."


class OutputPolicyViolationError(GuardrailError):
    """The response could not be returned under the current policy."""

    code = "guardrails.output_policy_violation"
    public_message = "The response could not be returned under the current policy."


class ApprovalRequiredError(GuardrailError):
    """This operation requires approval."""

    code = "guardrails.approval_required"
    public_message = "This operation requires approval."
