import React, { useState, useMemo } from "react";
import { Trash2, Save } from "lucide-react";
import { Badge, Button, IconButton, Input, Tabs, EmptyState } from "../../components/ui";

export default function ProjectBrain({
  memories = [],
  agentsMd = "",
  onDeleteMemory,
  onSaveAgentsMd,
}) {
  const [tab, setTab] = useState("memories");
  const [query, setQuery] = useState("");
  const [mdText, setMdText] = useState(agentsMd);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return memories;
    return memories.filter((m) => m.content.toLowerCase().includes(q));
  }, [memories, query]);

  return (
    <div className="flex h-full flex-col p-3 space-y-3">
      <Tabs
        tabs={[
          { id: "memories", label: "Memories" },
          { id: "agents_md", label: "AGENTS.md" },
        ]}
        activeId={tab}
        onChange={setTab}
      />

      {tab === "memories" ? (
        <div className="space-y-2">
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search memories..."
            aria-label="Search memories"
          />
          {filtered.length === 0 ? (
            <EmptyState title="No memories" description="Decisions, preferences, and lessons appear here." />
          ) : (
            <ul className="space-y-1.5">
              {filtered.map((m) => (
                <li
                  key={m.id}
                  className="flex items-center justify-between rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-surface)] px-2.5 py-2 text-xs"
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <Badge tone="accent">{m.kind}</Badge>
                    <span className="truncate text-[var(--text-primary)]">{m.content}</span>
                  </div>
                  {onDeleteMemory && (
                    <IconButton
                      label="Delete memory"
                      size="sm"
                      onClick={() => onDeleteMemory(m.id)}
                    >
                      <Trash2 className="h-3.5 w-3.5 text-[var(--danger)]" />
                    </IconButton>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      ) : (
        <div className="flex flex-1 flex-col space-y-2">
          <textarea
            value={mdText}
            onChange={(e) => setMdText(e.target.value)}
            aria-label="AGENTS.md editor"
            className="flex-1 min-h-40 rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-canvas)] p-2.5 font-mono text-xs text-[var(--text-primary)]"
          />
          <div className="flex justify-end">
            <Button size="sm" onClick={() => onSaveAgentsMd?.(mdText)}>
              <Save className="h-3.5 w-3.5" />
              <span>Save AGENTS.md</span>
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
