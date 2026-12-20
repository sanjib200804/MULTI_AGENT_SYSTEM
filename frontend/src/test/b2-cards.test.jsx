import React from "react";
import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import PlanCard from "../features/chat/PlanCard";
import ToolCallCard from "../features/chat/ToolCallCard";
import VerificationBadge from "../features/chat/VerificationBadge";

describe("B2 PlanCard, ToolCallCard & VerificationBadge", () => {
  it("renders PlanCard progress", () => {
    render(
      <PlanCard
        steps={[
          { id: "1", title: "Read files", status: "done" },
          { id: "2", title: "Run tests", status: "running" },
        ]}
      />
    );
    expect(screen.getByText("1/2")).toBeInTheDocument();
    expect(screen.getByText("Read files")).toBeInTheDocument();
  });

  it("truncates long ToolCallCard output and toggles Show more", () => {
    const longOutput = "x".repeat(500);
    render(
      <ToolCallCard
        toolCall={{
          id: "t1",
          name: "run_command",
          status: "running",
          output: longOutput,
        }}
      />
    );
    const btn = screen.getByRole("button", { name: "Show more" });
    fireEvent.click(btn);
    expect(screen.getByRole("button", { name: "Show less" })).toBeInTheDocument();
  });

  it("opens VerificationBadge evidence dialog on click", () => {
    render(
      <VerificationBadge
        verifications={[
          { kind: "tests", status: "pass", retries: 1, evidence: "13 passed" },
        ]}
      />
    );
    fireEvent.click(screen.getByText("tests"));
    expect(screen.getByText("Verification: tests")).toBeInTheDocument();
    expect(screen.getByText("13 passed")).toBeInTheDocument();
  });
});
