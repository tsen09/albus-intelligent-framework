"""Shared card metadata for the Albus catalog."""

from enum import StrEnum

from sqlalchemy import CheckConstraint, Enum, Index, String, false, true
from sqlalchemy.orm import Mapped, declared_attr, mapped_column

from ...types import CreatedAt, String64, String128, UpdatedAt, UUIDPrimaryKey


class RegistryStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    DISABLED = "disabled"
    DEPRECATED = "deprecated"


class RegistryMixin:
    """One catalog entry. The stable name matches a harness registration key."""

    id: Mapped[UUIDPrimaryKey]
    name: Mapped[String128] = mapped_column(unique=True)
    display_name: Mapped[String128]
    description: Mapped[str] = mapped_column(String(320))
    icon_key: Mapped[String64]
    category: Mapped[String64 | None]
    status: Mapped[RegistryStatus] = mapped_column(
        Enum(
            RegistryStatus,
            values_callable=lambda items: [item.value for item in items],
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            name="registry_status",
        ),
        default=RegistryStatus.DRAFT,
        server_default="draft",
    )
    is_builtin: Mapped[bool] = mapped_column(default=False, server_default=false())
    is_visible: Mapped[bool] = mapped_column(default=True, server_default=true())
    sort_order: Mapped[int] = mapped_column(default=100, server_default="100")
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]

    @declared_attr.directive
    def __table_args__(cls):
        return (
            CheckConstraint("name ~ '^[a-z][a-z0-9_.-]*$'", name="name_format"),
            CheckConstraint("icon_key ~ '^[a-z][a-z0-9_-]*$'", name="icon_key_format"),
            CheckConstraint(
                "display_name ~ '[^[:space:]]' AND description ~ '[^[:space:]]'",
                name="card_text",
            ),
            CheckConstraint("sort_order >= 0", name="sort_order"),
            Index(
                f"ix_{cls.__tablename__}_catalog",
                "is_builtin",
                "is_visible",
                "status",
                "sort_order",
                "name",
            ),
        )
