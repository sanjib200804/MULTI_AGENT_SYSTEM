import React, { useState, useMemo } from "react";
import { FileCode, Folder, FolderOpen } from "lucide-react";
import { EmptyState } from "../../components/ui";

export default function FileTree({ files = [], activePath, onSelect }) {
  const [filter, setFilter] = useState("");
  const [collapsed, setCollapsed] = useState({});

  const visibleFiles = useMemo(() => {
    const q = filter.trim().toLowerCase();
    const list = q
      ? files.filter((f) => f.path.toLowerCase().includes(q))
      : files;
    return list.slice(0, 200);
  }, [files, filter]);

  if (files.length === 0) {
    return <EmptyState title="No files" description="Workspace files will appear here." />;
  }

  return (
    <div className="flex h-full flex-col bg-[var(--bg-surface)]">
      <div className="border-b border-[var(--border-subtle)] p-2">
        <input
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Filter files..."
          aria-label="Filter files"
          className="h-7 w-full rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-canvas)] px-2 text-xs text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)]"
        />
      </div>
      <ul role="tree" className="flex-1 overflow-y-auto p-1 text-xs">
        {visibleFiles.map((file) => {
          const isDir = file.type === "dir";
          const isActive = file.path === activePath;
          const isClosed = Boolean(collapsed[file.path]);
          return (
            <li key={file.path} role="treeitem" aria-selected={isActive}>
              <button
                type="button"
                onClick={() => {
                  if (isDir) {
                    setCollapsed((c) => ({ ...c, [file.path]: !c[file.path] }));
                  } else {
                    onSelect?.(file);
                  }
                }}
                className={`flex w-full items-center gap-1.5 rounded-[var(--radius-sm)] px-2 py-1 text-left font-mono text-[11px] ${
                  isActive
                    ? "bg-[var(--accent)]/15 text-[var(--accent)]"
                    : "text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)]"
                }`}
              >
                {isDir ? (
                  isClosed ? <Folder className="h-3.5 w-3.5" /> : <FolderOpen className="h-3.5 w-3.5" />
                ) : (
                  <FileCode className="h-3.5 w-3.5 shrink-0" />
                )}
                <span className="truncate">{file.path}</span>
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
