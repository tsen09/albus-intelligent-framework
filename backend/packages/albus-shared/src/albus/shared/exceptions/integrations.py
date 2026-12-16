"""Exceptions for the integrations domain."""

from .base import AlbusError


class IntegrationError(AlbusError):
    """An external service operation failed."""

    code = "integrations.error"
    public_message = "An external service operation failed."


class ExternalServiceTimeoutError(IntegrationError):
    """The external service timed out."""

    code = "integrations.external_service_timeout"
    public_message = "The external service timed out."
    retryable = True


class ExternalServiceUnavailableError(IntegrationError):
    """The external service is temporarily unavailable."""

    code = "integrations.external_service_unavailable"
    public_message = "The external service is temporarily unavailable."
    retryable = True


class ExternalServiceResponseError(IntegrationError):
    """The external service returned an invalid response."""

    code = "integrations.external_service_response"
    public_message = "The external service returned an invalid response."
