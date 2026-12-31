"""SQLAlchemy mapping for Users."""

from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, relationship

from ...base import Base
from .mixins import UserMixin

if TYPE_CHECKING:
    from .action_token import UserActionToken
    from .api_key import UserAPIKey
    from .identity import UserIdentity
    from .password import UserPassword
    from .preferences import UserPreferences
    from .session import UserSession


class Users(UserMixin, Base):
    """Default Albus account. Explicitly load relationships in async queries."""

    __tablename__ = "users"

    password: Mapped["UserPassword | None"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    preferences: Mapped["UserPreferences | None"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    identities: Mapped[list["UserIdentity"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    tokens: Mapped[list["UserActionToken"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    api_keys: Mapped[list["UserAPIKey"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
