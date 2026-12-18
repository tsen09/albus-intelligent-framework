<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/albus-banner-dark.png">
    <img src=".github/assets/albus-banner.png" alt="Albus" width="600">
  </picture>

  <h1>Albus</h1>
  <p><strong>Open-source, full-stack AI harness for multi-user applications</strong></p>

[![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-20232A?logo=react)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)](https://docs.langchain.com/oss/python/langchain/overview)
[![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langgraph&logoColor=white)](https://docs.langchain.com/oss/python/langgraph/overview)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

  <p>
    <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
    <a href="#built-in-agents">Agents</a> &nbsp;·&nbsp;
    <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
    <a href="#deployment-and-isolation">Deployment</a> &nbsp;·&nbsp;
    <a href="#release-targets">Release targets</a> &nbsp;·&nbsp;
    <a href="#documentation">Documentation</a>
  </p>
</div>

---

Albus combines a **React chat interface**, a **Python backend**, and **reusable agents built with LangChain and LangGraph**. Use it to explore the codebase, research technical decisions, and turn requirements into an application plan.

Fork the full application to build your own assistant, or [install the Python packages](#reuse-the-python-packages) in an existing project. You can change an agent’s instructions, tools, model, and workflow while keeping the conversation UI, configuration, logging, and database access in place.

**Development status** · Active development. The capacity figures below are engineering targets. The API, monitoring, and deployment sections describe the planned architecture.

## Built-in agents

| Agent | What it does | Example request |
| --- | --- | --- |
| **Albus** | Explains the application, configuration, and extension points. | Where should I add a document search tool, and which existing modules can I reuse? |
| **Research** | Evaluates technical options against a set of constraints. | Compare full-text and vector search for 20,000 documents containing product codes and natural-language descriptions. |
| **Application planning** | Converts requirements and research into milestones, dependencies, and acceptance tests. | Plan a first release using PostgreSQL full-text search. Include ingestion, team permissions, and chat integration. |

Future releases will add more built-in agents. Developers can reuse an agent as supplied, adapt its workflow, or use it as the starting point for a specialised agent.

For example, to adapt the research agent for internal documentation, replace its search tool with a permission-aware retriever. Keep the comparison workflow and change the output to cite internal document IDs. Test the same query under two accounts with different access rights and verify that each answer cites only documents the requester can read.

## Quick start

For local development, use Bash with Git and curl, or WSL on Windows. The backend uses Python 3.13+ and [uv](https://docs.astral.sh/uv/). The frontend requires Node.js and npm. Have a PostgreSQL database and credentials for your model provider ready.

### 1. Clone and install

If you plan to maintain your own version, fork the repository first and use your fork's URL.

```bash
git clone https://github.com/tsen09/albus-intelligent-framework.git
cd albus-intelligent-framework
./albus.sh setup
```

### 2. Configure your environment

Create a local configuration file if you don't already have one.

```bash
cp -n .env.example .env
```

Set the environment in the root `.env` file and fill in the database credentials and API key for your chosen model provider using the names in `.env.example`.

```dotenv
ENV="development"
```

Check that the database host, port, and database name in `backend/config/global/development.toml` match your PostgreSQL instance. Set `ENV` to `testing`, `staging`, or `production` to select the corresponding TOML file in the same directory. Keep credentials out of version control.

### 3. Start Albus

```bash
./albus.sh run
```

Open the local chat interface and try this prompt.

> How does Albus load its development configuration, and where should I add a setting for a new agent?

If startup fails, check the selected environment, database connectivity, and provider credentials. Run `./albus.sh --help` to see the commands supported by your checkout.

<details>
<summary>CLI reference</summary>

| Command | Purpose |
| --- | --- |
| `./albus.sh setup` or `./albus.sh -s` | Install project dependencies and local packages. |
| `./albus.sh run` | Start Albus using the selected environment. |
| `./albus.sh --version` | Print the backend project version. |
| `./albus.sh --help` | List commands and options. |
| `./albus.sh --remove` or `./albus.sh -r` | Remove the local installation after confirmation. |
| `./albus.sh --remove --yes` | Skip the removal confirmation. |

</details>

## Architecture

The harness connects a model to tools, conversation state, and workflow logic. [LangChain](https://docs.langchain.com/oss/python/langchain/overview) provides the model, tool, and agent interfaces. [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) coordinates state transitions, branching, and multi-step execution.

| Component | Responsibility |
| --- | --- |
| **Chat UI** · React and TypeScript | Collect user input and render conversations and agent responses. |
| **Agent runtime** · `albus-harness` | Define agents, bind tools, and coordinate workflows. |
| **Shared services** · `albus-shared` | Validate configuration, emit structured logs, handle application exceptions, and manage database sessions. |

### Planned request flow

```mermaid
flowchart TD
    UI[Chat UI] --> LB[Load balancer]
    LB --> API[FastAPI replicas]
    API --> Auth[Identity and access checks]
    Auth --> Router[Message router]
    Router --> Agent[Agent runtime]
    Agent --> Model[Model provider]
    Agent --> Tools[Sandboxed tools]
    Agent --> DB[(Conversation state)]
    API -.-> Obs[Telemetry]
    Agent -.-> Obs
    Tools -.-> Obs
```

The **load balancer** distributes HTTP requests across [FastAPI](https://fastapi.tiangolo.com/) replicas. The **message router** selects an authorised agent or workflow using the request and conversation context. Persisting state outside the API process allows a different replica to resume a conversation.

A conversation ID identifies a thread. The API must verify the caller’s access before loading its history. Each tool must independently enforce permissions on the resources it reads or modifies.

## Agent observability and monitoring

The planned monitoring model covers **every agent**, including built-in agents, modified versions, and custom workflows. The harness will correlate each run with a trace ID and record the agent name and version so operators can compare behaviour across releases.

| Signal | What to capture | Operational use |
| --- | --- | --- |
| Traces | Parent run, workflow steps, model calls, tool calls, retries, and durations | Identify which step delayed or failed a response. |
| Metrics | Run volume, success rate, p95 latency, timeouts, and token usage by agent and model | Track performance and alert on sustained regressions. |
| Structured logs | Trace ID, execution outcome, error category, and access decisions | Investigate a failed run without collecting conversation content. |

For example, if research latency rises after a release, compare p95 latency by agent version. Follow a slow trace to distinguish model latency from repeated search timeouts. The default telemetry policy will exclude credentials, raw prompts, model responses, and tool payloads.

## Deployment and isolation

Albus will ship as a **self-hosted Docker distribution** for compatible virtual machines across cloud providers. The build will package the frontend, API, and agent runtime into versioned images. Operators will supply secrets and environment settings at deployment time and keep persistent data outside disposable containers.

| Boundary | Planned controls |
| --- | --- |
| Host | Run services as non-root users, drop unnecessary Linux capabilities, and deny access to the Docker socket and host directories. |
| Network | Expose only the application entry point. Keep internal services private and restrict outbound connections to approved destinations. |
| Agent execution | Give tool runs isolated workspaces, scoped credentials, execution deadlines, and [CPU and memory limits](https://docs.docker.com/engine/containers/resource_constraints/). |
| User data | Check conversation ownership and resource permissions before retrieving state or executing tools. |

**Sandboxing is a release objective.** Standard [Linux containers](https://docs.docker.com/engine/security/) share the host kernel. Running untrusted code calls for a stronger isolation boundary, such as a dedicated sandbox runtime or microVM, and explicit tests for cross-user access, host access, and unauthorised network traffic.

## Release targets

| Release | Capacity target | Validation focus |
| --- | --- | --- |
| **v1** | **10 users** on one deployment | Exercise multi-user conversations, verify access boundaries, and establish baseline resource usage. |
| **v2** | **100 daily active users** | Replay representative daily traffic and measure peak concurrency, queueing, latency, and error rates. |
| **Subsequent releases** | Progressively larger workloads | Set the next target from measured bottlenecks, model-provider quotas, and infrastructure costs. |

Daily active users count distinct users who interact with Albus during a day. Neither target specifies simultaneous sessions or concurrent agent runs. Published benchmarks should include the instance type, model, request mix, peak concurrency, p95 latency, and error rate so operators can reproduce the results.

## Reuse the Python packages

To use the backend components independently, run the following from the repository root with your consuming project's Python 3.13+ virtual environment activated and `uv` available.

```bash
uv pip install -e ./backend/packages/albus-shared -e ./backend/packages/albus-harness
uv pip show albus-shared albus-harness
```

[Editable installs](https://docs.astral.sh/uv/pip/packages/#editable-packages) let you work on the local packages alongside your application. If you only need configuration, logging, exceptions, or database utilities, install `albus-shared` on its own.

## Documentation

- [Project vision](.docs/project-vision.md) describes the goals and boundaries of Albus.
- [Development roadmap](.docs/development-roadmap.md) tracks milestones and planned features.
- [Technical blueprint](.docs/albus-blueprint.pdf) covers the architecture and implementation approach.
- [Executive summary](.docs/albus-executive-summary.pdf) provides a short project overview.

## Contributing

Bug reports, documentation fixes, new tools, and agent integrations are welcome. For a bug, include the command or prompt that triggered it, the expected result, and sanitised logs. For a new agent, include a sample task, required permissions, expected telemetry, and tests for tool failures and denied access.

## License

Created and maintained by [Tanmoy Sen](https://github.com/tsen09). Albus is distributed under the [MIT License](LICENSE).
