import React, { useState } from "react";
import { Copy, Check } from "lucide-react";
import { Dialog, Button, Input } from "../../components/ui";

export function ShareModal({ open, onClose, shareUrl = "" }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard?.writeText?.(shareUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <Dialog open={open} onClose={onClose} title="Share & Fork Session">
      <div className="flex items-center gap-2">
        <Input value={shareUrl} readOnly aria-label="Share URL" />
        <Button size="sm" onClick={handleCopy}>
          {copied ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
          <span>{copied ? "Copied" : "Copy"}</span>
        </Button>
      </div>
    </Dialog>
  );
}

export function PresenceBar({ users = [] }) {
  if (!users.length) return null;
  return (
    <div className="flex items-center -space-x-1.5" aria-label="Active collaborators">
      {users.map((u) => (
        <span
          key={u.id}
          title={u.name}
          className="flex h-6 w-6 items-center justify-center rounded-full border border-[var(--bg-surface)] bg-[var(--accent)] text-[10px] font-bold text-white"
        >
          {(u.name || "U")[0].toUpperCase()}
        </span>
      ))}
    </div>
  );
}
