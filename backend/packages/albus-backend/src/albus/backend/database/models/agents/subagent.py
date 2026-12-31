"""Subagents available to the Albus harness."""

from sqlalchemy.orm import Mapped, relationship

from ...base import Base
from .mixins import RegistryMixin
from .subagent_tool import SubagentTool


class SubagentRegistry(RegistryMixin, Base):
    __tablename__ = "subagents_registry"

    tool_links: Mapped[list[SubagentTool]] = relationship(
        back_populates="subagent",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
