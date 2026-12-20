import React, { Suspense, lazy } from "react";
import { Save, Lock, X } from "lucide-react";
import { Badge, Button, EmptyState, Skeleton } from "../../components/ui";

const MonacoEditor = lazy(() => import("@monaco-editor/react"));

export default function CodeEditor({
  tabs = [],
  activePath,
  onSelectTab,
  onCloseTab,
  onChangeContent,
  onSave,
  agentEditingPath = null,
}) {
  const activeTab = tabs.find((t) => t.path === activePath) || tabs[0];

  if (!activeTab) {
    return (
      <div className="flex h-full items-center justify-center">
        <EmptyState title="No file open" description="Select a file from the tree to edit." />
      </div>
    );
  }

  const isLockedByAgent = agentEditingPath === activeTab.path;

  return (
    <div className="flex h-full flex-col bg-[var(--bg-canvas)]">
      <div className="flex items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2">
        <div className="flex items-center gap-1 overflow-x-auto" role="tablist">
          {tabs.map((tab) => {
            const active = tab.path === activeTab.path;
            return (
              <div
                key={tab.path}
                role="tab"
                aria-selected={active}
                className={`flex items-center gap-1.5 border-b-2 px-2.5 py-1.5 text-xs font-mono ${
                  active
                    ? "border-[var(--accent)] text-[var(--text-primary)]"
                    : "border-transparent text-[var(--text-secondary)]"
                }`}
              >
                <button type="button" onClick={() => onSelectTab?.(tab.path)}>
                  {tab.path.split("/").pop()}
                  {tab.dirty ? " ●" : ""}
                </button>
                {onCloseTab && (
                  <button
                    type="button"
                    aria-label={`Close ${tab.path}`}
                    onClick={() => onCloseTab(tab.path)}
                    className="text-[var(--text-muted)] hover:text-[var(--text-primary)]"
                  >
                    <X className="h-3 w-3" />
                  </button>
                )}
              </div>
            );
          })}
        </div>

        <div className="flex items-center gap-2 py-1">
          {isLockedByAgent && (
            <Badge tone="warn">
              <Lock className="h-3 w-3" />
              <span>Agent editing</span>
            </Badge>
          )}
          {onSave && (
            <Button
              size="sm"
              variant="secondary"
              disabled={!activeTab.dirty || isLockedByAgent}
              onClick={() => onSave(activeTab.path)}
            >
              <Save className="h-3.5 w-3.5" />
              <span>Save</span>
            </Button>
          )}
        </div>
      </div>

      <div className="flex-1 min-h-0">
        <Suspense fallback={<Skeleton className="h-full w-full" />}>
          <MonacoEditor
            height="100%"
            theme="vs-dark"
            path={activeTab.path}
            value={activeTab.content || ""}
            onChange={(val) => onChangeContent?.(activeTab.path, val ?? "")}
            options={{
              readOnly: isLockedByAgent,
              minimap: { enabled: false },
              fontSize: 12,
              scrollBeyondLastLine: false,
            }}
          />
        </Suspense>
      </div>
    </div>
  );
}
