import React, { useMemo, useState } from "react";
import { Check, X } from "lucide-react";

export function buildHunks(prevText = "", nextText = "") {
  const prevLines = prevText.split("\n");
  const nextLines = nextText.split("\n");
  const maxLen = Math.max(prevLines.length, nextLines.length);
  const hunks = [];
  let current = null;

  for (let i = 0; i < maxLen; i++) {
    const a = prevLines[i];
    const b = nextLines[i];
    if (a !== b) {
      if (!current) {
        current = { id: `hunk_${hunks.length + 1}`, startLine: i + 1, lines: [] };
        hunks.push(current);
      }
      if (a !== undefined) current.lines.push({ kind: "del", text: a });
      if (b !== undefined) current.lines.push({ kind: "add", text: b });
    } else if (current) {
      current = null;
    }
  }
  return hunks;
}

export default function DiffViewer({ prevText = "", nextText = "", onHunkDecision }) {
  const hunks = useMemo(() => buildHunks(prevText, nextText), [prevText, nextText]);
  const [decisions, setDecisions] = useState({});

  if (!hunks.length) {
    return (
      <div className="p-4 text-xs text-slate-500 dark:text-zinc-400">
        No changes compared to previous version.
      </div>
    );
  }

  const decide = (hunkId, status) => {
    setDecisions((prev) => ({ ...prev, [hunkId]: status }));
    onHunkDecision?.(hunkId, status);
  };

  return (
    <div className="p-3 space-y-3 font-mono text-[11px] overflow-y-auto custom-scrollbar">
      {hunks.map((hunk) => {
        const status = decisions[hunk.id];
        return (
          <div
            key={hunk.id}
            className="rounded-xl border border-slate-200 dark:border-white/10 overflow-hidden bg-slate-950 text-zinc-100"
          >
            <div className="flex items-center justify-between px-3 py-1.5 bg-zinc-900 border-b border-white/10 text-[10px]">
              <span className="text-zinc-400">@@ line {hunk.startLine} @@</span>
              <div className="flex items-center gap-1.5">
                {status ? (
                  <span className={status === "accepted" ? "text-emerald-400" : "text-rose-400"}>
                    {status.toUpperCase()}
                  </span>
                ) : (
                  <>
                    <button
                      type="button"
                      onClick={() => decide(hunk.id, "accepted")}
                      className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 hover:bg-emerald-500/30 cursor-pointer"
                    >
                      <Check size={11} /> Accept
                    </button>
                    <button
                      type="button"
                      onClick={() => decide(hunk.id, "rejected")}
                      className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 hover:bg-rose-500/30 cursor-pointer"
                    >
                      <X size={11} /> Reject
                    </button>
                  </>
                )}
              </div>
            </div>
            <div className="p-2 space-y-0.5 overflow-x-auto">
              {hunk.lines.map((line, idx) => (
                <div
                  key={idx}
                  className={
                    line.kind === "add"
                      ? "bg-emerald-500/15 text-emerald-200 px-2"
                      : "bg-rose-500/15 text-rose-200 px-2"
                  }
                >
                  {line.kind === "add" ? "+ " : "- "}
                  {line.text}
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
