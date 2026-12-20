import React from "react";
import { Badge, Button, EmptyState } from "../../components/ui";

export default function MarketplacePage({ plugins = [], onToggle }) {
  return (
    <div className="mx-auto max-w-4xl space-y-4 p-6 text-[var(--text-primary)]">
      <h1 className="text-base font-semibold">Plugin Marketplace</h1>
      {plugins.length === 0 ? (
        <EmptyState title="No plugins available" description="Plugins will appear here." />
      ) : (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {plugins.map((p) => (
            <div
              key={p.id}
              className="flex items-center justify-between rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)] p-3 text-xs"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-semibold">{p.name}</span>
                  <Badge tone={p.enabled ? "success" : "neutral"}>
                    {p.enabled ? "Enabled" : "Disabled"}
                  </Badge>
                </div>
                <p className="text-[var(--text-secondary)]">{p.description}</p>
              </div>
              <Button
                size="sm"
                variant={p.enabled ? "secondary" : "primary"}
                onClick={() => onToggle?.(p.id)}
              >
                {p.enabled ? "Disable" : "Enable"}
              </Button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
