import React, { useState } from "react";
import { Rocket, RotateCcw, X } from "lucide-react";

export default function DeployModal({ open, onClose, branch = "main", onDeploy, onRollback }) {
  const [provider, setProvider] = useState("vercel");
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
      <div className="w-full max-w-md rounded-2xl border border-white/10 bg-zinc-950 p-4 text-xs text-zinc-100 space-y-3">
        <div className="flex items-center justify-between">
          <span className="font-semibold flex items-center gap-1.5">
            <Rocket size={14} /> One-Click Ship ({branch})
          </span>
          <button type="button" onClick={onClose} className="text-zinc-400 hover:text-white cursor-pointer">
            <X size={14} />
          </button>
        </div>
        <select
          value={provider}
          onChange={(e) => setProvider(e.target.value)}
          className="w-full px-2.5 py-1.5 rounded-lg bg-zinc-900 border border-white/10 font-mono"
        >
          <option value="vercel">Vercel Preview</option>
          <option value="render">Render Preview</option>
          <option value="docker">Docker Compose</option>
        </select>
        <div className="flex items-center gap-2 pt-1">
          <button
            type="button"
            onClick={() => onDeploy?.(provider)}
            className="flex-1 py-1.5 rounded-lg bg-white text-black font-semibold hover:opacity-90 cursor-pointer"
          >
            Deploy Preview
          </button>
          <button
            type="button"
            onClick={() => onRollback?.(provider)}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-white/15 text-zinc-300 hover:bg-white/10 cursor-pointer"
          >
            <RotateCcw size={12} /> Rollback
          </button>
        </div>
      </div>
    </div>
  );
}
