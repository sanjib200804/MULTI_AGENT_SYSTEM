# Agentra Frontend Tasks

## Legend: P0/P1/P2 · S/M/L

---

## Milestone A: Foundation (tokens, UI kit, app shell, API client, event layer)

- [x] A1 (P0, M) Core Stack & Testing Setup (Pure JS)
  - Why: Add state management, server-data caching, and unit/component testing in pure JS/JSX.
  - Files: `frontend/package.json`, `frontend/vitest.config.js`
  - Acceptance criteria: `zustand`, `@tanstack/react-query`, `vitest`, `@testing-library/react` installed; `npm run lint` passes.
  - Tests: Sample Vitest unit test runs and passes.
  - Depends on: None

- [x] A2 (P0, M) Design Tokens & Core UI Kit
  - Why: Establish dark-first developer aesthetic and reusable accessible primitives.
  - Files: `frontend/src/index.css`, `frontend/src/components/ui/*`
  - Acceptance criteria: CSS variables for bg/surface/border/text/accent/success/warn/danger; `Button`, `IconButton`, `Input`, `Select`, `Tabs`, `Tooltip`, `Dialog`, `Drawer`, `Dropdown`, `Toast`, `Badge`, `Kbd`, `Skeleton`, `EmptyState`, `ErrorBoundary`, `ResizablePanels`, `CommandPalette`.
  - Tests: Component render & keyboard focus tests in Vitest.
  - Depends on: A1

- [x] A3 (P0, M) API Client, JSDoc Models & SSE/WebSocket Event Layer
  - Why: Replace ad-hoc `axios`/`fetch` calls and add `requestAnimationFrame` delta batching + reconnect.
  - Files: `frontend/src/types/models.js`, `frontend/src/lib/api.js`, `frontend/src/lib/stream.js`, `frontend/src/stores/*`
  - Acceptance criteria: JSDoc-documented models (`Message`, `Run`, `ToolCall`, `PlanStep`, `Approval`, `Verification`, `TeamTask`, `Checkpoint`, `Memory`); SSE parser batches rapid deltas via `rAF`; WebSocket reconnects with exponential backoff.
  - Tests: Vitest tests for SSE event parsing and Zustand store updates.
  - Depends on: A1

- [x] A4 (P0, M) App Shell, Routes, Auth Guard & Global Shortcuts
  - Why: Add workspace/platform routes with auth guard, `/dashboard` redirect, 3-pane shell, and global shortcuts.
  - Files: `frontend/src/App.jsx`, `frontend/src/components/RequireAuth.jsx`, `frontend/src/features/workspace/AppShell.jsx`, `frontend/src/lib/shortcuts.js`
  - Acceptance criteria: Routes `/`, `/p/:projectId`, `/c/:conversationId`, `/settings`, `/marketplace`, `/share/:id` with auth guard and `/dashboard` redirect; collapsible/resizable sidebar & right pane; mobile bottom nav + drawers usable at 360px; shortcuts `Cmd/Ctrl+K`, `Esc`, `Cmd/Ctrl+B`, `Cmd/Ctrl+J`, `?` working; `SnowfallBackground` & `LenisScroll` isolated to marketing routes.
  - Subtasks (extract out of `Chat.jsx` piece by piece, one commit per extraction, behavior unchanged):
    - [x] A4.1 Extract UI/panel/navigation state from `Chat.jsx` into `useAppStore.js`
    - [x] A4.2 Extract SSE streaming & abort/steer logic from `Chat.jsx` into `useAgentStream.js` hook
    - [x] A4.3 Extract conversation/message CRUD from `Chat.jsx` into TanStack Query hooks
  - Tests: Route & auth guard tests, shortcut trigger tests.
  - Depends on: A2, A3

---

## Milestone B: Chat Core (messages, plan, tool cards, approvals, input dock, usage meter)

- [x] B1 (P0, L) Virtualized Streaming Message List & Markdown
  - Why: Prevent full-chat re-renders per token and support long sessions smoothly.
  - Files: `frontend/src/features/chat/MessageList.tsx`, `frontend/src/features/chat/MessageRow.tsx`
  - Acceptance criteria: Virtualized list, memoized rows, sanitized markdown/HTML, code blocks with language label + copy button, ARIA live region.
  - Tests: Vitest render & copy-button tests.
  - Depends on: A3, A4

