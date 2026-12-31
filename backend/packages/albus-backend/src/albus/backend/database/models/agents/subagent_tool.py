"""Explicit association object for the many-to-many capability map."""

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import CreatedAt

if TYPE_CHECKING:
    from .subagent import SubagentRegistry
    from .tool import ToolRegistry


class SubagentTool(Base):
    """A declared tool dependency. Runtime access policy is evaluated separately."""

    __tablename__ = "subagent_tools"
    subagent_id: Mapped[UUID] = mapped_column(
        ForeignKey("subagents_registry.id", ondelete="CASCADE"), primary_key=True
    )
    tool_id: Mapped[UUID] = mapped_column(
        ForeignKey("tools_registry.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
    created_at: Mapped[CreatedAt]
    subagent: Mapped["SubagentRegistry"] = relationship(
        back_populates="tool_links", lazy="raise"
    )
    tool: Mapped["ToolRegistry"] = relationship(
        back_populates="subagent_links", lazy="raise"
    )
