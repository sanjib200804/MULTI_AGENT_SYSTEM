import React from "react";

export function Tabs({ tabs = [], activeId, onChange, className = "" }) {
  return (
    <div
      role="tablist"
      className={`inline-flex items-center gap-1 border-b border-[var(--border-subtle)] ${className}`}
    >
      {tabs.map((tab) => {
        const active = tab.id === activeId;
        return (
          <button
            key={tab.id}
            role="tab"
            type="button"
            aria-selected={active}
            onClick={() => onChange?.(tab.id)}
            className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs font-medium border-b-2 transition-colors duration-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)] ${
              active
                ? "border-[var(--accent)] text-[var(--text-primary)]"
                : "border-transparent text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            }`}
          >
            {tab.icon}
            <span>{tab.label}</span>
          </button>
        );
      })}
    </div>
  );
}
