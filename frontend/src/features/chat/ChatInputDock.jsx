import React, { useState, useMemo } from "react";
import { Paperclip, Send } from "lucide-react";
import { Button, IconButton, Kbd } from "../../components/ui";
import ModelSelector from "./ModelSelector";
import UsageMeter from "./UsageMeter";

const SLASH_COMMANDS = [
  { id: "/plan", label: "/plan — Create implementation plan" },
  { id: "/review", label: "/review — Review current diff" },
  { id: "/test", label: "/test — Run test suite" },
  { id: "/clear", label: "/clear — Clear conversation" },
];

export default function ChatInputDock({
  value,
  onChange,
  onSend,
  onAttach,
  model,
  onModelChange,
  usage,
  disabled = false,
}) {
  const [showSlash, setShowSlash] = useState(false);

  const slashMatches = useMemo(() => {
    if (!value?.startsWith("/")) return [];
    const q = value.toLowerCase();
    return SLASH_COMMANDS.filter((c) => c.id.startsWith(q));
  }, [value]);

  const handleChange = (e) => {
    const next = e.target.value;
    onChange?.(next);
    setShowSlash(next.startsWith("/") && !next.includes(" "));
  };

  const handleKeyDown = (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      if (value?.trim() && !disabled) onSend?.();
    }
  };

  return (
    <div className="relative border-t border-[var(--border-subtle)] bg-[var(--bg-surface)] p-3">
      {showSlash && slashMatches.length > 0 && (
        <div
          role="listbox"
          aria-label="Slash commands"
          className="absolute bottom-full left-3 right-3 mb-1 rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)] p-1 shadow-lg"
        >
          {slashMatches.map((cmd) => (
            <button
              key={cmd.id}
              type="button"
              role="option"
              onClick={() => {
                onChange?.(`${cmd.id} `);
                setShowSlash(false);
              }}
              className="flex w-full items-center rounded-[var(--radius-sm)] px-2.5 py-1.5 text-left text-xs text-[var(--text-primary)] hover:bg-[var(--bg-hover)]"
            >
              {cmd.label}
            </button>
          ))}
        </div>
      )}

      <textarea
        rows={2}
        value={value}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        disabled={disabled}
        placeholder="Message Agentra... (/ for commands, @ for files)"
        aria-label="Chat message input"
        className="w-full resize-none rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-canvas)] p-2.5 text-xs text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)]"
      />

      <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <IconButton label="Attach file" size="sm" onClick={onAttach}>
            <Paperclip className="h-3.5 w-3.5" />
          </IconButton>
          <ModelSelector value={model} onChange={onModelChange} />
        </div>

        <div className="flex items-center gap-3">
          {usage && <UsageMeter {...usage} />}
          <Button
            size="sm"
            disabled={disabled || !value?.trim()}
            onClick={onSend}
          >
            <Send className="h-3.5 w-3.5" />
            <span>Send</span>
            <Kbd>⌘↵</Kbd>
          </Button>
        </div>
      </div>
    </div>
  );
}
