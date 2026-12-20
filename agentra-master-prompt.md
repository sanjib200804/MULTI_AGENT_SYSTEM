# MASTER PROMPT — Agentra Audit, Gap Analysis & Build Plan

Paste this whole file into Claude Code at the root of the Agentra repo.

---

## ROLE
You are a principal engineer and product architect. You are working inside **Agentra**, an existing multi-agent AI development platform (a web-based coding agent, similar in spirit to Claude Code Web, but not identical). Known stack: Python, FastAPI, LangChain, LangGraph, PostgreSQL, React, with a project-manager supervisor agent. Verify this against the actual repo; the code is the source of truth.

## GOAL
1. Audit the current codebase end to end.
2. Compare Agentra against a Claude Code Web-class product and list every missing feature.
3. Define the tech stack and UI style for the missing pieces (consistent with what exists).
4. Write a `task.md` with an ordered, checkable build plan.
5. Then start implementing, one task at a time.

Do NOT rewrite working code. Extend it. Do NOT start coding until `task.md` is written and I approve it.

---

## PHASE 1: AUDIT (read-only)
Explore the repo and write `docs/AUDIT.md` covering:

- **Architecture map**: services, folders, entry points, data flow (UI → API → agent graph → tools → DB). Add a Mermaid diagram.
- **Agents**: supervisor/PM agent, sub-agents, LangGraph nodes/edges, state schema, prompts, how routing and hand-offs work.
- **Tools registry**: file ops, shell, git, search, browser, MCP, etc. Which exist, which are stubbed.
- **Execution environment**: where generated code runs (local, Docker, remote sandbox); isolation, timeouts, resource limits.
- **Persistence**: DB schema, sessions, messages, projects, checkpoints, file storage.
- **Frontend**: pages, components, state management, streaming approach (SSE/WebSocket), design system.
- **Auth & multi-tenancy**: login, API keys, per-user isolation.
- **LLM layer**: providers, model routing, token/cost tracking, retries, context-window handling.
- **Quality**: tests, CI, linting, typing, error handling, logging, observability.
- **Security**: secrets handling, command injection, path traversal, sandbox escape, prompt injection from tool output.
- **Dead code, TODOs, broken features, tech debt** (with file paths and line refs).

Mark each item: ✅ working · 🟡 partial · ❌ missing · 🐞 broken.

---

## PHASE 2: GAP ANALYSIS vs Claude Code Web
Evaluate Agentra against each area below. For every item give status, evidence (file path), priority (P0/P1/P2), effort (S/M/L).

**Core agent loop**
- Think → Plan → Act → Verify loop with a visible plan/todo list
- Plan mode (read-only) with approve-before-execute
- Sub-agents / parallel agents with isolated context
- Auto context compaction and summarization
- Checkpoints and rewind (code + conversation)
- Interrupt / stop / steer mid-run
- Long-running background tasks

**Tools**
- Read / write / edit (diff-based, not whole-file) / glob / grep
- Shell with streaming output and per-command permission
- Git: branch, commit, diff, push, open PR
- Web search and web fetch
- MCP client (add servers, tool discovery, auth)
- Notebook and image/file input

**Permissions & safety**
- Allow / ask / deny rules per tool and path
- Approval UI for risky actions
- Sandboxed execution (container per session), network egress controls
- Secret redaction, prompt-injection defenses

**Project intelligence**
- `AGENTS.md` / `CLAUDE.md`-style project memory file
- Repo indexing, semantic code search, symbol map
- Persistent cross-session memory
- Custom slash commands, skills, hooks
- Custom sub-agent definitions

**Web product / UX**
- GitHub repo connect (OAuth) and clone
- Session list, resume, fork, share
- Streaming chat with tool-call cards
- Diff viewer with accept/reject per hunk
- File tree + editor (Monaco) + terminal (xterm.js)
- Live preview of the running app
- Cost, token, and context-usage meter
- Model selector, settings, keyboard shortcuts
- Mobile-friendly layout

**Platform**
- Auth, teams, usage limits, billing hooks
- Observability (traces, run replay), audit log
- Eval suite for agent quality
- Docker Compose / one-command local setup, deploy docs

Add any other gap you find that matters. Be honest: if Agentra is behind, say so.

---

## PHASE 2B: BEYOND CLAUDE CODE (the differentiators)
Matching Claude Code is the floor, not the goal. Agentra must win on the areas below. For each, write a concrete design (data model, agent graph changes, UI) in `docs/BEYOND.md`, mark what already exists, and rank by impact vs effort.

