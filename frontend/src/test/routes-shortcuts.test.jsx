import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { useGlobalShortcuts } from "../lib/shortcuts";
import RequireAuth from "../components/RequireAuth";

vi.mock("../context/AuthContext", () => ({
  useAuthContext: vi.fn(),
}));

import { useAuthContext } from "../context/AuthContext";

function ShortcutHarness({ handlers }) {
  useGlobalShortcuts(handlers);
  return <div>harness</div>;
}

describe("A4 Routes, Auth Guard & Shortcuts", () => {
  it("redirects unauthenticated users to / and opens auth modal", () => {
    const setIsAuthModalOpen = vi.fn();
    useAuthContext.mockReturnValue({
      user: null,
      loading: false,
      setIsAuthModalOpen,
    });

    render(
      <MemoryRouter initialEntries={["/c/new"]}>
        <Routes>
          <Route path="/" element={<div>Home Page</div>} />
          <Route
            path="/c/:conversationId"
            element={
              <RequireAuth>
                <div>Protected Chat</div>
              </RequireAuth>
            }
          />
        </Routes>
      </MemoryRouter>
    );

    expect(screen.getByText("Home Page")).toBeInTheDocument();
    expect(setIsAuthModalOpen).toHaveBeenCalledWith(true);
  });

  it("renders protected route when authenticated", () => {
    useAuthContext.mockReturnValue({
      user: { uid: "u1" },
      loading: false,
      setIsAuthModalOpen: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={["/c/123"]}>
        <Routes>
          <Route
            path="/c/:conversationId"
            element={
              <RequireAuth>
                <div>Protected Chat</div>
              </RequireAuth>
            }
          />
        </Routes>
      </MemoryRouter>
    );

    expect(screen.getByText("Protected Chat")).toBeInTheDocument();
  });

  it("triggers global shortcuts (Cmd/Ctrl+K, Cmd/Ctrl+B, ?)", () => {
    const onCommandPalette = vi.fn();
    const onToggleSidebar = vi.fn();
    const onShowHelp = vi.fn();

    render(
      <ShortcutHarness
        handlers={{ onCommandPalette, onToggleSidebar, onShowHelp }}
      />
    );

    fireEvent.keyDown(window, { key: "k", ctrlKey: true });
    fireEvent.keyDown(window, { key: "b", metaKey: true });
    fireEvent.keyDown(window, { key: "?" });

    expect(onCommandPalette).toHaveBeenCalledTimes(1);
    expect(onToggleSidebar).toHaveBeenCalledTimes(1);
    expect(onShowHelp).toHaveBeenCalledTimes(1);
  });
});
