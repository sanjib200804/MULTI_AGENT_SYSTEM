import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import MessageList from "../features/chat/MessageList";
import { MessageRow } from "../features/chat/MessageRow";

describe("B1 MessageList & MessageRow", () => {
  it("renders EmptyState when there are no messages", () => {
    render(<MessageList messages={[]} />);
    expect(screen.getByText("Start a new session")).toBeInTheDocument();
  });

  it("renders markdown code block with language label and copy button", () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, { clipboard: { writeText } });

    render(
      <MessageRow
        message={{
          id: "m1",
          role: "assistant",
          content: "```js\nconsole.log('hi');\n```",
        }}
      />
    );

    expect(screen.getByText("js")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Copy code" }));
    expect(writeText).toHaveBeenCalledWith("console.log('hi');");
  });
});
