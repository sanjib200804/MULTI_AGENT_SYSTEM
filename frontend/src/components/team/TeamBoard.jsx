import React from "react";
import { Users, GitBranch, AlertTriangle } from "lucide-react";

const COLUMNS = [
  { id: "queued", label: "Queued" },
  { id: "in_progress", label: "In Progress" },
  { id: "blocked", label: "Blocked" },
  { id: "done", label: "Done" },
];

export default function TeamBoard({ tasks = [] }) {
  return (
    <div className="p-3 bg-zinc-950 text-zinc-100 rounded-xl border border-white/10">
      <div className="flex items-center gap-2 mb-3 text-xs font-semibold">
        <Users size={14} />
        <span>Agent Team Board</span>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-2.5">
        {COLUMNS.map((col) => {
          const items = tasks.filter((t) => t.status === col.id);
          return (
            <div key={col.id} className="rounded-lg bg-zinc-900/70 border border-white/5 p-2 space-y-2">
              <div className="text-[10px] font-mono uppercase tracking-wider text-zinc-400">
                {col.label} ({items.length})
              </div>
              {items.map((t) => (
                <div key={t.id} className="p-2 rounded bg-black/50 border border-white/10 text-xs space-y-1">
                  <span className="inline-block px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 font-mono text-[10px]">
                    {t.role}
                  </span>
                  <p className="font-medium text-zinc-200">{t.title}</p>
                  {t.branch && (
                    <div className="flex items-center gap-1 text-[10px] font-mono text-zinc-400">
                      <GitBranch size={10} />
                      <span>{t.branch}</span>
                    </div>
                  )}
                  {t.blocker && (
                    <div className="flex items-center gap-1 text-[10px] text-rose-400">
                      <AlertTriangle size={10} />
                      <span>{t.blocker}</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
}
