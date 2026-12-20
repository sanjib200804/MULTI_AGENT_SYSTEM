import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import FileTree from "../features/workspace/FileTree";
import CodeEditor from "../features/workspace/CodeEditor";

vi.mock("@monaco-editor/react", () => ({
  default: ({ value }) => <textarea data-testid="monaco-mock" value={value} readOnly />,
}));

describe("C1 FileTree & CodeEditor", () => {
  it("filters and selects files in FileTree", () => {
    const onSelect = vi.fn();
    render(
      <FileTree
        files={[
          { path: "src/App.jsx", type: "file" },
          { path: "src/index.css", type: "file" },
        ]}
        onSelect={onSelect}
      />
    );
    fireEvent.change(screen.getByLabelText("Filter files"), {
      target: { value: "App" },
    });
    expect(screen.getByText("src/App.jsx")).toBeInTheDocument();
    expect(screen.queryByText("src/index.css")).not.toBeInTheDocument();
    fireEvent.click(screen.getByText("src/App.jsx"));
    expect(onSelect).toHaveBeenCalledWith({ path: "src/App.jsx", type: "file" });
  });

  it("shows dirty indicator and agent-editing lock in CodeEditor", () => {
    const onSave = vi.fn();
    render(
      <CodeEditor
        tabs={[{ path: "src/App.jsx", content: "const a = 1;", dirty: true }]}
        activePath="src/App.jsx"
        agentEditingPath="src/App.jsx"
        onSave={onSave}
      />
    );
    expect(screen.getByText(/App\.jsx ●/)).toBeInTheDocument();
    expect(screen.getByText("Agent editing")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Save/i })).toBeDisabled();
  });
});
