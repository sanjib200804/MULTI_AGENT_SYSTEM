import React from "react";
import { AlertTriangle, Inbox } from "lucide-react";
import { Button } from "./Button";

export function Skeleton({ className = "" }) {
  return (
    <div
      aria-hidden="true"
      className={`animate-pulse rounded-[var(--radius-md)] bg-[var(--bg-elevated)] ${className}`}
    />
  );
}

export function EmptyState({
  icon: Icon = Inbox,
  title = "Nothing here yet",
  description,
  actionLabel,
  onAction,
}) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 p-6 text-center">
      <Icon className="h-8 w-8 text-[var(--text-muted)]" />
      <p className="text-sm font-medium text-[var(--text-primary)]">{title}</p>
      {description && (
        <p className="max-w-xs text-xs text-[var(--text-secondary)]">{description}</p>
      )}
      {actionLabel && onAction && (
        <Button size="sm" variant="secondary" onClick={onAction} className="mt-1">
          {actionLabel}
        </Button>
      )}
    </div>
  );
}

export function ErrorState({
  title = "Something went wrong",
  description,
  onRetry,
}) {
  return (
    <div
      role="alert"
      className="flex flex-col items-center justify-center gap-2 rounded-[var(--radius-lg)] border border-[var(--danger)]/30 bg-[var(--danger)]/5 p-6 text-center"
    >
      <AlertTriangle className="h-7 w-7 text-[var(--danger)]" />
      <p className="text-sm font-medium text-[var(--text-primary)]">{title}</p>
      {description && (
        <p className="max-w-xs text-xs text-[var(--text-secondary)]">{description}</p>
      )}
      {onRetry && (
        <Button size="sm" variant="secondary" onClick={onRetry} className="mt-1">
          Retry
        </Button>
      )}
    </div>
  );
}
