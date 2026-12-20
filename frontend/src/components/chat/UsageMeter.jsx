import React from "react";

export default function UsageMeter({
  inputTokens = 0,
  outputTokens = 0,
  contextLimit = 128000,
  costUsd = 0,
}) {
  const total = inputTokens + outputTokens;
  const pct = Math.min(100, Math.round((total / Math.max(1, contextLimit)) * 100));
  const barColor = pct > 80 ? "bg-rose-500" : pct > 60 ? "bg-amber-500" : "bg-emerald-500";

  return (
    <div className="flex items-center gap-3 text-[11px] font-mono text-slate-600 dark:text-zinc-400">
      <div className="flex items-center gap-1.5">
        <div className="w-16 h-1.5 rounded-full bg-slate-200 dark:bg-white/10 overflow-hidden">
          <div className={`h-full ${barColor}`} style={{ width: `${pct}%` }} />
        </div>
        <span>{pct}% ctx</span>
      </div>
      <span>{total.toLocaleString()} tok</span>
      <span>${Number(costUsd || 0).toFixed(4)}</span>
    </div>
  );
}
