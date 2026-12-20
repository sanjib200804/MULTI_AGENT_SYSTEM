import React from "react";
import { Rocket, RotateCcw, ExternalLink } from "lucide-react";
import { Dialog, Button, Badge } from "../../components/ui";

export default function DeployModal({ open, onClose, previewUrl, status = "ready", onDeploy, onRollback }) {
  return (
    <Dialog open={open} onClose={onClose} title="Deploy Preview">
      <div className="space-y-3 text-xs">
        <div className="flex items-center justify-between">
          <span className="text-[var(--text-secondary)]">Status</span>
          <Badge tone={status === "live" ? "success" : "neutral"}>{status}</Badge>
        </div>

        {previewUrl && (
          <div className="flex items-center justify-between rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-canvas)] px-2.5 py-2 font-mono text-[11px]">
            <span className="truncate">{previewUrl}</span>
            <a
              href={previewUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-[var(--accent)] hover:underline"
            >
              <span>Open</span>
              <ExternalLink className="h-3 w-3" />
            </a>
          </div>
        )}

        <div className="flex items-center justify-end gap-2 pt-2">
          {onRollback && (
            <Button size="sm" variant="secondary" onClick={onRollback}>
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Rollback</span>
            </Button>
          )}
          <Button size="sm" onClick={onDeploy}>
            <Rocket className="h-3.5 w-3.5" />
            <span>Deploy</span>
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
