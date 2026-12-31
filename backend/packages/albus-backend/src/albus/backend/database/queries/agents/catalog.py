"""SQL projections for the built-in catalog. No session or connection at import."""

from typing import Literal

from sqlalchemy import literal, select, union_all
from sqlalchemy.sql import Select

from albus.backend.database.models.agents import (
    RegistryStatus,
    SubagentRegistry,
    ToolRegistry,
)

def builtin_cards(kind: Literal["subagent", "tool"] | None = None) -> Select:
    """Return active built-ins in stable display order, optionally by card type."""
    queries = []
    for label, model in (("subagent", SubagentRegistry), ("tool", ToolRegistry)):
        if kind is not None and kind != label:
            continue
        queries.append(
            select(
                literal(label).label("kind"),
                model.id,
                model.name,
                model.display_name,
                model.description,
                model.icon_key,
                model.category,
                model.status,
                model.sort_order,
            ).where(
                model.is_visible.is_(True),
                model.is_builtin.is_(True),
                model.status == RegistryStatus.ACTIVE,
            )
        )
    if not queries:
        raise ValueError("Expected 'subagent', 'tool' or None")
    cards = union_all(*queries).subquery("cards")
    return select(cards).order_by(
        cards.c.sort_order, cards.c.display_name, cards.c.kind, cards.c.name
    )
