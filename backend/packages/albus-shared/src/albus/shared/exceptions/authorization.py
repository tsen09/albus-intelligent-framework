"""Exceptions for the authorization domain."""

from .base import AlbusError


class AuthorizationError(AlbusError):
    """Access denied."""

    code = "authorization.error"
    public_message = "Access denied."


class UserNotAuthorizedError(AuthorizationError):
    """You are not authorized to perform this action."""

    code = "authorization.user_not_authorized"
    public_message = "You are not authorized to perform this action."


class InsufficientPermissionsError(AuthorizationError):
    """This operation requires additional permissions."""

    code = "authorization.insufficient_permissions"
    public_message = "This operation requires additional permissions."


class TenantAccessDeniedError(AuthorizationError):
    """Access denied."""

    code = "authorization.tenant_access_denied"
    public_message = "Access denied."
