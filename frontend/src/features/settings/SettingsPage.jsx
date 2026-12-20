import React, { useState } from "react";
import { Tabs, Input, Button, Badge } from "../../components/ui";

const TABS = [
  { id: "models", label: "Models" },
  { id: "keys", label: "BYO Keys" },
  { id: "budgets", label: "Budgets" },
  { id: "permissions", label: "Permissions" },
  { id: "teams", label: "Teams" },
  { id: "api_keys", label: "API Keys" },
];

export default function SettingsPage({ onSave }) {
  const [tab, setTab] = useState("budgets");
  const [budgetUsd, setBudgetUsd] = useState("10");
  const [byoKey, setByoKey] = useState("");
  const [saved, setSaved] = useState(false);

  const handleSave = (e) => {
    e.preventDefault();
    setSaved(true);
    onSave?.({ budgetUsd: Number(budgetUsd), byoKey });
  };

  return (
    <div className="mx-auto max-w-3xl space-y-4 p-6 text-[var(--text-primary)]">
      <div className="flex items-center justify-between">
        <h1 className="text-base font-semibold">Settings</h1>
        {saved && <Badge tone="success">Saved</Badge>}
      </div>

      <Tabs tabs={TABS} activeId={tab} onChange={setTab} />

      <form onSubmit={handleSave} className="space-y-4 rounded-[var(--radius-md)] border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
        {tab === "budgets" && (
          <div className="space-y-1.5">
            <label htmlFor="budget-cap" className="text-xs font-medium">
              Monthly Budget Cap (USD)
            </label>
            <Input
              id="budget-cap"
              type="number"
              min="1"
              value={budgetUsd}
              onChange={(e) => setBudgetUsd(e.target.value)}
            />
          </div>
        )}
        {tab === "keys" && (
          <div className="space-y-1.5">
            <label htmlFor="byo-key" className="text-xs font-medium">
              Provider API Key
            </label>
            <Input
              id="byo-key"
              type="password"
              value={byoKey}
              onChange={(e) => setByoKey(e.target.value)}
              placeholder="sk-..."
            />
          </div>
        )}
        {tab !== "budgets" && tab !== "keys" && (
          <p className="text-xs text-[var(--text-secondary)]">
            Configure {tab.replace("_", " ")} preferences for your workspace.
          </p>
        )}

        <Button type="submit" size="sm">
          Save changes
        </Button>
      </form>
    </div>
  );
}