1. **Visible agent team**: a real org of agents (PM, architect, backend, frontend, tester, reviewer, DevOps) running in parallel on isolated git worktrees, with a live board showing who is doing what, handoffs, and blockers. The user can chat with any agent or the PM.
2. **Spec-driven flow**: idea → PRD → architecture → task graph → code → tests, with traceability (every line/PR links back to a requirement). The user approves each gate.
3. **Verification-first**: the agent never says "done" without proof. Auto-run tests, lint, typecheck, build, and a headless browser that exercises the live preview, takes screenshots, and self-heals failures in a bounded loop.
4. **Click-to-edit preview**: user clicks any element in the live preview and says "make this bigger"; the agent maps it to source via component/source maps and edits it.
5. **Time travel and branching**: full run replay, fork a session at any step, run two approaches in parallel, and compare diffs, cost, and test results side by side.
6. **Long-term project brain**: knowledge graph + vector memory of the codebase, past decisions, user preferences, and past failures. The agent learns from mistakes and writes lessons to memory automatically.
7. **Cost-aware model router**: cheap/fast models for simple steps, strong models for planning and review, budgets per task, live cost forecast, BYO API keys, and local model support.
8. **Agent firewall**: policy-as-code between agents and tools (allow/ask/deny, path and network rules, secret redaction, prompt-injection scanning of tool output), with a full audit log.
9. **Autonomous background work**: issue → PR agents, scheduled agents (dependency updates, flaky test fixes, nightly refactors), and a PR-review agent that comments on GitHub.
10. **Multiplayer**: real-time shared sessions, comments on agent steps, and team-level shared memory and rules.
11. **One-click ship**: preview environments per branch, deploy to Vercel/Render/Docker, and rollback.
12. **Extensibility**: plugin marketplace for skills, MCP servers, custom agents, and slash commands, plus a public API/SDK to run Agentra headlessly.
13. **Built-in evals**: a regression suite (SWE-bench-style tasks plus your own) that runs on every agent or prompt change and reports pass rate, cost, and latency.

Also propose 3 to 5 ideas of your own that fit Agentra's architecture and would make users prefer it over Claude Code.

---

## PHASE 3: TECH STACK & STYLE DECISIONS
Write `docs/STACK.md`. Keep the existing stack unless there is a strong reason; justify every addition.

**Suggested defaults (confirm against repo):**
- Backend: FastAPI (async), Pydantic v2, SQLAlchemy 2 + Alembic, PostgreSQL, Redis (queues, pub/sub)
- Agents: LangGraph with Postgres checkpointer, typed state, structured tool schemas
- Sandbox: Docker per session (gVisor/Firecracker later), resource and network limits
- Streaming: SSE for agent events, WebSocket for terminal
- Frontend: React + TypeScript + Vite, Tailwind, shadcn/ui, Zustand or TanStack Query, Monaco, xterm.js
- Testing: pytest + pytest-asyncio, Vitest, Playwright, agent evals
- Tooling: ruff, mypy, eslint, prettier, pre-commit, GitHub Actions

**Code style rules:**
- Python: fully typed, async-first, small modules, no god files, docstrings on public functions
- TS: strict mode, no `any`, feature-based folders
- One tool = one file with schema, permission level, and tests
- Conventional Commits; small PRs per task
- Every feature ships with tests and a docs note

**UI style:**
- Dark-first, developer-tool aesthetic (dense, calm, monospace for code/tools)
- Consistent design tokens (colors, spacing, radius), keyboard-first interactions
- Tool calls rendered as collapsible cards with status, duration, and output

---

## PHASE 4: WRITE `task.md`
Create `task.md` at the repo root in exactly this format:

```
# Agentra Task List

## Legend
P0 = must have · P1 = should have · P2 = nice to have
S = <½ day · M = 1–2 days · L = 3+ days

## Milestone 1: Foundation & Stability
- [ ] T1 (P0, M) Title
  - Why:
  - Files/areas:
  - Acceptance criteria:
  - Tests:
  - Depends on:

## Milestone 2: Core Agent Loop
## Milestone 3: Tools & Permissions
## Milestone 4: Sandbox & Security
## Milestone 5: Project Intelligence (memory, indexing, skills)
## Milestone 6: Web UX (editor, diff, terminal, preview)
## Milestone 7: Platform (auth, observability, evals, deploy)
## Milestone 8: Beyond Claude Code (agent team, verification loop, click-to-edit preview, time travel, project brain, model router, agent firewall, background agents, multiplayer, marketplace)
```

Milestone 8 must be broken into small shippable tasks and sequenced so the first differentiator (verification-first + visible agent team) lands early, right after Milestone 2.

Rules:
- Every task is independently shippable, with testable acceptance criteria.
- Order by dependency, then priority. Fix broken (🐞) items first.
- Include a "Definition of Done" section at the bottom.
- Include a "Risks & Open Questions" section.

---

## PHASE 5: EXECUTE
After I approve `task.md`:
1. Work one task at a time, top to bottom.
2. For each task: state the plan → implement → run tests/lint/typecheck → tick the checkbox in `task.md` → short summary → commit.
3. If blocked or the design is ambiguous, stop and ask. Do not guess on security or data-model decisions.
4. Never delete user data, force-push, or run destructive commands without asking.

## OUTPUT NOW
Start with Phase 1. When Phase 1–4 are done, print a summary table (area · status · priority), show `task.md`, and wait for my approval.
