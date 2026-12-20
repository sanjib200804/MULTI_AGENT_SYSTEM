import React from "react";
import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import TeamBoard from "../features/team/TeamBoard";

describe("D1 TeamBoard", () => {
  it("renders Kanban columns, blockers, and opens per-agent drawer", () => {
    render(
      <TeamBoard
        tasks={[
          {
            id: "t1",
            title: "Build API",
            column: "running",
            assignee: "BackendAgent",
            handoffTo: "FrontendAgent",
          },
          {
            id: "t2",
            title: "Fix Auth",
            column: "blocked",
            assignee: "SecAgent",
            blocker: "Waiting for key",
          },
        ]}
      />
    );

    expect(screen.getByText("Build API")).toBeInTheDocument();
    expect(screen.getByText("Waiting for key")).toBeInTheDocument();

    fireEvent.click(screen.getByText("Build API"));
    expect(screen.getByText("Agent: BackendAgent")).toBeInTheDocument();
  });
});
