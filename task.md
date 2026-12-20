# Agentra Task List

## Legend
P0 = must have · P1 = should have · P2 = nice to have
S = <½ day · M = 1–2 days · L = 3+ days

## Milestone 1: Foundation & Stability
- [x] T1 (P0, S) Secure chat message endpoints and remove auth debug leaks
  - Why: `/chat/save-message` and `/chat/get-messages/{conversation_id}` lack auth (`chat_router.py:55,380`); `auth_routes.py:160-162` logs cookies/refresh tokens; commented dead code clutters gateway/auth.
  - Files/areas: `backend/services/chat/app/routes/chat_router.py`, `backend/services/auth/app/routes/auth_routes.py`, `backend/getaway/app/routes/agent.py`
  - Acceptance criteria: Internal service-to-service header or JWT auth enforced on message routes; debug prints and commented handlers removed.
  - Tests: `pytest` tests verifying 401/403 on unauthenticated access and 200 for authorized owner/service.
  - Depends on: None

- [x] T2 (P0, S) Replace in-memory rate limiter with Redis sliding window
  - Why: `backend/getaway/app/middlewares/rate_limit.py` uses `_hits` in RAM, losing limits on restart and failing across replicas.
  - Files/areas: `backend/getaway/app/middlewares/rate_limit.py`, `docker-compose.yml`
  - Acceptance criteria: Uses Redis sorted-set/counter sliding window with graceful fallback logging if Redis is briefly unavailable.
  - Tests: Unit tests for allow/429/retry-after using fake Redis.
  - Depends on: None

- [x] T3 (P0, S) Remove hardcoded fallback secrets and clean scratch workspace artifacts
  - Why: `docker-compose.yml` ships default `POSTGRES_PASSWORD=2004` and fallback `JWT_SECRET_KEY`; `backend/services/agent/workspaces/verify_p4/` contains leftover test files.
  - Files/areas: `docker-compose.yml`, `.env.example` files, `backend/services/agent/workspaces/`
  - Acceptance criteria: Required secrets fail fast or load strictly from `.env`; scratch workspace files removed and gitignored.
  - Tests: `docker compose config` validates cleanly; `git status` clean of workspace artifacts.
  - Depends on: None

- [x] T4 (P0, M) Add Alembic migrations for chat and auth services
  - Why: `chat/app/main.py` runs `Base.metadata.create_all()` + raw `ALTER TABLE` on startup.
  - Files/areas: `backend/services/chat/alembic/`, `backend/services/chat/app/main.py`
  - Acceptance criteria: Initial baseline migration covers `conversation`, `message`, `agent_runs`, `tool_calls`, `artifacts`.
  - Tests: Clean migrate up/down against Postgres in test script.
  - Depends on: None

- [x] T5 (P1, S) Add `ruff`, `eslint`, and frontend `vitest` to CI
  - Why: CI currently skips `ruff`, `mypy`, `eslint`, and frontend tests.
  - Files/areas: `.github/workflows/ci.yml`, `frontend/package.json`, `pyproject.toml`
  - Acceptance criteria: CI runs `ruff check`, `pytest`, `run_eval.py`, `npm run lint`, `npm test`, and `npm run build`.
  - Tests: CI workflow green on local check equivalents.
  - Depends on: None

## Milestone 2: Core Agent Loop
- [x] T6 (P0, S) Switch default `AGENT_MODE` to `react` and unify `agent()` + `stream_agent()`
  - Why: `settings.py:8` defaults to `"legacy"` and non-streaming `agent()` ignores `AGENT_MODE`.
  - Files/areas: `backend/services/agent/app/core/settings.py`, `backend/services/agent/app/services/agent_service.py`
  - Acceptance criteria: Both streaming and non-streaming endpoints honor `AGENT_MODE` (default `"react"`), with legacy DAG selectable explicitly.
  - Tests: Unit test verifying graph dispatch for `react` vs `legacy`.
  - Depends on: T1

- [x] T7 (P0, M) Add Postgres-backed LangGraph checkpointer (`AsyncPostgresSaver`)
  - Why: `react_graph.py:171` uses `MemorySaver()`; state is lost on restart and cannot pause/resume across requests.
  - Files/areas: `backend/services/agent/requirements.txt`, `backend/services/agent/app/workflows/react_graph.py`
  - Acceptance criteria: Durable checkpoints stored in Postgres keyed by `thread_id`; falls back to `MemorySaver` only in unit tests.
  - Tests: Integration test verifying graph state survives graph rebuild with same `thread_id`.
  - Depends on: T4, T6

