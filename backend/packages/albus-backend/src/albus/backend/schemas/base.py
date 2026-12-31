"""Base classes for HTTP contracts."""

from typing import ClassVar, Self

from pydantic import BaseModel, ConfigDict, model_validator


class BaseRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class BaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PatchRequest(BaseRequest):
    """Apply only changes() to preserve omitted values."""

    clearable: ClassVar[frozenset[str]] = frozenset()

    @model_validator(mode="after")
    def validate_changes(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Supply at least one field")
        for field in sorted(self.model_fields_set - self.clearable):
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be cleared")
        return self

    def changes(self) -> dict[str, object]:
        return self.model_dump(exclude_unset=True)
