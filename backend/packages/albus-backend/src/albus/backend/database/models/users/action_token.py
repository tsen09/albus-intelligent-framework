"""SQLAlchemy mapping for UserActionToken."""

from enum import StrEnum

from sqlalchemy import (
    Enum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import EmailAddress, TimestampTZ
from .account import Users
from .mixins import _ExpiringSecret


class TokenPurpose(StrEnum):
    VERIFY_EMAIL = "verify_email"
    RESET_PASSWORD = "reset_password"


class UserActionToken(_ExpiringSecret, Base):
    """One-use action bound to the account email at issuance."""

    __tablename__ = "user_action_tokens"
    purpose: Mapped[TokenPurpose] = mapped_column(
        Enum(
            TokenPurpose,
            values_callable=lambda members: [m.value for m in members],
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            name="token_purpose",
        )
    )
    email_at_issue: Mapped[EmailAddress]
    consumed_at: Mapped[TimestampTZ | None]
    user: Mapped[Users] = relationship(back_populates="tokens", lazy="raise")