- [x] T8 (P0, M) Persist `agent_runs` and `tool_calls` rows during streaming runs
  - Why: Tables exist in `agent_run_model.py`, but nothing writes to them — zero run history or audit trail.
  - Files/areas: `backend/services/chat/app/routes/chat_router.py`, `backend/services/agent/app/services/agent_service.py`
  - Acceptance criteria: Every run records status, model, token usage, cost USD, latency, and every tool call's args/result/duration.
  - Tests: `pytest` test verifying run + tool call persistence endpoints.
  - Depends on: T4, T6

- [x] T9 (P0, M) Add visible Plan / Todo step loop to ReAct graph and UI
  - Why: Agent currently has no explicit Think → Plan → Act → Verify checklist visible to the user.
  - Files/areas: `backend/services/agent/app/core/state.py`, `backend/services/agent/app/tools/plan.py`, `frontend/src/components/chat/PlanCard.jsx`
  - Acceptance criteria: Agent can emit/update a structured step list streamed via `plan.update` SSE event and rendered inline.
  - Tests: Unit test for plan state transitions and SSE event formatting.
  - Depends on: T6

- [x] T10 (P1, S) Add mid-run steer & explicit cancel endpoint
  - Why: Users can abort the SSE stream, but cannot stop server-side tasks reliably or inject a steering message mid-run.
  - Files/areas: `backend/services/agent/app/routes/agent_route.py`, `backend/services/agent/app/services/agent_service.py`, `frontend/src/utils/agentStream.js`
  - Acceptance criteria: `POST /agent/runs/{run_id}/stop` cancels active asyncio task; `POST /agent/runs/{run_id}/steer` queues a follow-up instruction.
  - Tests: Async test confirming cancellation stops subsequent model calls.
  - Depends on: T7

## Milestone 3: Tools & Permissions
- [x] T11 (P0, M) Wire real LangGraph `interrupt()` permission gate to `ApprovalCard`
  - Why: `APPROVAL_DECISIONS` in `agent_route.py` is orphaned; `react_graph.py` never pauses; `agentStream.js` ignores `tool.approval_required`.
  - Files/areas: `backend/services/agent/app/workflows/react_graph.py`, `backend/services/agent/app/routes/agent_route.py`, `frontend/src/utils/agentStream.js`, `frontend/src/pages/Chat.jsx`
  - Acceptance criteria: `mutating`/`destructive` tools pause via `interrupt()`, emit `tool.approval_required` with diff/command, and resume on Approve/Reject/Allow-for-session.
  - Tests: End-to-end pause/resume test with checkpointer.
  - Depends on: T7

- [x] T12 (P0, S) Upgrade `edit_file` to single-match + unified diff preview and `search_code` to `ripgrep`
  - Why: `edit_file` silently replaces all occurrences without returning a diff; `search_code` uses slow Python regex walk.
  - Files/areas: `backend/services/agent/app/tools/workspace.py`
  - Acceptance criteria: Returns unified diff string; errors clearly if target matches >1 time unless `replace_all=True`; uses `rg` when available with Python fallback.
  - Tests: Unit tests for single-match, ambiguous match, diff output, and search.
  - Depends on: None

- [x] T13 (P0, M) Add Git tool suite (`git_status`, `git_diff`, `git_branch`, `git_commit`, `git_push`, `git_create_pr`)
  - Why: No Git tools exist in `tools/__init__.py`.
  - Files/areas: `backend/services/agent/app/tools/git.py`, `backend/services/agent/app/tools/__init__.py`
  - Acceptance criteria: Each tool enforces workspace boundary and risk tier (`status`/`diff` safe, `commit`/`branch` mutating, `push`/`pr` destructive).
  - Tests: Unit tests in temp git repo.
  - Depends on: T11

- [x] T14 (P1, S) Add `web_fetch` tool and expose `pdf_rag` + `image` tools in ReAct registry
  - Why: `web_fetch` is missing; `pdf_rag` and `vision` only work in legacy DAG mode.
  - Files/areas: `backend/services/agent/app/tools/web_fetch.py`, `backend/services/agent/app/tools/pdf_rag.py`, `backend/services/agent/app/tools/__init__.py`
  - Acceptance criteria: All three registered with typed schemas, timeouts, and size caps.
  - Tests: Unit tests with mocked HTTP/Qdrant calls.
  - Depends on: T6

