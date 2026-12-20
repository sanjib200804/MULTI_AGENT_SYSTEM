# Agentra Frontend Audit

**Date:** 2026-12-20  
**Scope:** `frontend/src/` (React 19 + Vite 7 + Tailwind CSS v4 + React Router 7)

---

## 1. Route Map

Defined in `frontend/src/App.jsx`:
- `/` → `pages/Home.jsx` (Marketing landing page)
- `/features` → `pages/Home.jsx`
- `/pricing` → `pages/Home.jsx`
- `/contact` → `pages/Home.jsx`
- `/dashboard` → `pages/Chat.jsx` (Main Agentra workspace)

**Gaps:** No dedicated routes for `/settings`, `/marketplace`, `/share/:id`, `/projects/:id`, or `/login` (auth is currently a modal).

---

## 2. Component Tree & Architecture

- **Root (`App.jsx`):** `SnowfallBackground`, `LenisScroll`, `AuthModal`, `NavBar`, `ErrorBoundary` wrapping `<Routes>`.
- **Auth & Theme:** `context/AuthContext.jsx` (Firebase + `/api/auth/me` via `axios`), `context/ThemeContext.jsx` (dark/light class toggle).
- **Dashboard (`pages/Chat.jsx` — 619 lines):**
  - `Sidebar.jsx` (conversations list, new chat, user profile)
  - `MessageList.jsx` → `MarkdownMessage.jsx`, `PlanCard.jsx`, `ToolCallCard.jsx`, `ApprovalCard.jsx`, `VerificationBadge.jsx`, `ArtifactRenderer.jsx`
  - `ChatInputDock.jsx` → `ModelSelector.jsx`, `UsageMeter.jsx`, file attachment, agent selector
  - `ArtifactPane.jsx` → `DiffViewer.jsx` (tabs: Preview, Code, Diff)
- **Stub / Disconnected Components (exist in `src/components/` but not wired into `Chat.jsx` or `ArtifactPane.jsx`):**
  - `workspace/CodeEditor.jsx` (41 lines — basic `<textarea>` stub, no Monaco)
  - `workspace/FileTree.jsx` (35 lines — flat list stub, not virtualized)
  - `workspace/TerminalPane.jsx` (54 lines — stub, no xterm.js)
  - `workspace/DeployModal.jsx` (47 lines — stub)
  - `team/TeamBoard.jsx` (52 lines — stub)
  - `spec/SpecStepper.jsx` (30 lines — stub)
  - `chat/BranchCompare.jsx` (28 lines — stub)
  - `utils/previewInspector.js` (34 lines — stub)
  - `utils/shortcuts.js` (12 lines — stub)

---

## 3. State Flow

- **Server Data:** Raw `axios` (`utils/axiosIntences.js`) and `fetch` inside `Chat.jsx` `useEffect`s. No TanStack Query (`@tanstack/react-query` not installed).
- **UI / Session State:** Local `useState` / `useRef` inside `Chat.jsx` (619 lines) passed down via props. No Zustand (`zustand` not installed).
- **Streaming (`utils/agentStream.js`):** `POST /api/agent/stream` with `ReadableStream` SSE parser. Dispatches `run.started`, `token`, `tool.call`, `tool.output`, `tool.result`, `tool.approval_required`, `plan.update`, `artifact.update`, `run.completed`, `run.error`. No `requestAnimationFrame` batching for rapid deltas; no automatic reconnect for WebSockets.

---

## 4. Feature Coverage Matrix

| Feature / Area | Status | Notes |
| :--- | :---: | :--- |
| Plan / Todo (`plan.update`) | 🟡 partial | `PlanCard.jsx` exists; needs live status polish & accessibility. |
| Approvals (`tool.approval_required`) | 🟡 partial | `ApprovalCard.jsx` exists; missing risk badge, keyboard shortcuts, "Allow for session". |
| Streaming tool output (`tool.output`) | 🟡 partial | `ToolCallCard.jsx` exists; missing auto-scroll, truncation/"show more", duration timer. |
| Diff viewer | 🟡 partial | `DiffViewer.jsx` exists; missing split view, per-hunk accept/reject, syntax highlighting. |
| File tree + Monaco | ❌ missing | `FileTree.jsx` & `CodeEditor.jsx` are tiny stubs; `@monaco-editor/react` not installed. |
| Terminal | ❌ missing | `TerminalPane.jsx` is a stub; `xterm` / `@xterm/xterm` not installed. |
| Usage / cost meter | 🟡 partial | `UsageMeter.jsx` (25 lines) is minimal; missing 80%/100% budget cap warnings. |
| Model selector | 🟡 partial | `ModelSelector.jsx` (25 lines) is minimal; needs provider grouping & capabilities. |
| Verification badges | 🟡 partial | `VerificationBadge.jsx` (53 lines) exists; missing retry count & evidence drawer. |
| Agent team board | ❌ missing | `TeamBoard.jsx` (52 lines) is a static stub; not wired to live events or chat drawer. |
| Run timeline + branch compare | ❌ missing | `BranchCompare.jsx` (28 lines) is a stub; no checkpoint scrubber or fork flow. |
| Spec stepper | ❌ missing | `SpecStepper.jsx` (30 lines) is a stub; no approve/revise gates or `REQ-ID` links. |
| Click-to-edit preview | ❌ missing | `previewInspector.js` (34 lines) is a stub; not wired to iframe or inline prompt. |
| Deploy modal | ❌ missing | `DeployModal.jsx` (47 lines) is a stub; no preview URL or rollback. |
| Project brain / memory & `AGENTS.md` | ❌ missing | No UI components or routes exist. |
| Projects + `AGENTS.md` editor | ❌ missing | Sidebar only lists flat conversations, no project grouping. |
| GitHub connect + repo clone | ❌ missing | No UI exists. |
| Share / fork links | ❌ missing | No UI exists. |
| Marketplace (plugins) | ❌ missing | No UI exists. |
| Multiplayer (presence + comments) | ❌ missing | No UI exists. |
| Settings (models, BYO keys, budgets, teams, API keys) | ❌ missing | No UI exists. |
| Command Palette (`Cmd/Ctrl+K`) | ❌ missing | No UI exists. |

---

## 5. Technical & UX Problems

1. **Giant / Monolithic Files:** `pages/Chat.jsx` (619 lines) mixes layout, SSE streaming, conversation CRUD, and UI state. `index.css` (539 lines) mixes marketing styles with app styles.
2. **Missing Core Stack:** `zustand`, `@tanstack/react-query`, `@monaco-editor/react`, `@xterm/xterm`, `vitest`, `@testing-library/react`, `@playwright/test`, and `shadcn/ui` primitives are not installed.
3. **No TypeScript:** Codebase is `.jsx`/`.js` with no `tsconfig.json` or `tsc --noEmit` check.
4. **Missing States:** Most panels lack loading skeletons, empty states, and error states with retry.
5. **Accessibility Gaps:** Missing ARIA live regions for streaming tokens/approvals, focus trapping in modals, and keyboard shortcuts (`Cmd/Ctrl+K`, `Esc`, `Cmd/Ctrl+B`, `Cmd/Ctrl+J`, `?`).
6. **Mobile Breakage:** `ArtifactPane` and `Sidebar` lack mobile bottom-nav / slide-over drawer coordination at 360px width.
7. **Performance:** `MessageList` is not virtualized; rapid `token` deltas trigger full `Chat.jsx` state updates without `requestAnimationFrame` batching.
8. **Marketing Bloat in App Shell:** `SnowfallBackground` and `LenisScroll` are mounted globally in `App.jsx` even on `/dashboard`.
