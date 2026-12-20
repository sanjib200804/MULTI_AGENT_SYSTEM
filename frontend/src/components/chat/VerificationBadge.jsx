import React, { useState } from "react";
import { ShieldCheck, ShieldAlert, ChevronDown, ChevronRight } from "lucide-react";

export default function VerificationBadge({ report }) {
  const [expanded, setExpanded] = useState(false);
  if (!report || report.status === "skipped") return null;

  const passed = report.status === "passed";
  const checks = report.checks || [];

  return (
    <div
      className={`my-2 rounded-xl border text-xs overflow-hidden ${
        passed
          ? "border-emerald-500/30 bg-emerald-500/5 text-emerald-700 dark:text-emerald-300"
          : "border-rose-500/30 bg-rose-500/5 text-rose-700 dark:text-rose-300"
      }`}
    >
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="w-full flex items-center justify-between gap-2 px-3 py-2 cursor-pointer text-left"
      >
        <div className="flex items-center gap-2">
          {expanded ? <ChevronDown size={13} /> : <ChevronRight size={13} />}
          {passed ? <ShieldCheck size={14} /> : <ShieldAlert size={14} />}
          <span className="font-semibold">
            Verification {passed ? "Passed" : "Failed"} ({checks.filter((c) => c.ok).length}/{checks.length})
          </span>
        </div>
        <span className="font-mono text-[10px] uppercase">{report.status}</span>
      </button>

      {expanded && checks.length > 0 && (
        <div className="px-3 pb-2.5 pt-1 border-t border-current/15 space-y-1.5">
          {checks.map((c, idx) => (
            <div key={`${c.check}-${idx}`} className="font-mono text-[11px]">
              <div className="flex items-center justify-between">
                <span>{c.check}: <code>{c.command}</code></span>
                <span>{c.ok ? "PASS" : `FAIL (${c.exit_code})`}</span>
              </div>
              {!c.ok && (c.stderr_tail || c.stdout_tail) && (
                <pre className="mt-1 p-2 rounded bg-slate-950 text-zinc-200 overflow-x-auto max-h-32">
                  {c.stderr_tail || c.stdout_tail}
                </pre>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
