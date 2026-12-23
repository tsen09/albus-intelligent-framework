# Albus — Project Vision

> **A reusable backend for multi-agent AI applications.**

Albus is an open-source Python framework for building and running applications in which AI agents work together. Its core is the **agent harness**, the software that connects agents to models and tools, coordinates their work and tracks each request through to a result.

Our goal is to let developers concentrate on the expertise their application needs. A finance team should be able to define how to reconcile sales figures. A legal team should be able to specify which contract changes require review. Both teams should be able to rely on the same backend to manage permissions, coordinate specialists, recover interrupted work and measure the quality and cost of an answer.

## 1. Why Albus exists

A prototype can answer a question with a single model call. Running that assistant for several users introduces a different set of engineering problems. Which parts of a conversation may a specialist see? What happens if a worker stops halfway through a report? Can an operator explain why a new agent version costs more and produces fewer acceptable answers?

These questions recur across business intelligence, legal research, software development and enterprise knowledge applications. When every project solves them independently, each team inherits its own implementation to test, secure and maintain.

Albus aims to make that work reusable. A team that improves how the harness handles a failed tool call should be able to share the fix with every application that uses it. Each application should retain control over what the tool can do and when a failure needs human attention.

## 2. How agents work together

The Albus reference design separates three responsibilities.

- **The Lead Agent** interprets the request, identifies missing information, delegates tasks and reviews the evidence before returning an answer.
- **Specialist agents** perform bounded tasks. Each has instructions, permitted tools, a model profile and an expected result.
- **The harness** runs the workflow. It passes each specialist the context it needs, applies execution limits, records outcomes and returns results to the next step.

A simple question may need only one agent. Delegation makes sense when work can proceed independently, requires different permissions or benefits from a separate review.

### A finance workflow

An analyst asks, *“Why did net invoiced sales fall last quarter?”*

1. The Lead Agent confirms the comparison period and retrieves Finance’s approved definition of net invoiced sales.
2. The harness runs two independent tasks in parallel. One specialist calculates the change by region. Another retrieves the overall change from the ledger. Both use approved read-only queries.
3. The Lead Agent checks whether the regional changes add up to the ledger total. A discrepancy goes back to Finance for investigation.
4. If the figures reconcile, the answer identifies each region’s contribution and cites the source figures. A claim about the underlying cause, such as customer churn, requires additional evidence.

The same coordination pattern could support a travel policy assistant. Specialists would retrieve the previous and current policies, and the review step would check effective dates, exceptions and citations. The policy team supplies the documents and review rules. The harness can reuse the mechanisms for delegation, access checks and result handling.

## 3. What belongs in the shared backend

The following boundaries guide the target architecture. They also give contributors a way to decide where a new capability belongs.

| Area | Albus provides the mechanism | Application teams define the rules |
| --- | --- | --- |
| Agent coordination | Route requests, schedule independent tasks and combine results. | Choose the specialists, task dependencies and review criteria. |
| Models and tools | Connect providers, register tools and enforce budgets, deadlines and approvals. | Select approved models, grant tool permissions and identify sensitive actions. |
| Conversations and privacy | Check workspace and thread access and isolate each user’s history and outputs. | Decide who can access each resource and how long records should be kept. |
| Memory and context | Select relevant history, preserve citations and let users inspect or delete saved preferences. | Specify what an agent may remember, for what purpose and with whose consent. |
| Organisational knowledge | Retrieve authorised sources and make versioned definitions available to agents. | Maintain trusted documents, business terms, formulas and their effective dates. |
| Reliable execution | Queue work, save progress and resume interrupted tasks. | Identify safe retries, irreversible actions and escalation paths. |
| Observability and evaluation | Trace runs and compare latency, failures, cost and quality across versions. | Supply representative test cases, acceptance criteria and operating budgets. |

**A design test for contributors** — If two applications need the same behaviour but use different business rules, put the common mechanism in Albus and make the rules configurable. For example, the harness can pause a task for approval. The finance application decides who may release a report.

## 4. Operating a shared runtime

### Keep conversations and work separate

A **thread** holds a conversation. A **run** is one attempt to complete a request. A run can contain several **tasks**, each with its own status and result. This distinction lets an analyst close a session and return later to a report that continued in the background.

