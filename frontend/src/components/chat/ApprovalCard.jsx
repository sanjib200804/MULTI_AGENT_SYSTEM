import React from "react";
import { ShieldAlert, Check, X, ShieldCheck } from "lucide-react";

export default function ApprovalCard({ approval, onDecision }) {
  const isDestructive = approval.risk === "destructive";
  const borderClass = isDestructive
    ? "border-rose-500/35 bg-rose-50/80 dark:bg-rose-950/20"
    : "border-amber-500/35 bg-amber-50/80 dark:bg-amber-950/20";

  return (
    <div className={`my-2 rounded-xl border p-3 text-xs shadow-sm ${borderClass}`}>
      <div className="flex items-center justify-between gap-2 mb-2">
        <div className="flex items-center gap-2 min-w-0">
          <ShieldAlert
            size={14}
            className={isDestructive ? "text-rose-600 dark:text-rose-400" : "text-amber-600 dark:text-amber-400"}
          />
          <span className="font-semibold text-slate-900 dark:text-white truncate">
            Approval required: <code className="font-mono">{approval.name}</code>
          </span>
        </div>
        <span className="px-1.5 py-0.5 rounded text-[10px] font-mono uppercase border border-current opacity-80">
          {approval.risk || "mutating"}
        </span>
      </div>

      {approval.diff ? (
        <pre className="mb-2.5 p-2 rounded-lg bg-slate-950 text-zinc-100 text-[11px] font-mono overflow-x-auto max-h-44 custom-scrollbar">
          {approval.diff}
        </pre>
      ) : approval.args ? (
        <pre className="mb-2.5 p-2 rounded-lg bg-slate-950 text-zinc-100 text-[11px] font-mono overflow-x-auto max-h-36 custom-scrollbar">
          {JSON.stringify(approval.args, null, 2)}
        </pre>
      ) : null}

      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => onDecision?.(approval, "approve")}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-900 text-white dark:bg-white dark:text-black font-semibold hover:opacity-90 transition cursor-pointer"
        >
          <Check size={12} />
          <span>Approve</span>
        </button>
        <button
          type="button"
          onClick={() => onDecision?.(approval, "always_allow_session")}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-300 dark:border-white/20 bg-white dark:bg-zinc-900 text-slate-800 dark:text-zinc-200 font-medium hover:bg-slate-100 dark:hover:bg-white/10 transition cursor-pointer"
        >
          <ShieldCheck size={12} />
          <span>Allow for session</span>
        </button>
        <button
          type="button"
          onClick={() => onDecision?.(approval, "reject")}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-rose-300 dark:border-rose-500/30 text-rose-700 dark:text-rose-300 font-medium hover:bg-rose-100 dark:hover:bg-rose-500/10 transition cursor-pointer"
        >
          <X size={12} />
          <span>Reject</span>
        </button>
      </div>
    </div>
  );
}
