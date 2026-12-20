import React, { useEffect, useRef, useState } from "react";
import { Terminal as XTerm } from "@xterm/xterm";
import { FitAddon } from "@xterm/addon-fit";
import { Trash2, Copy } from "lucide-react";
import { Badge, IconButton } from "../../components/ui";
import { createReconnectingWebSocket } from "../../lib/stream";

export default function TerminalPane({ wsUrl }) {
  const containerRef = useRef(null);
  const termRef = useRef(null);
  const [status, setStatus] = useState("connecting");

  useEffect(() => {
    if (!containerRef.current) return;

    const term = new XTerm({
      fontSize: 12,
      fontFamily: "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace",
      theme: { background: "#09090b", foreground: "#f4f4f5" },
    });
    const fitAddon = new FitAddon();
    term.loadAddon(fitAddon);
    term.open(containerRef.current);
    fitAddon.fit();
    termRef.current = term;

    const onResize = () => fitAddon.fit();
    window.addEventListener("resize", onResize);

    let socket = null;
    if (wsUrl) {
      socket = createReconnectingWebSocket(wsUrl, {
        onOpen: () => setStatus("connected"),
        onClose: () => setStatus("reconnecting"),
        onMessage: (data) => term.write(data),
      });
      term.onData((data) => socket?.send(data));
    } else {
      setStatus("idle");
    }

    return () => {
      window.removeEventListener("resize", onResize);
      socket?.close();
      term.dispose();
    };
  }, [wsUrl]);

  const handleClear = () => termRef.current?.clear();
  const handleCopy = async () => {
    const sel = termRef.current?.getSelection?.() || "";
    if (sel) await navigator.clipboard?.writeText?.(sel);
  };

  return (
    <div className="flex h-full flex-col bg-[#09090b]">
      <div className="flex items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1.5">
        <Badge tone={status === "connected" ? "success" : "neutral"}>{status}</Badge>
        <div className="flex items-center gap-1">
          <IconButton label="Copy selection" size="sm" onClick={handleCopy}>
            <Copy className="h-3.5 w-3.5" />
          </IconButton>
          <IconButton label="Clear terminal" size="sm" onClick={handleClear}>
            <Trash2 className="h-3.5 w-3.5" />
          </IconButton>
        </div>
      </div>
      <div ref={containerRef} className="flex-1 min-h-0 p-2" />
    </div>
  );
}
