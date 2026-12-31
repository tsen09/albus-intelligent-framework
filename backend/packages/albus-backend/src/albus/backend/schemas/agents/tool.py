"""Tool registry contracts."""

from ..constraints import ShortLabel
from .registry import RegistryCreateRequest, RegistryResponse, RegistryUpdateRequest


class ToolCreateRequest(RegistryCreateRequest):
    provider: ShortLabel | None = None


class ToolUpdateRequest(RegistryUpdateRequest):
    clearable = RegistryUpdateRequest.clearable | {"provider"}
    provider: ShortLabel | None = None


class ToolResponse(RegistryResponse):
    provider: str | None
