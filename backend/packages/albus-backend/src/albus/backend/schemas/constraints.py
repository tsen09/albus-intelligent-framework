"""Validation constraints shared across API domains."""

from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import AfterValidator, Field, SecretStr, StringConstraints


def _timezone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("Expected an IANA time zone") from exc
    return value


def _password(value: SecretStr) -> SecretStr:
    if not value.get_secret_value().strip():
        raise ValueError("Password cannot be blank")
    return value


TimeZone = Annotated[str, StringConstraints(max_length=64), AfterValidator(_timezone)]
Username = Annotated[
    str, StringConstraints(min_length=1, max_length=64, pattern=r"^\S+$")
]
FullName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
]
Label = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)
]
ShortLabel = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)
]
RegistryName = Annotated[
    str, StringConstraints(max_length=128, pattern=r"^[a-z][a-z0-9_.-]*$")
]
NewPassword = Annotated[
    SecretStr, Field(min_length=12, max_length=128), AfterValidator(_password)
]
Credential = Annotated[SecretStr, Field(min_length=1)]
