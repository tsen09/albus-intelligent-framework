"""Albus technical dialogue. The caller owns history and request context."""

import asyncio
import os
from collections.abc import AsyncIterator, Sequence
from contextlib import aclosing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Literal

from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware, wrap_tool_call
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_openrouter import ChatOpenRouter
from langgraph.config import get_stream_writer
from structlog.stdlib import BoundLogger

from albus.shared.logging import get_logger

from .prompt import CONVERSATION_AGENT_SYSTEM_PROMPT

type History = Sequence[HumanMessage | AIMessage]


@dataclass(frozen=True, slots=True)
class ConversationEvent:
    """Public output only. HTTP framing belongs to the API layer."""

    event: Literal["token", "tool_start", "tool_end"]
    content: str


def _read_instructions(path: Path) -> str:
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"Empty instruction file: {path}")
    return content


def _messages(question: str, history: History) -> list[BaseMessage]:
    if not question.strip() or "\x00" in question:
        raise ValueError("Expected a non-blank question without null bytes")
    return [*history, HumanMessage(content=question)]


def _final_text(message: BaseMessage) -> str:
    if not isinstance(message, AIMessage) or message.tool_calls or message.invalid_tool_calls:
        raise RuntimeError("Expected a final assistant message")
    text = message.text
    if not text.strip() or "\x00" in text:
        raise RuntimeError("Invalid assistant text")
    return text


def _tool_events(log: BoundLogger):
    @wrap_tool_call
    async def report_tool(request, handler):
        # Never publish model-generated arguments, MCP responses or exception text.
        label = "Web search" if request.tool_call["name"] == "tavily_search" else "Tool"
        write = get_stream_writer()
        start = perf_counter()
        log.info("chat.tool.started", tool=label)
        write(ConversationEvent("tool_start", label))
        outcome = "failed"
        try:
            result = await handler(request)
            if not isinstance(result, ToolMessage) or result.status != "error":
                outcome = "completed"
            return result
        except asyncio.CancelledError:
            outcome = "cancelled"
            raise
        finally:
            emit = log.warning if outcome == "failed" else log.info
            emit(f"chat.tool.{outcome}", tool=label, duration_ms=round((perf_counter() - start) * 1000, 2))
            write(ConversationEvent("tool_end", f"{label} {outcome}"))

    return report_tool


class ConversationAgent:
    """Build once per worker. All turn-specific state is local to the call."""

    def __init__(
        self,
        web_search_tools: Sequence[BaseTool] = (),
        *,
        model: BaseChatModel | None = None,
        instructions_dir: Path = Path(__file__).resolve().parent,
        system_prompt: str = CONVERSATION_AGENT_SYSTEM_PROMPT,
        logger: BoundLogger | None = None,
        search_limit: int = 2,
    ) -> None:
        self._log = (logger if logger is not None else get_logger("albus.backend")).bind(
            agent="conversation_agent"
        )
        if not 0 <= search_limit <= 2:
            raise ValueError("search_limit must be between 0 and 2")
        tools = [t for t in web_search_tools if search_limit or t.name != "tavily_search"]
        has_search = any(t.name == "tavily_search" for t in tools)
        sections = [system_prompt.strip()]
        for filename in ("AGENTS.md", "SKILLS.md"):
            sections.append(f"## {filename}\n{_read_instructions(instructions_dir / filename)}")
        sections.append(
            f"Tavily is available. Maximum searches this turn: {search_limit}."
            if has_search else "The tavily_search tool is unavailable."
        )

        if model is None:
            key = os.getenv("OPENROUTER_API_KEY", "").strip()
            if not key:
                raise RuntimeError("OPENROUTER_API_KEY is not set")
            model = ChatOpenRouter(
                api_key=key,
                model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
                max_tokens=4096,
                max_retries=2,
                temperature=1.0,
            )

        middleware = []
        if has_search:
            middleware.append(ToolCallLimitMiddleware(
                tool_name="tavily_search", run_limit=search_limit, exit_behavior="continue",
            ))
        if tools:
            middleware.append(_tool_events(self._log))

        self._agent = create_agent(
            name="conversation_agent",
            model=model,
            tools=tools,
            system_prompt="\n\n".join(sections),
            middleware=middleware,
        )
        self._log.info("chat.agent.ready", search_enabled=has_search)

    @contextmanager
    def _run(self, mode: str, history: History):
        log = self._log.bind(response_mode=mode)
        start = perf_counter()
        log.info("chat.generation.started", history_messages=len(history))
        try:
            yield
        except (GeneratorExit, asyncio.CancelledError):
            log.info("chat.generation.cancelled")
            raise
        except Exception as exc:
            log.error("chat.generation.failed", error_type=type(exc).__name__)
            raise
        else:
            log.info("chat.generation.completed", duration_ms=round((perf_counter() - start) * 1000, 2))

    async def conversation_agent(self, question: str, *, history: History = ()) -> str:
        """Return a complete answer for JSON responses and lead-agent tools."""
        with self._run("json", history):
            result = await self._agent.ainvoke(
                {"messages": _messages(question, history)}, config={"recursion_limit": 24}
            )
            return _final_text(result["messages"][-1])

    async def astream(self, question: str, *, history: History = ()) -> AsyncIterator[ConversationEvent]:
        """Yield public text deltas and actual tool activity as LangGraph runs."""
        with self._run("sse", history):
            stream = self._agent.astream(
                {"messages": _messages(question, history)},
                config={"recursion_limit": 24},
                stream_mode=["messages", "custom", "values"],
            )
            last = None
            emitted = False
            async with aclosing(stream):
                async for mode, data in stream:
                    if mode == "custom" and isinstance(data, ConversationEvent):
                        yield data
                    elif mode == "values":
                        last = data["messages"][-1]
                    elif mode == "messages":
                        chunk, metadata = data
                        if metadata.get("langgraph_node") != "model" or not isinstance(chunk, AIMessage):
                            continue
                        # .text excludes structured reasoning and tool-call arguments.
                        text = chunk.text
                        if text and not chunk.tool_calls and not chunk.invalid_tool_calls:
                            if "\x00" in text:
                                raise RuntimeError("Invalid assistant delta")
                            emitted = True
                            yield ConversationEvent("token", text)
            if last is None:
                raise RuntimeError("No final state")
            final = _final_text(last)
            if not emitted:
                yield ConversationEvent("token", final)
