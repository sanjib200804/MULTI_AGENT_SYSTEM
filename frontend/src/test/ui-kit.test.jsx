import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  Button,
  Badge,
  EmptyState,
  ErrorState,
  Tabs,
  Dialog,
  CommandPalette,
} from "../components/ui";

describe("Core UI Kit", () => {
  it("renders Button and fires onClick", () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Run</Button>);
    fireEvent.click(screen.getByRole("button", { name: "Run" }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("renders Badge, EmptyState, and ErrorState with retry", () => {
    const onRetry = vi.fn();
    render(
      <div>
        <Badge tone="success">Passed</Badge>
        <EmptyState title="No runs" />
        <ErrorState title="Failed" onRetry={onRetry} />
      </div>
    );
    expect(screen.getByText("Passed")).toBeInTheDocument();
    expect(screen.getByText("No runs")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it("switches Tabs on click", () => {
    const onChange = vi.fn();
    render(
      <Tabs
        tabs={[
          { id: "preview", label: "Preview" },
          { id: "diff", label: "Diff" },
        ]}
        activeId="preview"
        onChange={onChange}
      />
    );
    fireEvent.click(screen.getByRole("tab", { name: "Diff" }));
    expect(onChange).toHaveBeenCalledWith("diff");
  });

  it("closes Dialog on Escape", () => {
    const onClose = vi.fn();
    render(
      <Dialog open={true} onClose={onClose} title="Settings">
        <p>Body</p>
      </Dialog>
    );
    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("filters CommandPalette commands", () => {
    const onSelect = vi.fn();
    render(
      <CommandPalette
        open={true}
        onClose={() => {}}
        commands={[
          { id: "1", label: "Toggle Terminal", onSelect },
          { id: "2", label: "New Chat", onSelect: () => {} },
        ]}
      />
    );
    fireEvent.change(screen.getByPlaceholderText("Type a command or search..."), {
      target: { value: "term" },
    });
    expect(screen.getByText("Toggle Terminal")).toBeInTheDocument();
    expect(screen.queryByText("New Chat")).not.toBeInTheDocument();
  });
});
