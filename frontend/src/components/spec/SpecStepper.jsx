import React from "react";

const STAGES = ["idea", "prd", "architecture", "tasks", "code", "tests"];

export default function SpecStepper({ currentStage = "idea", approvedStages = [] }) {
  return (
    <div className="flex items-center gap-1.5 overflow-x-auto px-3 py-2 bg-zinc-950 border-b border-white/10 text-[11px] font-mono">
      {STAGES.map((stage, idx) => {
        const done = approvedStages.includes(stage);
        const active = stage === currentStage;
        return (
          <React.Fragment key={stage}>
            <span
              className={`px-2 py-0.5 rounded capitalize ${
                done
                  ? "bg-emerald-500/20 text-emerald-300"
                  : active
                  ? "bg-white text-black font-semibold"
                  : "bg-zinc-900 text-zinc-500"
              }`}
            >
              {stage}
            </span>
            {idx < STAGES.length - 1 && <span className="text-zinc-600">→</span>}
          </React.Fragment>
        );
      })}
    </div>
  );
}
