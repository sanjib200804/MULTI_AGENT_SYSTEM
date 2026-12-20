import React from "react";
import { Badge } from "../../components/ui";

export default function UsageMeter({
  tokensUsed = 0,
  contextLimit = 128000,
  costUsd = 0,
  budgetUsd = 5,
}) {
  const pct = Math.min(100, Math.round((tokensUsed / Math.max(1, contextLimit)) * 100));
  const budgetPct = budgetUsd > 0 ? (costUsd / budgetUsd) * 100 : 0;

  const tone =
    budgetPct >= 100 ? "danger" : budgetPct >= 80 ? "warn" : "neutral";

  return (
    <div className="flex items-center gap-2 text-[11px] font-mono text-[var(--text-secondary)]">
      <span>{pct}% ctx</span>
      <span>·</span>
      <span>${costUsd.toFixed(3)}</span>
      {budgetPct >= 100 && <Badge tone="danger">Budget 100%</Badge>}
      {budgetPct >= 80 && budgetPct < 100 && <Badge tone="warn">Budget 80%+</Badge>}
      {budgetPct < 80 && <Badge tone={tone}>{tokensUsed.toLocaleString()} tok</Badge>}
    </div>
  );
}
