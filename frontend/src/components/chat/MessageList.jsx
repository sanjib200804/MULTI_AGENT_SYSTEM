import React, { useState, useCallback } from "react";
import { Copy, Check } from "lucide-react";
import MarkdownMessage from "../MarkdownMessage";
import ArtifactRenderer from "./ArtifactRenderer";
import ShinyText from "../ShinyText";
import TextType from "../TextType";
import ToolCallCard from "./ToolCallCard";
import { useThemeContext } from "../../context/ThemeContext";

export default function MessageList({
  messages,
  isThinking,
  thinkingLabel = "Thinking...",
  copiedId,
  handleCopy,
  messagesEndRef,
}) {
  const { theme } = useThemeContext();
  const [typedIds, setTypedIds] = useState({});

  const markTyped = useCallback((id) => {
    setTypedIds((prev) => (prev[id] ? prev : { ...prev, [id]: true }));
  }, []);

  return (
    <div className="max-w-3xl mx-auto w-full px-4 py-6 space-y-6 pb-44">
      {messages.map((msg) => {
        const isUser = msg.role === "user" || msg.sender === "user";
        const text = msg.content || msg.text || "";
        const timeString = msg.created_at
          ? new Date(msg.created_at).toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })
          : "Just now";

        return (
          <div
            key={msg.id}
            className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`group flex flex-col ${
                isUser ? "items-end" : "items-start"
              } max-w-[85%] w-full`}
            >
              {isUser ? (
                /* User Message Pill */
                <div className="rounded-2xl bg-slate-900 dark:bg-zinc-800/90 border border-slate-800 dark:border-white/15 text-white dark:text-zinc-100 px-4 py-2.5 text-sm sm:text-[15px] whitespace-pre-wrap leading-relaxed shadow-sm backdrop-blur-md">
                  {text}
                </div>
              ) : (
                /* Assistant Message Body */
                <div className="w-full text-sm sm:text-[15px] text-slate-800 dark:text-zinc-200 leading-relaxed font-normal">
                  {Array.isArray(msg.toolCalls) && msg.toolCalls.length > 0 && (
                    <div className="mb-2 space-y-1">
                      {msg.toolCalls.map((tool) => (
                        <ToolCallCard key={tool.call_id || tool.name} tool={tool} />
                      ))}
                    </div>
                  )}
                  {msg.animate && text && !typedIds[msg.id] && !/```/.test(text) ? (
                    <TextType
                      text={text}
                      as="div"
                      loop={false}
                      typingSpeed={12}
                      showCursor={true}
                      cursorCharacter="|"
                      cursorClassName="text-slate-500 dark:text-zinc-400"
                      className="w-full text-sm sm:text-[15px] text-slate-800 dark:text-zinc-200 leading-relaxed font-normal"
                      onTypingComplete={() => markTyped(msg.id)}
                    />
                  ) : (
                    <MarkdownMessage content={text} isUser={false} />
                  )}
                  {!isUser && msg.streaming && text && (
                    <span className="inline-block w-1.5 h-4 ml-0.5 align-middle bg-slate-900 dark:bg-white animate-pulse rounded-sm" />
                  )}

                  {/* Returned Images Grid */}
                  {msg.images && msg.images.length > 0 && (
                    <div className="mt-3 grid gap-2 grid-cols-2">
                      {msg.images.map((img, idx) => (
                        <img
                          key={idx}
                          src={img}
                          alt="Generated output"
                          className="rounded-xl border border-slate-200 dark:border-white/15 max-h-48 w-full object-cover shadow-sm"
                        />
                      ))}
                    </div>
                  )}

                  {/* Artifacts (Web Application Live Preview & Code View) */}
                  <ArtifactRenderer artifacts={msg.artifacts} content={text} />
                </div>
              )}

              {/* Action Toolbar */}
              <div
                className={`mt-1 flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity ${
                  isUser ? "flex-row-reverse" : ""
                }`}
              >
                <span className="text-[10px] text-slate-500 dark:text-zinc-500 font-mono">
                  {timeString}
                </span>
                {!isUser && (
                  <button
                    onClick={() => handleCopy(msg.id, text)}
                    className="flex items-center gap-1 px-1.5 py-0.5 text-[10px] font-medium text-slate-500 dark:text-zinc-400 hover:text-slate-900 dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/10 rounded transition cursor-pointer"
                  >
                    {copiedId === msg.id ? (
                      <>
                        <Check size={10} className="text-slate-900 dark:text-white" />
                        <span className="text-slate-900 dark:text-white font-semibold">Copied</span>
                      </>
                    ) : (
                      <>
                        <Copy size={10} />
                        <span>Copy</span>
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>
          </div>
        );
      })}

      {/* Thinking Indicator */}
      {isThinking && (
        <div className="flex items-center">
          <div className="flex items-center gap-2 rounded-xl bg-white/90 dark:bg-zinc-900/90 border border-slate-200 dark:border-white/15 px-4 py-2.5 text-xs text-slate-700 dark:text-zinc-300 shadow-sm backdrop-blur-md">
            <span className="size-2 rounded-full bg-slate-900 dark:bg-white animate-ping" />
            <ShinyText
              text={thinkingLabel}
              color={theme === "dark" ? "#a1a1aa" : "#71717a"}
              shineColor={theme === "dark" ? "#ffffff" : "#09090b"}
              speed={2}
              className="font-mono"
            />
          </div>
        </div>
      )}

      <div ref={messagesEndRef} />
    </div>
  );
}
