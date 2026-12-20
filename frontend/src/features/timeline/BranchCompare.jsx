import React from "react";
import { Badge, EmptyState } from "../../components/ui";

export default function BranchCompare({ left, right }) {
  if (!left || !right) {
    return (
      <EmptyState title="Select two branches" description="Compare diff, cost, and verification." />
    );
  }

  return (
    <div className="grid grid-cols-1 gap-3 p-3 md:grid-cols-2">
      {[left, right].map((branch) => (
        <div
          key={branch.id}
          className="rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)] p-3 space-y-2 text-xs"
        >
          <div className="flex items-center justify-between">
            <span className="font-semibold text-[var(--text-primary)]">{branch.label}</span>
            <Badge tone={branch.verified ? "success" : "warn"}>
              {branch.verified ? "Verified" : "Unverified"}
            </Badge>
          </div>
          <p className="font-mono text-[11px] text-[var(--text-secondary)]">
            Cost: ${(branch.costUsd || 0).toFixed(3)} · Files: {branch.filesChanged || 0}
          </p>
        </div>
      ))}
    </div>
  );
}
