import React, { useState, useRef, useEffect } from "react";

export function ResizablePanels({
  left,
  right,
  initialLeftWidth = 52,
  minLeft = 25,
  maxLeft = 75,
  className = "",
}) {
  const [leftPct, setLeftPct] = useState(initialLeftWidth);
  const draggingRef = useRef(false);
  const containerRef = useRef(null);

  useEffect(() => {
    const onMove = (e) => {
      if (!draggingRef.current || !containerRef.current) return;
      const rect = containerRef.current.getBoundingClientRect();
      const pct = ((e.clientX - rect.left) / rect.width) * 100;
      setLeftPct(Math.min(maxLeft, Math.max(minLeft, pct)));
    };
    const onUp = () => {
      draggingRef.current = false;
    };
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
  }, [minLeft, maxLeft]);

  return (
    <div ref={containerRef} className={`flex h-full w-full overflow-hidden ${className}`}>
      <div style={{ width: `${leftPct}%` }} className="h-full min-w-0 overflow-hidden">
        {left}
      </div>
      <div
        role="separator"
        aria-orientation="vertical"
        onMouseDown={() => {
          draggingRef.current = true;
        }}
        className="w-1 cursor-col-resize bg-[var(--border-subtle)] hover:bg-[var(--accent)] transition-colors duration-100"
      />
      <div style={{ width: `${100 - leftPct}%` }} className="h-full min-w-0 overflow-hidden">
        {right}
      </div>
    </div>
  );
}
