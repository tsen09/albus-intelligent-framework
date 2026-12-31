"""Self-service account data and account provisioning."""

from uuid import UUID

from pydantic import AwareDatetime, EmailStr

from ..base import BaseRequest, BaseResponse
from ..constraints import FullName, Username


class UserCreateRequest(BaseRequest):
    """Provision an account without credentials, for example for SSO."""

    email: EmailStr
    username: Username | None = None
    full_name: FullName | None = None


class UserResponse(BaseResponse):
    """Private account view for the owner or an authorized administrator."""

    id: UUID
    email: EmailStr
    username: str | None
    full_name: str | None
    avatar_url: str | None
    is_active: bool
    email_verified_at: AwareDatetime | None
    created_at: AwareDatetime
    updated_at: AwareDatetime