- [x] B2 (P0, M) Plan Card, Tool Call Cards & Verification Badges
  - Why: Give developers full visibility into agent execution, tool output, and verification.
  - Files: `frontend/src/features/chat/PlanCard.tsx`, `frontend/src/features/chat/ToolCallCard.tsx`, `frontend/src/features/chat/VerificationBadge.tsx`
  - Acceptance criteria: Live `plan.update` checklist; collapsible tool cards with live `tool.output` auto-scroll & truncation; verification pills (`tests`, `lint`, `typecheck`, `build`) with retry count & evidence drawer.
  - Tests: Vitest tests for status transitions and truncation toggle.
  - Depends on: B1

- [x] B3 (P0, M) Approval Card & Run Controls
  - Why: Safe human-in-the-loop gating for commands/diffs plus mid-run steering.
  - Files: `frontend/src/features/chat/ApprovalCard.tsx`, `frontend/src/features/chat/RunControls.tsx`
  - Acceptance criteria: Shows command/diff, risk badge, Approve / Reject / Allow for session, keyboard shortcuts; Stop (`Esc`), steer mid-run, regenerate, edit-and-resend.
  - Tests: Vitest tests for approval actions; Playwright `approve-tool` flow.
  - Depends on: B1

- [x] B4 (P0, M) Input Dock, Model Selector & Usage Meter
  - Why: Keyboard-first prompting with `/` commands, `@` mentions, and budget visibility.
  - Files: `frontend/src/features/chat/ChatInputDock.tsx`, `frontend/src/features/chat/ModelSelector.tsx`, `frontend/src/features/chat/UsageMeter.tsx`
  - Acceptance criteria: `/` slash command & skill autocomplete, `@` file mentions, attachments, model selector, usage meter with 80% warn & 100% cap alert.
  - Tests: Vitest tests for autocomplete & budget threshold states.
  - Depends on: A3, B1

---

## Milestone C: Workspace (files, Monaco, diff viewer, terminal, preview)

- [x] C1 (P0, L) Virtualized File Tree & Lazy-Loaded Monaco Editor
  - Why: Replace textarea stub with real multi-tab code editing.
  - Files: `frontend/src/features/workspace/FileTree.tsx`, `frontend/src/features/workspace/CodeEditor.tsx`
  - Acceptance criteria: Virtualized file tree, lazy-loaded `@monaco-editor/react` with tabs, dirty indicator, save, diff-against-agent-version, read-only lock while agent edits.
  - Tests: Vitest tests for tab state & dirty tracking.
  - Depends on: A4

- [x] C2 (P0, M) Unified/Split Diff Viewer with Per-Hunk Accept/Reject
  - Why: Let developers review and selectively accept agent-generated changes.
  - Files: `frontend/src/features/workspace/DiffViewer.tsx`
  - Acceptance criteria: Lazy-loaded, unified & split views, syntax highlighting, file list with `+/-` counts, per-hunk accept/reject, "Accept all".
  - Tests: Vitest tests for hunk parsing; Playwright `accept-diff` flow.
  - Depends on: C1

- [x] C3 (P1, M) xterm.js WebSocket Terminal
  - Why: Replace terminal stub with real interactive shell.
  - Files: `frontend/src/features/workspace/TerminalPane.tsx`
  - Acceptance criteria: Lazy-loaded `@xterm/xterm`, authenticated WebSocket, resize, reconnect with backoff, clear, copy.
  - Tests: Vitest tests for WebSocket reconnect logic.
  - Depends on: A4

- [x] C4 (P1, M) Sandboxed Live Preview & Click-to-Edit Inspector
  - Why: Visual preview with device presets and direct element-to-prompt editing.
  - Files: `frontend/src/features/workspace/PreviewPane.tsx`, `frontend/src/features/workspace/previewInspector.ts`
  - Acceptance criteria: Sandboxed iframe, device size toggles, reload, open in new tab; inspector overlay sends selector + source hint to agent.
  - Tests: Vitest tests for inspector message passing.
  - Depends on: A4

---

## Milestone D: Differentiators (team board, timeline/branches, spec stepper, brain)

- [x] D1 (P1, L) Agent Team Kanban Board & Per-Agent Chat Drawer
  - Why: Visualize multi-agent coordination, handoffs, and blockers live.
  - Files: `frontend/src/features/team/TeamBoard.tsx`, `frontend/src/features/team/AgentDrawer.tsx`
  - Acceptance criteria: Kanban (`Backlog` / `Running` / `Blocked` / `Review` / `Done`), avatars, handoff arrows, blockers, per-agent chat drawer.
  - Tests: Vitest tests for live task status updates.
  - Depends on: A4, B1

