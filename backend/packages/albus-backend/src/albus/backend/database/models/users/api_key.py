"""SQLAlchemy mapping for UserAPIKey."""

from sqlalchemy import (
    String,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import TimestampTZ
from .account import Users
from .mixins import _ExpiringSecret


class UserAPIKey(_ExpiringSecret, Base):
    """Personal access to Albus APIs. Provider credentials belong in a secret store."""

    __tablename__ = "user_api_keys"
    name: Mapped[str] = mapped_column(String(100))
    key_prefix: Mapped[str] = mapped_column(String(16))
    scopes: Mapped[list[str]] = mapped_column(
        MutableList.as_mutable(ARRAY(String(128))), default=list, server_default="{}"
    )
    last_used_at: Mapped[TimestampTZ | None]
    user: Mapped[Users] = relationship(back_populates="api_keys", lazy="raise")
