# Agentra Tech Stack, Code Style & UI Standards (`docs/STACK.md`)

Keep the existing microservices stack and extend incrementally. Every addition below is justified by a concrete gap identified in `docs/AUDIT.md`.

---

## 1. Backend Stack

| Layer | Current | Target / Addition | Justification |
| :--- | :--- | :--- | :--- |
| API Framework | FastAPI (async) | Keep | Already clean across gateway/auth/chat/agent |
| Validation | Pydantic v2 + `pydantic-settings` | Keep | Strongly typed schemas & env loading |
| Database | PostgreSQL 15 + SQLAlchemy 2 | **Add Alembic** | Replace `create_all()` + raw `ALTER TABLE` in `chat/app/main.py` |
| Queue / Pub-Sub | Redis | Keep + **use for rate limiting & background jobs** | Replace in-memory `_hits` dict in `rate_limit.py` |
| Agent Engine | LangGraph (`MemorySaver`) | **Add `langgraph-checkpoint-postgres` + `psycopg[binary]`** | Required for durable HITL approvals, rewind & time travel |
| Tools / MCP | `langchain-core` | **Add `mcp` SDK** | Wire existing `mcp/client.py` into tool loader |
| Sandbox | Local `shell=True` (default) | **Switch default to Docker (`backend/sandbox/Dockerfile`)** + container pool | Eliminate critical host shell execution risk |
| Streaming | SSE (`StreamingResponse`) | Keep SSE for agent events; **add WebSocket for terminal** | Low-overhead unidirectional events vs bidirectional PTY |
| Storage | MinIO / S3 (`boto3`) | Keep | Add `restore_snapshot()` alongside `save_snapshot()` |
| Vector DB | Qdrant | Keep | Reuse for Project Brain & semantic code index |
| Observability | JSON logs (`core/telemetry.py`) | **Add OpenTelemetry hooks (optional Langfuse exporter)** | Distributed traces across gateway → agent → tools |

## 2. Frontend Stack

| Layer | Current | Target / Addition | Justification |
| :--- | :--- | :--- | :--- |
| Framework | React 19 + Vite 7 (JSX) | Keep Vite/React; **gradual TypeScript migration** (`tsconfig.json` with `allowJs: true`) | Strict types for new features without rewriting existing JSX |
| Styling | TailwindCSS v4 | Keep | Already configured and consistent |
| State | Local `useState` in `Chat.jsx` | **Add Zustand** (for workspace/run/team state) | Decouple 619-line `Chat.jsx` |
| Code Editor | Plain `<pre>` | **Add `@monaco-editor/react`** | Proper syntax, diff editor, inline edits |
| Terminal | None | **Add `@xterm/xterm` + fit addon** | Interactive sandbox PTY over WebSocket |
| Animations | Framer Motion + Lenis | Keep | Already used on landing/UI |
| Testing | None | **Add Vitest + React Testing Library + Playwright** | Cover SSE parser, approval cards, live preview E2E |

## 3. Tooling & CI

- **Python:** `ruff` (lint + format), `mypy` (gradual typing on new modules), `pytest` + `pytest-asyncio`.
- **Frontend:** `eslint` (enforce in CI), `prettier`, `vitest`, `npm run build`.
- **Workflow:** GitHub Actions runs backend lint + pytest + evals and frontend lint + test + build on every PR. Pre-commit hooks optional via `pre-commit`.

---

## 4. Code Style Rules

- **Python:**
  - Fully typed function signatures; async-first for I/O.
  - Small focused modules; no god files. Docstrings on public functions.
  - **One tool = one file** under `backend/services/agent/app/tools/` exporting schema, `RISK_LEVEL`, and unit tests.
- **TypeScript / JS:**
  - Strict mode for all new `.ts`/`.tsx` files; no `any`.
  - Feature-based folders (`src/features/chat/`, `src/features/workspace/`, `src/features/team/`).
- **Git & Delivery:**
  - Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`).
  - Small PRs/commits per task in `task.md`. Every feature ships with tests and a brief docs note.

---

## 5. UI Style Guide

- **Aesthetic:** Dark-first developer tool (dense, calm, high-contrast neutral slate/zinc surfaces with restrained accent color).
- **Typography:** Inter/system sans for prose, monospace (`JetBrains Mono` / system mono) for code, tool names, paths, diffs, and token/cost readouts.
- **Design Tokens:** Define CSS custom properties in `frontend/src/index.css` for surfaces, borders, text hierarchy, status colors (`safe`/emerald, `mutating`/amber, `destructive`/rose), spacing, and radii.
- **Interaction Patterns:**
  - Keyboard-first (`Cmd/Ctrl+K` command palette, `Cmd/Ctrl+Enter` send, `Esc` stop run / close drawer).
  - Tool calls rendered as collapsible cards (`ToolCallCard`) with status badge, duration, risk tier, args, and expandable output.
  - Approval cards (`ApprovalCard`) show exact command or unified diff with **Approve / Reject / Allow for session**.
