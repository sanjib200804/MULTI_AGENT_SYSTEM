import React, { useMemo, useState } from "react";
import {
  X,
  Eye,
  Code,
  GitCompare,
  Download,
  Copy,
  Check,
  FileCode,
} from "lucide-react";

function buildPreviewDoc(artifact) {
  const files = artifact?.files || [];
  if (files.length === 0 && artifact?.content) {
    return artifact.content;
  }
  const htmlFile = files.find((f) => f.name === "index.html") || files[0] || { content: "" };
  const cssFile = files.find((f) => f.name === "style.css");
  const jsFile = files.find((f) => f.name === "script.js");
  let html = htmlFile.content || "";
  if (cssFile) {
    html = html.includes("</head>")
      ? html.replace("</head>", `<style>${cssFile.content}</style></head>`)
      : `<style>${cssFile.content}</style>${html}`;
  }
  if (jsFile) {
    html = html.includes("</body>")
      ? html.replace("</body>", `<script>${jsFile.content}</script></body>`)
      : `${html}<script>${jsFile.content}</script>`;
  }
  return html;
}

function getFileText(artifact, fileIdx = 0) {
  const files = artifact?.files || [];
  if (files.length > 0) {
    return files[fileIdx]?.content || "";
  }
  return artifact?.content || "";
}

function computeSimpleDiff(prevText = "", nextText = "") {
  const prevLines = prevText.split("\n");
  const nextLines = nextText.split("\n");
  const maxLen = Math.max(prevLines.length, nextLines.length);
  const rows = [];
  for (let i = 0; i < maxLen; i++) {
    const a = prevLines[i];
    const b = nextLines[i];
    if (a === b) {
      rows.push({ kind: "same", text: b ?? "" });
    } else {
      if (a !== undefined) rows.push({ kind: "del", text: a });
      if (b !== undefined) rows.push({ kind: "add", text: b });
    }
  }
  return rows;
}

