"""SQLAlchemy mapping for UserIdentity."""

from sqlalchemy import (
    CheckConstraint,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...base import Base
from ...types import String255
from .account import Users
from .mixins import _Owned


class UserIdentity(_Owned, Base):
    """An external OpenID Connect identity bound by exact issuer and subject."""

    __tablename__ = "user_identities"
    __table_args__ = (
        UniqueConstraint("issuer", "subject", name="uq_user_identities_issuer_subject"),
        CheckConstraint(
            "length(trim(issuer)) > 0 AND length(trim(subject)) > 0",
            name="identity_present",
        ),
    )
    issuer: Mapped[str] = mapped_column(String(512))
    subject: Mapped[String255]
    user: Mapped[Users] = relationship(back_populates="identities", lazy="raise")
