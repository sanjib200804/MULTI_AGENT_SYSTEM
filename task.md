# Agentra → Claude Code-Style Architecture: Complete Task List (`task.md`)

> Concrete engineering checklist for transforming **Agentra** from a single-shot router DAG into a stateful, streaming, tool-calling, sandboxed agent platform — mapped directly to this repository's real services and files.

---

## Architecture Shift Overview

| Layer | Current State | Target State (Claude Code-Style) |
| :--- | :--- | :--- |
| **Orchestration** | Single-shot DAG (`START → router → specialist → END`) | Bounded ReAct + tool-calling loop with Postgres checkpointing |
| **Transport** | Blocking `POST /agent` returning full JSON | `text/event-stream` (SSE) emitting typed lifecycle, token, tool, and approval events |
| **Execution** | Generates text/HTML snippets only (no verification) | Ephemeral Docker sandbox per session (`read_file`, `edit_file`, `search_code`, `run_command`) |
| **Context** | 20-message FIFO list in Redis (drops TTL on update) | Token-budgeted context + tool-output truncation + rolling structured compaction |
| **Safety** | Unverified `/auth/login` payload, no tool permission gate | Verified Firebase ID token auth + risk-tiered human-in-the-loop approvals |
| **Frontend** | Flat message list + simulated `TextType` typing | Live SSE timeline (prose + collapsible tool cards + diff approvals) + split-screen artifact/diff pane |

---

## Phase 1: Security, State Hygiene & Foundations

### Backend (`auth` service — `backend/services/auth/`)
- [ ] **Enforce Firebase ID token verification on login**
  - Files: `app/routes/auth_routes.py`, `app/services/auth_services.py`, `app/schemas/user_schema.py`
  - Change `/auth/login` to accept `TokenLoginRequest` (`id_token`) and call the existing `AuthServices.login_with_token()` instead of trusting raw client-supplied `fullname`, `email`, `firebase_id`.
- [ ] **Fix Redis refresh-token TTL bug**
  - File: `app/services/auth_services.py`
  - Change `expire_seconds=7 * 24 * 60 * 60 * 1000` (milliseconds, ~19 years) to `7 * 24 * 60 * 60` (seconds, 7 days) in both `login_with_token` and `login`.
- [ ] **Verify refresh token against Redis on `/auth/refresh`**
  - File: `app/services/auth_services.py`
  - Confirm the presented refresh token matches the stored value in `SessionRepository.get_refresh_token(user_id)` so revoked/logged-out tokens cannot be replayed.
- [ ] **Enforce server-side credit deduction atomically**
  - Files: `app/routes/auth_routes.py`, `backend/services/agent/app/utils/deduct_credits.py`
  - Replace non-atomic read-modify-write with an atomic SQL `UPDATE users SET credit = credit - :cost WHERE id = :id AND credit >= :cost RETURNING credit`.

### Backend (`agent` service — `backend/services/agent/`)
- [ ] **Fix Redis chat memory TTL bug**
  - File: `app/utils/memory.py`
  - Restore `ex=24 * 60 * 60` in `add_message()` so cached chat keys do not live forever.
- [ ] **Add structured logging & run tracing**
  - Add new module: `app/core/telemetry.py`
  - Attach `run_id`, `conversation_id`, `user_id`, `tool_name`, `model`, `input_tokens`, `output_tokens`, `latency_ms`, and `status` to every LLM/tool step (JSON logs + optional Langfuse / OpenTelemetry exporter).
- [ ] **Remove hardcoded Gemini-specific error messaging**
  - File: `app/services/agent_service.py`
  - Make authentication/rate-limit error hints provider-aware (`LLM_PROVIDER`: `openai`, `groq`, `mistral`, `gemini`).
- [ ] **Move `settings.py` provider keys to optional defaults**
  - File: `app/core/settings.py`
  - Make `GROQ_API_KEY`, `MISTRAL_API_KEY`, `GOOGLE_API_KEY`, and `OPENROUTER_API_KEY` optional (`str | None = None`) so running purely on `openai` (or any single provider) does not fail validation.

### Frontend (`frontend/src/`)
- [ ] **Send Firebase ID token on Google Sign-In**
  - File: `context/AuthContext.jsx`
  - Call `const idToken = await firebaseUser.getIdToken()` and send `{ id_token: idToken }` to `POST /api/auth/login`.
