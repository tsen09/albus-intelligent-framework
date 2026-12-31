"""Tool metadata. Provider configuration belongs to the harness."""

from sqlalchemy.orm import Mapped, relationship

from ...base import Base
from ...types import String64
from .mixins import RegistryMixin
from .subagent_tool import SubagentTool


class ToolRegistry(RegistryMixin, Base):
    __tablename__ = "tools_registry"

    provider: Mapped[String64 | None]
    subagent_links: Mapped[list[SubagentTool]] = relationship(
        back_populates="tool",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