export default function ArtifactPane({
  artifacts = [],
  activeIndex = 0,
  onSelectIndex,
  onClose,
}) {
  const [tab, setTab] = useState("preview"); // "preview" | "code" | "diff"
  const [fileIdx, setFileIdx] = useState(0);
  const [copied, setCopied] = useState(false);

  const safeIdx = Math.min(Math.max(0, activeIndex), Math.max(0, artifacts.length - 1));
  const artifact = artifacts[safeIdx];
  const prevArtifact = safeIdx > 0 ? artifacts[safeIdx - 1] : null;
  const files = artifact?.files || [];

  const currentCode = useMemo(() => getFileText(artifact, fileIdx), [artifact, fileIdx]);
  const prevCode = useMemo(() => getFileText(prevArtifact, fileIdx), [prevArtifact, fileIdx]);
  const diffRows = useMemo(
    () => (tab === "diff" ? computeSimpleDiff(prevCode, currentCode) : []),
    [tab, prevCode, currentCode]
  );
  const srcDoc = useMemo(() => buildPreviewDoc(artifact), [artifact]);

  if (!artifact) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(currentCode);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleDownload = () => {
    const filename = files[fileIdx]?.name || `${(artifact.title || "artifact").toLowerCase().replace(/\s+/g, "-")}.${artifact.language === "html" ? "html" : "txt"}`;
    const blob = new Blob([currentCode], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <aside className="hidden lg:flex w-[44%] min-w-[380px] max-w-[680px] h-screen flex-col border-l border-slate-200 dark:border-white/10 bg-white dark:bg-zinc-950 z-30 shrink-0">
      {/* Header */}
      <div className="flex items-center justify-between gap-2 px-4 py-3 border-b border-slate-200 dark:border-white/10">
        <div className="min-w-0">
          <h3 className="text-xs font-bold text-slate-900 dark:text-white truncate">
            {artifact.title || "Artifact Preview"}
          </h3>
          {artifacts.length > 1 && (
            <div className="flex items-center gap-1 mt-1">
              {artifacts.map((_, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => onSelectIndex?.(i)}
                  className={`px-1.5 py-0.5 rounded text-[10px] font-mono cursor-pointer transition ${
                    i === safeIdx
                      ? "bg-black text-white dark:bg-white dark:text-black font-bold"
                      : "bg-slate-100 dark:bg-white/10 text-slate-600 dark:text-zinc-400 hover:text-black dark:hover:text-white"
                  }`}
                >
                  v{i + 1}
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={() => setTab("preview")}
            className={`inline-flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold cursor-pointer transition ${
              tab === "preview"
                ? "bg-black text-white dark:bg-white dark:text-black"
                : "text-slate-600 dark:text-zinc-400 hover:bg-slate-100 dark:hover:bg-white/10"
            }`}
          >
            <Eye size={12} />
            <span>Preview</span>
          </button>
          <button
            type="button"
            onClick={() => setTab("code")}
            className={`inline-flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold cursor-pointer transition ${
              tab === "code"
                ? "bg-black text-white dark:bg-white dark:text-black"
                : "text-slate-600 dark:text-zinc-400 hover:bg-slate-100 dark:hover:bg-white/10"
            }`}
          >
            <Code size={12} />
            <span>Code</span>
          </button>
          <button
            type="button"
            onClick={() => setTab("diff")}
            className={`inline-flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold cursor-pointer transition ${
              tab === "diff"
                ? "bg-black text-white dark:bg-white dark:text-black"
                : "text-slate-600 dark:text-zinc-400 hover:bg-slate-100 dark:hover:bg-white/10"
            }`}
            title="Compare with previous version"
          >
            <GitCompare size={12} />
            <span>Diff</span>
          </button>
          <button
            type="button"
            onClick={handleCopy}
            className="p-1.5 rounded-lg text-slate-500 hover:text-black dark:text-zinc-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/10 cursor-pointer"
            title="Copy code"
          >
            {copied ? <Check size={13} /> : <Copy size={13} />}
          </button>
          <button
            type="button"
            onClick={handleDownload}
            className="p-1.5 rounded-lg text-slate-500 hover:text-black dark:text-zinc-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/10 cursor-pointer"
            title="Download file"
          >
            <Download size={13} />
          </button>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-500 hover:text-black dark:text-zinc-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/10 cursor-pointer"
            title="Close pane"
          >
            <X size={14} />
          </button>
        </div>
      </div>

      {/* File Tabs (when multi-file artifact) */}
      {files.length > 1 && (
        <div className="flex items-center gap-1 px-3 py-1.5 border-b border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-zinc-900 overflow-x-auto">
          {files.map((f, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => setFileIdx(idx)}
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-[11px] font-mono cursor-pointer transition ${
                idx === fileIdx
                  ? "bg-black text-white dark:bg-white dark:text-black font-semibold"
                  : "text-slate-600 dark:text-zinc-400 hover:bg-slate-200 dark:hover:bg-white/10"
              }`}
            >
              <FileCode size={11} />
              <span>{f.name}</span>
            </button>
          ))}
        </div>
      )}

      {/* Body */}
      {tab === "preview" && (
        <iframe
          srcDoc={srcDoc}
          title={artifact.title || "Artifact Split Preview"}
          className="flex-1 w-full border-0 bg-white"
          sandbox="allow-scripts allow-modals allow-forms"
        />
      )}

      {tab === "code" && (
        <pre className="flex-1 p-4 overflow-auto bg-[#100c1e] text-purple-100/90 text-[11px] font-mono leading-6 custom-scrollbar whitespace-pre">
          <code>{currentCode}</code>
        </pre>
      )}

      {tab === "diff" && (
        <div className="flex-1 overflow-auto bg-[#100c1e] text-[11px] font-mono leading-5 custom-scrollbar p-2">
          {!prevArtifact && (
            <p className="px-2 py-1 text-zinc-400 text-[10px]">
              Showing initial version (no previous version to compare).
            </p>
          )}
          {diffRows.map((row, idx) => (
            <div
              key={idx}
              className={`px-2 whitespace-pre ${
                row.kind === "add"
                  ? "bg-emerald-500/20 text-emerald-200"
                  : row.kind === "del"
                  ? "bg-rose-500/20 text-rose-200"
                  : "text-zinc-400"
              }`}
            >
              <span className="inline-block w-4 select-none opacity-70">
                {row.kind === "add" ? "+" : row.kind === "del" ? "-" : " "}
              </span>
              {row.text}
            </div>
          ))}
        </div>
      )}
    </aside>
  );
}
