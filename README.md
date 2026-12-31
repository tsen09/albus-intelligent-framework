<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/albus-banner-dark.png">
    <img src=".github/assets/albus-banner.png" alt="Albus" width="600">
  </picture>

  <p><strong>A reusable backend for multi-agent AI applications</strong></p>

![Status](https://img.shields.io/badge/Status-In%20development-2563EB)
[![License MIT](https://img.shields.io/badge/License-MIT-475569)](LICENSE)
[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)](https://docs.langchain.com/oss/python/langchain/overview)
[![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langgraph&logoColor=white)](https://docs.langchain.com/oss/python/langgraph/overview)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)

  <p>
    <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
    <a href="#the-agent-harness">Harness</a> &nbsp;·&nbsp;
    <a href="#agents-and-roadmap">Agents</a> &nbsp;·&nbsp;
    <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
    <a href="#reuse-the-python-packages">Python packages</a> &nbsp;·&nbsp;
    <a href="#documentation">Documentation</a>
  </p>
</div>

---

**Albus is an open-source Python framework for building applications in which multiple AI agents work together.** Its core is an agent harness, the software that connects agents to models and tools, coordinates their work and tracks a request through to a result.

A finance assistant, a legal research tool and a coding agent all need to manage permissions, keep conversations separate and recover when a task fails. Albus aims to let teams build and maintain those capabilities once. Application developers supply the specialist agents, trusted data sources, business rules and tests that define a good answer.

> **Project Status — Alpha**  
> Albus is currently in the alpha phase of active development. The codebase is evolving rapidly, and architectural changes, API revisions and breaking changes are expected as the framework matures. Features, interfaces and documentation may change frequently. The project is intended for early exploration, experimentation and development, with production readiness planned for future releases.

## The agent harness

An agent decides which step to take. The harness manages how that step runs. For example, a research agent may request a document search. The harness needs to identify the available tool, apply execution limits and return the result to the workflow. The search tool must also check that the caller can read each document.

| Responsibility | What the shared backend is designed to handle | What the application team defines |
| --- | --- | --- |
| Agent coordination | Route requests, delegate tasks and collect specialist results. | Agent roles, dependencies and review criteria. |
| Models and tools | Connect providers, discover tools and enforce execution budgets. | Approved models, connectors, permissions and approval rules. |
| Conversations and privacy | Isolate users, workspaces, threads and saved outputs. | Who may access each resource and how long to keep it. |
| Memory and context | Select relevant history and preserve evidence as conversations grow. | Which facts matter and which preferences users may retain. |
| Organisational knowledge | Retrieve authorised sources and apply shared definitions. | Trusted documents, business vocabulary and calculation rules. |
| Reliable execution | Queue long jobs, save progress and resume interrupted work. | Which actions are safe to retry and when to request human review. |
| Cost and quality | Trace runs and compare latency, failures and cost across versions. | Budgets, quality thresholds and representative test cases. |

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

Enable `conversation_agent` in the development settings and confirm that its model profile matches the provider credentials in `.env`.

### 3. Start Albus

```bash
./albus.sh run
```

Open the chat interface at the address printed by the startup script and try this prompt.

> How does Albus load its development configuration, and where should I add a setting for a new agent?

If chat returns HTTP 503, first check that the Conversation Agent is enabled and initialised. If startup fails, check the selected environment, database connectivity, and provider credentials. Run `./albus.sh --help` to see the commands supported by your checkout.

<details>
<summary>CLI reference</summary>

| Command | Purpose |
| --- | --- |
| `./albus.sh setup` or `./albus.sh -s` | Install project dependencies and local packages. |
| `./albus.sh run` | Start Albus using the selected environment. |
| `./albus.sh --version` | Print the backend project version. |
| `./albus.sh --help` | List commands and options. |
| `./albus.sh --remove` | Remove the local installation after confirmation. |
| `./albus.sh --remove --yes` | Skip the removal confirmation. |

</details>

## Agents and roadmap

| Agent | Responsibility | Status |
| --- | --- | --- |
| Lead Agent | Interpret the request, delegate work, review evidence and assemble the answer. | In development |
| Conversation Agent | Explain Albus, its configuration and how to extend it. | In development |
| Research Agent | Compare options against constraints and cite supporting evidence. | Planned |
| Application Planning Agent | Turn a selected approach into milestones, dependencies and acceptance tests. | Planned |
| Knowledge and Document agents | Retrieve authorised passages and compare document versions. | Proposed |
| Memory and Evaluation agents | Retain approved facts or evaluate answers against test criteria. | Proposed |

### How specialists work together

Consider a finance analyst asking **“Why did net invoiced sales fall last quarter?”** In this reference workflow, the Lead Agent confirms the reporting period and delegates two independent checks that can run in parallel.

```mermaid
flowchart TD
    Lead["Lead Agent confirms the period and sales definition"]
    Lead --> Sales["Sales Analysis Agent calculates regional changes"]
    Lead --> Ledger["Ledger Verification Agent retrieves the total change"]
    Sales --> Review{"Do the regional changes add up to the ledger total?"}
    Ledger --> Review
    Review -->|Yes| Report["Report regional contributions with source figures"]
    Review -->|No| Escalate["Flag the discrepancy for Finance"]
```

Finance defines net invoiced sales as posted invoices less credit notes, using the posting date for both. It supplies approved read-only queries and the fiscal calendar. The harness coordinates the calls and returns each result to the Lead Agent for review. If the figures reconcile, the answer can identify which regions contributed to the decline. Explaining *why* a region declined requires further evidence.

A policy assistant could reuse the same delegation and review pattern. Replace the two finance tasks with searches of the previous and current policies, then check effective dates, citations and exceptions before reporting a change.

## Architecture

The backend separates shared Python services from agent logic. Teams can fork the application, call its HTTP API from an existing product or [install the packages independently](#reuse-the-python-packages).

| Component | Role |
| --- | --- |
| [`albus-harness`](backend/packages/albus-harness/) | Agent definitions, model and tool integration, and workflow coordination. LangChain provides agent, model and tool interfaces. LangGraph coordinates state transitions and branching. |
| [`albus-shared`](backend/packages/albus-shared/) | Configuration validation, structured logging, common exceptions and SQLAlchemy sessions for the internal PostgreSQL database. |
| FastAPI application | Accept chat requests and return complete or streamed responses. |
| React and TypeScript client | Provide a local interface for interacting with agents during development. |

### Shared runtime design

The following services are planned for multi-user deployments.

1. **Route the request.** A load balancer distributes traffic across FastAPI instances. The API verifies workspace and thread access before the router selects an agent. Each tool checks its own resource permissions.
2. **Build the context.** Select relevant messages, approved preferences and authorised source passages. When summarising older messages, retain the source figures, dates and citations needed to verify the answer.
3. **Run the workflow.** Give each specialist only the tools and context it needs. Apply model restrictions, tool-call limits and deadlines. Queue long reports separately so they leave capacity for interactive requests.
4. **Recover interrupted work.** Save completed steps outside the API process. A worker can recheck access and resume from a checkpoint. Protect actions such as sending a report against duplicate execution.

A **thread** holds the conversation. A **run** represents one attempt to complete a request and can include several specialist tasks. Keeping these records separate lets a user return to a report after signing in again without starting the work over.

## Agent observability and monitoring

The planned monitoring model covers **every agent**, including built-in agents, modified versions, and custom workflows. The harness will correlate each run with a trace ID and record the agent name and version so operators can compare behaviour across releases.

| Signal | What to capture | Operational use |
| --- | --- | --- |
| Traces | Parent run, workflow steps, model calls, tool calls, retries, and durations | Identify which step delayed or failed a response. |
| Metrics | Run volume, success rate, p95 latency, timeouts, and token usage by agent and model | Track performance and alert on sustained regressions. |
| Structured logs | Trace ID, execution outcome, error category, and access decisions | Investigate a failed run without collecting conversation content. |

Track **cost per accepted answer** by dividing total operating cost, including retries and failed attempts, by the number of answers that pass the same quality checks. Compare this figure alongside the acceptance rate and p95 latency for each agent version.

The default telemetry policy will exclude credentials, raw prompts, model responses, and tool payloads.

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

These are engineering targets awaiting validation.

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
- [Concept blueprint](.docs/Albus_AI_Application_Harness.pdf) covers the concept architecture, vision and implementation.
- [Executive summary](.docs/albus-executive-summary.pdf) provides a short project overview.

## Contributing

Bug reports, documentation fixes, new tools, and agent integrations are welcome. For a bug, include the command or prompt that triggered it, the expected result, and sanitised logs. For a new agent, include a sample task, required permissions, expected telemetry, and tests for tool failures and denied access.

## License

Created and maintained by [Tanmoy Sen](https://github.com/tsen09). Albus is distributed under the [MIT License](LICENSE).
