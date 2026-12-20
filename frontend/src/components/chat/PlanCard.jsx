import React, { useState } from "react";
import { CheckCircle2, Circle, Loader2, XCircle, SkipForward, ChevronDown, ChevronRight, ListTodo } from "lucide-react";

function StepIcon({ status }) {
  switch (status) {
    case "done":
      return <CheckCircle2 size={13} className="text-emerald-500 shrink-0" />;
    case "in_progress":
      return <Loader2 size={13} className="text-sky-400 animate-spin shrink-0" />;
    case "failed":
      return <XCircle size={13} className="text-rose-500 shrink-0" />;
    case "skipped":
      return <SkipForward size={13} className="text-zinc-400 shrink-0" />;
    default:
      return <Circle size={13} className="text-zinc-500 shrink-0" />;
  }
}

export default function PlanCard({ steps = [] }) {
  const [expanded, setExpanded] = useState(true);
  if (!steps.length) return null;

  const doneCount = steps.filter((s) => s.status === "done").length;

  return (
    <div className="my-2 rounded-xl border border-slate-200 dark:border-white/10 bg-white/80 dark:bg-zinc-900/70 overflow-hidden text-xs shadow-sm">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="w-full flex items-center justify-between gap-2 px-3 py-2 hover:bg-slate-100/70 dark:hover:bg-white/[0.04] transition cursor-pointer text-left"
      >
        <div className="flex items-center gap-2">
          {expanded ? <ChevronDown size={13} className="text-slate-400" /> : <ChevronRight size={13} className="text-slate-400" />}
          <ListTodo size={13} className="text-slate-600 dark:text-zinc-300" />
          <span className="font-semibold text-slate-800 dark:text-zinc-200">Execution Plan</span>
        </div>
        <span className="font-mono text-[10px] text-slate-500 dark:text-zinc-400">
          {doneCount}/{steps.length} done
        </span>
      </button>

      {expanded && (
        <ul className="px-3 pb-2.5 pt-1 border-t border-slate-100 dark:border-white/[0.06] space-y-1.5">
          {steps.map((step, idx) => (
            <li key={`${idx}-${step.title}`} className="flex items-center gap-2 text-slate-700 dark:text-zinc-300">
              <StepIcon status={step.status} />
              <span className={step.status === "done" ? "line-through opacity-70" : ""}>{step.title}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
