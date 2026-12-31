"""Optional integration with the Albus user and registry packages."""

import asyncio
import os
from uuid import uuid4

import pytest
from albus.backend.schemas import agents, users


def test_postgres():
    url = os.getenv("ALBUS_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set ALBUS_TEST_DATABASE_URL for PostgreSQL integration")
    asyncio.run(check_mappings(url))


async def check_mappings(url):
    from albus.backend.database import Base
    from albus.backend.database.models import (
        SubagentRegistry,
        SubagentTool,
        ToolRegistry,
        UserPreferences,
        Users,
    )
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

    try:
        from albus.backend.database.queries.agents.catalog import builtin_cards
    except ModuleNotFoundError:
        from albus.backend.database.models.agents.cards import builtin_cards

    engine = create_async_engine(url)
    schema = "contracts_" + uuid4().hex
    try:
        async with engine.connect() as conn, conn.begin():
            await conn.execute(text(f"CREATE SCHEMA {schema}"))
            await conn.execute(text(f"SET LOCAL search_path TO {schema}"))
            await conn.run_sync(Base.metadata.create_all)
            async with AsyncSession(conn) as session:
                account = Users(
                    email="ada@example.org",
                    preferences=UserPreferences(settings={"private": "ignore"}),
                )
                common = {
                    "status": "active",
                    "icon_key": "search",
                    "description": "Search sources",
                }
                agent = SubagentRegistry(
                    **agents.SubagentCreateRequest(
                        name="conversation_agent", display_name="Conversation", **common
                    ).model_dump(),
                    is_builtin=True,
                )
                tool = ToolRegistry(
                    **agents.ToolCreateRequest(
                        name="tavily_search", display_name="Search", **common
                    ).model_dump(),
                    is_builtin=True,
                )
                link = SubagentTool(subagent=agent, tool=tool)
                session.add_all([account, link])
                await session.flush()
                assert users.UserResponse.model_validate(account).id == account.id
                assert (
                    "email"
                    not in users.UserProfileResponse.model_validate(
                        account
                    ).model_dump()
                )
                assert (
                    "settings"
                    not in users.UserPreferencesResponse.model_validate(
                        account.preferences
                    ).model_dump()
                )
                assert agents.SubagentResponse.model_validate(agent).status == "active"
                assert agents.ToolResponse.model_validate(tool).provider is None
                assert (
                    agents.SubagentToolResponse.model_validate(link).tool_id == tool.id
                )
                rows = (await session.execute(builtin_cards())).mappings().all()
                page = agents.CatalogResponse.model_validate(
                    {"items": rows, "total": len(rows), "offset": 0, "limit": 30}
                )
                assert {card.kind for card in page.items} == {"tool", "subagent"}
            await conn.rollback()
    finally:
        await engine.dispose()
