# Albus Harness

`albus-harness` is the agent development and orchestration package for the **Albus Modular Python Backend Framework**. It gives application services a common way to invoke agents, stream progress, and control which tools an agent can use.

The first planned agent is `ConversationAgent`. It wraps LangChain’s `create_agent` and can answer directly, call a Python function, or consult an external tool through the Model Context Protocol (MCP). Applications supply the agent’s identity, model, tools, and execution limits.

> **Alpha · 0.1.0** — The architecture, Python interfaces, and test scenarios below describe the intended implementation. The package metadata defines dependencies and build settings. It does not provide the agent implementations.

## Features

- **Conversation and streaming** — Return a complete answer or stream text, tool activity, and completion events through the same service interface.
- **Agent composition** — Run a single agent for simple requests. Delegate bounded tasks to registered specialists when a workflow requires them.
- **Tool integration** — Expose native Python functions and selected MCP operations through a common registry.
- **Execution controls** — Limit model turns, elapsed time, retries, and tool calls. Detect repeated requests that produce no new information.
- **Observability** — Correlate model and tool events with the originating request without recording raw credentials or private tool results.
- **Stateful workflows** — Use LangGraph checkpoints when a workflow needs to pause for clarification or resume after interruption.

## Architecture

The host application authenticates the caller and supplies a trusted execution context. The harness constructs the agent and checks proposed actions against that context.

```mermaid
flowchart TD
    A["Application service"] --> B["ConversationAgent"]
    B --> C{"Model decision"}
    C -->|Answer| D["Return or stream response"]
    C -->|Tool request| E{"Allowed and within budget?"}
    E -->|No| F["Report limit or request clarification"]
    E -->|Yes| G["Tool registry"]
    G --> H["Native function"]
    G --> I["MCP adapter"]
    H --> J["Validate result and record outcome"]
    I --> J
    J --> B
```

### Agent roles

| Role | Responsibility | Example |
| --- | --- | --- |
| Conversation agent | Interpret a message, select permitted tools, and compose the response | Explain a backend configuration setting |
| Lead agent | Plan related tasks, delegate work, and reconcile results | Coordinate a review of a proposed service design |
| Specialist subagent | Complete a bounded task with its own prompt, tools, and output schema | Retrieve relevant documentation and return source references |

A conversation agent can run independently or serve as a subagent. Applications can add domain-specific agents without changing the shared runtime.

## Directory structure

Proposed location in the repository is `backend/packages/albus-harness/`.

```text
albus-harness/
├── src/albus/
│   ├── agents/
│   │   ├── base.py
│   │   ├── conversation_agent/
│   │   │   ├── __init__.py
│   │   │   ├── agent.py
│   │   │   ├── prompt.py
│   │   │   └── schemas.py
│   │   ├── lead/
│   │   └── subagents/
│   ├── tools/
│   │   ├── native/
│   │   └── mcp/
│   ├── hooks/
│   ├── middleware/
│   ├── registry/
│   ├── runtime/
│   ├── skills/
│   └── memory/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── smoke/
├── pyproject.toml
└── README.md
```

The distribution name is `albus-harness`. Its Python modules share the `albus` namespace with `albus-shared`. Leave `src/albus/__init__.py` absent in both distributions. Each distribution should own distinct subpackages.

## Module overview

| Namespace | Responsibility |
| --- | --- |
| `albus.agents` | Define agent interfaces and keep each agent’s prompt and schemas alongside its implementation. |
| `albus.tools` | Adapt Python callables and MCP operations into tools with validated inputs and outputs. |
| `albus.registry` | Resolve agent and tool names to configured factories and reject duplicate registrations. |
| `albus.hooks` | Observe lifecycle events such as run start, tool completion, failure, and cancellation. |
| `albus.middleware` | Enforce authorization, timeouts, retry limits, and tool budgets before execution. |
| `albus.runtime` | Construct models, coordinate LangGraph workflows, and translate events into application-facing streams. |
| `albus.skills` | Package reusable task instructions and procedures for agents. |
| `albus.memory` | Manage conversation history, checkpoint references, and explicitly retained preferences. |

### Integration with Albus Shared

The backend supplies settings, logging, and persistence through the application’s composition layer. The harness can accept these as injected dependencies. This keeps the core package usable without a running FastAPI server or database. The package metadata leaves `albus-shared` out of the runtime dependencies because this design assumes no direct imports from it.

