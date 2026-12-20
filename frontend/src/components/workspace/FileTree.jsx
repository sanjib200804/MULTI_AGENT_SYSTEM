import React from "react";
import { FileCode2, FolderOpen } from "lucide-react";

export default function FileTree({ files = [], activePath, onSelect }) {
  return (
    <div className="h-full overflow-y-auto p-2 text-xs font-mono bg-zinc-950 text-zinc-300 border-r border-white/10">
      <div className="flex items-center gap-1.5 px-2 py-1.5 text-[10px] uppercase tracking-wider text-zinc-500">
        <FolderOpen size={12} />
        <span>Workspace Files</span>
      </div>
      {files.length === 0 ? (
        <p className="px-2 py-2 text-[11px] text-zinc-500">No files yet.</p>
      ) : (
        <ul className="space-y-0.5">
          {files.map((filePath) => (
            <li key={filePath}>
              <button
                type="button"
                onClick={() => onSelect?.(filePath)}
                className={`w-full flex items-center gap-1.5 px-2 py-1 rounded text-left truncate cursor-pointer transition ${
                  activePath === filePath
                    ? "bg-white/10 text-white font-semibold"
                    : "hover:bg-white/[0.05] text-zinc-400"
                }`}
              >
                <FileCode2 size={12} className="shrink-0" />
                <span className="truncate">{filePath}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
