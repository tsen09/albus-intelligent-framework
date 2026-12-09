# Albus Agents

A modular agent development and orchestration package for the Albus Intelligent Application Framework.

`albus-agents` provides reusable abstractions for building autonomous, conversational, and tool-enabled intelligent agents. Built on LangChain and LangGraph, it simplifies agent development by providing a consistent interface for agent execution, tool integration, lifecycle management, and memory.

The package is designed to remain independent of application-specific business logic.

---

## Features

- **Agent Abstraction:** Common interfaces for building and executing intelligent agents.
- **Conversational Agents:** General-purpose conversational agents powered by LangChain's `create_agent`.
- **Tool Integration:** Native tools, external services, tool registration, and MCP integration.
- **Lifecycle Hooks:** Reusable functions for monitoring and extending agent execution.
- **Middleware:** Execution policies, logging, retries, guardrails, and resource limits.
- **Memory Management:** Conversation checkpointing and persistent memory.
- **Model Management:** Configurable LLM providers and model initialization.
- **Asynchronous Execution:** Support for synchronous, asynchronous, and streaming execution.
- **Shared Infrastructure:** Integration with `albus-shared` for logging and common utilities.

---

## Directory Structure

```text
albus-agents/
├── src/
│   └── albus/
│       └── agents/
│           ├── __init__.py
│           ├── base.py
│           ├── conversation_agent.py
│           ├── factory.py
│           ├── config.py
│           ├── exceptions.py
│           │
│           ├── schemas/
│           │   ├── __init__.py
│           │   ├── request.py
│           │   ├── response.py
│           │   └── context.py
│           │
│           ├── models/
│           │   ├── __init__.py
│           │   ├── factory.py
│           │   └── config.py
│           │
│           ├── tools/
│           │   ├── __init__.py
│           │   ├── registry.py
│           │   ├── search/
│           │   └── mcp/
│           │
│           ├── hooks/
│           │   ├── __init__.py
│           │   ├── agent.py
│           │   ├── model.py
│           │   └── tool.py
│           │
│           ├── middleware/
│           │   ├── __init__.py
│           │   ├── logging.py
│           │   ├── retry.py
│           │   ├── limits.py
│           │   └── guardrails.py
│           │
│           ├── memory/
│           │   ├── __init__.py
│           │   ├── checkpoint.py
│           │   └── store.py
│           │
│           └── prompts/
│               ├── __init__.py
│               └── conversation.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── smoke/
│
├── pyproject.toml
└── README.md
```

---

## Module Overview

| Module | Description |
|---|---|
| `base.py` | Common abstract interface for Albus agents. |
| `conversation_agent.py` | General-purpose conversational agent implementation. |
| `factory.py` | Agent construction and runtime initialization. |
| `config.py` | Centralized agent configuration. |
| `exceptions.py` | Agent-specific exception hierarchy. |
| `schemas/` | Request, response, and execution context models. |
| `models/` | LLM provider configuration and initialization. |
| `tools/` | Agent tools, tool registry, and MCP integration. |
| `hooks/` | Reusable agent lifecycle functions. |
| `middleware/` | Execution policies and runtime interception. |
| `memory/` | Conversation checkpointing and persistent memory. |
| `prompts/` | Reusable system prompts and prompt templates. |
| `tests/` | Unit, integration, and smoke tests. |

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

## Design Principles

- **Modularity:** Independent and reusable agent components.
- **Extensibility:** Support for additional agents, tools, models, and execution strategies.
- **Provider Independence:** Avoid unnecessary coupling to specific LLM providers.
- **Composition over Inheritance:** Assemble agent capabilities through configurable components.
- **Separation of Concerns:** Keep application-specific business logic outside the framework.
- **Observability:** Enable consistent logging, monitoring, and execution tracing.
- **Controlled Autonomy:** Support autonomous execution within configurable operational and safety boundaries.
- **Consistent Interfaces:** Provide standardized interfaces for agent initialization, execution, and response handling.

---

## Testing

The package follows a layered testing strategy:

- **Unit Tests:** Validate individual components in isolation.
- **Integration Tests:** Validate interactions between agents, models, tools, and middleware.
- **Smoke Tests:** Validate basic end-to-end agent functionality.

Run the package tests from the Albus backend directory:

```bash
uv run pytest packages/albus-agents/tests
```

---

## Development Status

**Under Development**

The directory structure, features, and usage examples represent the intended package architecture and public interface.

Components will be implemented incrementally as part of the Albus development roadmap. Usage examples are illustrative until the corresponding interfaces have been implemented and tested.

---

## License

This package is part of the Albus Intelligent Application Framework and follows the project's root license.