# FRONTEND MASTER PROMPT: Agentra UI (Beyond Claude Code Web)

Paste this into Claude Code at the repo root. All backend tasks in `task.md` are done; this prompt turns them into a polished, cohesive frontend.

---

## ROLE

You are a senior frontend engineer and product designer. Build a production-grade web UI for **Agentra**, a multi-agent AI development platform. The UI must feel like a professional developer tool: fast, dense, calm, keyboard-first. It should clearly beat Claude Code Web on visibility into what the agents are doing.

## RULES

- Read the existing `frontend/` first. Extend it, do not rewrite working code.
- Stack: React + Vite, Tailwind, shadcn/ui, Zustand, TanStack Query, Monaco, xterm.js, Vitest + Testing Library, Playwright for 3 to 5 critical flows.
- Use targeted edits, never re-output whole files. Do not paste file contents into chat. Show only the first errors from `tsc`/lint output.
- One task at a time. Tick the checkbox in `frontend-task.md`, run `tsc --noEmit`, lint, tests, build, then commit (Conventional Commits).
- Ask before any destructive action or a change to API contracts.

---

## PHASE 1: AUDIT (read-only, write `docs/FRONTEND_AUDIT.md`)

- Route map, component tree, state flow (stores, queries, SSE/WebSocket handling).
- Which backend features already have UI and which have none. Check each: plan/todo (`plan.update`), approvals (`tool.approval_required`), streaming tool output (`tool.output`), diff viewer, file tree + Monaco, terminal, usage/cost meter, model selector, verification badges, agent team board, run timeline + branch compare, spec stepper, click-to-edit preview, deploy modal, project brain/memory, projects + `AGENTS.md`, GitHub connect, share/fork, marketplace, multiplayer, settings, API keys/teams.
- Problems: giant files, duplicated logic, missing loading/empty/error states, accessibility gaps, mobile breakage, slow renders, console errors, unused code.
- Mark each item ✅ done · 🟡 partial · ❌ missing · 🐞 broken.

## PHASE 2: DESIGN SYSTEM (write `docs/UI_SPEC.md`)

**Look and feel:** dark-first developer tool (light theme supported), dense layout, monospace for code/tool output, subtle borders, minimal shadows, one accent color. Smooth but quick motion (under 150ms), and respect `prefers-reduced-motion`.

**Tokens:** colors (bg/surface/border/text/accent/success/warn/danger), spacing scale, radius, type scale, z-index layers. Define them as CSS variables used by Tailwind.

**Core components** (build once, reuse everywhere): Button, IconButton, Input, Select, Tabs, Tooltip, Dialog, Drawer, Dropdown, Toast, Badge/Pill, Kbd, Skeleton, EmptyState, ErrorBoundary, ResizablePanels, CommandPalette.

**Every screen needs:** loading skeleton, empty state, error state with retry, and keyboard focus styles.

## PHASE 3: LAYOUT AND SCREENS

**App shell:** left sidebar (projects, sessions, search, settings), main workspace, right artifact pane. Resizable and collapsible panels. Mobile: bottom nav + slide-over drawers; chat stays usable at 360px width.

**Workspace (the main screen), tabbed right pane:** Preview · Files · Editor · Terminal · Diff · Team · Timeline.

**Chat panel**

- Streaming messages with markdown + code blocks (copy button, language label).
- **Plan card:** live checklist from `plan.update` (pending / running / done / failed).
- **Tool call cards:** collapsible, with name, args, status, duration, and live-streamed output (`tool.output` deltas, auto-scroll, truncation with "show more").
- **Approval card:** shows the command or diff, buttons Approve / Reject / Allow for session, with risk-level badge and keyboard shortcuts.
- **Verification badges:** pass/fail pills for tests, lint, typecheck, build, plus retry count, click to see evidence.
- Stop, steer (send a message mid-run), regenerate, edit-and-resend.
- Input dock: `/` slash commands and skills autocomplete, `@` file mentions, attachments, model selector, usage meter.

**Usage meter:** context fill %, tokens, run USD cost, budget cap warning at 80% and 100%.

**Diff viewer:** unified and split views, per-hunk accept/reject, syntax highlighting, "accept all", file list with +/- counts.

**Files + Editor:** virtualized file tree, Monaco with tabs, dirty indicator, save, diff-against-agent-version, read-only while the agent is editing that file.

