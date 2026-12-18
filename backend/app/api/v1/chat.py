"""Temporary conversational endpoints for Albus frontend integration."""

import asyncio
import re
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ...schemas.chat import AssistantMessage, ChatRequest, ChatResponse, StreamResponse

router = APIRouter(prefix="/chat", tags=["Chat"])

_TEMPLATE = (
    "Hello! I am Albus, your intelligent technical companion.\n\n"
    "The frontend and backend are connected successfully. "
    "My agent capabilities are currently under development.\n\n"
)
_CHUNK_DELAY_SECONDS = 0.04


def _template_reply(_request: ChatRequest) -> ChatResponse:
    """Return the same answer for every validated conversation until harness integration."""
    return ChatResponse(message=AssistantMessage(content=_TEMPLATE))


@router.post(
    "",
    response_model=ChatResponse,
    summary="Send a message to Albus",
    description="Validate the conversation and return a fixed assistant reply.",
)
async def chat(request: ChatRequest) -> ChatResponse:
    """Return the complete reply as JSON."""
    return _template_reply(request)


async def _stream_reply(reply: ChatResponse) -> AsyncIterator[str]:
    """Simulate generation while preserving every space and paragraph break."""
    for match in re.finditer(r"\S+\s*|\s+", reply.message.content):
        chunk = StreamResponse(
            request_id=reply.request_id,
            event="token",
            content=match.group(),
        )
        yield f"data: {chunk.model_dump_json()}\n\n"
        await asyncio.sleep(_CHUNK_DELAY_SECONDS)

    done = StreamResponse(request_id=reply.request_id, event="done")
    yield f"data: {done.model_dump_json()}\n\n"


@router.post(
    "/stream",
    response_class=StreamingResponse,
    summary="Stream a message from Albus",
    responses={
        200: {
            "description": (
                "Each SSE data field contains a JSON StreamResponse. "
                "Append token content verbatim until the done event."
            ),
            "content": {"text/event-stream": {"schema": {"type": "string"}}},
        }
    },
)
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """Stream the same template reply as word-sized server-sent events."""
    reply = _template_reply(request)
    return StreamingResponse(
        _stream_reply(reply),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
