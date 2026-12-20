import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import SpecStepper from "../features/spec/SpecStepper";
import ProjectBrain from "../features/brain/ProjectBrain";

describe("D3 SpecStepper & D4 ProjectBrain", () => {
  it("approves and revises SpecStepper stages with REQ-IDs", () => {
    const onApprove = vi.fn();
    const onRevise = vi.fn();
    render(
      <SpecStepper
        activeStage="PRD"
        reqIds={["REQ-101"]}
        onApprove={onApprove}
        onRevise={onRevise}
      />
    );

    expect(screen.getByText("REQ-101")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Approve PRD/i }));
    expect(onApprove).toHaveBeenCalledWith("PRD");
    fireEvent.click(screen.getByRole("button", { name: /Revise/i }));
    expect(onRevise).toHaveBeenCalledWith("PRD");
  });

  it("filters memories and saves AGENTS.md in ProjectBrain", () => {
    const onDeleteMemory = vi.fn();
    const onSaveAgentsMd = vi.fn();
    render(
      <ProjectBrain
        memories={[
          { id: "m1", kind: "decision", content: "Use pure JS" },
          { id: "m2", kind: "lesson", content: "Batch SSE deltas" },
        ]}
        agentsMd="# Rules"
        onDeleteMemory={onDeleteMemory}
        onSaveAgentsMd={onSaveAgentsMd}
      />
    );

    fireEvent.change(screen.getByLabelText("Search memories"), {
      target: { value: "pure" },
    });
    expect(screen.getByText("Use pure JS")).toBeInTheDocument();
    expect(screen.queryByText("Batch SSE deltas")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("tab", { name: "AGENTS.md" }));
    fireEvent.click(screen.getByRole("button", { name: /Save AGENTS\.md/i }));
    expect(onSaveAgentsMd).toHaveBeenCalledWith("# Rules");
  });
});
