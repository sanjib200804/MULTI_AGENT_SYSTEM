import React from "react";
import { GitFork } from "lucide-react";

export default function BranchCompare({ left, right }) {
  if (!left || !right) return null;
  const branches = [left, right];

  return (
    <div className="p-3 rounded-xl border border-white/10 bg-zinc-950 text-zinc-100 text-xs">
      <div className="flex items-center gap-2 mb-3 font-semibold">
        <GitFork size={14} />
        <span>Branch Comparison (Arena Mode)</span>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {branches.map((b, i) => (
          <div key={i} className="p-3 rounded-lg bg-zinc-900/70 border border-white/10 space-y-1.5 font-mono">
            <div className="font-semibold text-white">{b.label || `Branch ${i + 1}`}</div>
            <div className="text-[11px] text-zinc-400">
              Verification: <span className={b.verified ? "text-emerald-400" : "text-rose-400"}>{b.verified ? "PASSED" : "FAILED"}</span>
            </div>
            <div className="text-[11px] text-zinc-400">Cost: ${Number(b.costUsd || 0).toFixed(4)}</div>
            <div className="text-[11px] text-zinc-400">Files changed: {b.filesChanged ?? 0}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