### Tools and lifecycle

A tool registration should declare its name, input schema, permissions, timeout, and whether retrying it is safe. The runtime checks permissions before every invocation, including after a checkpoint resumes. A tool discovered on an MCP server becomes available only when the application enables it.

Use hooks to observe execution and middleware to control it. For example, a hook can record search latency. Middleware can stop a second identical search when the first one already returned usable evidence. Count completed tool calls by call ID so streamed argument fragments do not inflate usage.

### State and memory

| State | Lifetime | Example |
| --- | --- | --- |
| Run state | One invocation | Remaining calls, intermediate results, and elapsed time |
| Conversation history | One authorized thread | Prior questions and clarification answers |
| Checkpoint | Until completion or expiry | Workflow position before a request for approval |
| User preference | Until changed or removed | Preferred explanation depth |

Scope stored state by tenant, user, and thread as appropriate. Recheck access before restoring a thread. Keep application secrets outside prompts and checkpoints.

## Example workflow

A developer asks *“Which Python version does this project require, and how do I start it?”*

1. The conversation agent selects a native tool that reads approved project metadata.
2. The tool returns the Python requirement and the relevant setup instructions.
3. The agent explains the requirement and presents the setup and run commands. It does not execute them.
4. If the developer asks about an upstream release, the agent can use an enabled search tool such as Tavily through MCP. If search is unavailable, it identifies what remains unverified.

## Installation

Use Python 3.13 or later. From the repository root, the Albus setup script installs the backend and both local packages into `backend/.venv`.

```bash
bash albus.sh setup
```

For isolated package development, run the following from the repository root after the source directory exists.

```bash
cd backend/packages/albus-harness
uv sync --group dev
```

The core dependencies include LangChain, LangChain Core, LangGraph, Pydantic v2, and Pydantic Settings. Choose optional integrations for the application.

| Extra | Packages | Purpose |
| --- | --- | --- |
| `openai` | `langchain-openai` | OpenAI chat models |
| `anthropic` | `langchain-anthropic` | Anthropic chat models |
| `mcp` | `langchain-mcp-adapters`, `mcp` | Connect to external MCP servers |
| `postgres` | `psycopg`, `langgraph-checkpoint-postgres` | Persist LangGraph checkpoints in PostgreSQL |

For example, from the package directory, install OpenAI and MCP support together.

```bash
uv sync --group dev --extra openai --extra mcp
```

For a backend uv workspace, declare the required extras on the backend’s `albus-harness` dependency so subsequent backend syncs retain them. Supply provider credentials through the host environment. Installing an extra does not configure a provider or start an MCP server.

## Proposed public interface

The conversation package should re-export `ConversationAgent` from its `__init__.py`. The following service example assumes the application has already constructed the agent with its model and permitted tools.

```python
from albus.agents.conversation_agent import ConversationAgent


def answer_question(agent: ConversationAgent, question: str) -> str:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]}
    )
    return result["messages"][-1].text
```

The planned asynchronous counterparts are `ainvoke()` and `astream()`. The API layer handles HTTP and server-sent event formatting. Agent implementations remain independent of the transport.

## Testing

| Layer | Representative checks |
| --- | --- |
| Unit | Reject duplicate tool names, validate arguments, stop repeated calls, and enforce retry limits. |
| Integration | Exercise a local MCP fixture, check namespace imports alongside Albus Shared, and resume an authorized checkpoint. |
| Smoke | Ask a question, observe one tool completion, and receive a final response without live provider credentials. |

Once the source and tests exist, run these commands from the package directory.

```bash
uv run pytest tests --cov=albus --cov-report=term-missing
uv run ruff check src tests
uv run ruff format --check src tests
uv run pyright
uv build
```

## Development status

| Phase | Planned deliverable |
| --- | --- |
| 1 · Conversation | Base agent, conversation wrapper, native tools, streamed responses, and deterministic tests |
| 2 · Integrations | MCP adapters, provider configuration, lifecycle hooks, execution limits, and tool tracing |
| 3 · Orchestration | Lead agents, specialist delegation, resumable workflows, and persistent memory |

## License

`albus-harness` is distributed under the MIT License. See the repository root for the license text.
