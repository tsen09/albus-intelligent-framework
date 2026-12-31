"""Shared administrative contracts for tools and subagents."""

from typing import Annotated, Literal
from uuid import UUID

from pydantic import AwareDatetime, Field, StrictBool, StringConstraints

from ..base import BaseRequest, BaseResponse, PatchRequest
from ..constraints import Label, RegistryName, ShortLabel

Status = Literal["draft", "active", "disabled", "deprecated"]
Description = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=320)
]
IconKey = Annotated[
    str, StringConstraints(max_length=64, pattern=r"^[a-z][a-z0-9_-]*$")
]
Order = Annotated[int, Field(strict=True, ge=0, le=2147483647)]


class RegistryCreateRequest(BaseRequest):
    name: RegistryName
    display_name: Label
    description: Description
    icon_key: IconKey
    category: ShortLabel | None = None
    status: Status = "draft"
    is_visible: StrictBool = True
    sort_order: Order = 100


class RegistryUpdateRequest(PatchRequest):
    clearable = frozenset({"category"})
    display_name: Label | None = None
    description: Description | None = None
    icon_key: IconKey | None = None
    category: ShortLabel | None = None
    status: Status | None = None
    is_visible: StrictBool | None = None
    sort_order: Order | None = None


class RegistryResponse(BaseResponse):
    id: UUID
    name: str
    display_name: str
    description: str
    icon_key: str
    category: str | None
    status: Status
    is_builtin: bool
    is_visible: bool
    sort_order: int
    created_at: AwareDatetime
    updated_at: AwareDatetime
