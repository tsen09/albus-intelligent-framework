"""Albus technical dialogue subagent. Construct once during application startup."""

from collections.abc import Sequence
from pathlib import Path
import os
from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.tools import BaseTool
from langchain_openrouter import ChatOpenRouter

from .prompt import CONVERSATION_AGENT_SYSTEM_PROMPT


def _read_instructions(path: Path) -> str:
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"Empty instruction file: {path}")
    return content


class ConversationAgent:
    """Reusable LangChain graph with conversation history owned by the caller."""

    def __init__(
        self,
        web_search_tools: Sequence[BaseTool] = (),
        *,
        model: BaseChatModel | None = None,
        instructions_dir: Path = Path(__file__).resolve().parent,
        system_prompt: str = CONVERSATION_AGENT_SYSTEM_PROMPT,
    ) -> None:
        tools = list(web_search_tools)
        has_search = any(tool.name == "tavily_search" for tool in tools)
        sections = [system_prompt.strip()]
        for filename in ("AGENTS.md", "SKILLS.md"):
            content = _read_instructions(instructions_dir / filename)
            sections.append(f"## {filename}\n{content}")
        sections.append(
            "Tavily search is available. Use at most two searches per request."
            if has_search
            else "The tavily_search tool is unavailable."
        )

        if model is None:
            api_key = os.getenv("OPENROUTER_API_KEY")

            if not api_key:
                raise RuntimeError("OPENROUTER_API_KEY is not set")

            model = ChatOpenRouter(
                api_key=api_key,
                model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
                max_tokens=4096,
                max_retries=2,
                temperature=1.0,
            )

        middleware = []
        if has_search:
            middleware.append(
                ToolCallLimitMiddleware(
                    tool_name="tavily_search",
                    run_limit=2,
                    exit_behavior="continue",
                )
            )

        self._agent = create_agent(
            name="conversation_agent",
            model=model,
            tools=tools,
            system_prompt="\n\n".join(sections),
            middleware=middleware,
        )

    async def conversation_agent(
        self,
        question: str,
        *,
        history: Sequence[HumanMessage | AIMessage] = (),
    ) -> str:
        """Answer a technical or Albus question using prior completed dialogue."""
        question = question.strip()
        if not question:
            raise ValueError("question must contain text")

        messages: list[BaseMessage] = [*history, HumanMessage(content=question)]
        result = await self._agent.ainvoke(
            {"messages": messages},
            config={"recursion_limit": 24},
        )
        reply = result["messages"][-1]
        if not isinstance(reply, AIMessage) or reply.tool_calls or not reply.text.strip():
            raise RuntimeError("Albus did not return a final text answer")
        return reply.text.strip()
