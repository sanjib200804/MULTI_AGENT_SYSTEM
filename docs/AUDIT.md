# Agentra Codebase Audit & Gap Analysis

> **Audit date:** 2026-12-20  
> **Scope:** Read-only end-to-end audit of `backend/` (`getaway`, `auth`, `chat`, `agent`, `sandbox`, `shared`, `tests`, `evals`) and `frontend/`.  
> **Legend:** ✅ working · 🟡 partial · ❌ missing · 🐞 broken

---

## 1. Architecture Map

Agentra is a **microservices-based multi-agent web platform** (not a monolith) composed of four FastAPI services, a React 19 + Vite 7 frontend (JavaScript/JSX, no TypeScript), PostgreSQL 15, Redis, MinIO (S3-compatible object storage), and Qdrant Cloud (vector store).

```mermaid
flowchart TD
    UI["React 19 + Vite Frontend (JSX)<br/>frontend/src/pages/Chat.jsx"]
    GW["API Gateway :8000<br/>backend/getaway/app/main.py<br/>CORS → AuthMiddleware → RateLimitMiddleware"]
    AUTH["Auth Service :8001<br/>backend/services/auth/app/main.py"]
    CHAT["Chat Service :8002<br/>backend/services/chat/app/main.py"]
    AGENT["Agent Service :8003<br/>backend/services/agent/app/main.py"]

    subgraph AgentEngine["Agent Orchestration (AGENT_MODE)"]
        LEGACY["Legacy DAG (DEFAULT)<br/>workflows/graph.py<br/>START → router → specialist → END"]
        REACT["ReAct Loop (opt-in)<br/>workflows/react_graph.py<br/>context_builder → model ↔ tools → extract_artifacts"]
    end

    TOOLS["Tools Registry<br/>tools/__init__.py<br/>search, artifacts, doc_gen, subagent, workspace"]
    SB["SandboxManager<br/>sandbox/manager.py<br/>(DEFAULT: local shell=True)"]
    MCP["MCP Client (UNWIRED)<br/>mcp/client.py"]
    PG[("PostgreSQL 15<br/>users, conversation, message,<br/>agent_runs, tool_calls, artifacts")]
    RD[("Redis<br/>refresh tokens, msg cache")]
    MINIO[("MinIO / S3<br/>PDFs, PPTs, images, snapshots")]
    QD[("Qdrant Cloud<br/>PDF RAG embeddings")]

    UI -->|"SSE fetch /api/agent/stream<br/>REST /api/auth, /api/chat"| GW
    GW --> AUTH
    GW --> CHAT
    GW --> AGENT
    AGENT -->|"AGENT_MODE=legacy"| LEGACY
    AGENT -->|"AGENT_MODE=react"| REACT
    REACT --> TOOLS
    TOOLS --> SB
    TOOLS -.->|"not wired"| MCP
    AUTH --> PG
    AUTH --> RD
    CHAT --> PG
    CHAT --> RD
    AGENT -->|"HTTP /chat/save-message"| CHAT
    AGENT -->|"HTTP /auth/tokens/*"| AUTH
    AGENT --> RD
    AGENT --> MINIO
    LEGACY --> QD
    SB -->|"tar.gz snapshots"| MINIO
```

### Entry Points
| Service | Path | Port | Status |
| :--- | :--- | :--- | :--- |
| API Gateway | `backend/getaway/app/main.py` | 8000 | ✅ (note directory typo: `getaway`) |
| Auth Service | `backend/services/auth/app/main.py` | 8001 | ✅ |
| Chat Service | `backend/services/chat/app/main.py` | 8002 | ✅ |
| Agent Service | `backend/services/agent/app/main.py` | 8003 | 🟡 (defaults to legacy DAG) |
| Frontend | `frontend/src/main.jsx` → `App.jsx` | 5173 / 80 | ✅ |

---

## 2. Subsystem Audit

### 2.1 Agents & Orchestration — 🟡 Partial
- **Legacy DAG (`backend/services/agent/app/workflows/graph.py`)** ✅: Single-shot `START → router → specialist → END` with 9 specialists (`chat`, `search`, `coding`, `pdf`, `ppt`, `vision`, `pdfRag`, `website`, `imageAnalyzer`).
- **Default mode bug (`core/settings.py:8`, `services/agent_service.py:45`)** 🐞: `AGENT_MODE` defaults to `"legacy"`, and the non-streaming `agent()` function (`agent_service.py:138`) *always* calls `graph.ainvoke(...)` even when `AGENT_MODE=react`.
- **ReAct Graph (`workflows/react_graph.py`)** 🟡:
  - Has `context_builder → model → (tools → extract_artifacts → model) | END` with `MAX_DEFAULT_ITERATIONS = 10` and `AGENTRA.md` loading.
  - **Checkpointer (`react_graph.py:171`)** 🐞: Uses `MemorySaver()` (in-memory only). `langgraph-checkpoint-postgres` is not in `requirements.txt`. State is lost on restart and cannot pause/resume across HTTP requests or workers.
  - **Permission Gate** 🐞: No `permission_gate` node and no LangGraph `interrupt()`. `APPROVAL_DECISIONS` and `SESSION_ALLOWLIST` in `routes/agent_route.py:11-12` are orphaned in-memory dicts that `react_graph.py` never reads.
  - **Sub-agent delegation (`tools/subagent.py`)** 🟡: Single-call `llm.ainvoke` with no tools, no workspace/git worktree isolation, and no live board state.

