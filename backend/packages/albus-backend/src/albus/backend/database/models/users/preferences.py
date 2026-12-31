"""SQLAlchemy mapping for UserPreferences."""

from uuid import UUID

from sqlalchemy import (
    ForeignKey,
    String,
    false,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import String64, String128
from .account import Users
from .mixins import _Timestamps


class UserPreferences(_Timestamps, Base):
    """Optional per-user defaults. Agent and model choices confer no permissions."""

    __tablename__ = "user_preferences"
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    locale: Mapped[str | None] = mapped_column(String(35))
    timezone: Mapped[String64] = mapped_column(server_default="UTC")
    default_agent: Mapped[String128 | None]
    model_profile: Mapped[String128 | None]
    memory_enabled: Mapped[bool] = mapped_column(default=False, server_default=false())
    settings: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB), default=dict, server_default="{}"
    )
    user: Mapped[Users] = relationship(back_populates="preferences", lazy="raise")
