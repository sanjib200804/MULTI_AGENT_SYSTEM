import React, { useState } from "react";
import { Badge, Dialog } from "../../components/ui";

export default function VerificationBadge({ verifications = [] }) {
  const [selected, setSelected] = useState(null);

  if (!verifications.length) return null;

  return (
    <>
      <div className="my-1.5 flex flex-wrap items-center gap-1.5">
        {verifications.map((v, i) => {
          const tone =
            v.status === "pass"
              ? "success"
              : v.status === "fail"
              ? "danger"
              : "accent";
          return (
            <button
              key={v.kind || i}
              type="button"
              onClick={() => setSelected(v)}
              className="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)] rounded-[var(--radius-sm)]"
            >
              <Badge tone={tone}>
                <span>{v.kind}</span>
                <span>· {v.status}</span>
                {v.retries > 0 && <span>({v.retries} retries)</span>}
              </Badge>
            </button>
          );
        })}
      </div>

      <Dialog
        open={Boolean(selected)}
        onClose={() => setSelected(null)}
        title={selected ? `Verification: ${selected.kind}` : "Verification"}
      >
        <pre className="max-h-72 overflow-y-auto rounded bg-[var(--bg-canvas)] p-3 font-mono text-xs text-[var(--text-primary)] whitespace-pre-wrap">
          {selected?.evidence || "No evidence recorded."}
        </pre>
      </Dialog>
    </>
  );
}
