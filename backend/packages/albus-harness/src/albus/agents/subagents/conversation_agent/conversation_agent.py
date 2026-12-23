"""Albus technical dialogue. The caller owns history and request context."""

import asyncio
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import aclosing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Literal

from albus.agents.base import BaseAgent
from albus.shared.config.loader import ConfigurationError
from albus.shared.config.settings import Settings, get_settings
from albus.shared.logging import get_logger
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
    wrap_tool_call,
)
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import BaseTool
from langgraph.config import get_stream_writer
from structlog.stdlib import BoundLogger

from .prompt import CONVERSATION_AGENT_SYSTEM_PROMPT

AGENT_NAME = "conversation_agent"
DEFAULT_DIR = Path(__file__).resolve().parent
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
    if (
        not isinstance(message, AIMessage)
        or message.tool_calls
        or message.invalid_tool_calls
    ):
        raise RuntimeError("Expected a final assistant message")
    text = message.text
    if not text.strip() or "\x00" in text:
        raise RuntimeError("Invalid assistant text")
    return text


def _build_model(settings: Settings) -> BaseChatModel:
    """Build the client only when this optional subagent is instantiated."""
    profile = settings.model_for(AGENT_NAME)
    if profile.provider != "openrouter":
        raise ConfigurationError(
            f"Unsupported conversation_agent provider '{profile.provider}'. "
            "Configure an OpenRouter model profile."
        )
    from langchain_openrouter import ChatOpenRouter

    key = settings.api_key_for(AGENT_NAME)
    if key is None:
        raise ConfigurationError("Missing OpenRouter credential for conversation_agent")

    provider = settings.llm.providers[profile.provider]
    options = {}
    if provider.base_url:
        options["base_url"] = str(provider.base_url)

    return ChatOpenRouter(
        api_key=key,
        model=profile.model,
        max_tokens=profile.max_output_tokens,
        max_retries=settings.llm.max_retries,
        timeout=max(1, round(settings.llm.timeout_seconds * 1000)),  # milliseconds
        temperature=getattr(profile, "temperature", 1.0),
        **options,
    )


def _tool_events(log: BoundLogger):
    @wrap_tool_call
    async def report_tool(request, handler):
        # Keep arguments, tool responses and exception messages private.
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
            emit(
                f"chat.tool.{outcome}",
                tool=label,
                duration_ms=round((perf_counter() - start) * 1000, 2),
            )
            write(ConversationEvent("tool_end", f"{label} {outcome}"))

    return report_tool


