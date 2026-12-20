import React, { useState } from "react";
import { Square, RotateCcw, Pencil, Send } from "lucide-react";
import { Button, Input, Kbd } from "../../components/ui";

export default function RunControls({
  isRunning = false,
  onStop,
  onSteer,
  onRegenerate,
  onEditResend,
}) {
  const [steerText, setSteerText] = useState("");

  const handleSteerSubmit = (e) => {
    e.preventDefault();
    if (!steerText.trim()) return;
    onSteer?.(steerText.trim());
    setSteerText("");
  };

  if (isRunning) {
    return (
      <div className="flex items-center gap-2 border-t border-[var(--border-subtle)] bg-[var(--bg-surface)] px-4 py-2">
        <Button size="sm" variant="danger" onClick={onStop}>
          <Square className="h-3 w-3" />
          <span>Stop</span>
          <Kbd>Esc</Kbd>
        </Button>
        <form onSubmit={handleSteerSubmit} className="flex flex-1 items-center gap-1.5">
          <Input
            value={steerText}
            onChange={(e) => setSteerText(e.target.value)}
            placeholder="Steer agent mid-run..."
            aria-label="Steer agent mid-run"
          />
          <Button type="submit" size="sm" variant="secondary">
            <Send className="h-3 w-3" />
            <span>Steer</span>
          </Button>
        </form>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-2 px-4 py-1.5">
      {onRegenerate && (
        <Button size="sm" variant="ghost" onClick={onRegenerate}>
          <RotateCcw className="h-3 w-3" />
          <span>Regenerate</span>
        </Button>
      )}
      {onEditResend && (
        <Button size="sm" variant="ghost" onClick={onEditResend}>
          <Pencil className="h-3 w-3" />
          <span>Edit & resend</span>
        </Button>
      )}
    </div>
  );
}