### 2.2 Tools Registry — 🟡 Partial
Registered in `backend/services/agent/app/tools/__init__.py`:
| Tool | File | Risk Tier | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `web_search` | `tools/search.py` | `safe` | ✅ | Tavily search (returns title, url, snippet) |
| `create_artifact` | `tools/artifacts.py` | `safe` | ✅ | Returns in-memory artifact JSON (no DB persistence from tool itself) |
| `generate_pdf` | `tools/doc_gen.py` | `safe` | ✅ | ReportLab → S3/MinIO |
| `generate_ppt` | `tools/doc_gen.py` | `safe` | ✅ | python-pptx → S3/MinIO |
| `delegate_task` | `tools/subagent.py` | `safe` | 🟡 | Single LLM call without tools or isolated worktree |
| `read_file` | `tools/workspace.py` | `safe` | ✅ | Paged read with boundary guard |
| `write_file` | `tools/workspace.py` | `mutating` | 🟡 | No approval gate enforced; no diff output |
| `edit_file` | `tools/workspace.py` | `mutating` | 🟡 | String replace (no unified diff preview, replaces ALL occurrences without warning) |
| `list_files` | `tools/workspace.py` | `safe` | ✅ | Depth-limited walk, skips `node_modules/.git/__pycache__/.venv` |
| `search_code` | `tools/workspace.py` | `safe` | 🟡 | Pure Python regex scan (not `ripgrep`), capped at 100 matches |
| `run_command` | `tools/workspace.py` | `destructive` | 🐞 | Defaults to local `shell=True`; no approval gate; no streaming output |
| `git` tools | — | — | ❌ | Missing (`status`, `diff`, `branch`, `commit`, `push`, `PR`) |
| `web_fetch` | — | — | ❌ | Missing |
| `pdf_rag` tool | `agents/pdf_rag_agent.py` | — | 🟡 | Only exists as legacy DAG node, not registered in `ALL_TOOLS` |
| `image` tool | `agents/vision_agent.py` | — | 🟡 | Only exists as legacy DAG node, not registered in `ALL_TOOLS` |
| MCP client | `mcp/client.py` | — | 🐞 | Written, but **never imported or invoked** by `tools/__init__.py` or `react_graph.py`; `mcp` package missing from `requirements.txt` |

### 2.3 Execution Environment — 🐞 Broken / Unsafe Default
- `backend/sandbox/Dockerfile` exists ✅.
- `backend/services/agent/app/sandbox/manager.py:45`: `SANDBOX_MODE` defaults to `"local"`, executing `subprocess.run(command, shell=True, cwd=str(root))` directly on the host/agent container (`manager.py:106`).
- Docker mode (`SANDBOX_MODE=docker`) sets `--network none`, `--memory 512m`, `--cpus 1`, `--pids-limit 128`, `--user sandbox`, which is good, **but** mounts host directory directly with no container reuse/lifecycle TTL or idle reaping, and spawns a fresh container per command.
- Path traversal is properly blocked by `SandboxManager.resolve_path()` (`manager.py:54-62`).
- `save_snapshot()` uploads `.tar.gz` to MinIO/S3, but there is no `restore_snapshot()` method.

### 2.4 Persistence — 🟡 Partial
- **Auth DB (`services/auth/app/models/user_model.py`)** ✅: `users` table with `tokens`, `token_limit`, `tokens_reset_at` (5-hour rolling window).
- **Chat DB (`services/chat/app/models/`)** 🟡:
  - `conversation`, `message`, `agent_runs`, `tool_calls`, `artifacts` tables exist.
  - **Gap:** `agent_runs` and `tool_calls` models are defined in `agent_run_model.py`, but **no code writes to them** during agent runs!
  - **Gap:** No Alembic migrations — `chat/app/main.py:13-22` uses `Base.metadata.create_all()` + raw `ALTER TABLE` statements.
  - **Gap:** No `projects` table (mentioned in old `task.md`, not actually implemented).
- **Redis (`shared/redis/rediss.py`)** ✅: Refresh tokens + 24h TTL message cache (`utils/memory.py:20,45`).

