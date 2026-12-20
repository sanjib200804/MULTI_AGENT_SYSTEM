import React from "react";
import { CheckCircle2, Circle, Loader2, XCircle } from "lucide-react";

const ICONS = {
  done: <CheckCircle2 className="h-3.5 w-3.5 text-[var(--success)]" />,
  running: <Loader2 className="h-3.5 w-3.5 animate-spin text-[var(--accent)]" />,
  failed: <XCircle className="h-3.5 w-3.5 text-[var(--danger)]" />,
  pending: <Circle className="h-3.5 w-3.5 text-[var(--text-muted)]" />,
};

export default function PlanCard({ steps = [] }) {
  if (!steps.length) return null;
  const doneCount = steps.filter((s) => s.status === "done").length;

  return (
    <div className="my-2 rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)] p-3">
      <div className="mb-2 flex items-center justify-between text-xs">
        <span className="font-semibold text-[var(--text-primary)]">Execution Plan</span>
        <span className="font-mono text-[11px] text-[var(--text-secondary)]">
          {doneCount}/{steps.length}
        </span>
      </div>
      <ul className="space-y-1.5">
        {steps.map((step, i) => (
          <li key={step.id || i} className="flex items-center gap-2 text-xs">
            {ICONS[step.status] || ICONS.pending}
            <span
              className={
                step.status === "done"
                  ? "text-[var(--text-muted)] line-through"
                  : "text-[var(--text-primary)]"
              }
            >
              {step.title}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
