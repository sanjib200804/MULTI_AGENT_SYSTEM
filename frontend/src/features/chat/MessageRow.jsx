import React, { useState, memo } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import { Copy, Check, User, Sparkles } from "lucide-react";

function extractText(node) {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(extractText).join("");
  if (React.isValidElement(node) && node.props?.children) {
    return extractText(node.props.children);
  }
  return "";
}

function CodeBlock({ className = "", children }) {
  const [copied, setCopied] = useState(false);
  const match = /language-(\w+)/.exec(className);
  const lang = match ? match[1] : "text";
  const text = extractText(children).replace(/\n$/, "");

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Clipboard unavailable
    }
  };

  return (
    <div className="my-2 overflow-hidden rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-canvas)]">
      <div className="flex items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1 text-[11px] text-[var(--text-secondary)]">
        <span className="font-mono uppercase">{lang}</span>
        <button
          type="button"
          onClick={handleCopy}
          aria-label="Copy code"
          className="inline-flex items-center gap-1 hover:text-[var(--text-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)]"
        >
          {copied ? <Check className="h-3 w-3 text-[var(--success)]" /> : <Copy className="h-3 w-3" />}
          <span>{copied ? "Copied" : "Copy"}</span>
        </button>
      </div>
      <pre className="overflow-x-auto p-3 text-xs font-mono leading-relaxed">
        <code className={className}>{children}</code>
      </pre>
    </div>
  );
}

export const MessageRow = memo(function MessageRow({ message, isStreaming = false }) {
  const isUser = message.role === "user";

  return (
    <div
      className={`flex gap-3 px-4 py-3 ${
        isUser ? "bg-transparent" : "bg-[var(--bg-surface)]/50 border-y border-[var(--border-subtle)]"
      }`}
      aria-live={isStreaming ? "polite" : undefined}
    >
      <div
        className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-[var(--radius-sm)] border ${
          isUser
            ? "border-[var(--border-default)] bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
            : "border-[var(--accent)]/40 bg-[var(--accent)]/15 text-[var(--accent)]"
        }`}
      >
        {isUser ? <User className="h-3.5 w-3.5" /> : <Sparkles className="h-3.5 w-3.5" />}
      </div>
      <div className="min-w-0 flex-1 text-xs leading-relaxed text-[var(--text-primary)]">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          rehypePlugins={[rehypeHighlight]}
          components={{
            code({ inline, className, children, ...props }) {
              if (inline) {
                return (
                  <code
                    className="rounded bg-[var(--bg-elevated)] px-1 py-0.5 font-mono text-[11px]"
                    {...props}
                  >
                    {children}
                  </code>
                );
              }
              return <CodeBlock className={className}>{children}</CodeBlock>;
            },
          }}
        >
          {message.content || ""}
        </ReactMarkdown>
      </div>
    </div>
  );
});
