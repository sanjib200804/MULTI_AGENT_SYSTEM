# Agentra UI & Architecture Specification

---

## 1. Design System

### Look & Feel
- **Dark-first developer tool** (light theme supported via `.dark` / `:root` CSS variables).
- **Dense, calm, keyboard-first** layout with subtle 1px borders, minimal shadows, and a single primary accent (`#4288BC`).
- **Typography:** Sans-serif (`Inter` / `Open Sans`) for UI; monospace (`JetBrains Mono` / `ui-monospace`) for code, terminal, diffs, and tool output.
- **Motion:** Under 150ms for state transitions; respects `prefers-reduced-motion: reduce`.

### Design Tokens (CSS Variables → Tailwind v4 `@theme`)
- **Surfaces:** `--bg-canvas`, `--bg-surface`, `--bg-elevated`, `--bg-hover`
- **Borders:** `--border-subtle`, `--border-default`, `--border-focus`
- **Text:** `--text-primary`, `--text-secondary`, `--text-muted`
- **Semantic:** `--accent` (`#4288BC`), `--success` (`#10B981`), `--warn` (`#F59E0B`), `--danger` (`#EF4444`)
- **Spacing & Radius:** 4px base grid (`--space-1`..`--space-8`), `--radius-sm` (4px), `--radius-md` (6px), `--radius-lg` (8px)
- **Z-Index Layers:** `base (0)`, `sticky (10)`, `drawer (30)`, `modal (40)`, `toast (50)`, `palette (60)`

### Core UI Kit (`src/components/ui/`)
`Button`, `IconButton`, `Input`, `Select`, `Tabs`, `Tooltip`, `Dialog`, `Drawer`, `Dropdown`, `Toast`, `Badge`, `Kbd`, `Skeleton`, `EmptyState`, `ErrorBoundary`, `ResizablePanels`, `CommandPalette`.

Every screen/panel must implement:
1. Loading `Skeleton`
2. `EmptyState` with primary action
3. Error state with retry button
4. Visible keyboard focus rings (`focus-visible:ring-2`)

---

## 2. Layout & Screens

### App Shell
- **Desktop:** Resizable & collapsible Left Sidebar (projects, sessions, search, settings) + Main Chat Workspace + Right Artifact/Workspace Pane.
- **Mobile (360px+):** Bottom navigation bar (`Chat`, `Workspace`, `Team`, `More`) + slide-over drawers. Chat remains usable at 360px width.

### Workspace Right Pane Tabs
`Preview` · `Files` · `Editor` · `Terminal` · `Diff` · `Team` · `Timeline`

### Chat Panel
- **Streaming Messages:** Markdown + syntax-highlighted code blocks (copy button + language label).
- **Plan Card:** Live checklist from `plan.update` (`pending` / `running` / `done` / `failed`).
- **Tool Call Cards:** Collapsible; name, args, status, live duration, streamed `tool.output` with auto-scroll and truncation ("Show more").
- **Approval Card:** Command or diff preview, `Approve` / `Reject` / `Allow for session`, risk-level badge, keyboard shortcuts.
- **Verification Badges:** Pass/fail pills (`tests`, `lint`, `typecheck`, `build`), retry count, click for evidence drawer.
- **Run Controls:** Stop (`Esc`), steer (send mid-run), regenerate, edit-and-resend.
- **Input Dock:** `/` slash commands & skills autocomplete, `@` file mentions, attachments, model selector, usage meter (80% / 100% budget cap warnings).

### Keyboard Shortcuts
- `Cmd/Ctrl+K`: Command Palette
- `Esc`: Stop active run / close modal
- `Cmd/Ctrl+Enter`: Send message
- `Cmd/Ctrl+B`: Toggle sidebar
- `Cmd/Ctrl+J`: Toggle terminal
- `?`: Shortcut help modal

---

## 3. Target Architecture (Phase 4)

```text
frontend/src/
├── components/ui/          # Shared design system primitives (.jsx)
├── features/
│   ├── chat/               # MessageList, PlanCard, ToolCallCard, ApprovalCard, InputDock, UsageMeter
│   ├── workspace/          # FileTree, Monaco Editor, DiffViewer, TerminalPane, Preview + Click-to-Edit
│   ├── team/               # TeamBoard Kanban + per-agent chat drawer
│   ├── timeline/           # Checkpoint scrubber + BranchCompare
│   ├── spec/               # SpecStepper (Idea -> PRD -> Arch -> Tasks -> Code -> Tests)
│   ├── brain/              # Project Brain memories + AGENTS.md editor
│   ├── marketplace/        # Plugin discovery & install/enable/disable
│   └── settings/           # Models, BYO keys, budgets, permissions, teams, API keys
├── lib/
│   ├── api.js              # Single API client (with JSDoc types)
│   ├── stream.js           # SSE/WebSocket layer with rAF delta batching & reconnect
│   └── shortcuts.js        # Global keyboard shortcut registry
├── stores/                 # Zustand stores (UI, session, workspace)
└── types/                  # Shared JSDoc typedefs (Message, Run, ToolCall, PlanStep, Approval, etc.)
```

- **State:** Zustand for UI/session state; TanStack Query for server data. No prop drilling beyond 2 levels.
- **Code Splitting:** Lazy-load heavy modules (Monaco, xterm.js, DiffViewer) with `React.lazy`.
- **File Size:** Keep files under ~300 lines.
