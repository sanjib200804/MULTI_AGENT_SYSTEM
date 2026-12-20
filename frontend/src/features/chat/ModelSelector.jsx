import React from "react";
import { Select } from "../../components/ui";

const DEFAULT_MODELS = [
  { id: "auto", label: "Auto (Router)" },
  { id: "claude-sonnet-4", label: "Claude Sonnet 4" },
  { id: "gpt-4.1", label: "GPT-4.1" },
  { id: "gemini-2.5-pro", label: "Gemini 2.5 Pro" },
];

export default function ModelSelector({ value = "auto", onChange, models = DEFAULT_MODELS }) {
  return (
    <Select
      aria-label="Select model"
      value={value}
      onChange={(e) => onChange?.(e.target.value)}
      className="h-7 text-[11px]"
    >
      {models.map((m) => (
        <option key={m.id} value={m.id}>
          {m.label}
        </option>
      ))}
    </Select>
  );
}