- [x] T15 (P1, M) Wire MCP client (`load_mcp_tools`) into ReAct graph & add `mcp` dependency
  - Why: `mcp/client.py` exists but is never called; `mcp` is missing from `requirements.txt`.
  - Files/areas: `backend/services/agent/requirements.txt`, `backend/services/agent/app/mcp/client.py`, `backend/services/agent/app/workflows/react_graph.py`
  - Acceptance criteria: Configured MCP servers register tools at startup/per-session with `ask` default risk tier and error isolation.
  - Tests: Unit test loading mocked MCP tool list into graph toolset.
  - Depends on: T11

## Milestone 4: Sandbox & Security
- [x] T16 (P0, M) Build dedicated `sandbox-manager` daemon (no `/var/run/docker.sock` in backend) behind swappable backend interface
  - Why: Local `shell=True` default (`sandbox/manager.py:45`) is a critical host-execution vulnerability, and mounting `/var/run/docker.sock` into the backend is effectively root on host.
  - Files/areas: `backend/services/sandbox_manager/`, `backend/services/agent/app/sandbox/manager.py`, `backend/sandbox/Dockerfile`, `docker-compose.yml`
  - Acceptance criteria: Dedicated `sandbox-manager` is the only service with Docker access; backend calls authenticated internal API (create, exec, stream logs, destroy); containers run non-root, CPU/RAM/PID limits, read-only rootfs where possible, per-session volume, no network by default (allowlist egress), TTL auto-cleanup; interface allows swapping Docker for gVisor/Sysbox/Kubernetes later.
  - Tests: Unit/integration tests for manager interface, authenticated API, container limits, timeout, and snapshot round-trip.
  - Depends on: T3

- [x] T17 (P0, M) Build Agent Firewall (policy-as-code, secret redaction, prompt-injection scanner)
  - Why: No rules engine, no secret redaction, no prompt-injection defense on tool outputs.
  - Files/areas: `backend/services/agent/app/security/firewall.py`, `backend/services/agent/app/security/redactor.py`, `backend/services/agent/app/workflows/react_graph.py`
  - Acceptance criteria: Evaluates allow/ask/deny rules per tool/path/command/domain; redacts API keys/tokens in tool outputs before LLM sees them; flags injection patterns and logs to audit table.
  - Tests: Unit tests for secret patterns, deny rules, path globs, and injection warnings.
  - Depends on: T8, T11

- [x] T18 (P1, S) Add streaming shell output (`tool.output` delta events)
  - Why: `run_command` currently buffers everything until exit.
  - Files/areas: `backend/services/agent/app/sandbox/manager.py`, `backend/services/agent/app/services/agent_service.py`, `frontend/src/components/chat/ToolCallCard.jsx`
  - Acceptance criteria: Long-running commands stream stdout/stderr chunks live into the collapsible tool card.
  - Tests: Async test asserting incremental chunks emitted before exit.
  - Depends on: T16

## Milestone 5: Project Intelligence (memory, indexing, skills)
- [x] T19 (P1, M) Add `projects` model, API CRUD, and shared `AGENTS.md` / `CLAUDE.md` loader
  - Why: Conversations lack persistent project scoping, shared knowledge base, and custom instructions.
  - Files/areas: `backend/services/chat/app/models/project_model.py`, `backend/services/chat/app/routes/project_router.py`, `backend/services/agent/app/workflows/react_graph.py`, `frontend/src/components/Sidebar.jsx`
  - Acceptance criteria: Users create/select projects, attach `AGENTRA.md` (and fallback `CLAUDE.md`) rules, and scope conversations + PDFs to a project.
  - Tests: CRUD + instruction injection unit tests.
  - Depends on: T4

- [x] T20 (P1, L) Add repo indexer, symbol map, and semantic code search (Qdrant)
  - Why: Agents currently rely only on regex `search_code`.
  - Files/areas: `backend/services/agent/app/indexing/`, `backend/services/agent/app/tools/semantic_search.py`
  - Acceptance criteria: Incremental file hashing + chunking into Qdrant per `workspace_id`, returning file path, line range, and symbol name.
  - Tests: Indexing + retrieval accuracy test on sample repo.
  - Depends on: T19

