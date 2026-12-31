"""Shared account and credential mixins."""

from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    LargeBinary,
    Text,
    false,
    func,
    true,
)
from sqlalchemy.orm import Mapped, declared_attr, mapped_column

from ...types import (
    CreatedAt,
    EmailAddress,
    String64,
    String255,
    TimestampTZ,
    UpdatedAt,
    UUIDPrimaryKey,
)


class _Timestamps:
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class _Entity(_Timestamps):
    id: Mapped[UUIDPrimaryKey]


class _Owned(_Entity):
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )


class _ExpiringSecret(_Owned):
    """Store only the 32-byte digest supplied by the authentication service."""

    token_digest: Mapped[bytes] = mapped_column(
        LargeBinary, unique=True, deferred=True, deferred_raiseload=True
    )
    expires_at: Mapped[TimestampTZ] = mapped_column(index=True)
    revoked_at: Mapped[TimestampTZ | None]

    @declared_attr.directive
    def __table_args__(cls):
        return (
            CheckConstraint("expires_at > created_at", name="expiry_after_creation"),
            CheckConstraint("octet_length(token_digest) = 32", name="digest_size"),
        )


class UserMixin(_Entity):
    """Account columns without a table, registry or dependency on Albus relationships.

    Set the table name on the concrete class. Preserve super().__table_args__
    if adding constraints. A soft-deleted account retains both login identifiers.
    """

    email: Mapped[EmailAddress]
    username: Mapped[String64 | None]
    full_name: Mapped[String255 | None]
    avatar_url: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
    is_superuser: Mapped[bool] = mapped_column(default=False, server_default=false())
    email_verified_at: Mapped[TimestampTZ | None]
    last_login_at: Mapped[TimestampTZ | None]
    locked_until: Mapped[TimestampTZ | None]
    deleted_at: Mapped[TimestampTZ | None]

    @declared_attr.directive
    def __table_args__(cls):
        # Generate new index and constraint objects for each mapped subclass.
        table = cls.__tablename__
        return (
            Index(f"uq_{table}_email_ci", func.lower(cls.email), unique=True),
            Index(f"uq_{table}_username_ci", func.lower(cls.username), unique=True),
            CheckConstraint(
                "email <> '' AND email !~ '[[:space:]]'", name=f"{table}_email_format"
            ),
            CheckConstraint(
                "username IS NULL OR (username <> '' AND username !~ '[[:space:]]')",
                name=f"{table}_username_format",
            ),
            CheckConstraint(
                "deleted_at IS NULL OR NOT is_active", name=f"{table}_deleted_inactive"
            ),
        )
