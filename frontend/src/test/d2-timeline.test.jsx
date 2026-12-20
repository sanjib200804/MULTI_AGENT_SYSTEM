import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import RunTimeline from "../features/timeline/RunTimeline";
import BranchCompare from "../features/timeline/BranchCompare";

describe("D2 RunTimeline & BranchCompare", () => {
  it("scrubs checkpoints and forks from selected step", () => {
    const onFork = vi.fn();
    render(
      <RunTimeline
        checkpoints={[
          { id: "cp1", label: "Init", costUsd: 0.01 },
          { id: "cp2", label: "Edit App", costUsd: 0.04 },
        ]}
        onFork={onFork}
      />
    );

    fireEvent.change(screen.getByLabelText("Checkpoint scrubber"), {
      target: { value: "0" },
    });
    expect(screen.getByText("Init")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Fork from here/i }));
    expect(onFork).toHaveBeenCalledWith("cp1");
  });

  it("renders side-by-side BranchCompare", () => {
    render(
      <BranchCompare
        left={{ id: "b1", label: "Main", costUsd: 0.02, filesChanged: 2, verified: true }}
        right={{ id: "b2", label: "Alt", costUsd: 0.05, filesChanged: 4, verified: false }}
      />
    );
    expect(screen.getByText("Main")).toBeInTheDocument();
    expect(screen.getByText("Alt")).toBeInTheDocument();
    expect(screen.getByText("Verified")).toBeInTheDocument();
  });
});
