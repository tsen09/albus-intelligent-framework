"""Structured output for conversation title generation."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SessionTitle(BaseModel):
    """A short, single-line conversation title."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=60, description="Conversation title.")

    @field_validator("title", mode="before")
    @classmethod
    def normalize_title(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        if "\x00" in value:
            raise ValueError("Title cannot contain null bytes.")
        text = " ".join(value.split())
        if len(text) >= 2 and text[0] in ("'", '"', "`") and text[-1] == text[0]:
            text = text[1:-1].strip()
        return text