- [ ] **Add basic error boundary & toast feedback**
  - Add new component: `components/ErrorBoundary.jsx`
  - Wrap `<Routes>` in `App.jsx` and surface actionable API/auth errors instead of silent console logs.

---

## Phase 2: Real-Time SSE Streaming & Cancellation

### Backend (`agent` service — `backend/services/agent/`)
- [ ] **Define typed streaming event schema**
  - Add new file: `app/schemas/events.py`
  - Event types:
    - `run.started` (`run_id`, `conversation_id`)
    - `token` (`delta`)
    - `thinking` (`delta`) — when supported by provider
    - `tool.call` (`call_id`, `name`, `args`, `risk`)
    - `tool.approval_required` (`call_id`, `name`, `args`, `diff`)
    - `tool.result` (`call_id`, `ok`, `preview`, `duration_ms`)
    - `artifact.update` (`artifact_id`, `title`, `language`, `version`, `content`)
    - `run.completed` (`usage`, `credits_remaining`)
    - `run.error` (`code`, `message`, `retryable`)
- [ ] **Convert `POST /agent` to SSE `StreamingResponse`**
  - File: `app/routes/agent_route.py`, `app/services/agent_service.py`
  - Stream events using `graph.astream_events(..., version="v2")` (or custom async generator).
  - Return `media_type="text/event-stream"` with headers `Cache-Control: no-cache`, `Connection: keep-alive`, `X-Accel-Buffering: no`.
- [ ] **Support request cancellation**
  - Check `await request.is_disconnected()` inside the stream loop and cancel the active asyncio task so stopped runs stop consuming tokens immediately.
- [ ] **Persist intermediate state per step**
  - Save each completed tool call and partial assistant output to `chat-service` / PostgreSQL instead of only once at the end of `agent()`.

### Backend (`gateway` — `backend/getaway/`)
- [ ] **Stream SSE through the API Gateway without buffering**
  - File: `app/routes/agent.py`
  - Use `httpx.AsyncClient.stream("POST", ...)` with `StreamingResponse` yielding chunks as they arrive (`timeout=None` for read timeout, finite connect timeout).
  - Forward `X-User-ID`, `X-User-Email`, and `X-Request-ID`.

### Frontend (`frontend/src/`)
- [ ] **Replace `axios.post("/api/agent/")` with streaming `fetch` reader**
  - Add new helper: `utils/agentStream.js`
  - Parse SSE frames (`data: {...}\n\n`), support `AbortController`, and emit structured callbacks (`onToken`, `onToolCall`, `onToolResult`, `onApproval`, `onArtifact`, `onDone`, `onError`).
- [ ] **Update `Chat.jsx` to render live streaming state**
  - File: `pages/Chat.jsx`
  - Keep an `activeRunRef` + `AbortController` per run.
  - Append tokens incrementally to the active assistant message.
  - Add a **Stop** button in `ChatInputDock.jsx` while `isThinking`/`isStreaming` is true.
- [ ] **Retire simulated `TextType` for streamed replies**
  - File: `components/chat/MessageList.jsx`
  - Render streamed markdown tokens live (only use `ShinyText` `"Thinking..."` before the first token/tool event arrives).

---

## Phase 3: True ReAct Tool-Calling Loop & Persistence

### Backend (`agent` service — `backend/services/agent/`)
- [ ] **Upgrade `AgentState` to typed structured state**
  - File: `app/core/state.py`
  - Include: `messages: list[BaseMessage]`, `run_id`, `conversation_id`, `user_id`, `workspace_id`, `tool_ledger: list[ToolEvent]`, `artifacts: list[Artifact]`, `iteration: int`, `max_iterations: int`, `status: str`.
- [ ] **Refactor specialist agents into typed `@tool` definitions**
  - Add new directory: `app/tools/`
  - Wrap existing capabilities as JSON-schema tools the LLM can chain dynamically:
    - `app/tools/search.py` (Tavily web search returning structured sources/URLs)
    - `app/tools/pdf_rag.py` (Qdrant semantic search with chunk citations)
    - `app/tools/doc_gen.py` (`generate_pdf`, `generate_ppt` uploading to MinIO/S3)
    - `app/tools/image.py` (`generate_image`, `analyze_image`)
    - `app/tools/artifacts.py` (`create_artifact`, `update_artifact` with version numbers)