- [x] T21 (P1, M) Add persistent cross-session Project Brain (decisions, preferences, failure lessons)
  - Why: Agent forgets learned lessons and user conventions between sessions.
  - Files/areas: `backend/services/chat/app/models/memory_model.py`, `backend/services/agent/app/workflows/reflection.py`
  - Acceptance criteria: Post-run reflection saves structured lessons; `context_builder` retrieves top-k relevant entries; UI lets user inspect/delete memories.
  - Tests: Write/retrieve/forget unit tests.
  - Depends on: T19

- [x] T22 (P2, M) Add custom slash commands, skills, and custom sub-agent definitions
  - Why: Power users need reusable prompts/workflows stored in `.agentra/`.
  - Files/areas: `backend/services/agent/app/skills/`, `frontend/src/components/chat/ChatInputDock.jsx`
  - Acceptance criteria: Autocomplete `/` commands in chat dock load markdown skill/agent definitions from workspace.
  - Tests: Parser + loader unit tests.
  - Depends on: T19

## Milestone 6: Web UX (editor, diff, terminal, preview)
- [x] T23 (P0, M) Upgrade `ArtifactPane` with hunk-level Diff viewer (accept/reject) and mobile drawer
  - Why: Current diff view is a naive index-based line comparison and is hidden below `lg`.
  - Files/areas: `frontend/src/components/chat/ArtifactPane.jsx`, `frontend/src/components/chat/DiffViewer.jsx`
  - Acceptance criteria: Real unified diff with per-hunk accept/reject buttons and slide-over drawer on mobile viewports.
  - Tests: Vitest component tests for hunk parsing and accept/reject callbacks.
  - Depends on: T12

- [x] T24 (P1, L) Refactor `Chat.jsx` into Zustand store + add workspace File Tree & Monaco Editor
  - Why: `Chat.jsx` is 619 lines of mixed concerns; no real code editor or sandbox file browser.
  - Files/areas: `frontend/src/stores/chatStore.js`, `frontend/src/components/workspace/FileTree.jsx`, `frontend/src/components/workspace/CodeEditor.jsx`
  - Acceptance criteria: Clean feature folder structure; browse/edit files from sandbox workspace via REST API with Monaco syntax highlighting.
  - Tests: Vitest tests for store actions and file tree rendering.
  - Depends on: T16

- [x] T25 (P1, M) Add interactive terminal (`xterm.js`) over WebSocket to sandbox container
  - Why: Users cannot inspect or run commands in the sandbox themselves.
  - Files/areas: `backend/services/agent/app/routes/terminal_ws.py`, `backend/getaway/app/routes/agent.py`, `frontend/src/components/workspace/TerminalPane.jsx`
  - Acceptance criteria: Authenticated WebSocket PTY attached to user's sandbox container with resize support.
  - Tests: WebSocket echo smoke test.
  - Depends on: T16

- [x] T26 (P1, S) Add Model Selector, live token/cost/context-usage meter, and keyboard shortcuts
  - Why: Users have no visibility into context fill %, estimated USD cost, or active model.
  - Files/areas: `frontend/src/components/chat/UsageMeter.jsx`, `frontend/src/components/chat/ModelSelector.jsx`, `frontend/src/pages/Chat.jsx`
  - Acceptance criteria: Shows context %, run USD estimate, model dropdown, and shortcuts (`Cmd/Ctrl+K`, `Esc` stop).
  - Tests: Vitest tests for meter thresholds and shortcut handler.
  - Depends on: T8

- [x] T27 (P1, M) Add GitHub OAuth repo connect, clone, and session fork/share links
  - Why: Users cannot pull existing repos into Agentra or share/fork sessions.
  - Files/areas: `backend/services/auth/`, `backend/services/agent/app/tools/git.py`, `frontend/src/components/Sidebar.jsx`
  - Acceptance criteria: Connect GitHub repo, clone into workspace sandbox, fork conversation, generate read-only share link.
  - Tests: API tests for fork/share permissions.
  - Depends on: T13, T16

## Milestone 7: Platform (auth, observability, evals, deploy)
- [x] T28 (P1, M) Build LLM-backed agent eval suite (coding, RAG, doc-gen) with cost/latency report
  - Why: `run_eval.py` only tests 3 local helper functions.
  - Files/areas: `backend/evals/tasks/`, `backend/evals/run_eval.py`
  - Acceptance criteria: Runs fixed task suite against configured provider; reports pass rate, median tool calls, USD cost, p95 TTFT; persists JSON report.
  - Tests: Dry-run mode passes in CI without paid API keys.
  - Depends on: T8

