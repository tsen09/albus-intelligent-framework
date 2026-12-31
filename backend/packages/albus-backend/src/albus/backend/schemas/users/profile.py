"""Public profile and self-service profile changes."""

from uuid import UUID

from pydantic import HttpUrl

from ..base import BaseResponse, PatchRequest
from ..constraints import FullName, Username


class UserUpdateRequest(PatchRequest):
    clearable = frozenset({"full_name", "username", "avatar_url"})
    username: Username | None = None
    full_name: FullName | None = None
    avatar_url: HttpUrl | None = None

    def changes(self) -> dict[str, object]:
        return self.model_dump(mode="json", exclude_unset=True)


class UserProfileResponse(BaseResponse):
    id: UUID
    username: str | None
    full_name: str | None
    avatar_url: str | None
