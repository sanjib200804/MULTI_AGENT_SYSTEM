import React, { useState } from "react";
import { GitFork, Clock } from "lucide-react";
import { Button, Badge, EmptyState } from "../../components/ui";

export default function RunTimeline({ checkpoints = [], onFork }) {
  const [selectedIdx, setSelectedIdx] = useState(Math.max(0, checkpoints.length - 1));

  if (!checkpoints.length) {
    return (
      <div className="flex h-full items-center justify-center">
        <EmptyState title="No checkpoints" description="Run checkpoints will appear here." />
      </div>
    );
  }

  const current = checkpoints[selectedIdx] || checkpoints[0];

  return (
    <div className="space-y-3 p-3">
      <div className="flex items-center justify-between text-xs">
        <span className="flex items-center gap-1.5 font-semibold">
          <Clock className="h-3.5 w-3.5 text-[var(--accent)]" />
          <span>Run Timeline</span>
        </span>
        <Badge>{selectedIdx + 1} / {checkpoints.length}</Badge>
      </div>

      <input
        type="range"
        min={0}
        max={checkpoints.length - 1}
        value={selectedIdx}
        onChange={(e) => setSelectedIdx(Number(e.target.value))}
        aria-label="Checkpoint scrubber"
        className="w-full accent-[var(--accent)]"
      />

      <div className="flex items-center justify-between rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)] p-3 text-xs">
        <div>
          <p className="font-medium text-[var(--text-primary)]">{current.label}</p>
          {current.costUsd != null && (
            <p className="font-mono text-[11px] text-[var(--text-muted)]">
              ${current.costUsd.toFixed(3)}
            </p>
          )}
        </div>
        <Button size="sm" variant="secondary" onClick={() => onFork?.(current.id)}>
          <GitFork className="h-3.5 w-3.5" />
          <span>Fork from here</span>
        </Button>
      </div>
    </div>
  );
}
