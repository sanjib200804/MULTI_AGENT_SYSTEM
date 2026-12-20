import React from "react";

const TONES = {
  neutral:
    "bg-[var(--bg-elevated)] text-[var(--text-secondary)] border-[var(--border-subtle)]",
  accent:
    "bg-[var(--accent)]/15 text-[var(--accent)] border-[var(--accent)]/30",
  success:
    "bg-[var(--success)]/15 text-[var(--success)] border-[var(--success)]/30",
  warn: "bg-[var(--warn)]/15 text-[var(--warn)] border-[var(--warn)]/30",
  danger:
    "bg-[var(--danger)]/15 text-[var(--danger)] border-[var(--danger)]/30",
};

export function Badge({ tone = "neutral", className = "", children }) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-[var(--radius-sm)] border px-1.5 py-0.5 text-[11px] font-medium leading-none ${TONES[tone] || TONES.neutral} ${className}`}
    >
      {children}
    </span>
  );
}

export function Kbd({ className = "", children }) {
  return (
    <kbd
      className={`inline-flex items-center justify-center rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-elevated)] px-1.5 py-0.5 font-mono text-[10px] text-[var(--text-secondary)] ${className}`}
    >
      {children}
    </kbd>
  );
}
