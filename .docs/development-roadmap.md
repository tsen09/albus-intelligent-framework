# Albus Development Roadmap

**v1 goal** — Demonstrate one working multi-agent workflow on a developer’s machine. A user asks a question about Albus, the Lead Agent delegates it to the Conversation Agent, and the harness streams back an answer grounded in the project documentation.

**v2 direction** — Extend the same harness to support additional specialists, multiple users and longer-running tasks.

## v1.0.0 — Local prototype

### Start with the existing foundation

Reuse the setup and run scripts, typed configuration, structured logging, FastAPI endpoints and chat client. Keep shared services in `albus-shared` and agent execution in `albus-harness`. Use the existing PostgreSQL configuration where required. The demo needs no new database tables.

### Build one workflow

| Step | Minimum implementation |
| --- | --- |
| 1. Receive a question | Accept a message through the existing chat API. Use one configured model provider and one model profile for both agents. |
| 2. Delegate once | The Lead Agent sends the question to the Conversation Agent through the harness. Use a fixed handoff so the execution path is easy to test. |
| 3. Check the source | Give the Conversation Agent one read-only tool that reads the root README and project vision. Return the relevant text and source filename. |
| 4. Return the answer | Stream the specialist’s answer through the existing API to the chat client. Name the source or state what the documents do not establish. |

The Lead Agent can forward the specialist’s response directly. A second model call to rewrite it is unnecessary. Keep the handoff in the harness so the API and chat client do not need to know which specialist handles the request.

### Definition of done

From a fresh checkout with the documented prerequisites and credentials, run `./albus.sh setup`, enable the agents in the development configuration and run `./albus.sh run`.

- [ ] **Start locally.** Open the chat client and confirm that the backend can reach the configured model.
- [ ] **Demonstrate delegation.** Ask “What does the Albus harness do, and what does the application team own?” Verify that the logs show one handoff and a documentation lookup. The streamed answer should explain both responsibilities and name its source.
- [ ] **Check an unsupported claim.** Ask “What measured production throughput has Albus achieved?” The answer should distinguish capacity targets from measured results.
- [ ] **Handle a failure.** Simulate a provider timeout. Confirm the stream ends with a clear error, logs omit credentials and the next request succeeds after service is restored.

**Release v1 when these four checks pass.** Record the setup steps, demo questions and known limitations in the README. A local run with one trusted developer is sufficient. Keep the prototype on localhost and use project documentation only.

The existing **10-user target** is a follow-up validation exercise for one deployment. It does not block the prototype or imply support for 10 simultaneous runs. Verify access controls and conversation isolation before inviting other users.

## v2 — Shared multi-agent backend

Prioritise the next capability according to the first application that needs it. The priorities below are provisional.

| Priority | Capability | How to validate it |
| --- | --- | --- |
| 1 | **Shared access and history.** Add authentication, thread ownership, persistent messages and resource permissions. | Run overlapping conversations and verify that one user cannot retrieve another user’s messages or tool results. |
| 2 | **More specialists.** Add Research and Application Planning agents, configurable routing and parallel tasks where useful. | Complete a second workflow without changing the chat API or duplicating execution logic. |
| 3 | **Knowledge and memory.** Retrieve authorised documents, preserve citations and retain approved preferences. | Check that answers use the correct document version and respect access and deletion rules. |
| 4 | **Long-running work.** Add background workers, checkpoints and approval steps for sensitive actions. | Interrupt a job and resume it without repeating a completed action. |
| 5 | **Deployment and measurement.** Add self-hosted packaging, tracing, cost tracking and load tests. | Evaluate the target of 100 daily active users. Report peak concurrency, latency, failures and cost per accepted answer separately. |

Defer provider failover, sandboxed code execution, distributed infrastructure and public package publishing until a concrete use case justifies them.

## Related documents

- [Project vision](project-vision.md)
- [Root README](../README.md)
