import React, { useEffect, useRef, useState } from "react";
import { Terminal as TerminalIcon } from "lucide-react";

export default function TerminalPane({ workspaceId }) {
  const [lines, setLines] = useState([]);
  const [cmd, setCmd] = useState("");
  const wsRef = useRef(null);

  useEffect(() => {
    if (!workspaceId) return;
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${proto}//${window.location.host}/api/agent/workspaces/${encodeURIComponent(workspaceId)}/terminal`);
    wsRef.current = ws;
    ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        const out = [data.stdout, data.stderr].filter(Boolean).join("\n");
        if (out) setLines((prev) => [...prev, out]);
      } catch {
        setLines((prev) => [...prev, ev.data]);
      }
    };
    return () => ws.close();
  }, [workspaceId]);

  const sendCommand = (e) => {
    e.preventDefault();
    if (!cmd.trim() || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    setLines((prev) => [...prev, `$ ${cmd}`]);
    wsRef.current.send(cmd);
    setCmd("");
  };

  return (
    <div className="flex flex-col h-full bg-black text-zinc-100 font-mono text-xs">
      <div className="flex items-center gap-2 px-3 py-1.5 border-b border-white/10 text-[11px] text-zinc-400">
        <TerminalIcon size={12} />
        <span>Sandbox Terminal ({workspaceId || "default"})</span>
      </div>
      <pre className="flex-1 p-3 overflow-y-auto whitespace-pre-wrap custom-scrollbar">
        {lines.join("\n") || "Ready."}
      </pre>
      <form onSubmit={sendCommand} className="flex items-center border-t border-white/10 px-3 py-2 gap-2">
        <span className="text-emerald-400">$</span>
        <input
          value={cmd}
          onChange={(e) => setCmd(e.target.value)}
          placeholder="Enter command..."
          className="flex-1 bg-transparent focus:outline-none text-zinc-100"
        />
      </form>
    </div>
  );
}
