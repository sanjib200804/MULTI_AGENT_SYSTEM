import React, { useState, useRef, useEffect } from "react";
import { MessageSquare } from "lucide-react";
import { EmptyState } from "../../components/ui";
import { MessageRow } from "./MessageRow";

const WINDOW_STEP = 50;

export default function MessageList({ messages = [], isStreaming = false }) {
  const [visibleCount, setVisibleCount] = useState(WINDOW_STEP);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView?.({ behavior: "smooth" });
  }, [messages.length, isStreaming]);

  if (messages.length === 0) {
    return (
      <div className="flex flex-1 items-center justify-center p-6">
        <EmptyState
          icon={MessageSquare}
          title="Start a new session"
          description="Ask Agentra to build, debug, refactor, or review code."
        />
      </div>
    );
  }

  const startIdx = Math.max(0, messages.length - visibleCount);
  const visibleMessages = messages.slice(startIdx);

  return (
    <div className="flex-1 overflow-y-auto" role="log" aria-label="Chat messages">
      {startIdx > 0 && (
        <div className="flex justify-center py-2">
          <button
            type="button"
            onClick={() => setVisibleCount((c) => c + WINDOW_STEP)}
            className="rounded-[var(--radius-sm)] border border-[var(--border-default)] bg-[var(--bg-elevated)] px-3 py-1 text-xs text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
          >
            Load {Math.min(startIdx, WINDOW_STEP)} earlier messages
          </button>
        </div>
      )}
      {visibleMessages.map((msg, idx) => (
        <MessageRow
          key={msg.id || startIdx + idx}
          message={msg}
          isStreaming={isStreaming && startIdx + idx === messages.length - 1}
        />
      ))}
      <div ref={bottomRef} />
    </div>
  );
}
