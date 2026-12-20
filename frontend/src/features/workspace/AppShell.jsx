import React, { useState } from "react";
import { MessageSquare, Code2, Users, Menu } from "lucide-react";
import { useAppStore } from "../../stores/useAppStore";
import { useGlobalShortcuts, SHORTCUT_LIST } from "../../lib/shortcuts";
import {
  ResizablePanels,
  Drawer,
  CommandPalette,
  Dialog,
  Kbd,
} from "../../components/ui";

export default function AppShell({
  sidebar,
  main,
  rightPane,
  commands = [],
  onStopRun,
}) {
  const {
    sidebarOpen,
    setSidebarOpen,
    toggleSidebar,
    rightPaneOpen,
    setRightPaneOpen,
    setRightPaneTab,
    commandPaletteOpen,
    setCommandPaletteOpen,
  } = useAppStore();

  const [helpOpen, setHelpOpen] = useState(false);

  useGlobalShortcuts({
    onCommandPalette: () => setCommandPaletteOpen(!commandPaletteOpen),
    onToggleSidebar: toggleSidebar,
    onToggleTerminal: () => setRightPaneTab("terminal"),
    onStopRun,
    onShowHelp: () => setHelpOpen((v) => !v),
  });

  return (
    <div className="flex h-screen w-full flex-col overflow-hidden bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Desktop Sidebar */}
        {sidebarOpen && (
          <aside className="hidden md:flex w-64 shrink-0 flex-col border-r border-[var(--border-subtle)] bg-[var(--bg-surface)]">
            {sidebar}
          </aside>
        )}

        {/* Main + Right Pane */}
        <main className="flex-1 min-w-0 overflow-hidden">
          {rightPaneOpen && rightPane ? (
            <div className="hidden md:block h-full">
              <ResizablePanels left={main} right={rightPane} />
            </div>
          ) : (
            main
          )}
          {/* Mobile main view */}
          <div className="flex h-full flex-col md:hidden">{main}</div>
        </main>
      </div>

      {/* Mobile Bottom Nav */}
      <nav
        aria-label="Mobile navigation"
        className="flex md:hidden items-center justify-around border-t border-[var(--border-subtle)] bg-[var(--bg-surface)] py-1.5"
      >
        <button
          type="button"
          onClick={() => setSidebarOpen(true)}
          className="flex flex-col items-center gap-0.5 text-[11px] text-[var(--text-secondary)]"
        >
          <Menu className="h-4 w-4" />
          <span>Menu</span>
        </button>
        <button
          type="button"
          onClick={() => setRightPaneOpen(false)}
          className="flex flex-col items-center gap-0.5 text-[11px] text-[var(--text-secondary)]"
        >
          <MessageSquare className="h-4 w-4" />
          <span>Chat</span>
        </button>
        <button
          type="button"
          onClick={() => setRightPaneTab("editor")}
          className="flex flex-col items-center gap-0.5 text-[11px] text-[var(--text-secondary)]"
        >
          <Code2 className="h-4 w-4" />
          <span>Workspace</span>
        </button>
        <button
          type="button"
          onClick={() => setRightPaneTab("team")}
          className="flex flex-col items-center gap-0.5 text-[11px] text-[var(--text-secondary)]"
        >
          <Users className="h-4 w-4" />
          <span>Team</span>
        </button>
      </nav>

      {/* Mobile Drawers */}
      <Drawer
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        title="Projects & Sessions"
        side="left"
      >
        <div className="md:hidden">{sidebar}</div>
      </Drawer>

      <CommandPalette
        open={commandPaletteOpen}
        onClose={() => setCommandPaletteOpen(false)}
        commands={commands}
      />

      <Dialog
        open={helpOpen}
        onClose={() => setHelpOpen(false)}
        title="Keyboard Shortcuts"
        maxWidth="max-w-sm"
      >
        <div className="space-y-2">
          {SHORTCUT_LIST.map((s) => (
            <div key={s.keys} className="flex items-center justify-between text-xs">
              <span className="text-[var(--text-secondary)]">{s.label}</span>
              <Kbd>{s.keys}</Kbd>
            </div>
          ))}
        </div>
      </Dialog>
    </div>
  );
}
