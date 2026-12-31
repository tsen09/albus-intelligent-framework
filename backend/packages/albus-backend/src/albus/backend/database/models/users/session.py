"""SQLAlchemy mapping for UserSession."""

from sqlalchemy import (
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import TimestampTZ
from .account import Users
from .mixins import _ExpiringSecret


class UserSession(_ExpiringSecret, Base):
    """One sign-in per device or browser session, with a rotatable refresh token."""

    __tablename__ = "user_sessions"
    last_seen_at: Mapped[TimestampTZ | None]
    ip_address: Mapped[str | None] = mapped_column(String(45))
    user_agent: Mapped[str | None] = mapped_column(String(1024))
    user: Mapped[Users] = relationship(back_populates="sessions", lazy="raise")
