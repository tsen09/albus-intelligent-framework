"""Reusable SQLAlchemy column templates for Albus models.

Use these assignment aliases inside Mapped. Keep nullability on the field
and domain-specific constraints on the owning model.
"""

from datetime import datetime
from typing import Annotated
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import mapped_column

UUIDPrimaryKey = Annotated[UUID, mapped_column(primary_key=True, default=uuid4)]
TimestampTZ = Annotated[datetime, mapped_column(DateTime(timezone=True))]
CreatedAt = Annotated[
    datetime, mapped_column(DateTime(timezone=True), server_default=func.now())
]
UpdatedAt = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    ),
]

EmailAddress = Annotated[str, mapped_column(String(320))]
String64 = Annotated[str, mapped_column(String(64))]
String128 = Annotated[str, mapped_column(String(128))]
String255 = Annotated[str, mapped_column(String(255))]

__all__ = [
    "CreatedAt",
    "EmailAddress",
    "String64",
    "String128",
    "String255",
    "TimestampTZ",
    "UUIDPrimaryKey",
    "UpdatedAt",
]
