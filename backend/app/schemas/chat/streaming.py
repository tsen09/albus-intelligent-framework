"""Individual events emitted by the chat streaming endpoint."""

from typing import Literal, Self
from uuid import UUID

from pydantic import ConfigDict, Field, model_validator

from ..base import BaseResponse

StreamEvent = Literal["token", "status", "tool_start", "tool_end", "error", "done"]


class StreamResponse(BaseResponse):
    """Reuse the same request ID for every event in a stream."""

    model_config = ConfigDict(extra="forbid")

    request_id: UUID = Field(description="Request ID captured before streaming starts.")
    event: StreamEvent = Field(description="Event type. Both error and done are terminal.")
    content: str = Field(default="", description="Text fragment or public event details.")

    @model_validator(mode="after")
    def validate_event(self) -> Self:
        if self.event == "done":
            if self.content:
                raise ValueError("The done event must have empty content.")
        elif not self.content or (self.event != "token" and not self.content.strip()):
            raise ValueError(f"The {self.event} event requires content.")
        if "\x00" in self.content:
            raise ValueError("Event content cannot contain null bytes.")
        return self
