import React, { useState } from "react";
import {
  ChevronDown,
  ChevronRight,
  CheckCircle2,
  XCircle,
  Loader2,
  Terminal,
  FileCode2,
  Search,
  Globe,
  FileText,
} from "lucide-react";

const RISK_STYLES = {
  safe: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/20",
  mutating: "bg-amber-500/10 text-amber-700 dark:text-amber-300 border-amber-500/20",
  destructive: "bg-rose-500/10 text-rose-700 dark:text-rose-300 border-rose-500/20",
};

function getToolIcon(name = "") {
  if (name === "run_command") return Terminal;
  if (name === "search_code") return Search;
  if (name === "web_search" || name === "search") return Globe;
  if (["read_file", "write_file", "edit_file", "list_files", "coding"].includes(name)) return FileCode2;
  return FileText;
}

export default function ToolCallCard({ tool }) {
  const [expanded, setExpanded] = useState(false);
  const Icon = getToolIcon(tool.name);
  const status = tool.status || "running";
  const risk = tool.risk || "safe";
  const riskClass = RISK_STYLES[risk] || RISK_STYLES.safe;

  return (
    <div className="my-1.5 rounded-xl border border-slate-200 dark:border-white/10 bg-white/80 dark:bg-zinc-900/70 overflow-hidden text-xs shadow-sm transition-colors">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="w-full flex items-center justify-between gap-2 px-3 py-2 hover:bg-slate-100/70 dark:hover:bg-white/[0.04] transition cursor-pointer text-left"
      >
        <div className="flex items-center gap-2 min-w-0">
          {expanded ? (
            <ChevronDown size={13} className="text-slate-400 shrink-0" />
          ) : (
            <ChevronRight size={13} className="text-slate-400 shrink-0" />
          )}
          <Icon size={13} className="text-slate-600 dark:text-zinc-300 shrink-0" />
          <span className="font-mono font-semibold text-slate-800 dark:text-zinc-200 truncate">
            {tool.name}
          </span>
          <span className={`px-1.5 py-0.5 text-[10px] rounded border font-mono uppercase ${riskClass}`}>
            {risk}
          </span>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {tool.duration_ms !== undefined && (
            <span className="text-[10px] font-mono text-slate-500 dark:text-zinc-400">
              {tool.duration_ms}ms
            </span>
          )}
          {status === "running" && (
            <Loader2 size={13} className="animate-spin text-slate-500 dark:text-zinc-400" />
          )}
          {status === "ok" && (
            <CheckCircle2 size={13} className="text-emerald-600 dark:text-emerald-400" />
          )}
          {status === "error" && (
            <XCircle size={13} className="text-rose-600 dark:text-rose-400" />
          )}
        </div>
      </button>

      {expanded && (
        <div className="px-3 pb-2.5 pt-1 border-t border-slate-100 dark:border-white/[0.06] space-y-2 bg-slate-50/70 dark:bg-black/30">
          {tool.args && Object.keys(tool.args).length > 0 && (
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 dark:text-zinc-500 mb-1">
                Arguments
              </p>
              <pre className="p-2 rounded-lg bg-slate-900 text-zinc-100 text-[11px] font-mono overflow-x-auto custom-scrollbar max-h-40">
                {JSON.stringify(tool.args, null, 2)}
              </pre>
            </div>
          )}
          {tool.preview && (
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 dark:text-zinc-500 mb-1">
                Output
              </p>
              <pre className="p-2 rounded-lg bg-slate-900 text-zinc-200 text-[11px] font-mono overflow-x-auto whitespace-pre-wrap custom-scrollbar max-h-48">
                {tool.preview}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
