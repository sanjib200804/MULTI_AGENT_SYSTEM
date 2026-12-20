# Beyond Claude Code: Agentra Differentiators (`docs/BEYOND.md`)

Matching Claude Code Web is the floor. This document defines concrete designs (data model, agent graph changes, UI) for the 13 differentiators plus 4 original ideas tailored to Agentra's multi-agent microservices architecture, ranked by **impact vs effort**.

---

## Ranking Matrix (Impact vs Effort)

| Rank | Differentiator | Existing State | Impact | Effort | Sequence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Verification-First Loop** | 🟡 Prompt instruction only | Very High | M | Right after Milestone 2 |
| 2 | **Visible Agent Team** (org on git worktrees) | 🟡 `delegate_task` stub | Very High | L | Right after Milestone 2 (phased) |
| 3 | **Cost-Aware Model Router** | 🟡 Single provider helper | High | S | Milestone 3/4 |
| 4 | **Agent Firewall** (policy-as-code + redaction) | 🟡 Risk map only | Very High | M | Milestone 4 |
| 5 | **Built-in Evals** (SWE-bench-style + regression) | 🟡 3 micro-benches | High | M | Milestone 7 |
| 6 | **Time Travel & Branching** | ❌ Missing | High | M | Milestone 8 |
| 7 | **Spec-Driven Flow** (idea → PRD → arch → tasks → code) | ❌ Missing | High | M | Milestone 8 |
| 8 | **Click-to-Edit Preview** | ❌ Missing | High | M | Milestone 8 |
| 9 | **Long-Term Project Brain** (KG + vector memory) | 🟡 Qdrant PDF RAG only | High | L | Milestone 8 |
| 10 | **One-Click Ship** (branch previews + deploy) | ❌ Missing | Medium-High | M | Milestone 8 |
| 11 | **Autonomous Background Work** (issue→PR, cron) | ❌ Missing | Medium-High | L | Milestone 8 |
| 12 | **Multiplayer** (shared sessions, comments) | ❌ Missing | Medium | L | Milestone 8 |
| 13 | **Extensibility Marketplace** (plugins, SDK) | 🟡 `mcp/client.py` unwired | Medium | L | Milestone 8 |

---

## Core Differentiator Designs

### 1. Verification-First Loop
- **Concept:** The agent cannot emit a final "done" response without attached verification proof (tests, lint, typecheck, build, and optional Playwright preview check) passing in a bounded self-heal loop (max 3 repair attempts).
- **Data Model (`chat` service):** Extend `agent_runs` with `verification_status` (`pending | passed | failed | skipped`), `verification_evidence` (JSONB list of `{ check, command, exit_code, stdout_tail, screenshot_key }`).
- **Agent Graph (`workflows/react_graph.py`):** Add a `verifier` node between `model` (when no tool calls remain) and `END`. Runs project-detected checks (`pytest`, `npm run lint`, `npm run build`, Playwright smoke test if web app). If any fail and `repair_attempts < 3`, injects concise failure summary as a `ToolMessage` and routes back to `model`.
- **UI:** Verification badge + expandable evidence strip at the bottom of the assistant turn showing pass/fail pills and screenshot thumbnails.

### 2. Visible Agent Team
- **Concept:** Real org of specialists (`pm`, `architect`, `backend`, `frontend`, `tester`, `reviewer`, `devops`), each running a tool-capable ReAct loop in its own isolated `git worktree`, collaborating on a shared task board.
- **Data Model:**
  - `team_runs` (`id`, `conversation_id`, `pm_run_id`, `status`)
  - `team_tasks` (`id`, `team_run_id`, `assignee_role`, `title`, `status`, `branch`, `worktree_path`, `depends_on_ids`, `blocker_note`)
  - `team_messages` (`id`, `team_run_id`, `from_role`, `to_role`, `content`, `created_at`)
- **Agent Graph:** `pm` supervisor node decomposes prompt into `team_tasks` DAG → dispatches independent tasks in parallel via LangGraph `Send` → each worker runs on its own git worktree → `reviewer` checks diffs & verification evidence → merge step resolves conflicts or escalates to user.
- **UI:** Live Kanban/swimlane board drawer alongside chat showing each agent's status, current file/tool, handoffs, blockers, and a per-agent chat tab.

### 3. Spec-Driven Flow
- **Concept:** Gated pipeline `Idea → PRD → Architecture → Task Graph → Code → Tests` with requirement IDs (`REQ-1`, `REQ-2`) linked to commits/diffs/tests.
- **Data Model:** `specs` (`id`, `project_id`, `stage`, `content_md`, `approved_at`, `approved_by`), `spec_links` (`spec_id`, `req_id`, `file_path`, `test_name`).
- **Agent Graph:** Explicit gate nodes using LangGraph `interrupt()` between stages until the user approves/edits each artifact.
- **UI:** Stepper bar in header (`PRD → Arch → Tasks → Build → Verify`) with approve/edit buttons and traceability badges on diffs.

### 4. Click-to-Edit Preview
- **Concept:** User clicks any DOM element in the live preview iframe; injected lightweight inspector script captures selector, text snippet, and React/source-map hint (`data-source="src/..."` or Vite transform plugin) and pre-fills chat context.
- **Data Model:** Element selection payload `{ selector, tag, text, bounding_box, source_file, source_line }` attached to message metadata.
- **Agent Graph:** `context_builder` prepends the selected element metadata so the agent jumps directly to `read_file`/`edit_file` on the right component.
- **UI:** Crosshair toggle in `ArtifactPane` preview toolbar; clicking highlights element and opens inline prompt popover.

