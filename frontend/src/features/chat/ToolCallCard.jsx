import React, { useState, useRef, useEffect } from "react";
import { ChevronDown, ChevronRight, Terminal } from "lucide-react";
import { Badge } from "../../components/ui";

const MAX_PREVIEW_CHARS = 400;

export default function ToolCallCard({ toolCall }) {
  const [open, setOpen] = useState(toolCall.status === "running");
  const [expanded, setExpanded] = useState(false);
  const outRef = useRef(null);

  const output = toolCall.output || "";
  const isTruncated = output.length > MAX_PREVIEW_CHARS && !expanded;
  const visibleOutput = isTruncated
    ? `${output.slice(0, MAX_PREVIEW_CHARS)}…`
    : output;

  useEffect(() => {
    if (open && toolCall.status === "running" && outRef.current) {
      outRef.current.scrollTop = outRef.current.scrollHeight;
    }
  }, [open, output, toolCall.status]);

  const tone =
    toolCall.status === "done"
      ? "success"
      : toolCall.status === "error"
      ? "danger"
      : toolCall.status === "running"
      ? "accent"
      : "neutral";

  return (
    <div className="my-1.5 rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)]">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        className="flex w-full items-center justify-between px-3 py-2 text-left text-xs hover:bg-[var(--bg-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)]"
      >
        <span className="flex items-center gap-2 font-mono">
          {open ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronRight className="h-3.5 w-3.5" />}
          <Terminal className="h-3.5 w-3.5 text-[var(--text-muted)]" />
          <span className="font-medium text-[var(--text-primary)]">{toolCall.name}</span>
        </span>
        <span className="flex items-center gap-2">
          {toolCall.durationMs != null && (
            <span className="font-mono text-[11px] text-[var(--text-muted)]">
              {toolCall.durationMs}ms
            </span>
          )}
          <Badge tone={tone}>{toolCall.status}</Badge>
        </span>
      </button>

      {open && (
        <div className="border-t border-[var(--border-subtle)] p-3 space-y-2">
          {toolCall.args && (
            <pre className="overflow-x-auto rounded bg-[var(--bg-canvas)] p-2 font-mono text-[11px] text-[var(--text-secondary)]">
              {JSON.stringify(toolCall.args, null, 2)}
            </pre>
          )}
          {output && (
            <div>
              <pre
                ref={outRef}
                className="max-h-48 overflow-y-auto rounded bg-[var(--bg-canvas)] p-2 font-mono text-[11px] text-[var(--text-primary)] whitespace-pre-wrap"
              >
                {visibleOutput}
              </pre>
              {output.length > MAX_PREVIEW_CHARS && (
                <button
                  type="button"
                  onClick={() => setExpanded((v) => !v)}
                  className="mt-1 text-[11px] text-[var(--accent)] hover:underline"
                >
                  {expanded ? "Show less" : "Show more"}
                </button>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
