"""Exceptions for the application domain."""

from .base import AlbusError


class ApplicationError(AlbusError):
    """The application could not complete the operation."""

    code = "application.error"
    public_message = "The application could not complete the operation."


class RequestValidationError(ApplicationError):
    """The request is invalid."""

    code = "application.request_validation"
    public_message = "The request is invalid."


class ResourceNotFoundError(ApplicationError):
    """The requested resource was not found."""

    code = "application.resource_not_found"
    public_message = "The requested resource was not found."


class ResourceConflictError(ApplicationError):
    """The request conflicts with the current state."""

    code = "application.resource_conflict"
    public_message = "The request conflicts with the current state."


class RateLimitExceededError(ApplicationError):
    """Too many requests. Try again later."""

    code = "application.rate_limit_exceeded"
    public_message = "Too many requests. Try again later."
    retryable = True


class ServiceUnavailableError(ApplicationError):
    """The service is temporarily unavailable."""

    code = "application.service_unavailable"
    public_message = "The service is temporarily unavailable."
    retryable = True
