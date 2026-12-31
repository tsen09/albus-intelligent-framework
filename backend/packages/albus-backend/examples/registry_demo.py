"""Run in a fresh development database with the registry migration applied."""

import asyncio
import json
import os

from albus.backend.database.models.agents import (
    RegistryStatus,
    SubagentRegistry,
    SubagentTool,
    ToolRegistry,
)
from albus.backend.database.queries.agents.catalog import builtin_cards
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine


async def preview(url: str) -> None:
    engine = create_async_engine(url)
    try:
        async with AsyncSession(engine) as session:
            agent = SubagentRegistry(
                name="conversation_agent",
                display_name="Conversation Agent",
                description="Answers questions and uses tools to look up current information.",
                icon_key="message-circle",
                category="Conversation",
                sort_order=10,
                status=RegistryStatus.ACTIVE,
                is_builtin=True,
            )
            tool = ToolRegistry(
                name="tavily_search",
                display_name="Tavily Search",
                description="Searches the web for sources relevant to a question.",
                icon_key="search",
                category="Web search",
                provider="Tavily",
                sort_order=20,
                status=RegistryStatus.ACTIVE,
                is_builtin=True,
            )
            session.add(SubagentTool(subagent=agent, tool=tool))
            await session.flush()
            rows = (await session.execute(builtin_cards())).mappings()
            print(json.dumps([dict(row) for row in rows], default=str, indent=2))
            await session.rollback()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(preview(os.environ["ALBUS_DEMO_DATABASE_URL"]))