**Terminal:** xterm.js over authenticated WebSocket, resize, reconnect with backoff, clear, copy.

**Live preview:** iframe with device sizes, reload, open in new tab. **Click-to-edit:** inspector overlay, click an element, show a small inline prompt box, send selector + source hint to the agent.

**Agent Team board:** Kanban (Backlog / Running / Blocked / Review / Done) with agent avatars, per-agent status, handoff arrows, blockers, and a per-agent chat drawer. Updates live.

**Run Timeline + Branch Compare:** scrubber over checkpoints, fork from any step, side-by-side compare of diff, cost, and verification results.

**Spec stepper:** Idea → PRD → Architecture → Tasks → Code → Tests, with approve/revise at each gate and `REQ-ID` traceability links.

**Project Brain:** list/search/edit/delete memories (decisions, preferences, lessons) and edit `AGENTS.md`.

**Other:** Deploy modal (preview URL, rollback), GitHub connect + repo clone, share/fork links, Marketplace (install/enable/disable plugins), multiplayer presence avatars + step comments, Settings (models, BYO keys, budgets, permissions rules, teams, API keys), Command Palette (`Cmd/Ctrl+K`).

**Keyboard shortcuts:** `Cmd/Ctrl+K` palette, `Esc` stop, `Cmd/Ctrl+Enter` send, `Cmd/Ctrl+B` toggle sidebar, `Cmd/Ctrl+J` toggle terminal, `?` shortcut help.

## PHASE 4: ARCHITECTURE

- Feature-based folders: `features/{chat,workspace,team,timeline,spec,brain,settings,marketplace}/` plus `components/ui/`, `lib/`, `stores/`, `types/`.
- One typed API client; shared types for `Message`, `Run`, `ToolCall`, `PlanStep`, `Approval`, `Verification`, `TeamTask`, `Checkpoint`, `Memory`. Generate from the OpenAPI schema if the backend exposes one.
- One SSE/WebSocket layer with typed event handlers, automatic reconnect, and backpressure (batch rapid deltas with `requestAnimationFrame`).
- Zustand for UI/session state, TanStack Query for server data. No prop drilling beyond 2 levels.
- Split large files (over about 300 lines). Lazy-load heavy parts (Monaco, xterm, diff viewer) with `React.lazy`.

## PHASE 5: QUALITY

- **Performance:** virtualize long message lists and file trees; memoize message rows; no re-render of the whole chat per streamed token; Lighthouse performance 90 or higher on the main route.
- **Accessibility:** WCAG AA contrast, full keyboard navigation, ARIA roles/live regions for streaming and approvals, focus trapping in dialogs.
- **Security:** sanitize rendered markdown/HTML, sandbox the preview iframe, never store tokens in `localStorage` if httpOnly cookies are available, never log secrets.
- **Tests:** Vitest for stores, event parsing, diff hunks, and key components; Playwright for send-message, approve-tool, accept-diff, and fork-run flows.
- **Observability:** error boundary reporting and a small client-side debug panel (hidden behind a flag).

## PHASE 6: WRITE `frontend-task.md`

Use this format, ordered by dependency (design system first, then the chat core, then the workspace panes, then the differentiators):

```
# Agentra Frontend Tasks
## Legend: P0/P1/P2 · S/M/L
## Milestone A: Foundation (tokens, UI kit, app shell, API client, event layer)
## Milestone B: Chat core (messages, plan, tool cards, approvals, input dock, usage meter)
## Milestone C: Workspace (files, Monaco, diff viewer, terminal, preview)
## Milestone D: Differentiators (team board, timeline/branches, verification, spec stepper, click-to-edit, brain)
## Milestone E: Platform (settings, marketplace, GitHub, share/fork, multiplayer, deploy)
## Milestone F: Polish (a11y, performance, mobile, tests, docs)
- [ ] F1 (P0, M) Title
  - Why / Files / Acceptance criteria / Tests / Depends on
```

Include a Definition of Done and a "Risks & Open Questions" section.

## OUTPUT NOW

Do Phases 1 to 4 and write `docs/FRONTEND_AUDIT.md`, `docs/UI_SPEC.md`, and `frontend-task.md`. Print a summary table (area · status · priority) and the open questions, then wait for my approval before building.
