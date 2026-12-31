"""Public projections returned by builtin_cards()."""

from typing import Literal
from uuid import UUID

from ..base import BaseResponse
from ..common import PageRequest, PageResponse
from .registry import Status

CatalogKind = Literal["subagent", "tool"]


class CatalogFilterRequest(PageRequest):
    kind: CatalogKind | None = None


class CatalogCardResponse(BaseResponse):
    kind: CatalogKind
    id: UUID
    name: str
    display_name: str
    description: str
    icon_key: str
    category: str | None
    status: Status
    sort_order: int


class CatalogResponse(PageResponse[CatalogCardResponse]):
    """A page of catalog entries and the total matching count."""
