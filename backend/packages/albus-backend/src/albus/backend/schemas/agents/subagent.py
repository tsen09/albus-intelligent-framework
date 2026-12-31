"""Subagent administration and explicit tool assignments."""

from uuid import UUID

from pydantic import AwareDatetime

from ..base import BaseRequest, BaseResponse
from .registry import RegistryCreateRequest, RegistryResponse, RegistryUpdateRequest


class SubagentCreateRequest(RegistryCreateRequest):
    """Register a subagent under a stable harness key."""


class SubagentUpdateRequest(RegistryUpdateRequest):
    """Change subagent metadata."""


class SubagentResponse(RegistryResponse):
    """Subagent registry entry."""


class SubagentToolRequest(BaseRequest):
    tool_id: UUID


class SubagentToolResponse(BaseResponse):
    tool_id: UUID
    subagent_id: UUID
    created_at: AwareDatetime
