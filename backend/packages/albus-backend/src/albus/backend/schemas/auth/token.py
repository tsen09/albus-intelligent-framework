"""Bearer credentials. All expiry durations are seconds."""

from typing import Literal

from pydantic import Field

from ..base import BaseRequest, BaseResponse
from ..constraints import Credential


class RefreshTokenRequest(BaseRequest):
    refresh_token: Credential


class RefreshTokenResponse(BaseResponse):
    access_token: str = Field(repr=False, min_length=1)
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(gt=0)
    refresh_token: str | None = Field(default=None, repr=False, min_length=1)
