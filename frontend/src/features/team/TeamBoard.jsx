import React, { useState } from "react";
import { ArrowRight, AlertCircle } from "lucide-react";
import { Badge, Drawer, EmptyState } from "../../components/ui";

const COLUMNS = [
  { id: "backlog", label: "Backlog" },
  { id: "running", label: "Running" },
  { id: "blocked", label: "Blocked" },
  { id: "review", label: "Review" },
  { id: "done", label: "Done" },
];

export default function TeamBoard({ tasks = [] }) {
  const [selectedAgent, setSelectedAgent] = useState(null);

  if (!tasks.length) {
    return (
      <div className="flex h-full items-center justify-center">
        <EmptyState title="No active team tasks" description="Multi-agent tasks will appear here." />
      </div>
    );
  }

  return (
    <>
      <div className="grid h-full grid-cols-1 gap-2 overflow-x-auto p-3 md:grid-cols-5">
        {COLUMNS.map((col) => {
          const colTasks = tasks.filter((t) => t.column === col.id);
          return (
            <div
              key={col.id}
              className="flex flex-col rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2"
            >
              <div className="mb-2 flex items-center justify-between text-xs font-semibold">
                <span>{col.label}</span>
                <Badge>{colTasks.length}</Badge>
              </div>
              <div className="space-y-2">
                {colTasks.map((task) => (
                  <button
                    key={task.id}
                    type="button"
                    onClick={() => setSelectedAgent(task)}
                    className="w-full rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-canvas)] p-2 text-left text-xs hover:border-[var(--accent)]"
                  >
                    <p className="font-medium text-[var(--text-primary)]">{task.title}</p>
                    <div className="mt-1.5 flex items-center justify-between text-[11px] text-[var(--text-secondary)]">
                      <span className="inline-flex items-center gap-1">
                        <span className="flex h-4 w-4 items-center justify-center rounded-full bg-[var(--accent)]/20 text-[10px] font-bold text-[var(--accent)]">
                          {(task.assignee || "A")[0].toUpperCase()}
                        </span>
                        <span>{task.assignee}</span>
                      </span>
                      {task.handoffTo && (
                        <span className="inline-flex items-center gap-0.5 text-[10px]">
                          <ArrowRight className="h-3 w-3" />
                          {task.handoffTo}
                        </span>
                      )}
                    </div>
                    {task.blocker && (
                      <div className="mt-1.5 flex items-center gap-1 text-[10px] text-[var(--danger)]">
                        <AlertCircle className="h-3 w-3" />
                        <span>{task.blocker}</span>
                      </div>
                    )}
                  </button>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      <Drawer
        open={Boolean(selectedAgent)}
        onClose={() => setSelectedAgent(null)}
        title={selectedAgent ? `Agent: ${selectedAgent.assignee}` : "Agent"}
      >
        {selectedAgent && (
          <div className="space-y-2 text-xs">
            <p className="font-medium text-[var(--text-primary)]">{selectedAgent.title}</p>
            <Badge tone="accent">{selectedAgent.column}</Badge>
            <p className="text-[var(--text-secondary)]">
              Direct agent message stream will appear here.
            </p>
          </div>
        )}
      </Drawer>
    </>
  );
}
