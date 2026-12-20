import React, { useEffect } from "react";
import { ShieldAlert, Check, X, ShieldCheck } from "lucide-react";
import { Badge, Button, Kbd } from "../../components/ui";

const RISK_TONE = {
  high: "danger",
  medium: "warn",
  low: "neutral",
};

export default function ApprovalCard({ approval, onDecision }) {
  const isPending = approval.status === "pending";

  useEffect(() => {
    if (!isPending) return;
    const onKey = (e) => {
      const tag = e.target?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (e.key.toLowerCase() === "a") onDecision?.(approval.id, "approve");
      if (e.key.toLowerCase() === "r") onDecision?.(approval.id, "reject");
      if (e.key.toLowerCase() === "s") onDecision?.(approval.id, "allow_session");
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [isPending, approval.id, onDecision]);

  return (
    <div
      role="region"
      aria-label={`Approval required for ${approval.toolName}`}
      className="my-2 rounded-[var(--radius-md)] border border-[var(--warn)]/40 bg-[var(--warn)]/5 p-3 space-y-2"
    >
      <div className="flex items-center justify-between text-xs">
        <span className="flex items-center gap-2 font-medium text-[var(--text-primary)]">
          <ShieldAlert className="h-4 w-4 text-[var(--warn)]" />
          <span>Approval required: {approval.toolName}</span>
        </span>
        <Badge tone={RISK_TONE[approval.risk] || "warn"}>{approval.risk || "medium"} risk</Badge>
      </div>

      {(approval.command || approval.diff) && (
        <pre className="max-h-40 overflow-auto rounded bg-[var(--bg-canvas)] p-2 font-mono text-[11px] text-[var(--text-primary)]">
          {approval.command || approval.diff}
        </pre>
      )}

      {isPending ? (
        <div className="flex flex-wrap items-center gap-2">
          <Button size="sm" onClick={() => onDecision?.(approval.id, "approve")}>
            <Check className="h-3.5 w-3.5" />
            <span>Approve</span>
            <Kbd>A</Kbd>
          </Button>
          <Button
            size="sm"
            variant="secondary"
            onClick={() => onDecision?.(approval.id, "allow_session")}
          >
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Allow for session</span>
            <Kbd>S</Kbd>
          </Button>
          <Button
            size="sm"
            variant="danger"
            onClick={() => onDecision?.(approval.id, "reject")}
          >
            <X className="h-3.5 w-3.5" />
            <span>Reject</span>
            <Kbd>R</Kbd>
          </Button>
        </div>
      ) : (
        <Badge tone={approval.status === "approved" ? "success" : "danger"}>
          {approval.status}
        </Badge>
      )}
    </div>
  );
}
