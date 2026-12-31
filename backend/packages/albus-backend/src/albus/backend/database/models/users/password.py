"""SQLAlchemy mapping for UserPassword."""

from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import TimestampTZ
from .account import Users
from .mixins import _Timestamps


class UserPassword(_Timestamps, Base):
    """Optional local credential. SSO-only users have no row."""

    __tablename__ = "user_passwords"
    __table_args__ = (
        CheckConstraint("failed_attempts >= 0", name="nonnegative_attempts"),
        CheckConstraint("length(trim(hashed_password)) > 0", name="nonempty_hash"),
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    hashed_password: Mapped[str] = mapped_column(
        Text, deferred=True, deferred_raiseload=True
    )
    password_changed_at: Mapped[TimestampTZ] = mapped_column(server_default=func.now())
    failed_attempts: Mapped[int] = mapped_column(default=0, server_default="0")
    last_failed_at: Mapped[TimestampTZ | None]
    user: Mapped[Users] = relationship(back_populates="password", lazy="raise")