### 2.5 Frontend — 🟡 Partial
- Stack: React 19, Vite 7, TailwindCSS v4, Framer Motion, Lenis, Lucide React, `react-markdown`, `highlight.js`. **No TypeScript** (`.jsx` files only).
- **Pages**: `Home.jsx` (marketing/landing) and `Chat.jsx` (619-line dashboard).
- **Streaming (`utils/agentStream.js`)** 🟡: Handles `run.started`, `token`, `tool.call`, `tool.result`, `artifact.update`, `run.completed`, `run.error`. **Missing `tool.approval_required` handler.**
- **Components**:
  - `ToolCallCard.jsx` ✅ collapsible card with risk badge, duration, args, output preview.
  - `ApprovalCard.jsx` 🟡 UI built, **never triggered** because backend never emits `tool.approval_required`.
  - `ArtifactPane.jsx` 🟡 Preview / Code / simple index-diff tabs + version switcher. No Monaco Editor, no hunk-level accept/reject, no workspace file tree.
  - Terminal (`xterm.js`) ❌ missing.
  - Live preview with click-to-edit ❌ missing.
  - Model selector / keyboard shortcuts / cost & context meter ❌ missing (only basic token info).
  - Mobile split-pane: `ArtifactPane` is `hidden lg:flex`.

### 2.6 Auth & Multi-Tenancy — 🟡 Partial
- Firebase ID token verification on `/auth/login` + HttpOnly JWT access/refresh cookies + Redis refresh token check ✅.
- **Security issue (`chat_router.py:55,380`)** 🐞: `POST /chat/save-message` and `GET /chat/get-messages/{conversation_id}` have **no `get_current_user_id` dependency** — any caller who can hit those routes can read or inject messages in any conversation.
- **Debug leftovers (`auth_routes.py:160-162`)** 🟡: Prints raw cookies and refresh tokens to stdout.
- No teams/orgs, API keys, or RBAC ❌.

### 2.7 LLM Layer — 🟡 Partial
- `backend/services/agent/app/config/llmModels.py` ✅ supports `openai` (with custom `OPENAI_BASE_URL`), `groq`, `mistral`, `gemini` via `LLM_PROVIDER`.
- **Gap:** `get_llm_model(agent: str)` ignores the `agent` parameter completely — no per-role model routing, no cost-aware router, no fallback/retry policy, no USD cost calculation.
- Token tracking (`utils/context_budget.py`) uses `tiktoken` (falls back to `len//4`) rather than actual provider `usage_metadata`.

### 2.8 Quality, Testing, CI & Observability — 🟡 Partial
- **Tests (`backend/tests/test_phase7.py`)**: 5 unit tests covering SSE format, context compaction, workspace tools, MCP config parser, and tool risk levels. **0 tests** for `auth`, `chat`, `gateway`, SSE integration, or permission pause/resume. **0 frontend tests.**
- **Evals (`backend/evals/run_eval.py`)**: Only 3 deterministic micro-benchmarks (no LLM/agent quality evals).
- **CI (`.github/workflows/ci.yml`)**: Runs `py_compile`, `pytest`, `run_eval.py`, and frontend `npm run build`. Does **not** run `ruff`, `mypy`, `eslint`, or frontend tests.
- **Observability**: `core/telemetry.py` writes structured JSON logs. No OpenTelemetry, Langfuse, distributed traces, or run replay UI.

### 2.9 Security Findings
| Severity | Location | Finding |
| :--- | :--- | :--- |
| **Critical** | `sandbox/manager.py:45,106` | `SANDBOX_MODE` defaults to `"local"` (`shell=True`) — arbitrary command execution on host |
| **High** | `routes/agent_route.py:11-12` + `workflows/react_graph.py` | Approval gate not enforced; `run_command` and `write_file`/`edit_file` execute without confirmation |
| **High** | `services/chat/app/routes/chat_router.py:55,380` | Unauthenticated `/chat/save-message` and `/chat/get-messages/{conversation_id}` |
| **Medium** | `docker-compose.yml:9,60,122` | Hardcoded fallback secrets (`POSTGRES_PASSWORD=2004`, default `JWT_SECRET_KEY`) |
| **Medium** | `getaway/app/middlewares/rate_limit.py:14` | In-memory `_hits` dict instead of Redis — resets on restart, bypassed across replicas |
| **Medium** | `services/agent/app/tools/workspace.py` | No secret redaction or prompt-injection sanitization on tool outputs / shell stdout |
| **Medium** | `services/auth/app/routes/auth_routes.py:161` | Logs cookies and refresh token to stdout in `/auth/refresh` |
| **Low** | `backend/services/agent/workspaces/verify_p4/` | Leftover scratch files present in workspace directory |

