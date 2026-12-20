import React, { useState } from "react";
import { Check, X, Columns, AlignLeft } from "lucide-react";
import { Badge, Button, EmptyState } from "../../components/ui";

export default function DiffViewer({
  files = [],
  onAcceptHunk,
  onRejectHunk,
  onAcceptAll,
}) {
  const [mode, setMode] = useState("unified"); // "unified" | "split"
  const [activeFileIdx, setActiveFileIdx] = useState(0);

  if (!files.length) {
    return (
      <div className="flex h-full items-center justify-center">
        <EmptyState title="No pending diffs" description="Agent file changes will appear here." />
      </div>
    );
  }

  const file = files[activeFileIdx] || files[0];

  return (
    <div className="flex h-full flex-col bg-[var(--bg-canvas)]">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-2">
        <div className="flex items-center gap-1.5 overflow-x-auto">
          {files.map((f, idx) => (
            <button
              key={f.path}
              type="button"
              onClick={() => setActiveFileIdx(idx)}
              className={`inline-flex items-center gap-1.5 rounded-[var(--radius-sm)] px-2 py-1 font-mono text-[11px] ${
                idx === activeFileIdx
                  ? "bg-[var(--accent)]/15 text-[var(--accent)]"
                  : "text-[var(--text-secondary)] hover:bg-[var(--bg-hover)]"
              }`}
            >
              <span>{f.path}</span>
              <span className="text-[var(--success)]">+{f.additions || 0}</span>
              <span className="text-[var(--danger)]">-{f.deletions || 0}</span>
            </button>
          ))}
        </div>

        <div className="flex items-center gap-1.5">
          <Button
            size="sm"
            variant={mode === "unified" ? "secondary" : "ghost"}
            onClick={() => setMode("unified")}
          >
            <AlignLeft className="h-3.5 w-3.5" />
            <span>Unified</span>
          </Button>
          <Button
            size="sm"
            variant={mode === "split" ? "secondary" : "ghost"}
            onClick={() => setMode("split")}
          >
            <Columns className="h-3.5 w-3.5" />
            <span>Split</span>
          </Button>
          {onAcceptAll && (
            <Button size="sm" onClick={onAcceptAll}>
              <Check className="h-3.5 w-3.5" />
              <span>Accept all</span>
            </Button>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {(file.hunks || []).map((hunk, hIdx) => (
          <div
            key={hunk.id || hIdx}
            className="overflow-hidden rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)]"
          >
            <div className="flex items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1.5 text-[11px] font-mono">
              <span className="text-[var(--text-secondary)]">{hunk.header || `Hunk #${hIdx + 1}`}</span>
              <div className="flex items-center gap-1.5">
                {hunk.status ? (
                  <Badge tone={hunk.status === "accepted" ? "success" : "danger"}>
                    {hunk.status}
                  </Badge>
                ) : (
                  <>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => onAcceptHunk?.(file.path, hunk.id)}
                    >
                      <Check className="h-3 w-3 text-[var(--success)]" />
                      <span>Accept</span>
                    </Button>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => onRejectHunk?.(file.path, hunk.id)}
                    >
                      <X className="h-3 w-3 text-[var(--danger)]" />
                      <span>Reject</span>
                    </Button>
                  </>
                )}
              </div>
            </div>

            {mode === "unified" ? (
              <pre className="overflow-x-auto p-2 font-mono text-[11px] leading-relaxed">
                {(hunk.lines || []).map((line, lIdx) => (
                  <div
                    key={lIdx}
                    className={
                      line.startsWith("+")
                        ? "bg-[var(--success)]/10 text-[var(--success)]"
                        : line.startsWith("-")
                        ? "bg-[var(--danger)]/10 text-[var(--danger)]"
                        : "text-[var(--text-secondary)]"
                    }
                  >
                    {line}
                  </div>
                ))}
              </pre>
            ) : (
              <div className="grid grid-cols-2 divide-x divide-[var(--border-subtle)] font-mono text-[11px]">
                <pre className="overflow-x-auto p-2 text-[var(--danger)]">
                  {(hunk.lines || []).filter((l) => !l.startsWith("+")).join("\n")}
                </pre>
                <pre className="overflow-x-auto p-2 text-[var(--success)]">
                  {(hunk.lines || []).filter((l) => !l.startsWith("-")).join("\n")}
                </pre>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
