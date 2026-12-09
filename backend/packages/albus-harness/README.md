# Albus Harness

A modular agent harness for building, executing, and managing intelligent agents within the Albus Intelligent Application Framework.

`albus-harness` provides the foundational runtime, abstractions, and capabilities required to build autonomous, conversational, and tool-enabled intelligent applications.

Built on LangChain and LangGraph, it provides consistent interfaces for agent execution, tool integration, lifecycle management, model configuration, memory, and controlled autonomy.

The package exposes two primary namespaces:

- `albus.agents` — Agent development, execution, and orchestration.
- `albus.tools` — Tool development, registration, discovery, and integration.

The harness is designed to remain independent of application-specific business logic.

---

## Features

- **Agent Abstraction:** Common interfaces for building and executing intelligent agents.
- **Conversational Agents:** General-purpose conversational agents powered by LangChain's `create_agent`.
- **Tool Abstraction:** Reusable interfaces for developing and integrating tools independently of agents.
- **Tool Registry:** Centralized tool registration, discovery, and retrieval.
- **External Tool Integration:** Support for external services, APIs, and MCP servers.
- **Lifecycle Hooks:** Reusable functions for monitoring and extending agent execution.
- **Middleware:** Execution policies, logging, retries, guardrails, and resource limits.
- **Memory Management:** Conversation checkpointing and persistent memory.
- **Model Management:** Configurable LLM providers and model initialization.
- **Execution Interfaces:** Support for synchronous, asynchronous, and streaming execution.
- **Shared Infrastructure:** Integration with `albus-shared` for logging and common utilities.

---

## Directory Structure

```text
albus-harness/
├── src/
│   └── albus/
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── conversation_agent.py
│       │   ├── factory.py
│       │   ├── config.py
│       │   ├── exceptions.py
│       │   │
│       │   ├── schemas/
│       │   │   ├── __init__.py
│       │   │   ├── request.py
│       │   │   ├── response.py
│       │   │   └── context.py
│       │   │
│       │   ├── models/
│       │   │   ├── __init__.py
│       │   │   ├── factory.py
│       │   │   └── config.py
│       │   │
│       │   ├── hooks/
│       │   │   ├── __init__.py
│       │   │   ├── agent.py
│       │   │   ├── model.py
│       │   │   └── tool.py
│       │   │
│       │   ├── middleware/
│       │   │   ├── __init__.py
│       │   │   ├── logging.py
│       │   │   ├── retry.py
│       │   │   ├── limits.py
│       │   │   └── guardrails.py
│       │   │
│       │   ├── memory/
│       │   │   ├── __init__.py
│       │   │   ├── checkpoint.py
│       │   │   └── store.py
│       │   │
│       │   └── prompts/
│       │       ├── __init__.py
│       │       └── conversation.py
│       │
│       └── tools/
│           ├── __init__.py
│           ├── base.py
│           ├── registry.py
│           ├── factory.py
│           ├── config.py
│           ├── exceptions.py
│           │
│           ├── schemas/
│           │   ├── __init__.py
│           │   ├── metadata.py
│           │   └── response.py
│           │
│           ├── search/
│           │   ├── __init__.py
│           │   └── tavily.py
│           │
│           └── mcp/
│               ├── __init__.py
│               ├── client.py
│               └── config.py
│
├── tests/
│   ├── unit/
│   │   ├── agents/
│   │   └── tools/
│   ├── integration/
│   │   ├── agents/
│   │   └── tools/
│   └── smoke/
│       ├── agents/
│       └── tools/
│
├── pyproject.toml
└── README.md
```

---

## Module Overview

### Agents (`albus.agents`)

Provides abstractions and runtime components for constructing, configuring, and executing intelligent agents.

| Module | Description |
|---|---|
| `base.py` | Common abstract interface for Albus agents. |
| `conversation_agent.py` | General-purpose conversational agent implementation. |
| `factory.py` | Agent construction and runtime initialization. |
| `config.py` | Centralized agent configuration. |
| `exceptions.py` | Agent-specific exception hierarchy. |
| `schemas/` | Request, response, and execution context models. |
| `models/` | LLM provider configuration and initialization. |
| `hooks/` | Reusable agent lifecycle functions. |
| `middleware/` | Execution policies and runtime interception. |
| `memory/` | Conversation checkpointing and persistent memory. |
| `prompts/` | Reusable system prompts and prompt templates. |

### Tools (`albus.tools`)

Provides reusable capabilities for tool development, registration, discovery, configuration, and external integration.

