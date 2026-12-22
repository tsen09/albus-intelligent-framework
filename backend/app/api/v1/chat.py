"""Albus conversation endpoints with JSON and live SSE responses."""

import asyncio
import os
from collections.abc import AsyncIterator
from contextlib import aclosing
from uuid import UUID, uuid4

from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessage, HumanMessage

from albus.agents.subagents.conversation_agent.conversation_agent import ConversationAgent
from albus.shared.config import Settings
from albus.shared.logging import get_contextvars
from albus.tools.mcp.tavily import get_web_search_tools

from ...schemas.chat import AssistantMessage, ChatRequest, ChatResponse, StreamResponse

router = APIRouter(prefix="/chat", tags=["Chat"])


async def initialize_chat(app: FastAPI, settings: Settings) -> None:
    """Build one stateless agent per worker. Keep health checks available on failure."""
    logger = app.state.logger
    app.state.conversation_agent = None
    options = settings.agents.get("conversation_agent")
    app.state.chat_timeout = options.execution_timeout_seconds if options else 120

    if not settings.llm.allow_remote or (options and not options.enabled):
        logger.info("chat.agent.disabled")
        return
    if not os.getenv("OPENROUTER_API_KEY", "").strip():
        logger.error("chat.agent.unavailable", reason="missing_openrouter_key")
        return

    tools = []
    if os.getenv("TAVILY_API_KEY", "").strip() and (not options or options.max_tool_calls):
        try:
            tools = await asyncio.wait_for(get_web_search_tools(), timeout=10)
        except Exception as exc:
            tools = []
            logger.warning("chat.search.unavailable", error_type=type(exc).__name__)
    else:
        logger.info("chat.search.disabled")

    try:
        app.state.conversation_agent = ConversationAgent(
            web_search_tools=tools,
            logger=logger,
            search_limit=min(options.max_tool_calls, 2) if options else 2,
        )
    except Exception as exc:
        logger.error("chat.agent.init_failed", error_type=type(exc).__name__)
        return


def _conversation(payload: ChatRequest) -> tuple[str, list[HumanMessage | AIMessage]]:
    """ChatRequest guarantees the last message is from the user."""
    history: list[HumanMessage | AIMessage] = [
        HumanMessage(content=item.content)
        if item.role == "user"
        else AIMessage(content=item.content)
        for item in payload.messages[:-1]
    ]
    return payload.messages[-1].content, history


def _turn(request: Request) -> tuple[ConversationAgent, UUID]:
    state = request.app.state
    if state.conversation_agent is None:
        state.logger.warning("chat.agent.unavailable")
        raise HTTPException(503, "Conversation agent is unavailable.")
    value = get_contextvars().get("request_id")
    return state.conversation_agent, UUID(str(value)) if value else uuid4()


@router.post("", response_model=ChatResponse, summary="Send a message to Albus")
async def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    """Return one complete assistant message."""
    agent, request_id = _turn(request)
    question, history = _conversation(payload)
    state = request.app.state
    try:
        async with asyncio.timeout(state.chat_timeout):
            answer = await agent.conversation_agent(question, history=history)
        return ChatResponse(request_id=request_id, message=AssistantMessage(content=answer))
    except TimeoutError:
        state.logger.warning("chat.generation.timeout", timeout_seconds=state.chat_timeout)
        raise HTTPException(504, "Conversation agent timed out.") from None
    except Exception:
        raise HTTPException(502, "Conversation agent could not generate a reply.") from None


@router.post(
    "/stream",
    response_class=StreamingResponse,
    summary="Stream a message from Albus",
    responses={200: {
        "description": "Append only token content. Stop at done or error.",
        "content": {"text/event-stream": {"schema": {"type": "string"}}},
    }},
)
async def chat_stream(payload: ChatRequest, request: Request) -> StreamingResponse:
    """Use one request ID for status, tool, text and terminal SSE events."""
    agent, request_id = _turn(request)
    question, history = _conversation(payload)
    state = request.app.state

    def frame(event: str, content: str = "") -> str:
        item = StreamResponse(request_id=request_id, event=event, content=content)
        return f"data: {item.model_dump_json()}\n\n"

    async def events() -> AsyncIterator[str]:
        deadline = asyncio.get_running_loop().time() + state.chat_timeout
        yield frame("status", "Generating response")
        try:
            async with aclosing(agent.astream(question, history=history)) as stream:
                while True:
                    # Never leave a timeout context active across an ASGI send.
                    async with asyncio.timeout_at(deadline):
                        item = await anext(stream, None)
                    if item is None:
                        break
                    yield frame(item.event, item.content)
        except asyncio.CancelledError:
            raise
        except TimeoutError:
            state.logger.warning("chat.stream.timeout", timeout_seconds=state.chat_timeout)
            yield frame("error", "Conversation agent timed out.")
        except Exception as exc:
            state.logger.error("chat.stream.failed", error_type=type(exc).__name__)
            yield frame("error", "Albus could not complete this response.")
        else:
            yield frame("done")

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