- [x] T29 (P1, M) Add OpenTelemetry tracing & optional Langfuse exporter + run replay API
  - Why: Debugging multi-step agent failures requires span trees across gateway → agent → tools.
  - Files/areas: `backend/services/agent/app/core/telemetry.py`, `backend/services/chat/app/routes/chat_router.py`
  - Acceptance criteria: Trace IDs propagated end-to-end; `GET /runs/{run_id}/trace` returns ordered spans for UI replay.
  - Tests: Unit test asserting span structure and trace propagation.
  - Depends on: T8

- [x] T30 (P1, L) Add Teams/Workspaces RBAC, API keys, and billing usage hooks
  - Why: Needed for multi-tenant SaaS adoption beyond individual Firebase accounts.
  - Files/areas: `backend/services/auth/`, `backend/services/chat/`
  - Acceptance criteria: Org/workspace membership roles, scoped API keys for headless calls, webhook hook for usage metering.
  - Tests: RBAC authorization unit tests.
  - Depends on: T19

- [x] T31 (P2, S) Consolidate one-command Docker Compose setup and deployment docs
  - Why: Rename/document `backend/getaway` path cleanly and document prod TLS/secrets setup.
  - Files/areas: `docker-compose.yml`, `README.md`, `docs/DEPLOY.md`
  - Acceptance criteria: Fresh clone boots with `cp .env.example .env && docker compose up --build` and passes health checks.
  - Tests: Smoke-check script hitting `/health` on all 4 services.
  - Depends on: T3, T16

## Milestone 8: Beyond Claude Code (sequenced: Verification-First & Agent Team right after Milestone 2)
- [x] T32 (P0, M) **Verification-First Loop** (auto test/lint/typecheck/build + bounded self-heal) — *land right after M2*
  - Why: Core differentiator — Agentra never declares "done" without attached proof.
  - Files/areas: `backend/services/agent/app/workflows/verifier.py`, `backend/services/agent/app/workflows/react_graph.py`, `frontend/src/components/chat/VerificationBadge.jsx`
  - Acceptance criteria: Detects project checks, runs them in sandbox, retries up to 3 times on failure, stores `verification_evidence` on `agent_runs`, renders pass/fail pills in chat.
  - Tests: Test with intentionally broken code verifying self-heal loop passes on retry 2.
  - Depends on: T8, T9

- [x] T33 (P0, L) **Visible Agent Team** (PM supervisor + parallel workers on isolated git worktrees + live board) — *land right after T32*
  - Why: Flagship Agentra differentiator turning single-agent chat into a real engineering org.
  - Files/areas: `backend/services/agent/app/workflows/team_graph.py`, `backend/services/chat/app/models/team_model.py`, `frontend/src/components/team/TeamBoard.jsx`
  - Acceptance criteria: PM decomposes prompt into task DAG; `backend`/`frontend`/`tester`/`reviewer` run in parallel on isolated git worktrees; live Kanban board shows status, handoffs, blockers, and per-agent chat.
  - Tests: Integration test running 2 parallel worktree tasks and merging cleanly.
  - Depends on: T13, T32

- [x] T34 (P1, S) **Cost-Aware Model Router** (role-based routing, budget caps, BYO keys, Ollama/local)
  - Why: `get_llm_model(agent)` ignores role; users want cheap models for edits and strong models for planning/review.
  - Files/areas: `backend/services/agent/app/config/llmModels.py`, `backend/services/agent/app/config/model_router.py`, `frontend/src/components/settings/ModelSettings.jsx`
  - Acceptance criteria: Routes by role/complexity, enforces per-run USD budget cap, supports encrypted BYO keys and local OpenAI-compatible endpoints.
  - Tests: Unit tests for routing matrix and budget downgrade.
  - Depends on: T8

- [x] T35 (P1, M) **Click-to-Edit Preview** (inspector script + source-map lookup + inline edit prompt)
  - Why: Lets users point directly at rendered UI elements and request targeted edits.
  - Files/areas: `frontend/src/components/chat/ArtifactPane.jsx`, `frontend/src/utils/previewInspector.js`, `backend/services/agent/app/workflows/react_graph.py`
  - Acceptance criteria: Clicking an element in preview captures selector/text/source file hint and routes edit to the exact component.
  - Tests: Vitest test for inspector message payload handling.
  - Depends on: T23

