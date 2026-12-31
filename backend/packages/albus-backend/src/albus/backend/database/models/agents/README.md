# Albus capability catalog

The two registries describe the subagents and tools an installation can display. A subagent can use many tools and a tool can be shared by many subagents. The grid reads directly from the registries so entries can appear before any tools are assigned.

## Install

Merge the archive into `backend/packages/albus-backend/`. This extension uses the existing `database/base.py` and `database/types.py` from the typed users package. The included parent `models/__init__.py` combines both domains. If you already export other models there, merge the imports and `__all__` entries.

Import `albus.backend.database.models` in the host application's Alembic environment and use `Base.metadata` as the migration target. Generate a revision, review the three new tables and their constraints, then apply it. No rows are inserted on import. The deployment supplies the catalog entries.

| Model | Table | Invariant |
| --- | --- | --- |
| SubagentRegistry | subagents_registry | One stable name per subagent |
| ToolRegistry | tools_registry | One stable name per tool, with optional provider |
| SubagentTool | subagent_tools | One row per subagent and tool pair |

Deleting either endpoint removes only its links. The composite primary key prevents duplicate assignments. A separate tool index supports reverse lookup. Relationships use explicit loading. To fetch linked tools, use `selectinload(SubagentRegistry.tool_links).selectinload(SubagentTool.tool)` on a subagent query.

## Populate the catalog

Use the harness key as `name` (lowercase, starting with a letter, followed by letters, digits, dots, underscores or hyphens). Change `display_name` when renaming a card. Keep public descriptions short. Set `is_builtin=True` for entries distributed with Albus, including integrations that call external providers.

New rows default to draft, visible and non-built-in. Publish by setting `status=RegistryStatus.ACTIVE`. Disabled and deprecated records remain available for administration. Use `is_visible=False` to hide a card independently of lifecycle status. Catalog state does not grant execution privileges or establish runtime availability. Keep credentials and executable definitions in the harness.

From the package root, set ALBUS_DEMO_DATABASE_URL to a fresh migrated PostgreSQL development database using asyncpg. Run `PYTHONPATH=src python examples/registry_demo.py` to preview the Conversation Agent and Tavily Search cards. The example rolls back. For a persistent installation, populate entries from the deployed harness during setup, matching existing rows by name and preserving administrator visibility choices.

## Read the grid

```python
from albus.backend.database.queries.agents.catalog import builtin_cards


async def list_cards(session, kind=None):
    result = await session.execute(builtin_cards(kind))
    return [dict(row) for row in result.mappings()]
```

Use no argument for a combined grid, or pass `"subagent"` or `"tool"` for separate tabs. The query selects active, visible built-ins and orders by sort order, title, kind and name. Smaller sort values appear first. Use a UUID-aware serializer when returning the rows.

See `examples/cards.json` for a sample response. Map `icon_key` to a local icon component with a fallback. Put the icon on the left, then display the title above the description. Use `kind` and `id` together as the React key. The frontend controls column count and spacing.

## Verify

Set ALBUS_TEST_DATABASE_URL to a disposable postgresql+asyncpg database with schema creation privileges. Run `PYTHONPATH=src python -m pytest -q tests/test_agent_models.py`. Without the URL only the mapper and query checks run.
