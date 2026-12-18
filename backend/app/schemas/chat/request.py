"""Validation of client-supplied chat history."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .message import Message

MAX_MESSAGES = 50
MAX_HISTORY_CHARS = 100_000


class ChatRequest(BaseModel):
    """Ordered history ending with the current user message."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {"messages": [{"role": "user", "content": "Who are you?"}]}
            ]
        },
    )

    messages: list[Message] = Field(
        min_length=1,
        max_length=MAX_MESSAGES,
        description=f"Oldest first. Up to {MAX_HISTORY_CHARS:,} characters in total.",
    )

    @model_validator(mode="after")
    def validate_history(self) -> Self:
        if self.messages[-1].role != "user":
            raise ValueError("The latest message must come from the user.")
        if sum(len(item.content) for item in self.messages) > MAX_HISTORY_CHARS:
            raise ValueError(f"History exceeds {MAX_HISTORY_CHARS:,} characters.")
        return self
