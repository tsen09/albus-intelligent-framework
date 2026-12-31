"""Account owner's sign-in history."""

from uuid import UUID

from pydantic import AwareDatetime

from ..base import BaseResponse


class UserSessionResponse(BaseResponse):
    id: UUID
    created_at: AwareDatetime
    last_seen_at: AwareDatetime | None
    expires_at: AwareDatetime
    revoked_at: AwareDatetime | None
    ip_address: str | None
    user_agent: str | None
