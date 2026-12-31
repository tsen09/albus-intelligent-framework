"""Shared API response envelopes and query parameters."""

from pydantic import Field

from .base import BaseRequest, BaseResponse


class PageRequest(BaseRequest):
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=30, ge=1, le=100)


class PageResponse[T](BaseResponse):
    items: list[T]
    total: int = Field(ge=0)
    offset: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)


class MessageResponse(BaseResponse):
    message: str


class ErrorResponse(BaseResponse):
    code: str
    message: str
    request_id: str | None = None
