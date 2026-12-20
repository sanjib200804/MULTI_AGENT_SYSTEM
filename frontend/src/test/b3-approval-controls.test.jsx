import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import ApprovalCard from "../features/chat/ApprovalCard";
import RunControls from "../features/chat/RunControls";

describe("B3 ApprovalCard & RunControls", () => {
  it("fires approval decisions on click and keyboard shortcut", () => {
    const onDecision = vi.fn();
    render(
      <ApprovalCard
        approval={{
          id: "ap1",
          toolName: "run_command",
          command: "rm -rf dist",
          risk: "high",
          status: "pending",
        }}
        onDecision={onDecision}
      />
    );

    expect(screen.getByText("high risk")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Approve/i }));
    expect(onDecision).toHaveBeenCalledWith("ap1", "approve");

    fireEvent.keyDown(window, { key: "r" });
    expect(onDecision).toHaveBeenCalledWith("ap1", "reject");
  });

  it("supports Stop and Steer while running", () => {
    const onStop = vi.fn();
    const onSteer = vi.fn();
    render(<RunControls isRunning={true} onStop={onStop} onSteer={onSteer} />);

    fireEvent.click(screen.getByRole("button", { name: /Stop/i }));
    expect(onStop).toHaveBeenCalledTimes(1);

    fireEvent.change(screen.getByLabelText("Steer agent mid-run"), {
      target: { value: "Use vitest" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Steer/i }));
    expect(onSteer).toHaveBeenCalledWith("Use vitest");
  });
});