### 5. Time Travel & Branching
- **Concept:** Every LangGraph checkpoint is durable in Postgres. Users can scrub to any step, replay events, fork a new branch (`thread_id`), run two approaches in parallel, and compare diffs/cost/test results side by side.
- **Data Model:** `session_branches` (`id`, `parent_conversation_id`, `fork_checkpoint_id`, `label`, `summary_metrics_json`).
- **Agent Graph:** Uses `AsyncPostgresSaver` checkpoint IDs for `fork` and `replay` invocations.
- **UI:** Timeline scrubber on run view + "Fork from here" action on any message/step + side-by-side compare modal (Diff / Cost / Pass Rate).

### 6. Long-Term Project Brain
- **Concept:** Hybrid memory per `project_id`: vector store (Qdrant) for code/docs/past sessions + structured lesson table capturing decisions, user preferences, and past failure→fix pairs.
- **Data Model:** `project_memories` (`id`, `project_id`, `kind: decision|preference|lesson|convention`, `content`, `source_run_id`, `confidence`, `created_at`).
- **Agent Graph:** Post-run reflection node extracts durable lessons from failures/corrections and persists them; `context_builder` retrieves top-k relevant memories alongside `AGENTRA.md`.
- **UI:** Project Brain tab to inspect, pin, edit, or delete learned memories.

### 7. Cost-Aware Model Router
- **Concept:** Route steps by complexity & budget (`cheap/fast` for summaries/edits/search, `strong` for planning/architecture/review). Support BYO API keys (encrypted) and local models (Ollama/vLLM via `OPENAI_BASE_URL`).
- **Data Model:** `user_model_configs` (`user_id`, `provider`, `encrypted_api_key`, `base_url`, `role_map_json`, `budget_usd_per_run`).
- **Agent Graph:** Replace `get_llm_model(agent)` ignore-arg behavior with `route_model(role, task_complexity, budget_remaining)` returning model + cost rates per 1M tokens.
- **UI:** Live cost counter, estimated remaining cost, budget cap slider, and role-to-model matrix in Settings.

### 8. Agent Firewall
- **Concept:** Policy-as-code layer sitting between every agent tool call and execution: allow/ask/deny rules by tool + path glob + command pattern + egress domain, secret redaction on outputs, prompt-injection scanning on untrusted web/file content, and immutable audit log.
- **Data Model:** `firewall_policies` (`id`, `project_id`, `rules_yaml`, `updated_at`), `audit_logs` (`id`, `run_id`, `user_id`, `tool_name`, `decision`, `reason`, `redacted_count`, `injection_score`, `created_at`).
- **Agent Graph:** Dedicated `firewall_gate` node executed before `tools` (and output filter on `ToolMessage`).
- **UI:** Policy editor + Security/Audit log view showing blocked actions, redactions, and injection alerts.

### 9. Autonomous Background Work
- **Concept:** Triggered or scheduled agents (GitHub webhook issue→PR, PR review bot, cron dependency/flaky-test fixer).
- **Data Model:** `background_jobs` (`id`, `project_id`, `trigger_type: webhook|cron|manual`, `cron_expr`, `prompt`, `status`, `last_run_id`).
- **Architecture:** Redis queue + worker process reusing the headless `react_graph` runner and GitHub PR tools.

### 10. Multiplayer
- **Concept:** Real-time shared sessions via Redis pub/sub + WebSocket, comments pinned to agent steps, and team-level shared `AGENTRA.md` and firewall policies.
- **Data Model:** `workspaces`, `workspace_members`, `step_comments`.

### 11. One-Click Ship
- **Concept:** Push branch & trigger preview deployment (Vercel / Render / Docker Compose target) directly from a verified run, with one-click rollback to prior deployment SHA.
- **Data Model:** `deployments` (`id`, `project_id`, `run_id`, `provider`, `url`, `commit_sha`, `status`).

### 12. Extensibility & Headless SDK
- **Concept:** Plugin manifest for MCP servers, skills, slash commands, and custom agent roles + REST/SSE API key auth & lightweight Python/TS SDK.
- **Data Model:** `plugins` (`id`, `name`, `manifest_json`, `enabled`), `api_keys`.

### 13. Built-in Evals
- **Concept:** Versioned task suite (coding bugfixes, feature edits, RAG accuracy, doc gen) executed automatically against any model/prompt change, reporting pass rate, cost, latency, and tool efficiency.
- **Data Model:** `eval_runs` (`id`, `commit_sha`, `model`, `pass_rate`, `avg_cost_usd`, `p95_ttft_ms`, `results_json`).

---

## 4 Original Ideas Tailored to Agentra

1. **Failure-to-Test Crystallizer:** Whenever the self-heal verification loop catches and fixes a bug, Agentra automatically generates a minimal regression test for that exact failure and offers to commit it with the fix — turning every agent mistake into permanent repo safety.
2. **Artifact-to-App Promotion:** Agentra already generates PDFs, PPTs, images, and HTML sites. Add one-click promotion from a single-file `ArtifactPane` prototype into a full sandboxed git workspace with build, tests, and deploy pipeline — bridging creative ideation and production engineering.
3. **Parallel Speculative Runs ("Arena Mode"):** Because Agentra supports multiple providers (OpenAI, Groq, Mistral, Gemini, local), let users trigger 2 cheap/fast models or 2 architectural approaches on the same task inside separate git worktrees, auto-score both with the Verification-First loop, and pick the winner with one click.
4. **Budget-Aware Delegation Guard:** When the PM supervisor delegates to sub-agents, enforce a token/USD envelope per sub-task. If a sub-agent burns 80% of its budget without passing verification, auto-escalate to the PM with a compact status report instead of looping silently.