Tools can be consumed by agents, workflows, application services, and other intelligent system components.

| Module | Description |
|---|---|
| `base.py` | Common tool interfaces and abstractions. |
| `registry.py` | Tool registration, discovery, and retrieval. |
| `factory.py` | Tool construction and initialization. |
| `config.py` | Centralized tool configuration. |
| `exceptions.py` | Tool-specific exception hierarchy. |
| `schemas/` | Tool metadata and response models. |
| `search/` | Web search tools and provider integrations. |
| `mcp/` | MCP client configuration and external tool discovery. |

---

## Architecture

The harness separates agent execution from tool development and integration.

```text
Application / Service Layer
            │
            ▼
┌─────────────────────────────────────┐
│            Albus Harness            │
│                                     │
│  ┌──────────────┐                   │
│  │ albus.agents │                   │
│  │              │                   │
│  │ Agents       │                   │
│  │ Models       │                   │
│  │ Hooks        │                   │
│  │ Middleware   │                   │
│  │ Memory       │                   │
│  │ Prompts      │                   │
│  └──────┬───────┘                   │
│         │                           │
│         ▼                           │
│  ┌───────────────────────────────┐  │
│  │          albus.tools          │  │
│  │                               │  │
│  │ Native Tools | Registry | MCP │  │
│  └───────────────────────────────┘  │
│                                     │
│       LangChain / LangGraph         │
└──────────────────┬──────────────────┘
                   │
                   ▼
            albus-shared
```

The dependency direction between the primary namespaces is unidirectional:

- `albus.agents` may consume `albus.tools`.
- `albus.tools` must remain independent of `albus.agents`.
- Both namespaces may consume `albus.shared`.
- `albus.shared` must remain independent of `albus-harness`.

---

## Technology Stack

- **Python 3.13+** — Core programming language.
- **LangChain** — Agent construction and tool integration.
- **LangGraph** — Stateful agent execution and orchestration.
- **Pydantic v2** — Configuration and data validation.
- **Model Context Protocol (MCP)** — External tool and capability integration.
- **uv** — Python package and workspace management.
- **albus-shared** — Shared framework utilities and infrastructure.

---

## Installation

From the Albus backend directory, synchronize the workspace dependencies:

```bash
uv sync
```

The package is intended to be managed as a member of the Albus uv workspace.

---

## Public Interface

The harness exposes its capabilities through the shared `albus` namespace.

### Agents

```python
from albus.agents.conversation_agent import ConversationAgent
```

### Tools

```python
from albus.tools.registry import ToolRegistry
```

### Search Tools

```python
from albus.tools.search.tavily import TavilySearchTool
```

### MCP Integration

```python
from albus.tools.mcp.client import MCPClient
```

These imports represent the intended public interfaces of the harness.

---

## Design Principles

- **Modularity:** Independent and reusable harness components.
- **Extensibility:** Support for additional agents, tools, models, and execution strategies.
- **Provider Independence:** Avoid unnecessary coupling to specific LLM or tool providers.
- **Composition over Inheritance:** Assemble capabilities through configurable components.
- **Separation of Concerns:** Keep agent execution, tool development, and application-specific business logic separate.
- **Observability:** Enable consistent logging, monitoring, and execution tracing.
- **Controlled Autonomy:** Support autonomous execution within configurable operational and safety boundaries.
- **Consistent Interfaces:** Provide standardized interfaces for initialization, execution, and response handling.
- **Independent Tool Consumption:** Enable tools to operate independently of the agent runtime.
- **Unidirectional Dependencies:** Maintain clear dependency boundaries between framework components.

---

## Testing

The package follows a layered testing strategy:

- **Unit Tests:** Validate individual agent and tool components in isolation.
- **Integration Tests:** Validate interactions between agents, models, tools, middleware, and external services.
- **Smoke Tests:** Validate basic end-to-end harness functionality.

Run the package tests from the Albus backend directory:

```bash
uv run pytest packages/albus-harness/tests
```

Run agent-specific unit tests:

```bash
uv run pytest packages/albus-harness/tests/unit/agents
```

Run tool-specific unit tests:

```bash
uv run pytest packages/albus-harness/tests/unit/tools
```

---

## Development Status

**Under Development**

The directory structure, features, and public interfaces represent the intended architecture of the Albus Harness.

Components will be implemented incrementally as part of the Albus development roadmap.

Public interfaces and usage examples are illustrative until the corresponding components have been implemented and tested.

---

## License

This package is part of the Albus Intelligent Application Framework and follows the project's root license.