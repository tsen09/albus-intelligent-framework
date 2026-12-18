# Albus | Development roadmap

[Overview](../README.md) · [Project vision](project-vision.md) · [Executive summary](albus-executive-summary.pdf)

**Release objective** — Deliver an open-source, full-stack AI harness that teams can run, fork or extend. The application combines a React interface, reusable LangChain and LangGraph agents, a Python backend and shared services. Teams can also install the Python packages independently.

## Release plan

| Milestone | Outcome | Evidence |
| --- | --- | --- |
| v0.1–v0.3 | Project scope, developer tooling and shared packages | Reproducible setup, configuration and logging tests |
| v0.4–v0.6 | Persistence, access control and model routing | Isolation, transaction and provider failure tests |
| v0.7–v0.9 | Built-in agents, FastAPI, sandboxing and monitoring | Traced workflows with access checks, cancellation and cleanup |
| v0.10 | Integrated React application | End-to-end user journeys and independent package examples |
| [v1](#version-1) | **10 users on one deployment** | Pilot results, isolation tests and a repeatable Docker deployment |
| [v2](#version-2) | **100 daily active users** | Daily traffic replay, measured peak concurrency and operational review |

The targets describe adoption. Neither specifies concurrent sessions. Measure simultaneous requests and agent runs separately.

Checked items record completed work from the project checklist. Open items represent implementation or validation still to track. Milestones group related work and can overlap. Release criteria describe what must be demonstrated before closing a milestone.

[Shared packages](#shared-packages) · [Agent runtime](#agent-runtime) · [Sandboxing](#sandboxing) · [Monitoring](#monitoring) · [React interface](#react-interface)

---

## `v0.1.0` — Project Definition & Documentation

*Goal — Establish the identity, vision, scope, and foundational structure of Albus.*

- [x] Define framework vision, core principles, and architectural boundaries.
- [x] Define the reusable Python backend as the initial foundation for Albus.
- [x] Author initial `README.md` with project overview, features, roadmap, setup instructions, and acknowledgements.
- [ ] Establish repository structure and initial configuration templates.
- [x] Add project license and foundational documentation.
- [x] Define the initial technology stack and development direction.

---

## `v0.2.0` — Environment Automation & CLI Tooling

*Goal — Establish a consistent, reproducible development environment and simplify project lifecycle management.*

- [x] Implement `./albus.sh` lifecycle script with `setup`, `run`, `--remove`, `--version`, and `--help` commands.
- [x] Automate `uv` installation when unavailable.
- [x] Automate Python 3.13+ installation/resolution and virtual environment creation.
- [x] Install project dependencies using `uv`.
- [x] Support editable installation for local Python development.
- [x] Implement environment selection through `.env` (`ENV`).
- [x] Load environment-specific TOML configuration from the backend configuration directory.
- [x] Implement environment cleanup while preserving source code, configuration, and system dependencies.
- [ ] Verify setup for `backend/packages/albus-shared`, `backend/packages/albus-harness` and the React frontend.
- [ ] Test `ENV` selection against `backend/config/global/<environment>.toml`.
- [ ] Add developer quality gates to `./albus.sh`.
  - [ ] `lint` — Ruff linting and formatting checks.
  - [ ] `typecheck` — Static type checking using mypy or an equivalent tool.
  - [ ] `test` — Run the test suite using pytest.
  - [ ] `check` — Execute all quality gates collectively.

**Release criteria**

- A fresh clone can be set up without manually installing Python or `uv`.
- CLI commands behave consistently across supported environments.
- Environment configuration is loaded predictably.
- Setup and cleanup scripts handle errors safely.
- Quality checks can be executed locally through the CLI.

---

<a id="shared-packages"></a>

## `v0.3.0` — Shared packages, configuration and utilities

*Goal — Establish the foundational framework layer used by every Albus component and consuming application.*

### Package Architecture

- [x] Establish a clean, modular Python package structure.
- [ ] Define public APIs and internal implementation boundaries.
- [ ] Separate framework infrastructure from application-specific functionality.
- [x] Establish consistent naming conventions, typing standards, and documentation conventions.
- [x] Implement package-level exports and prevent unnecessary exposure of internal modules.
- [ ] Define component lifecycle and initialization patterns.

### Configuration Engine

- [x] Implement typed configuration using Pydantic Settings.
- [x] Support `.env` files, environment variables, and TOML configuration.
- [x] Establish a predictable configuration precedence:
  - Environment variables.
  - `.env` values.
  - Environment-specific TOML configuration.
  - Default values.
- [x] Support `development`, `testing`, `staging`, and `production` environments.
- [x] Support nested configuration sections and typed settings.
- [x] Validate configurations during initialization with descriptive errors.
- [x] Support application-specific configuration extensions without modifying Albus core.
- [x] Ensure sensitive values are not exposed in logs or diagnostic output.

### Logging Infrastructure

- [x] Implement centralised logging configuration.
- [x] Support console and file logging.
- [x] Support configurable log levels and formats.
- [x] Support structured logging and JSON output.
- [x] Implement rotating log files with configurable retention and compression.
- [x] Support contextual logging with request, user, application, agent, and session identifiers.
- [x] Provide framework-wide logging utilities with consistent behaviour.
- [x] Ensure credentials, secrets, and sensitive payloads can be redacted.

### Exception Framework

- [ ] Establish a standard Albus exception hierarchy.
- [ ] Implement `AlbusBaseError` as the common exception base.
- [ ] Define reusable exceptions for:
  - Configuration errors.
  - Authentication and authorization.
  - Database and persistence failures.
  - Model and provider failures.
  - Agent execution failures.
  - Resource and validation errors.
  - External service failures.
  - Timeout and rate-limit errors.
- [ ] Support consistent error metadata and contextual information.
- [ ] Establish exception-to-response mapping mechanisms.

### Shared Utilities

- [ ] UTC-aware datetime utilities.
- [ ] UUID generation and identifier utilities.
- [ ] Retry and exponential backoff utilities.
- [ ] Timeout helpers.
- [ ] Pagination schemas and utilities.
- [ ] Common validation helpers.
- [ ] Reusable serialization utilities.
- [ ] Async helper utilities.
- [ ] Dependency and version compatibility helpers.

### Developer Experience

- [ ] Configure Ruff for linting and formatting.
- [ ] Configure static type checking.
- [ ] Configure pytest and test discovery.
- [ ] Establish unit testing conventions.
- [ ] Add pre-commit hooks.
- [ ] Add GitHub Actions CI for linting, typing, and testing.

**Release criteria**

- Core modules can be imported independently.
- Configuration validation works across environments.
- Logging behaves consistently across consuming applications.
- Exceptions follow a common contract.
- Shared utilities have unit tests.
- CI validates all core modules.

---

## `v0.4.0` — Database Infrastructure & Persistence Layer

*Goal — Provide reusable database infrastructure that can be integrated into different assistant projects without imposing application-specific data models.*

### Application persistence

- [ ] Store conversations, messages, run state and artifact metadata with explicit ownership.
- [ ] Verify that a second worker can resume a permitted workflow from persisted state.
- [ ] Test deletion and retention rules for conversations, checkpoints and associated files.

### Database Abstractions

- [ ] Establish a database configuration and provider abstraction.
- [ ] Implement SQLAlchemy engine and connection management.
- [ ] Support asynchronous database access as the primary backend pattern.
- [ ] Support synchronous database access where required.
- [ ] Provide configurable connection pooling.
- [ ] Support pool sizing, timeouts, recycling, and connection health checks.
- [ ] Support database URL configuration through Albus settings.
- [ ] Implement clean database lifecycle management.

### Database Support

- [ ] Establish PostgreSQL as the primary reference database.
- [ ] Support PostgreSQL using `asyncpg`.
- [ ] Keep database integrations extensible for other SQLAlchemy-compatible databases.
- [ ] Avoid PostgreSQL-specific assumptions within generic database utilities.
- [ ] Separate provider-specific functionality from shared database interfaces.

### Session Management

- [ ] Implement async session factories.
- [ ] Implement sync session factories where supported.
- [ ] Provide FastAPI database dependencies.
- [ ] Support transaction management.
- [ ] Support commit, rollback, and cleanup patterns.
- [ ] Ensure sessions are properly scoped to requests or tasks.
- [ ] Handle database exceptions consistently.

### ORM Infrastructure

- [ ] Establish reusable SQLAlchemy declarative base classes.
- [ ] Support common model mixins where appropriate.
- [ ] Implement timestamp mixins (`created_at`, `updated_at`).
- [ ] Support UUID-based primary key patterns.
- [ ] Provide reusable database metadata and naming conventions.
- [ ] Support application-specific ORM models without coupling them to Albus.

### Repository & Query Utilities

- [ ] Implement optional generic repository abstractions.
- [ ] Support reusable CRUD operations.
- [ ] Support filtering, ordering, pagination, and bulk operations.
- [ ] Support soft deletion as an optional model/repository capability.
- [ ] Support custom query implementations without forcing repository patterns.
- [ ] Provide transaction-safe operations.
- [ ] Avoid hiding SQLAlchemy functionality behind overly restrictive abstractions.

### Migration Infrastructure

- [ ] Integrate Alembic.
- [ ] Support async migration execution.
- [ ] Establish migration configuration and environment handling.
- [ ] Support consuming applications maintaining their own migration histories.
- [ ] Support application-specific model discovery.
- [ ] Document migration workflows.

### Optional Persistence Integrations

- [ ] Define persistence interfaces for agent state and conversation checkpoints.
- [ ] Implement optional LangGraph PostgreSQL checkpoint integration.
- [ ] Keep checkpointing separate from the core database module.
- [ ] Support checkpoint configuration and lifecycle management.

**Release criteria**

- Database infrastructure can be initialized through configuration.
- Database sessions can be integrated into FastAPI applications.
- Async database operations are tested.
- Transaction handling and connection cleanup are verified.
- PostgreSQL integration tests pass.
- Consuming applications can define their own models and migrations.
- Database integrations do not unnecessarily constrain application architecture.

---

## `v0.5.0` — Authentication, Authorization & Security Infrastructure

*Goal — Provide reusable security infrastructure for intelligent assistant applications while allowing consuming projects to define their own security policies.*

### Authentication Infrastructure

- [ ] Establish a pluggable authentication architecture.
- [ ] Implement JWT access token support.
- [ ] Support configurable token expiry and signing algorithms.
- [ ] Implement refresh token workflows and rotation.
- [ ] Support secure password hashing and verification.
- [ ] Provide FastAPI authentication dependencies.
- [ ] Support authentication provider extensions.
- [ ] Define integration interfaces for OAuth2 and OpenID Connect.

### API Key Management

- [ ] Implement API key generation and validation.
- [ ] Store hashed API keys rather than plaintext secrets.
- [ ] Support key identification and revocation.
- [ ] Support configurable expiry.
- [ ] Support key scopes and permissions.
- [ ] Support service-to-service authentication.

### Authorization

- [ ] Implement reusable authorization abstractions.
- [ ] Support role-based access control (RBAC).
- [ ] Provide permission-checking utilities.
- [ ] Implement FastAPI dependency guards.
- [ ] Support resource-level authorization.
- [ ] Support application-defined roles and permissions.
- [ ] Avoid hard-coding application-specific roles into the framework.

### Multi-Tenancy

- [ ] Establish tenant-context abstractions.
- [ ] Support tenant identification and resolution.
- [ ] Provide tenant-aware request and database context helpers.
- [ ] Support configurable tenant isolation strategies.
- [ ] Support shared database, schema-based, or database-based isolation patterns where applicable.
- [ ] Ensure tenant context is propagated safely across asynchronous tasks.
- [ ] Provide tenant-aware authorization utilities.

### Security Middleware & Protection

- [ ] Implement configurable CORS middleware.
- [ ] Implement security headers.
- [ ] Support request validation and payload size limits.
- [ ] Implement configurable rate-limiting interfaces.
- [ ] Support IP-, user-, tenant-, and API-key-based throttling.
- [ ] Implement sensitive-data redaction.
- [ ] Provide secure error responses.
- [ ] Support configurable request timeouts.

### Security Testing

- [ ] Test authentication and token validation.
- [ ] Test authorization boundaries.
- [ ] Test tenant isolation.
- [ ] Test API key revocation and expiry.
- [ ] Test rate-limiting behaviour.
- [ ] Review sensitive data exposure.

**Release criteria**

- Authentication mechanisms are configurable and extensible.
- Authorization can be integrated without hard-coded application roles.
- Security dependencies can be reused by consuming applications.
- Tenant isolation can be enforced consistently.
- Security tests cover critical access-control boundaries.

---

## `v0.6.0` — Model adapters, provider integrations and routing

*Goal — Provide a unified abstraction for model integrations, configuration, routing, and resilience across local and cloud inference providers.*

### Model Interface

- [ ] Establish a provider-independent model interface.
- [ ] Support chat and conversational models.
- [ ] Support structured output.
- [ ] Support tool/function calling.
- [ ] Support streaming responses.
- [ ] Support model metadata and capability discovery.
- [ ] Support token usage reporting.
- [ ] Support configurable timeouts.
- [ ] Support cancellation and async execution.
- [ ] Support model-specific configuration without leaking provider implementation details.

### Provider Integrations

- [ ] Implement OpenAI-compatible endpoint integration.
- [ ] Support local inference endpoints such as vLLM.
- [ ] Support Ollama.
- [ ] Support llama.cpp server endpoints.
- [ ] Support cloud provider integrations through optional adapters.
- [ ] Support provider-specific capabilities through extension interfaces.
- [ ] Keep provider dependencies optional.

### Model Registry

- [ ] Implement configurable model definitions.
- [ ] Support model aliases such as:
  - `fast-model`
  - `reasoning-model`
  - `coding-model`
  - `embedding-model`
- [ ] Define model capabilities and metadata.
- [ ] Support configuration-driven model selection.
- [ ] Allow consuming applications to register custom providers and models.
- [ ] Support environment-specific model configurations.

### Routing & Load Balancing

- [ ] Implement model routing abstractions.
- [ ] Support round-robin routing.
- [ ] Support weighted routing.
- [ ] Support capability-based routing.
- [ ] Support priority-based routing.
- [ ] Support multiple inference endpoints.
- [ ] Implement endpoint health tracking.
- [ ] Support configurable concurrency limits.
- [ ] Support request queueing where appropriate.
- [ ] Support fallback models and provider failover.

### Resilience

- [ ] Implement configurable retries.
- [ ] Implement exponential backoff.
- [ ] Support timeout handling.
- [ ] Support circuit breakers.
- [ ] Support provider failure classification.
- [ ] Prevent retry storms.
- [ ] Handle rate limits and provider throttling.
- [ ] Support graceful degradation.

### Model Usage Tracking

- [ ] Track token usage.
- [ ] Track model latency.
- [ ] Track provider usage.
- [ ] Track retries and fallback events.
- [ ] Support cost estimation where provider pricing is available.
- [ ] Provide usage metadata for observability integrations.

**Release criteria**

- Models can be instantiated through configuration or framework interfaces.
- Providers can be swapped without rewriting application-level integration logic.
- Multiple endpoints can be configured and routed.
- Failure handling and fallback mechanisms are tested.
- Model integrations remain optional dependencies.

---

<a id="agent-runtime"></a>

## `v0.7.0` — Agent Runtime, Application Factory & Streaming

*Goal — Provide reusable runtime infrastructure for integrating intelligent assistant workflows into FastAPI applications.*

### FastAPI Application Factory

- [ ] Implement a configurable Albus FastAPI application factory.
- [ ] Support application lifecycle hooks.
- [ ] Support startup and shutdown initialization.
- [ ] Support modular router registration.
- [ ] Support middleware registration.
- [ ] Support configurable API prefixes and versioning.
- [ ] Support dependency injection.
- [ ] Support custom exception handlers.
- [ ] Support configurable OpenAPI documentation.
- [ ] Allow consuming applications to extend or override framework defaults.

### Built-in agents and message routing

- [ ] Validate the Albus agent against questions about configuration, setup and extension points.
- [ ] Test the research agent on a comparison task with conflicting evidence and unavailable sources.
- [ ] Verify that the application planning agent produces dependencies, milestones and testable acceptance criteria.
- [ ] Route a message using the selected agent, user permissions and conversation context. Request clarification for ambiguous intent.
- [ ] Reject unauthorised requests before loading thread history or invoking a tool.
- [ ] Document how to copy and adapt an agent’s instructions, tools and model without changing the original.
- [ ] Require a version, permission list, evaluation cases and telemetry for every catalogue entry.

### Agent Integration

- [ ] Establish agent runtime abstractions.
- [ ] Integrate LangChain models and tools with LangGraph workflows in `albus-harness`.
- [ ] Support custom graph registration.
- [ ] Implement an agent registry.
- [ ] Implement configurable agent factories.
- [ ] Support graph lifecycle and invocation.
- [ ] Support runtime configuration and metadata.
- [ ] Support custom state schemas.
- [ ] Support configurable tools and dependencies.
- [ ] Verify that `albus-shared` installs without LangGraph or the frontend.

### Streaming Infrastructure

- [ ] Implement reusable asynchronous streaming infrastructure.
- [ ] Support Server-Sent Events (SSE).
- [ ] Define a standard event schema.
- [ ] Support events including:
  - `message`
  - `token`
  - `tool_start`
  - `tool_end`
  - `status`
  - `artifact`
  - `error`
  - `done`
- [ ] Support event metadata and correlation IDs.
- [ ] Implement streaming response utilities.
- [ ] Handle client disconnects and cancellation.
- [ ] Support streaming from different runtime implementations.
- [ ] Document event contracts for consuming clients.

### Human-in-the-Loop

- [ ] Establish interrupt and resume abstractions.
- [ ] Support pausing agent execution.
- [ ] Support approval and rejection workflows.
- [ ] Support human input during execution.
- [ ] Support resumable workflows.
- [ ] Implement optional LangGraph interrupt integration.
- [ ] Support authorization for resume operations.

### Background Execution

- [ ] Establish background execution interfaces.
- [ ] Support lightweight in-process tasks.
- [ ] Define task lifecycle and status.
- [ ] Support task cancellation.
- [ ] Support error reporting.
- [ ] Support configurable execution limits.
- [ ] Evaluate optional queue integrations such as ARQ.
- [ ] Avoid relying on FastAPI `BackgroundTasks` for workloads requiring durable execution.

**Release criteria**

- A consuming application can create a FastAPI application using Albus.
- Applications can register their own agents or workflows.
- Streaming event contracts are documented and stable.
- Runtime integrations are modular.
- Client disconnects and execution errors are handled correctly.
- HITL workflows can be integrated without application-specific framework modifications.

---

<a id="sandboxing"></a>

## `v0.8.0` — Sandboxed Execution & Tool Infrastructure

*Goal — Isolate tool execution from the host, application services and other users.*

### Tool Framework

- [ ] Establish reusable tool interfaces.
- [ ] Support tool registration and discovery.
- [ ] Support tool schemas and validation.
- [ ] Support execution context and permissions.
- [ ] Support timeout and cancellation.
- [ ] Support structured tool outputs.
- [ ] Support tool error handling.
- [ ] Support tool execution logging.
- [ ] Provide integration patterns for LangGraph tools.

### Sandbox Infrastructure

- [ ] Implement a Docker-based execution environment with a documented threat model.
- [ ] Require a validated isolation boundary for untrusted code and disable that execution mode when the boundary is unavailable.
- [ ] Support ephemeral execution containers.
- [ ] Support configurable container images.
- [ ] Support execution timeout enforcement.
- [ ] Support CPU and memory limits.
- [ ] Support process and file-system isolation.
- [ ] Support read-only root filesystems where applicable.
- [ ] Drop unnecessary Linux capabilities.
- [ ] Support non-root execution.
- [ ] Disable network access by default.
- [ ] Support configurable network policies.
- [ ] Restrict mounted directories.
- [ ] Prevent access to host secrets and credentials.
- [ ] Avoid exposing the Docker socket directly to untrusted workloads.

### Workspace Management

- [ ] Implement isolated execution workspaces.
- [ ] Support scoped file operations.
- [ ] Support session- or task-based workspace management.
- [ ] Support configurable persistence.
- [ ] Support artifact retrieval.
- [ ] Support workspace cleanup.
- [ ] Implement stale resource cleanup.
- [ ] Support configurable retention policies.

### Execution Tools

- [ ] Implement optional Python execution.
- [ ] Implement optional shell execution.
- [ ] Implement workspace file read/write tools.
- [ ] Support structured execution results.
- [ ] Support stdout and stderr capture.
- [ ] Support execution status and exit codes.
- [ ] Support cancellation and timeout handling.
- [ ] Support resource usage tracking.

### Security Validation

- [ ] Test container isolation.
- [ ] Test resource limits.
- [ ] Test network restrictions.
- [ ] Test workspace isolation.
- [ ] Test malicious execution scenarios.
- [ ] Test cleanup after failures.
- [ ] Document sandbox limitations and threat model.

**Release criteria**

- Tool execution in the application enforces isolation. Shared package consumers can omit execution dependencies.
- Execution environments are ephemeral and appropriately restricted.
- Resource limits are enforced.
- Workspaces cannot access unrelated application data.
- Security and cleanup behaviour are tested.

---

<a id="monitoring"></a>

## `v0.9.0` — Observability, Diagnostics & Operational Infrastructure

*Goal — Provide visibility into backend health, model operations, agent execution, and infrastructure behaviour.*

### Monitoring coverage

- [ ] Instrument the harness so built-in, modified and custom agents all produce run traces, structured logs and metrics.
- [ ] Correlate agent version, run ID and trace ID across routing, model calls, tool calls and background jobs.
- [ ] Exclude credentials, prompts, responses and tool payloads by default. Test redaction on failure paths.
- [ ] Build dashboards by agent and version for task completion, p95 latency, token usage and estimated cost per successful task.
- [ ] Define alert thresholds from pilot baselines. Simulate a timeout and verify that an operator can identify the failing step.
- [ ] Test exporter failures and report dropped telemetry without exposing sensitive data.

### Logging & Context

- [ ] Support correlation IDs across requests and executions.
- [ ] Propagate request, user, tenant, agent, thread, and task context.
- [ ] Support contextual logging across asynchronous operations.
- [ ] Provide configurable structured log output.
- [ ] Support sensitive data redaction.
- [ ] Support configurable logging integrations.

### Metrics

- [ ] Establish metrics instrumentation interfaces.
- [ ] Track request count and latency.
- [ ] Track error rates.
- [ ] Track database connection pool metrics.
- [ ] Track model latency and usage.
- [ ] Track agent execution duration.
- [ ] Track tool execution duration.
- [ ] Track retries, fallbacks, and failures.
- [ ] Track background task metrics.
- [ ] Track sandbox resource usage where applicable.

### Tracing

- [ ] Implement optional OpenTelemetry integration.
- [ ] Support trace propagation.
- [ ] Support spans for model calls, database operations, tools, and agent workflows.
- [ ] Support configurable exporters.
- [ ] Document integrations with Jaeger and compatible tracing platforms.
- [ ] Evaluate optional Langfuse integration for LLM/agent observability.

### Health & Diagnostics

- [ ] Implement configurable health endpoints.
- [ ] Implement liveness checks.
- [ ] Implement readiness checks.
- [ ] Support database health checks.
- [ ] Support model endpoint health checks.
- [ ] Support optional dependency health checks.
- [ ] Provide diagnostic information without exposing sensitive configuration.
- [ ] Support configurable health check registration.

### Audit & Usage Tracking

- [ ] Establish audit event interfaces.
- [ ] Support authentication and authorization audit events.
- [ ] Support model and tool execution audit events.
- [ ] Support configurable persistence.
- [ ] Support usage tracking.
- [ ] Support token and cost metadata.
- [ ] Support tenant-aware usage reporting.
- [ ] Keep audit storage implementation configurable.

**Release criteria**

- Logs, metrics, and traces can be correlated.
- Operational health can be evaluated through standard endpoints.
- All registered agents emit the required signals. Operators can replace the telemetry exporter.
- Diagnostics do not leak sensitive information.
- Core infrastructure exposes enough information to troubleshoot failures.

---

<a id="react-interface"></a>

## `v0.10.0` — Full-stack integration and React interface

*Goal — Validate the application as an end-to-end product and the Python packages as independently reusable components.*

### Application integration

- [ ] Connect the React and TypeScript application built with Vite to documented FastAPI endpoints.
- [ ] Exercise all three built-in agents from sign-in through completion and trace inspection.
- [ ] Verify conversation recovery after a worker restart and permission checks on every resumed run.
- [ ] Test a modified research agent with a restricted data source and two accounts with different access rights.

### React interface

- [ ] Support research comparisons, application plans and generated files alongside chat.
- [ ] Test keyboard navigation, focus management and loading, empty and failure states.
- [ ] Use Tailwind CSS.
- [ ] Evaluate shadcn/ui.
- [ ] Implement authentication UI.
- [ ] Implement agent selection.
- [ ] Implement conversation/thread management.
- [ ] Implement SSE streaming.
- [ ] Implement markdown rendering.
- [ ] Implement syntax-highlighted code blocks.
- [ ] Implement tool execution display.
- [ ] Implement HITL approval workflows.
- [ ] Implement artifact upload and download.

### Integration Examples

- [ ] Create a minimal assistant using Albus.
- [ ] Create a database-backed assistant example.
- [ ] Create a LangGraph-powered assistant example.
- [ ] Create a model-routing example.
- [ ] Create a tool-enabled assistant example.
- [ ] Create an authentication example.
- [ ] Document integration with an existing FastAPI project.
- [ ] Demonstrate installing Albus as a Git dependency.
- [ ] Demonstrate installing Albus as a local editable dependency.

**Release criteria**

- A user can move from a research question to a reviewed application plan in the React interface.
- Examples do not depend on copying framework source code.
- Frontend communicates through documented backend interfaces.
- Examples demonstrate common integration scenarios.
- External projects can install the Python packages without building the React interface.

---

<a id="version-1"></a>

## `v1.0.0` — Multi-user release for 10 users

*Goal — Ship a self-hosted application for 10 users on one deployment and validate independent package reuse.*

### Public API Stabilisation

- [ ] Define stable public package namespaces.
- [ ] Finalise public interfaces for core components.
- [ ] Establish API versioning and compatibility policies.
- [ ] Document supported extension points.
- [ ] Avoid exposing internal implementation modules as public APIs.
- [ ] Define deprecation policies.
- [ ] Establish semantic versioning.
- [ ] Validate backward compatibility across releases.

### Packaging & Distribution

- [ ] Finalise `pyproject.toml`.
- [ ] Verify build backend and package metadata.
- [ ] Build source distributions.
- [ ] Build wheels.
- [ ] Validate clean package installation.
- [ ] Support installation from Git.
- [ ] Support editable installation.
- [ ] Publish to PyPI.
- [ ] Establish release automation.
- [ ] Verify optional dependency groups.
- [ ] Validate package contents and import namespaces.

### Testing

- [ ] Complete core unit test coverage.
- [ ] Add integration tests for supported providers.
- [ ] Add database integration tests.
- [ ] Add authentication and authorization tests.
- [ ] Add streaming tests.
- [ ] Add model routing and fallback tests.
- [ ] Test sandbox isolation, resource limits and failure cleanup.
- [ ] Add configuration validation tests.
- [ ] Add package installation tests.
- [ ] Test clean installation in isolated environments.

### Performance & Load Validation

- [ ] Establish baseline performance benchmarks.
- [ ] Evaluate database connection pool behaviour.
- [ ] Test concurrent asynchronous requests.
- [ ] Test concurrent model calls.
- [ ] Test streaming workloads.
- [ ] Test background tasks.
- [ ] Test resource cleanup under load.
- [ ] Run a pilot with 10 distinct users on one deployment. Verify ownership of conversations, files and approvals.
- [ ] Vary simultaneous sessions independently. Record peak active runs, request mix, instance size, model, p95 latency, error rates and cost per completed task.
- [ ] Identify and document performance bottlenecks.
- [ ] Validate graceful behaviour under provider and database failures.

### Documentation

- [ ] Finalise README.
- [ ] Add installation documentation.
- [ ] Add configuration reference.
- [ ] Add API documentation.
- [ ] Add component-level documentation.
- [ ] Add integration guides.
- [ ] Add architecture documentation.
- [ ] Add examples for supported integrations.
- [ ] Document security considerations.
- [ ] Document deployment recommendations.
- [ ] Document supported Python versions and dependencies.

### Docker distribution and cloud deployment

- [ ] Automate builds of versioned images for the frontend, API and agent runtime.
- [ ] Provide a Docker Compose deployment for a compatible cloud VM and document CPU, memory, storage and runtime prerequisites.
- [ ] Keep state outside replaceable containers. Test backup, restore, upgrade and rollback on a clean instance.
- [ ] Run services without root privileges, restrict host mounts and expose only the application entry point.
- [ ] Scope tool credentials and network access per task. Verify that denied access leaves no readable artifacts.
- [ ] Include PostgreSQL as an optional reference service.
- [ ] Provide production configuration examples.
- [ ] Document reverse proxy and TLS configuration.
- [ ] Document secrets management.
- [ ] Document health checks.
- [ ] Document deployment and upgrade workflows.
- [ ] Ensure sandbox integrations do not require unrestricted Docker socket exposure.

### Consumer Validation

- [ ] Create a clean external assistant project consuming Albus.
- [ ] Install Albus using its published package.
- [ ] Verify configuration without modifying Albus source.
- [ ] Verify application-specific routers, models, and agents can be registered.
- [ ] Verify custom integrations can extend framework functionality.
- [ ] Validate that consuming projects can upgrade Albus independently.
- [ ] Document the consumer integration workflow.

### Release Checklist

- [ ] All core components have stable public interfaces.
- [ ] CI passes across supported Python versions.
- [ ] Core unit and integration tests pass.
- [ ] Package builds and installs successfully.
- [ ] Documentation is complete for MVP capabilities.
- [ ] Security-sensitive integrations have been reviewed.
- [ ] The deployed application passes all pilot journeys and the external package example works independently.
- [ ] Release notes and migration guidance are prepared.
- [ ] `v1.0.0` is tagged and published.

**Release criteria**

The release report records the 10-user pilot, measured concurrency, recovery tests and known limitations. Each built-in agent and at least one customised agent can be monitored end to end. The deployment guide reproduces the tested environment on a clean VM.

---

<a id="version-2"></a>

## `v2.0.0` — 100 daily active users

**Target** — Support 100 distinct users who interact with Albus during a day. Count each user once across sessions and devices. Report test traffic separately from observed adoption.

### Workload and scaling

- [ ] Use v1 measurements to define the mix of chat, research, planning, file operations and background work.
- [ ] Agree on acceptable latency, error rate, recovery time and cost per successful task before testing.
- [ ] Replay a full day of activity for 100 distinct test users. Include bursts, long-running tools and provider throttling.
- [ ] Measure simultaneous sessions and runs, queue delay, time to first response, p95 completion time, database pool saturation and provider quotas.
- [ ] Load balance requests across FastAPI replicas. Verify that a worker restart preserves authorised state and prevents duplicate tool actions.
- [ ] Test overload handling, cancellation and per-user limits so a single workload cannot exhaust shared capacity.

### Agent catalogue and operations

- [ ] Select new built-in agents from recurring user needs and publish usage examples and customisation guides.
- [ ] Compare each new or modified agent against a versioned evaluation set. Verify permissions, monitoring and rollback before release.
- [ ] Run recovery exercises covering provider downtime, unavailable storage and failed tool execution.
- [ ] Repeat the deployment on another compatible cloud environment and publish the tested configurations.

**Release criteria**

Publish the workload, infrastructure, thresholds and results. Demonstrate that the 100-user daily workload meets the agreed thresholds and that access checks and monitoring hold during failures. Record any limits on simultaneous runs separately.

---

## Beyond v2

Set the next capacity target from observed usage, bottlenecks, provider quotas and operating cost. Evaluate the following options as demand emerges.

- [ ] Additional database providers and persistence backends.
- [ ] Additional model providers and multimodal model integrations.
- [ ] Advanced model routing and scheduling.
- [ ] Distributed task execution.
- [ ] Advanced multi-tenant isolation.
- [ ] Distributed rate limiting.
- [ ] Advanced policy-based authorization.
- [ ] Vector database and retrieval integrations.
- [ ] Memory management abstractions.
- [ ] Additional sandbox providers.
- [ ] Kubernetes deployment templates.
- [ ] Advanced observability and cost analytics.
- [ ] Plugin and extension ecosystem.
- [ ] Framework CLI for generating assistant projects.
- [ ] Assistant project templates and scaffolding.
- [ ] Enterprise deployment and operational tooling.

---

## Release review

For each release, publish the supported installation paths, migration steps, test evidence and known limitations. Compare task success, engineering effort and operating costs with the previous release. Use these findings to prioritise new agents, improvements to existing workflows and infrastructure changes.
