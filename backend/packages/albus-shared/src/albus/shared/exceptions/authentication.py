"""Exceptions for the authentication domain."""

from .base import AlbusError


class AuthenticationError(AlbusError):
    """Authentication is required."""

    code = "authentication.error"
    public_message = "Authentication is required."


class InvalidCredentialsError(AuthenticationError):
    """Authentication failed."""

    code = "authentication.invalid_credentials"
    public_message = "Authentication failed."


class InvalidTokenError(AuthenticationError):
    """The authentication token is invalid."""

    code = "authentication.invalid_token"
    public_message = "The authentication token is invalid."


class ExpiredTokenError(AuthenticationError):
    """The authentication token has expired."""

    code = "authentication.expired_token"
    public_message = "The authentication token has expired."


class SessionExpiredError(AuthenticationError):
    """The session has expired."""

    code = "authentication.session_expired"
    public_message = "The session has expired."
