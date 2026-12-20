import React, { useState } from "react";

export function Tooltip({ content, children }) {
  const [open, setOpen] = useState(false);
  return (
    <span
      className="relative inline-flex"
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onBlur={() => setOpen(false)}
    >
      {children}
      {open && content && (
        <span
          role="tooltip"
          className="pointer-events-none absolute bottom-full left-1/2 z-[var(--z-toast)] mb-1.5 -translate-x-1/2 whitespace-nowrap rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-elevated)] px-2 py-1 text-[11px] text-[var(--text-primary)] shadow-sm"
        >
          {content}
        </span>
      )}
    </span>
  );
}
