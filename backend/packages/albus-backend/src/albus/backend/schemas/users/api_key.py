"""Personal access key creation and metadata."""

from typing import Annotated
from uuid import UUID

from pydantic import AwareDatetime, Field, FutureDatetime, StringConstraints

from ..base import BaseRequest, BaseResponse
from ..constraints import Label


class APIKeyCreateRequest(BaseRequest):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]
    scopes: list[Label] = Field(default_factory=list)
    expires_at: Annotated[AwareDatetime, FutureDatetime]


class APIKeyResponse(BaseResponse):
    id: UUID
    name: str
    key_prefix: str
    scopes: list[str]
    created_at: AwareDatetime
    last_used_at: AwareDatetime | None
    expires_at: AwareDatetime
    revoked_at: AwareDatetime | None


class APIKeyCreatedResponse(BaseResponse):
    key: APIKeyResponse
    api_key: str = Field(repr=False, min_length=1)
