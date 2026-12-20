import React from "react";
import { Check, RotateCcw } from "lucide-react";
import { Badge, Button } from "../../components/ui";

const STAGES = ["Idea", "PRD", "Architecture", "Tasks", "Code", "Tests"];

export default function SpecStepper({
  activeStage = "PRD",
  reqIds = [],
  onApprove,
  onRevise,
}) {
  const activeIdx = Math.max(0, STAGES.indexOf(activeStage));

  return (
    <div className="space-y-3 p-3">
      <div className="flex flex-wrap items-center gap-1.5">
        {STAGES.map((stage, idx) => {
          const tone =
            idx < activeIdx ? "success" : idx === activeIdx ? "accent" : "neutral";
          return (
            <Badge key={stage} tone={tone}>
              {stage}
            </Badge>
          );
        })}
      </div>

      {reqIds.length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-mono">
          <span className="text-[var(--text-muted)]">Traceability:</span>
          {reqIds.map((id) => (
            <Badge key={id} tone="neutral">
              {id}
            </Badge>
          ))}
        </div>
      )}

      <div className="flex items-center gap-2">
        <Button size="sm" onClick={() => onApprove?.(activeStage)}>
          <Check className="h-3.5 w-3.5" />
          <span>Approve {activeStage}</span>
        </Button>
        <Button size="sm" variant="secondary" onClick={() => onRevise?.(activeStage)}>
          <RotateCcw className="h-3.5 w-3.5" />
          <span>Revise</span>
        </Button>
      </div>
    </div>
  );
}
