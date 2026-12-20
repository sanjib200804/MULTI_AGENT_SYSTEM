import React, { useEffect, useState } from "react";
import { Save } from "lucide-react";

export default function CodeEditor({ path, content = "", onSave, saving = false }) {
  const [draft, setDraft] = useState(content);

  useEffect(() => {
    setDraft(content);
  }, [content, path]);

  if (!path) {
    return (
      <div className="flex-1 flex items-center justify-center text-xs text-zinc-500 font-mono">
        Select a file from the workspace tree to view or edit.
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col h-full bg-[#0d0d12]">
      <div className="flex items-center justify-between px-3 py-2 border-b border-white/10 text-xs font-mono">
        <span className="text-zinc-200 truncate">{path}</span>
        <button
          type="button"
          disabled={saving}
          onClick={() => onSave?.(path, draft)}
          className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-white text-black font-semibold hover:opacity-90 disabled:opacity-50 cursor-pointer"
        >
          <Save size={12} />
          <span>{saving ? "Saving..." : "Save"}</span>
        </button>
      </div>
      <textarea
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
        spellCheck={false}
        className="flex-1 w-full p-3 bg-transparent text-zinc-100 font-mono text-xs leading-5 resize-none focus:outline-none"
      />
    </div>
  );
}
