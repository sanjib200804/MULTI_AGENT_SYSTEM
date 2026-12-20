import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import PreviewPane from "../features/workspace/PreviewPane";

describe("C4 PreviewPane & Click-to-Edit", () => {
  it("renders sandboxed iframe and sends click-to-edit payload", () => {
    const onClickToEdit = vi.fn();
    render(<PreviewPane srcDoc="<h1>Hi</h1>" onClickToEdit={onClickToEdit} />);

    const iframe = screen.getByTitle("Live Preview");
    expect(iframe).toHaveAttribute("sandbox", "allow-scripts allow-forms");

    fireEvent.click(screen.getByRole("button", { name: /Inspect/i }));
    fireEvent.change(screen.getByLabelText("Target selector"), {
      target: { value: "h1" },
    });
    fireEvent.change(screen.getByLabelText("Click-to-edit prompt"), {
      target: { value: "Make it larger" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Apply" }));

    expect(onClickToEdit).toHaveBeenCalledWith({
      type: "click_to_edit",
      selector: "h1",
      sourceHint: "",
      prompt: "Make it larger",
    });
  });
});