- [x] T36 (P1, M) **Time Travel & Branching** (run replay, fork from checkpoint, side-by-side compare)
  - Why: Durable Postgres checkpoints unlock debugging and parallel approach comparison ("Arena Mode").
  - Files/areas: `backend/services/agent/app/routes/replay_route.py`, `frontend/src/components/chat/RunTimeline.jsx`, `frontend/src/components/chat/BranchCompare.jsx`
  - Acceptance criteria: Scrub to any checkpoint, fork new thread, compare diff/cost/verification side by side.
  - Tests: Integration test for fork-from-checkpoint divergence.
  - Depends on: T7, T32

- [ ] T37 (P1, M) **Spec-Driven Flow** (Idea → PRD → Architecture → Task Graph → Code → Tests with gates)
  - Why: Adds requirement-to-line traceability with human approval at every gate.
  - Files/areas: `backend/services/chat/app/models/spec_model.py`, `backend/services/agent/app/workflows/spec_graph.py`, `frontend/src/components/spec/SpecStepper.jsx`
  - Acceptance criteria: Gated stages pause with `interrupt()`, tag tasks/diffs with `REQ-ID`, and verify all requirements have passing tests.
  - Tests: State-machine test stepping through all gates.
  - Depends on: T11, T32

- [ ] T38 (P1, M) **Failure-to-Test Crystallizer** (auto-generate regression test from self-healed bug)
  - Why: Agentra original differentiator — turns every agent mistake into permanent repo safety.
  - Files/areas: `backend/services/agent/app/workflows/verifier.py`
  - Acceptance criteria: After a failed verification passes on repair, proposes a minimal regression test file in the same diff.
  - Tests: Unit test verifying test-generation prompt triggered only on repaired failures.
  - Depends on: T32

- [ ] T39 (P2, M) **One-Click Ship** (preview deploy per branch to Vercel/Render/Docker + rollback)
  - Why: Closes the loop from idea to live URL.
  - Files/areas: `backend/services/agent/app/deploy/`, `frontend/src/components/workspace/DeployModal.jsx`
  - Acceptance criteria: Deploy verified branch, display live preview URL, and support one-click rollback to prior SHA.
  - Tests: Mocked provider API deploy + rollback tests.
  - Depends on: T13, T32

- [ ] T40 (P2, L) **Autonomous Background Work** (GitHub issue→PR, PR review bot, cron tasks)
  - Why: Extends Agentra to run unattended on queues/schedules.
  - Files/areas: `backend/services/worker/`, `backend/services/agent/app/routes/webhooks.py`
  - Acceptance criteria: Redis-backed job worker runs issue→PR and scheduled tasks using headless ReAct graph.
  - Tests: Webhook signature verification + mocked job execution test.
  - Depends on: T13, T16, T32

- [ ] T41 (P2, L) **Multiplayer Sessions & Extensibility Marketplace** (shared rooms, comments, plugin SDK)
  - Why: Team collaboration + community MCP/skill/agent plugins.
  - Files/areas: `backend/services/chat/app/routes/collab_ws.py`, `backend/services/agent/app/plugins/`, `frontend/src/pages/Marketplace.jsx`
  - Acceptance criteria: Real-time shared session presence, step comments, plugin manifest install/enable/disable, and documented headless API SDK.
  - Tests: WebSocket broadcast + plugin manifest validation tests.
  - Depends on: T15, T30

---

## Definition of Done
A task is complete only when:
1. Implementation matches the acceptance criteria with minimal, scoped changes (no unrelated rewrites).
2. Automated unit/integration tests covering the new behavior pass locally.
3. Relevant linters/typechecks/builds pass (`ruff`, `pytest`, `eslint`, `vitest`, `npm run build` as applicable).
4. Security boundaries (auth, workspace path guard, permission gate, secret redaction) are verified.
5. `task.md` checkbox is ticked, a concise docs note is updated if behavior/env changed, and changes are committed with a Conventional Commit message.

## Risks & Open Questions
1. **Sandbox Daemon (Decided):** Dedicated `sandbox-manager` service holds Docker access; backend never mounts `/var/run/docker.sock`.
2. **Rename `backend/getaway/` → `backend/gateway/` (Decided):** Do as its own isolated commit after grepping the whole repo for external dependencies.
3. **Database migration baseline:** Are existing production/dev Postgres databases populated with data that requires careful Alembic stamping (`alembic stamp head`) instead of running initial CREATE TABLE migrations?
4. **Frontend language (Decided):** Stay on JS/JSX.
5. **LLM provider budget for evals (T28):** Which provider/model should be the default baseline for CI/nightly paid eval runs?
