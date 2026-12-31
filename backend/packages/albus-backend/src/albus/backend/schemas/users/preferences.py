"""Explicit preference fields, excluding private application settings."""

from typing import Annotated

from pydantic import StrictBool, StringConstraints

from ..base import BaseResponse, PatchRequest
from ..constraints import Label, RegistryName, TimeZone


class UserPreferencesUpdateRequest(PatchRequest):
    clearable = frozenset({"locale", "default_agent", "model_profile"})
    locale: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=35)
        ]
        | None
    ) = None
    timezone: TimeZone | None = None
    default_agent: RegistryName | None = None
    model_profile: Label | None = None
    memory_enabled: StrictBool | None = None


class UserPreferencesResponse(BaseResponse):
    locale: str | None
    timezone: str
    default_agent: str | None
    model_profile: str | None
    memory_enabled: bool
