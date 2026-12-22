"""Discover Tavily MCP tools and select web search for the conversation agent."""

import asyncio
import os

from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

TAVILY_MCP_URL = "https://mcp.tavily.com/mcp/"


async def get_tavily_tools() -> list[BaseTool]:
    """Discover all Tavily tools using the application environment."""
    api_key = os.getenv("TAVILY_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Set TAVILY_API_KEY before loading Tavily MCP tools.")

    client = MultiServerMCPClient(
        {
            "tavily": {
                "transport": "http",
                "url": TAVILY_MCP_URL,
                "headers": {"Authorization": f"Bearer {api_key}"},
            }
        }
    )
    return await client.get_tools()


async def get_web_search_tools() -> list[BaseTool]:
    """Expose only the tool covered by ConversationAgent's search middleware."""
    tools = await get_tavily_tools()
    for tool in tools:
        if tool.name == "tavily_search":
            return [tool]

    names = ", ".join(tool.name for tool in tools) or "(none)"
    raise RuntimeError(f"Tavily MCP did not expose tavily_search. Available tools: {names}")


async def _main() -> None:
    """List remote tool metadata without executing a search."""
    for tool in await get_tavily_tools():
        print(f"Name: {tool.name}")
        print(f"Description: {tool.description}")
        print("-" * 80)


if __name__ == "__main__":
    asyncio.run(_main())