- [x] D2 (P1, M) Run Timeline & Branch Compare
  - Why: Time-travel debugging and side-by-side run comparison.
  - Files: `frontend/src/features/timeline/RunTimeline.tsx`, `frontend/src/features/timeline/BranchCompare.tsx`
  - Acceptance criteria: Checkpoint scrubber, fork from any step, side-by-side diff, cost, and verification comparison.
  - Tests: Playwright `fork-run` flow.
  - Depends on: A4, C2

- [x] D3 (P1, M) Spec Stepper (`Idea → Tests`)
  - Why: Structured spec-driven workflow with `REQ-ID` traceability.
  - Files: `frontend/src/features/spec/SpecStepper.tsx`
  - Acceptance criteria: 6-stage stepper (`Idea` → `PRD` → `Architecture` → `Tasks` → `Code` → `Tests`), approve/revise gates, `REQ-ID` links.
  - Tests: Vitest tests for gate transitions.
  - Depends on: A4

- [x] D4 (P2, M) Project Brain & `AGENTS.md` Editor
  - Why: Persistent project memory and agent instructions management.
  - Files: `frontend/src/features/brain/ProjectBrain.tsx`, `frontend/src/features/brain/AgentsMdEditor.tsx`
  - Acceptance criteria: List/search/edit/delete memories (decisions, preferences, lessons); edit & save `AGENTS.md`.
  - Tests: Vitest tests for memory filtering & CRUD.
  - Depends on: A4

---

## Milestone E: Platform (settings, marketplace, GitHub, share/fork, multiplayer, deploy)

- [x] E1 (P1, M) Settings (Models, BYO Keys, Budgets, Permissions, Teams, API Keys)
  - Why: Centralize workspace & account configuration.
  - Files: `frontend/src/features/settings/SettingsPage.tsx`
  - Acceptance criteria: Tabbed settings for models, BYO keys, budget caps, permission rules, teams, API keys.
  - Tests: Vitest form validation tests.
  - Depends on: A2, A3

- [x] E2 (P2, M) Deploy Modal & GitHub Connect
  - Why: One-click preview/deploy and repo cloning.
  - Files: `frontend/src/features/workspace/DeployModal.tsx`, `frontend/src/features/workspace/GitHubConnect.tsx`
  - Acceptance criteria: Deploy modal with preview URL & rollback; GitHub OAuth connect & repo clone.
  - Tests: Vitest modal state tests.
  - Depends on: A4

- [x] E3 (P2, M) Marketplace, Share/Fork & Multiplayer Presence
  - Why: Extensibility and collaborative sessions.
  - Files: `frontend/src/features/marketplace/MarketplacePage.tsx`, `frontend/src/features/chat/ShareModal.tsx`, `frontend/src/features/chat/PresenceBar.tsx`
  - Acceptance criteria: Plugin install/enable/disable; share/fork links; presence avatars + step comments.
  - Tests: Vitest tests for plugin toggle & share link copy.
  - Depends on: A4

---

## Milestone F: Polish (a11y, performance, mobile, tests, docs)

- [x] F1 (P0, M) Accessibility, Security & Performance Pass
  - Why: Meet WCAG AA, sanitize outputs, and hit Lighthouse Performance ≥ 90.
  - Files: `frontend/src/**/*`
  - Acceptance criteria: WCAG AA contrast, focus trapping, ARIA live regions, sanitized markdown, sandboxed preview iframe, Lighthouse ≥ 90.
  - Tests: Playwright E2E suite (`send-message`, `approve-tool`, `accept-diff`, `fork-run`) + `npm run lint` + `npm run build`.
  - Depends on: A–E

---

## Definition of Done
- `npm run lint` passes with 0 errors.
- Vitest unit/component tests pass.
- Playwright E2E tests pass for `send-message`, `approve-tool`, `accept-diff`, and `fork-run`.
- `npm run build` succeeds cleanly.
- Every screen has loading skeleton, empty state, error state with retry, and keyboard focus styles.

## Risks & Open Questions
1. **Auth Token Storage:** `AuthContext.jsx` currently uses Firebase + `/api/auth/me`. Confirm whether `httpOnly` cookies are already enforced for all API & WebSocket endpoints.
2. **Heavy Dependencies:** Installing `@monaco-editor/react`, `@xterm/xterm`, `zustand`, `@tanstack/react-query`, `vitest`, and `@playwright/test` will increase `node_modules` size—confirm if any package is restricted.
