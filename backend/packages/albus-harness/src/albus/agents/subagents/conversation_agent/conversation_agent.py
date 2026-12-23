"""Albus technical dialogue. The caller owns history and request context."""

import asyncio
from collections.abc import AsyncIterator, Sequence
from contextlib import aclosing
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from albus.agents.base import BaseAgent
from albus.agents.middleware.tool_events import tool_events
from albus.agents.utils import load_instructions
from albus.agents.utils import History, build_messages, final_text, text_delta
from albus.models.factory import build_model
from albus.shared.config.loader import ConfigurationError
from albus.shared.config.settings import Settings, get_settings
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
)
from langchain_core.tools import BaseTool
from structlog.stdlib import BoundLogger

from .prompt import CONVERSATION_AGENT_SYSTEM_PROMPT

AGENT_NAME = "conversation_agent"
DEFAULT_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True, slots=True)
class ConversationEvent:
    """Public output only. HTTP framing belongs to the API layer."""

    event: Literal["token", "tool_start", "tool_end"]
    content: str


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
            logger=logger,
        )
        if not 0 <= search_limit <= 2:
            raise ValueError("search_limit must be between 0 and 2")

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
        sections.append(
            load_instructions(
                agents_file, skills_path=skills_path, skills=config.skills
            )
        )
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
            middleware.append(tool_events(self._log, ConversationEvent))

        self._agent = create_agent(
            name=self.name,
            model=build_model(settings, self.name),
            tools=tools,
            system_prompt=config.prompt_overlay.apply("\n\n".join(sections)),
            middleware=middleware,
        )
        self._log.info("chat.agent.ready", search_enabled=has_search)

    async def ainvoke(self, question: str, *, history: History = ()) -> str:
        """Answer a delegated question using the existing conversation API."""
        return await self.conversation_agent(question, history=history)

    async def conversation_agent(self, question: str, *, history: History = ()) -> str:
        """Return a complete answer for JSON responses and lead-agent tools."""
        with self._run("json", history):
            async with asyncio.timeout(self._timeout):
                result = await self._agent.ainvoke(
                    {"messages": build_messages(question, history)},
                    config={"recursion_limit": self._recursion_limit},
                )
                return final_text(result["messages"][-1])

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
                {"messages": build_messages(question, history)},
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
                        if metadata.get("langgraph_node") == "model":
                            text = text_delta(chunk)
                            if text:
                                emitted = True
                                yield ConversationEvent("token", text)
            if last is None:
                raise RuntimeError("No final state")
            final = final_text(last)
            if not emitted:
                yield ConversationEvent("token", final)