The runtime should check access before loading history, resuming a run or releasing a saved result. Tools must independently check permissions on the data they read and the actions they perform. Permission to read a report does not imply permission to send it outside the organisation.

For tools that execute code, the planned sandbox should restrict filesystem access, outbound connections, CPU time and memory. Self-hosted Docker deployments will need isolation tests covering the host, other users and internal services.

### Preserve evidence as context grows

The harness should select the messages, definitions and source passages needed for the current task. When it summarises a long conversation, it should preserve the figures, dates and citations needed to verify the answer. Temporary calculations can expire with the task. Saving a preference across conversations should require permission.

### Recover without repeating actions

Long-running jobs should use background workers so that a monthly report leaves capacity for interactive requests. A checkpoint should record completed steps and their results. If a worker fails after retrieving sales figures, another worker should be able to resume the analysis after checking access.

Some failures leave the outcome uncertain. If a worker stops after sending a report but before recording delivery, the runtime should verify the delivery status or request review before retrying.

### Make performance and quality visible

Operators should be able to trace a request across agents, model calls, tool calls and retries. Telemetry should identify the component and version involved while excluding credentials, raw prompts, responses and tool payloads by default.

Measure **cost per accepted answer** by dividing total operating cost, including retries and failed attempts, by the number of answers that pass the agreed checks. Compare this with the acceptance rate and response time on the same workload. A cheaper model can raise total cost if it causes enough retries.

## 5. Modular adoption and technical direction

Teams should be able to adopt Albus incrementally. An existing Python service can start with shared utilities, add the harness when it needs agent execution or call the HTTP API from its own interface. Teams building a new assistant can fork the reference application.

| Component | Role |
| --- | --- |
| `albus-shared` | Configuration, structured logging, common exceptions and database sessions for Albus’s internal records. |
| `albus-harness` | Agent development, model and tool integration, and workflow coordination using LangChain and LangGraph. |
| Application API | FastAPI endpoints and Pydantic schemas for validated requests and complete or streamed responses. |
| Reference client | A React and TypeScript interface for local development, testing and demonstrations. |

The initial stack uses Python 3.13+, `uv`, SQLAlchemy and PostgreSQL. Application teams connect their own data sources through scoped tools. For example, a read-only finance connector has its own permissions, separate from the database sessions Albus uses internally.

Three principles guide the design of these components.

- **Keep adoption lightweight.** A service that needs logging and configuration should be able to use `albus-shared` without installing an agent runtime or running a frontend.
- **Keep integrations replaceable.** Isolate provider, storage and deployment choices behind documented interfaces. Support local and self-hosted use. For disconnected environments, identify every dependency that requires network access.
- **Protect consuming applications as Albus evolves.** Test shared interfaces, document breaking changes and provide migration guidance. Add infrastructure when measured workloads justify the operational cost.

## 6. Development priorities and measures of success

Albus is in active development. The shared Python packages, API and reference client form the current foundation. The Lead and Conversation agents are in development. Research and Application Planning agents are planned. The multi-agent workflow and shared runtime described above are design goals.

| Priority | Evidence of progress |
| --- | --- |
| Demonstrate reuse | Build a second workflow in a different domain. Compare engineering hours, time to first usable release and changes to shared code against a comparable standalone build. |
| Validate access and recovery | Run overlapping conversations, test denied tool access and interrupt workers. Verify that users see only authorised results and that retries do not duplicate completed actions. |
| Validate answer quality | Compare agent versions on the same cases. Track accuracy, citation quality, acceptance rate, latency and total cost per accepted answer. |
| Validate capacity | Test 10 users on one deployment for v1 and 100 daily active users for v2. Measure peak simultaneous sessions and agent runs separately. Both figures are targets awaiting validation. |

The clearest sign of success is what the next application team has to build. Its work should centre on specialist agents, trusted data, business rules and evaluation. Improvements to the backend should reach that team through a package or service upgrade, without requiring a rewrite of its workflows.

## Related documents

- [Root README](../README.md) — installation, package reuse and local development.
- [Development roadmap](development-roadmap.md) — milestones and planned capabilities.
- [Technical blueprint](albus-blueprint.pdf) — architecture and implementation approach.
- [Executive summary](albus-executive-summary.pdf) — business case and adoption criteria.