### 2.10 Dead Code, Tech Debt & Leftovers
- `backend/getaway/` directory name typo (should be `gateway` or aliased cleanly in docs/compose).
- Commented-out old proxy handler in `backend/getaway/app/routes/agent.py:1-42`.
- Commented-out old refresh handler in `backend/services/auth/app/routes/auth_routes.py:124-150`.
- Unused/orphaned `APPROVAL_DECISIONS` and `SESSION_ALLOWLIST` in `backend/services/agent/app/routes/agent_route.py:11-12`.
- `backend/services/agent/app/workflows/router_agent.py` keyword fallback still active in legacy mode.
- `frontend/src/pages/Chat.jsx` (619 lines) mixes layout, SSE orchestration, artifact state, and API calls — needs hook/feature extraction.

---

## 3. Gap Analysis vs Claude Code Web

| Area | Feature | Status | Evidence | Priority | Effort |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Core Loop** | Think → Plan → Act → Verify with visible todo/plan | ❌ | No plan state/UI in `react_graph.py` | P0 | M |
| | Plan mode (read-only) with approve-before-execute | ❌ | Missing | P1 | M |
| | Sub-agents / parallel agents with isolated context | 🟡 | `tools/subagent.py` (no tools/worktrees) | P0 | L |
| | Auto context compaction & summarization | ✅ | `utils/context_budget.py` | P0 | S |
| | Checkpoints & rewind (code + conversation) | 🐞 | `MemorySaver()` only; no Postgres checkpointer | P0 | M |
| | Interrupt / stop / steer mid-run | 🟡 | AbortController stops stream; no mid-run steer | P0 | S |
| | Long-running background tasks | ❌ | Missing | P2 | L |
| **Tools** | Read / write / edit (diff-based) / glob / grep | 🟡 | `tools/workspace.py` (no unified diff, no `ripgrep`) | P0 | S |
| | Shell with streaming output & per-command permission | 🐞 | `run_command` is blocking, local `shell=True`, ungated | P0 | M |
| | Git: branch, commit, diff, push, open PR | ❌ | Missing | P0 | M |
| | Web search & web fetch | 🟡 | `web_search` exists; `web_fetch` missing | P1 | S |
| | MCP client (add servers, discovery, auth) | 🐞 | `mcp/client.py` unwired, not in `requirements.txt` | P1 | M |
| | Notebook & image/file input | 🟡 | PDF/image upload in legacy mode only | P1 | M |
| **Permissions** | Allow / ask / deny rules per tool & path | 🟡 | Risk tiers exist; rules engine missing | P0 | M |
| | Approval UI for risky actions | 🐞 | `ApprovalCard.jsx` exists; backend never emits | P0 | S |
| | Sandboxed container per session + network egress | 🟡 | Docker mode exists, not default, no lifecycle manager | P0 | L |
| | Secret redaction & prompt-injection defenses | ❌ | Missing | P0 | M |
| **Project Intel** | `AGENTRA.md` / `CLAUDE.md` project memory | 🟡 | `react_graph.py:61` loads `AGENTRA.md` only | P1 | S |
| | Repo indexing, semantic code search, symbol map | ❌ | Missing | P1 | L |
| | Persistent cross-session memory | ❌ | Only 24h Redis message buffer | P1 | M |
| | Custom slash commands, skills, hooks | ❌ | Missing | P2 | M |
| | Custom sub-agent definitions | ❌ | Missing | P2 | M |
| **Web UX** | GitHub repo connect (OAuth) & clone | ❌ | Missing | P1 | L |
| | Session list, resume, fork, share | 🟡 | List & resume ✅; fork & share ❌ | P1 | M |
| | Streaming chat with tool-call cards | ✅ | `agentStream.js`, `ToolCallCard.jsx` | P0 | S |
| | Diff viewer with accept/reject per hunk | 🟡 | `ArtifactPane.jsx` (simple line diff only) | P0 | M |
| | File tree + editor (Monaco) + terminal (xterm.js) | ❌ | Missing | P1 | L |
| | Live preview of running app | 🟡 | HTML `srcDoc` only; no live dev-server preview | P1 | L |
| | Cost, token & context-usage meter | 🟡 | Basic 5h token quota; no USD/context% meter | P1 | S |
| | Model selector, settings, keyboard shortcuts | ❌ | Missing | P1 | M |
| | Mobile-friendly layout | 🟡 | `ArtifactPane` hidden below `lg` | P2 | S |
| **Platform** | Auth, teams, usage limits, billing hooks | 🟡 | Individual auth + token quota; no teams/billing | P1 | L |
| | Observability (traces, run replay), audit log | 🟡 | JSON logs only; `agent_runs`/`tool_calls` unused | P0 | M |
| | Eval suite for agent quality | 🟡 | `run_eval.py` has 3 micro-benches only | P1 | M |
| | Docker Compose / one-command setup, deploy docs | ✅ | `docker-compose.yml`, `README.md` | P0 | S |
