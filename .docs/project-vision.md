# Albus | Project vision

[Overview](../README.md) · [Development roadmap](development-roadmap.md) · [Executive summary](albus-executive-summary.pdf)

**Albus is an open-source, modular, full-stack AI harness for building multi-user applications.** It brings a React interface, a Python backend and reusable agents together in one application. The harness connects each agent to its model, tools and workflow state.

A team building an internal research assistant should be able to start with its own documents, access rules and evaluation criteria. Albus supplies the common application components so the team can focus on how the assistant should work for its users.

## How teams can adopt Albus

| Starting point | What the team can do |
| --- | --- |
| Run the application | Clone the repository, install the application and use the built-in agents to explore Albus, research options and plan changes. |
| Build a product | Fork the application, adapt the React interface and connect agents to the organisation’s data and services. |
| Extend an existing system | Install `albus-harness` and `albus-shared` in a Python project, or use `albus-shared` independently for common backend services. |

Albus is distributed under the [MIT License](../LICENSE). Teams can modify the source and maintain their own deployments. They remain responsible for their data policies, model-provider agreements and operating costs.

## The user experience

The **React interface** is the application’s user-facing layer. Chat is one way to interact with Albus. The design also accommodates agent selection, research results, application plans, tool approvals and generated files. The [roadmap](development-roadmap.md) tracks delivery of these interactions.

### Built-in agents

Consider a team adding search to a collection of internal reports.

| Agent | Contribution | Example output |
| --- | --- | --- |
| **Albus** | Explains the codebase and identifies reusable components. | A description of where to register a search tool and how to configure it. |
| **Research** | Compares approaches against the team’s evidence and constraints. | A comparison of keyword and semantic search for exact report IDs and natural-language questions. |
| **Application planning** | Turns the chosen approach into an implementation plan. | Milestones for ingestion, permissions and retrieval, with acceptance tests for each. |

The catalogue will grow over successive releases. Developers can use an agent as supplied, change its instructions or tools, or build a specialised workflow from it. Each new agent should document its inputs, outputs, permitted resources, failure behaviour and evaluation cases.

For example, a team could adapt the research agent to cite internal reports. One acceptance test would run the same query under two accounts with different permissions. Each answer, citation and downloadable file must respect the requesting user’s access rights.

## Architecture and ownership

Albus includes a complete application while keeping its Python packages independently usable. The following boundaries guide development.

| Component | Albus provides or plans to provide | Adopting teams control |
| --- | --- | --- |
| React, TypeScript and Vite | Application interface, conversation views and workflow interactions | Branding, navigation and domain-specific views |
| Python 3.13+ and `uv` | Package management, local setup and lifecycle commands | Environment values and deployment configuration |
| `albus-shared` | Pydantic settings, structured logging, exceptions and SQLAlchemy sessions for PostgreSQL | Business entities, data sources and retention rules |
| `albus-harness` | LangChain model and tool interfaces, LangGraph workflows and reusable agents | Agent instructions, model selection, approved tools and evaluation criteria |
| Planned FastAPI service | Typed endpoints, identity checks, message routing and streamed events | Identity provider, access policies and custom endpoints |
| Planned Docker distribution | Versioned application images and a documented deployment procedure | Cloud provider, instance sizing, network policy, secrets and backups |

Shared packages must stay independent of the React build and any one organisation’s business rules. A developer using only configuration or database utilities should be able to install them without an agent runtime. Integrations with specific providers should remain replaceable.

## Operating a shared deployment

The following capabilities are engineering objectives under active development.

### Request handling and access

A load balancer distributes HTTP traffic across available API instances. The API verifies the user’s access to the requested conversation. A message router selects an authorised agent, and the agent invokes only the tools permitted for that request. Model routing selects an eligible provider or endpoint within the deployment’s data and cost policies.

Conversation state must survive a change of worker. The service must check ownership again when a user resumes a run, approves an action or retrieves an artifact. A thread identifier alone grants no access.

### Monitoring every agent

Built-in, modified and custom agents will share a common monitoring contract. Each run will carry an agent name, version and trace identifier. Operators should be able to locate a slow or failed step, assess its effect on users and compare versions after a release.

- **Reliability** covers success rates, cancellations, timeouts, retries and tool failures.
- **Performance** covers queue time, time to first response and end-to-end latency.
- **Cost** covers token consumption and estimated cost per successful task where pricing is available.
- **Privacy** requires excluding credentials, raw prompts, responses and tool payloads from telemetry by default.

Teams can select a monitoring backend while retaining the same signals across agents.

### Cloud deployment and sandboxing

The planned build will package the interface, API and agent runtime as versioned Docker images for self-hosting on compatible cloud virtual machines. Operators will inject secrets at deployment time and store persistent data separately from replaceable containers.

The isolation objective covers the application, individual tool runs and user data. Services should run with minimal privileges. Tool runs need isolated workspaces, scoped credentials, outbound network restrictions and resource limits. Untrusted code requires a separately validated execution boundary. Teams must verify host protection, cross-user isolation and cleanup before enabling it.

## How progress will be measured

| Release | Adoption target | Evidence to collect |
| --- | --- | --- |
| **v1** | 10 users on one deployment | Completion of representative tasks, separation of user data and baseline operating cost |
| **v2** | 100 daily active users | Peak simultaneous runs, queue time, response latency, failure rates and cost per successful task |
| **Later releases** | Larger workloads based on measured demand | Repeatable benchmarks, infrastructure limits and provider capacity |

These are targets awaiting validation. Daily active users count distinct people who use Albus during a day. Concurrency measures simultaneous activity and requires a separate test.

For a pilot, compare one workflow with a similar project built from scratch. Track engineering hours to first usable release, task success against an agreed evaluation set and ongoing operating costs. Use the results to decide which components to reuse and where further investment is justified.
