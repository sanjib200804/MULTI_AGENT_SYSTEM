import React from "react";

export function Input({ className = "", error = false, ...props }) {
  return (
    <input
      className={`h-8 w-full rounded-[var(--radius-md)] bg-[var(--bg-surface)] px-2.5 text-xs text-[var(--text-primary)] placeholder:text-[var(--text-muted)] border ${
        error ? "border-[var(--danger)]" : "border-[var(--border-default)]"
      } focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)] disabled:opacity-50 ${className}`}
      {...props}
    />
  );
}

export function Select({ className = "", children, ...props }) {
  return (
    <select
      className={`h-8 rounded-[var(--radius-md)] bg-[var(--bg-surface)] px-2.5 text-xs text-[var(--text-primary)] border border-[var(--border-default)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)] disabled:opacity-50 ${className}`}
      {...props}
    >
      {children}
    </select>
  );
}
