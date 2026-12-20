import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import SettingsPage from "../features/settings/SettingsPage";
import DeployModal from "../features/workspace/DeployModal";
import MarketplacePage from "../features/marketplace/MarketplacePage";
import { ShareModal, PresenceBar } from "../features/chat/ShareModal";

describe("Milestone E Platform", () => {
  it("saves SettingsPage budget", () => {
    const onSave = vi.fn();
    render(<SettingsPage onSave={onSave} />);
    fireEvent.change(screen.getByLabelText("Monthly Budget Cap (USD)"), {
      target: { value: "25" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Save changes" }));
    expect(onSave).toHaveBeenCalledWith({ budgetUsd: 25, byoKey: "" });
  });

  it("triggers Deploy and Rollback in DeployModal", () => {
    const onDeploy = vi.fn();
    const onRollback = vi.fn();
    render(
      <DeployModal
        open={true}
        onClose={() => {}}
        previewUrl="https://preview.agentra.dev"
        onDeploy={onDeploy}
        onRollback={onRollback}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /Deploy/i }));
    fireEvent.click(screen.getByRole("button", { name: /Rollback/i }));
    expect(onDeploy).toHaveBeenCalledTimes(1);
    expect(onRollback).toHaveBeenCalledTimes(1);
  });

  it("toggles plugins in MarketplacePage and renders ShareModal + PresenceBar", () => {
    const onToggle = vi.fn();
    render(
      <div>
        <MarketplacePage
          plugins={[{ id: "p1", name: "GitHub", description: "Repo sync", enabled: false }]}
          onToggle={onToggle}
        />
        <PresenceBar users={[{ id: "u1", name: "Alice" }]} />
        <ShareModal open={true} onClose={() => {}} shareUrl="https://agentra.dev/share/1" />
      </div>
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable" }));
    expect(onToggle).toHaveBeenCalledWith("p1");
    expect(screen.getByLabelText("Active collaborators")).toBeInTheDocument();
    expect(screen.getByDisplayValue("https://agentra.dev/share/1")).toBeInTheDocument();
  });
});
