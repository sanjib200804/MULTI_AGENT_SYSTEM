import React from "react";

const MODELS = [
  { id: "openai", label: "OpenAI (gpt-4o-mini)" },
  { id: "groq", label: "Groq (Llama 3.3 70B)" },
  { id: "mistral", label: "Mistral (Small)" },
  { id: "gemini", label: "Gemini (Flash)" },
];

export default function ModelSelector({ value = "openai", onChange }) {
  return (
    <select
      aria-label="Model selector"
      value={value}
      onChange={(e) => onChange?.(e.target.value)}
      className="px-2.5 py-1 rounded-lg border border-slate-200 dark:border-white/10 bg-white dark:bg-zinc-900 text-xs font-mono text-slate-800 dark:text-zinc-200 focus:outline-none cursor-pointer"
    >
      {MODELS.map((m) => (
        <option key={m.id} value={m.id}>
          {m.label}
        </option>
      ))}
    </select>
  );
}