- [ ] **Replace single-shot router DAG with bounded ReAct loop**
  - File: `app/workflows/graph.py`
  - Bind all active tools via `llm.bind_tools(tools)`.
  - Cycle: `context_builder → model → (has tool_calls?) → permission_gate → tool_executor → model`, terminating on final response or `max_iterations`.
  - Retire `router_agent.py` keyword-matching fallback (or keep it solely as an optional "force tool mode" hint when user picks a specific mode in the dropdown).
- [ ] **Add Postgres-backed LangGraph checkpointer**
  - Package: `langgraph-checkpoint-postgres`
  - Enable durable pause/resume (required for human-in-the-loop tool approvals and crash recovery).

### Backend (`chat` service — `backend/services/chat/`)
- [ ] **Extend database schema for runs, tool calls & artifact versions**
  - Add models/tables:
    - `agent_runs` (`id`, `conversation_id`, `status`, `model`, `input_tokens`, `output_tokens`, `cost_usd`, `started_at`, `finished_at`)
    - `tool_calls` (`id`, `run_id`, `message_id`, `name`, `args_json`, `result_json`, `status`, `duration_ms`, `created_at`)
    - `artifacts` (`id`, `conversation_id`, `title`, `kind`, `language`, `version`, `storage_key`, `content`, `created_at`)
  - Add migrations (Alembic) instead of relying solely on `Base.metadata.create_all()`.
- [ ] **Add message edit / regenerate / branch endpoints**
  - File: `app/routes/chat_router.py`
  - `PATCH /messages/{id}` (edit user message & truncate/branch subsequent turns)
  - `GET /conversations/{id}/artifacts` (list all artifact versions for split-pane viewer)

---

## Phase 4: Sandboxed Workspace & Code Verification Engine

### Infrastructure (`docker-compose.yml` & new sandbox image)
- [ ] **Create ephemeral sandbox container image**
  - Add `backend/sandbox/Dockerfile` (non-root user, Python + Node + `ripgrep` + `git`, no privileged mode).
  - Enforce resource limits: CPU quota, memory limit, PID limit, read-only rootfs where possible, writable `/workspace`, per-command timeout, and configurable network egress.
- [ ] **Add sandbox manager service/module**
  - Add `backend/services/agent/app/sandbox/manager.py`
  - Lifecycle: create/attach container per `workspace_id`, execute commands safely, tar snapshot to/from `agentra_minio` (`localhost:9002`), auto-reap idle containers via TTL.
- [ ] **Expose minimal high-leverage coding tools**
  - Add `backend/services/agent/app/tools/workspace.py`:
    - `read_file(path, start_line, end_line)` (paged reads)
    - `write_file(path, content)`
    - `edit_file(path, target, replacement)` (exact diff patch, avoids full-file rewrites)
    - `list_files(path, max_depth)`
    - `search_code(pattern, glob)` (`ripgrep`)
    - `run_command(command, timeout_s)` (truncated head/tail stdout/stderr + exit code)
- [ ] **Wire self-correction verification loop**
  - Instruct coding/web-builder runs to execute build/lint/test commands after edits, read stderr on failure, patch, and re-verify before replying.
- [ ] **Persist workspace snapshots in MinIO**
  - Reuse `config/s3.py` (`AWS_ENDPOINT_URL`) to store versioned workspace archives and downloadable generated projects.

---

## Phase 5: Context Management, Memory & Projects

### Backend (`agent` service — `backend/services/agent/`)
- [ ] **Token-aware context budgeter**
  - Add `app/utils/context_budget.py`
  - Track exact token count (`tiktoken` / provider usage metadata) instead of counting 20 raw messages.
- [ ] **Tool output truncation & offloading**
  - Store oversized stdout/file dumps in MinIO or sandbox `/tmp/` and return a compact preview + retrieval pointer inside the prompt.
- [ ] **Rolling structured compaction**
  - When context crosses ~70% of budget, summarize older turns into a pinned working-memory block (`Goal & constraints`, `Files changed`, `Key decisions`, `Open failures`, `Next steps`) while keeping recent turns verbatim.
- [ ] **Prompt caching layout**
  - Order prompts stably: `system prompt → tool schemas → project instructions → compacted summary → recent turns`.
- [ ] **Support Projects & custom instructions (`AGENTRA.md`)**
  - Scope PDFs/Qdrant collections, custom system instructions, and default tools to a `project_id` shared across multiple conversations.

---

## Phase 6: Human-in-the-Loop Permissions & Frontend Workspace UX