class ConversationAgent(BaseAgent):
    """Build once per worker. All turn-specific state is local to the call."""

    DEFAULT_DESCRIPTION = (
        "Answer quick questions about Albus, its architecture, configuration, "
        "and technology stack. Use for concise explanations. Leave extensive "
        "research and application planning to other agents."
    )

    @classmethod
    def from_settings(
        cls, settings: Settings | None = None, **kwargs
    ) -> "ConversationAgent | None":
        """Skip registration when absent or disabled, before reading any files."""
        settings = get_settings() if settings is None else settings
        config = settings.subagents.get(AGENT_NAME)
        if config is None or not config.enabled:
            return None
        return cls(settings=settings, **kwargs)

    def __init__(
        self,
        tools: Sequence[BaseTool] = (),
        *,
        settings: Settings | None = None,
        description: str = DEFAULT_DESCRIPTION,
        display_name: str | None = None,
        agents_md_path: str | Path | None = None,
        skills_path: str | Path | None = None,
        instructions_dir: Path = DEFAULT_DIR,
        web_search_tools: Sequence[BaseTool] | None = None,
        system_prompt: str | None = None,
        logger: BoundLogger | None = None,
        search_limit: int = 2,
    ) -> None:
        settings = get_settings() if settings is None else settings
        try:
            config = settings.subagents[AGENT_NAME]
        except KeyError:
            raise ConfigurationError(f"Missing [subagents.{AGENT_NAME}]") from None
        if not config.enabled:
            raise ConfigurationError(f"Subagent '{AGENT_NAME}' is disabled")
        super().__init__(
            name=config.name,
            display_name=display_name
            if display_name is not None
            else (getattr(config, "display_name", None) or "Conversation Agent"),
            description=description,
        )
        if not 0 <= search_limit <= 2:
            raise ValueError("search_limit must be between 0 and 2")

        self._log = (
            logger if logger is not None else get_logger("albus.backend")
        ).bind(agent=self.name)
        self._timeout = config.execution_timeout_seconds
        self._streaming = config.streaming_enabled
        # Graph steps also include middleware and tools. Limit model calls separately.
        self._recursion_limit = max(24, 10 * config.max_turns + 10)

        # Retain the original keyword for callers that inject only web tools.
        if web_search_tools is not None:
            if tools:
                raise ValueError("Pass either tools or web_search_tools")
            tools = web_search_tools
        search_limit = min(search_limit, config.max_tool_calls)
        denied = set(config.disallowed_tools or ())
        tools = [
            tool
            for tool in tools
            if config.max_tool_calls > 0
            and (config.tools is None or tool.name in config.tools)
            and tool.name not in denied
            and (tool.name != "tavily_search" or search_limit > 0)
        ]
        has_search = any(tool.name == "tavily_search" for tool in tools)

        prompt = system_prompt if system_prompt is not None else config.system_prompt
        if prompt is None:
            prompt = CONVERSATION_AGENT_SYSTEM_PROMPT
        sections = [prompt.strip()]
        agents_file = (
            Path(agents_md_path).expanduser()
            if agents_md_path is not None
            else Path(instructions_dir) / "AGENTS.md"
        )
        sections.append(f"## AGENTS.md\n{_read_instructions(agents_file)}")

        # Only load trusted instructions explicitly selected by the application.
        # A single Markdown file is a bundle. A directory uses named SKILL.md files.
        names = getattr(config, "skills", None)
        if skills_path is not None and names != []:
            source = Path(skills_path).expanduser().resolve(strict=True)
            if source.is_dir():
                available = {
                    path.parent.name: path
                    for path in source.glob("*/SKILL.md")
                    if path.is_file() and path.resolve().is_relative_to(source)
                }
                for name in sorted(available) if names is None else names:
                    if name not in available:
                        raise ConfigurationError(f"Missing skill '{name}' in {source}")
                    sections.append(f"## {name}\n{_read_instructions(available[name])}")
            else:
                sections.append(f"## Skills\n{_read_instructions(source)}")
        if has_search:
            sections.append(
                f"Tavily is available. Maximum searches this turn: {search_limit}."
            )

        middleware = [
            ModelCallLimitMiddleware(run_limit=config.max_turns, exit_behavior="error")
        ]
        if tools:
            middleware.append(
                ToolCallLimitMiddleware(
                    run_limit=config.max_tool_calls, exit_behavior="continue"
                )
            )
            if has_search and search_limit < config.max_tool_calls:
                middleware.append(
                    ToolCallLimitMiddleware(
                        tool_name="tavily_search",
                        run_limit=search_limit,
                        exit_behavior="continue",
                    )
                )
            middleware.append(_tool_events(self._log))

        self._agent = create_agent(
            name=self.name,
            model=_build_model(settings),
            tools=tools,
            system_prompt=config.prompt_overlay.apply("\n\n".join(sections)),
            middleware=middleware,
        )
        self._log.info("chat.agent.ready", search_enabled=has_search)

    @contextmanager
    def _run(self, mode: str, history: History) -> Iterator[None]:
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
            log.info(
                "chat.generation.completed",
                duration_ms=round((perf_counter() - start) * 1000, 2),
            )

    async def ainvoke(self, question: str, *, history: History = ()) -> str:
        """Answer a delegated question using the existing conversation API."""
        return await self.conversation_agent(question, history=history)

    async def conversation_agent(self, question: str, *, history: History = ()) -> str:
        """Return a complete answer for JSON responses and lead-agent tools."""
        with self._run("json", history):
            async with asyncio.timeout(self._timeout):
                result = await self._agent.ainvoke(
                    {"messages": _messages(question, history)},
                    config={"recursion_limit": self._recursion_limit},
                )
                return _final_text(result["messages"][-1])

    async def astream(
        self, question: str, *, history: History = ()
    ) -> AsyncIterator[ConversationEvent]:
        """Yield text and tool events, or one complete answer when streaming is off."""
        if not self._streaming:
            yield ConversationEvent(
                "token", await self.conversation_agent(question, history=history)
            )
            return

        with self._run("sse", history):
            deadline = asyncio.get_running_loop().time() + self._timeout
            stream = self._agent.astream(
                {"messages": _messages(question, history)},
                config={"recursion_limit": self._recursion_limit},
                stream_mode=["messages", "custom", "values"],
            )
            last = None
            emitted = False
            async with aclosing(stream):
                while True:
                    # Never leave a cancellation timer active while yielding to the caller.
                    async with asyncio.timeout_at(deadline):
                        item = await anext(stream, None)
                    if item is None:
                        break
                    mode, data = item
                    if mode == "custom" and isinstance(data, ConversationEvent):
                        yield data
                    elif mode == "values" and data.get("messages"):
                        last = data["messages"][-1]
                    elif mode == "messages":
                        chunk, metadata = data
                        if metadata.get("langgraph_node") != "model" or not isinstance(
                            chunk, AIMessage
                        ):
                            continue
                        text = chunk.text
                        if (
                            text
                            and not chunk.tool_calls
                            and not chunk.invalid_tool_calls
                        ):
                            if "\x00" in text:
                                raise RuntimeError("Invalid assistant delta")
                            emitted = True
                            yield ConversationEvent("token", text)
            if last is None:
                raise RuntimeError("No final state")
            final = _final_text(last)
            if not emitted:
                yield ConversationEvent("token", final)
