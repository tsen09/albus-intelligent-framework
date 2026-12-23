"""Monitor async tools without exposing arguments, results or errors."""

import asyncio
from collections.abc import Callable
from time import perf_counter
from typing import Literal

from langchain.agents.middleware import wrap_tool_call
from langchain_core.messages import ToolMessage
from langgraph.config import get_stream_writer
from structlog.stdlib import BoundLogger


def tool_events(
    log: BoundLogger,
    event_factory: Callable[[Literal["tool_start", "tool_end"], str], object],
):
    """Let each caller construct its own public stream events."""

    @wrap_tool_call
    async def report_tool(request, handler):
        # Keep arguments, tool responses and exception messages private.
        label = "Web search" if request.tool_call["name"] == "tavily_search" else "Tool"
        write = get_stream_writer()
        start = perf_counter()
        log.info("chat.tool.started", tool=label)
        write(event_factory("tool_start", label))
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
            write(event_factory("tool_end", f"{label} {outcome}"))

    return report_tool