### Backend
- [ ] **Classify tool risk levels**
  - `SAFE` (auto-run): `read_file`, `search_code`, `list_files`, `search_web`, `query_pdf_rag`
  - `MUTATING` (diff preview + approval): `write_file`, `edit_file`
  - `DESTRUCTIVE` (explicit confirm): `run_command` (installs, deletes, network egress)
- [ ] **Pause/resume approval endpoint**
  - Add `POST /agent/runs/{run_id}/approve` (proxied through `gateway`) accepting `{ call_id, decision: "approve" | "reject" | "always_allow_session" }`.
  - Use LangGraph `interrupt()` + Postgres checkpointer so no HTTP coroutine blocks waiting for the user.

### Frontend (`frontend/src/`)
- [ ] **Add collapsible Tool Execution Timeline cards**
  - Add `components/chat/ToolCallCard.jsx`
  - Show tool name, status badge (`running`, `ok`, `error`, `awaiting approval`), args, duration, and expandable stdout/stderr or search citations.
- [ ] **Add Permission Approval card**
  - Add `components/chat/ApprovalCard.jsx`
  - Render unified diff preview for `edit_file`/`write_file` and exact command string for `run_command`, with **Approve**, **Reject**, and **Allow for session** buttons.
- [ ] **Upgrade `ArtifactRenderer.jsx` to a split-screen pane**
  - File: `components/chat/ArtifactRenderer.jsx` + `pages/Chat.jsx`
  - Desktop layout: Chat on left, resizable right drawer with **Preview / Code / Diff** tabs, file tree, download button, and **version switcher** (`v1`, `v2`, `v3`).
- [ ] **Add message actions & source citations**
  - File: `components/chat/MessageList.jsx`
  - Add **Edit prompt**, **Regenerate**, and **Copy** controls on hover.
  - Render inline clickable web/RAG citation chips linking to Tavily URLs or PDF page numbers.
- [ ] **Add sidebar Projects & Run cost readout**
  - File: `components/Sidebar.jsx`
  - Group conversations under Projects (with shared knowledge base + instructions) and show per-run token/credit usage.
- [ ] **Clean up dead/unused UI files**
  - Remove or repurpose unused `components/chat/ChatWelcome.jsx` and unused `agentDockRef` prop in `ChatInputDock.jsx` / `Chat.jsx`.

---

## Phase 7: Extensibility (MCP), Testing & Production Hardening

- [ ] **Add MCP client plugin layer**
  - Add `backend/services/agent/app/mcp/client.py` using the official Python `mcp` SDK so external servers (GitHub, Postgres, Slack, Google Drive) register tools dynamically into the ReAct loop.
- [ ] **Add sub-agent delegation tool**
  - Add `delegate_task(role, prompt)` tool that spawns an isolated child graph run with its own context window and returns only the distilled result (prevents main context bloat).
- [ ] **Add automated test suites**
  - Backend: `pytest` unit tests (tool schemas, Redis TTLs, context compaction, auth token verification) + integration tests for SSE streaming and permission pause/resume.
  - Frontend: `vitest` + React Testing Library tests for SSE parser, message state transitions, and approval card flows.
  - CI: GitHub Actions workflow running `pytest`, `npm run lint`, and `npm run build` on every PR.
- [ ] **Add agent eval benchmark suite**
  - Track task completion rate, median tool calls per task, token/USD cost per task, and p95 time-to-first-token across a fixed set of coding, RAG, and doc-gen prompts.
- [ ] **Add rate limiting & abuse protection**
  - Redis sliding-window rate limits per user on `gateway` for `/api/agent/` and `/api/auth/login`.
- [ ] **Consolidate environment docs**
  - Keep `.env.example` synced across `gateway`, `auth`, `chat`, `agent`, and `shared` (documenting `LLM_PROVIDER`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`, `AWS_ENDPOINT_URL`, etc.).

---

## Suggested Implementation Order

1. **Phase 1** — Auth verification, Redis TTL fixes, structured logging (`run_id`), optional provider keys
2. **Phase 2** — Real SSE streaming + Gateway pass-through + Frontend `fetch` reader + Stop button
3. **Phase 3** — Typed `@tool` wrappers + ReAct loop + Postgres checkpointer + DB schema for runs/tools/artifacts
4. **Phase 4** — Docker sandbox + `read_file`/`edit_file`/`search_code`/`run_command` + MinIO snapshots
5. **Phase 5 & 6** — Context compaction, permission gates, tool timeline cards, split-screen diff/artifact pane
6. **Phase 7** — MCP client, sub-agents, automated tests, CI, and evals
