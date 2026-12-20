import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import DiffViewer from "../features/workspace/DiffViewer";

describe("C2 DiffViewer", () => {
  const sampleFiles = [
    {
      path: "src/App.jsx",
      additions: 1,
      deletions: 1,
      hunks: [
        {
          id: "h1",
          header: "@@ -1,2 +1,2 @@",
          lines: ["-const a = 1;", "+const a = 2;"],
        },
      ],
    },
  ];

  it("supports per-hunk accept/reject and Accept all", () => {
    const onAcceptHunk = vi.fn();
    const onRejectHunk = vi.fn();
    const onAcceptAll = vi.fn();

    render(
      <DiffViewer
        files={sampleFiles}
        onAcceptHunk={onAcceptHunk}
        onRejectHunk={onRejectHunk}
        onAcceptAll={onAcceptAll}
      />
    );

    fireEvent.click(screen.getByRole("button", { name: "Accept" }));
    expect(onAcceptHunk).toHaveBeenCalledWith("src/App.jsx", "h1");

    fireEvent.click(screen.getByRole("button", { name: "Reject" }));
    expect(onRejectHunk).toHaveBeenCalledWith("src/App.jsx", "h1");

    fireEvent.click(screen.getByRole("button", { name: /Accept all/i }));
    expect(onAcceptAll).toHaveBeenCalledTimes(1);
  });

  it("toggles between Unified and Split views", () => {
    render(<DiffViewer files={sampleFiles} />);
    fireEvent.click(screen.getByRole("button", { name: /Split/i }));
    expect(screen.getByText("-const a = 1;")).toBeInTheDocument();
    expect(screen.getByText("+const a = 2;")).toBeInTheDocument();
  });
});
