"""Non-streaming chat responses."""

from pydantic import ConfigDict, Field

from ..base import BaseResponse
from .message import AssistantMessage


class ChatResponse(BaseResponse):
    """Return the newly generated answer once per turn."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "request_id": "d3b07384-d9a0-4e73-8c19-338f8a9e1871",
                    "message": {"role": "assistant", "content": "I am Albus."},
                }
            ]
        },
    )

    message: AssistantMessage = Field(description="Completed assistant answer.")
