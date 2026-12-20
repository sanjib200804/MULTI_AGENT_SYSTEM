import React, { useState } from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import ChatInputDock from "../features/chat/ChatInputDock";
import UsageMeter from "../features/chat/UsageMeter";

describe("B4 ChatInputDock & UsageMeter", () => {
  it("shows slash command autocomplete when typing /", () => {
    function Wrapper() {
      const [val, setVal] = useState("");
      return <ChatInputDock value={val} onChange={setVal} onSend={() => {}} />;
    }
    render(<Wrapper />);
    fireEvent.change(screen.getByLabelText("Chat message input"), {
      target: { value: "/te" },
    });
    expect(screen.getByText(/\/test — Run test suite/)).toBeInTheDocument();
  });

  it("sends on Cmd/Ctrl+Enter", () => {
    const onSend = vi.fn();
    render(<ChatInputDock value="hello" onChange={() => {}} onSend={onSend} />);
    fireEvent.keyDown(screen.getByLabelText("Chat message input"), {
      key: "Enter",
      ctrlKey: true,
    });
    expect(onSend).toHaveBeenCalledTimes(1);
  });

  it("displays 80% and 100% budget warnings in UsageMeter", () => {
    const { rerender } = render(
      <UsageMeter tokensUsed={1000} costUsd={4.1} budgetUsd={5} />
    );
    expect(screen.getByText("Budget 80%+")).toBeInTheDocument();

    rerender(<UsageMeter tokensUsed={1000} costUsd={5.0} budgetUsd={5} />);
    expect(screen.getByText("Budget 100%")).toBeInTheDocument();
  });
});
