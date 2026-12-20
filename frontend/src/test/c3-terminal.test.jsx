import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { createReconnectingWebSocket } from "../lib/stream";
import TerminalPane from "../features/workspace/TerminalPane";

vi.mock("@xterm/xterm", () => ({
  Terminal: class {
    loadAddon = vi.fn();
    open = vi.fn();
    write = vi.fn();
    onData = vi.fn();
    clear = vi.fn();
    getSelection = vi.fn(() => "");
    dispose = vi.fn();
  },
}));

vi.mock("@xterm/addon-fit", () => ({
  FitAddon: class {
    fit = vi.fn();
  },
}));

describe("C3 TerminalPane & WebSocket reconnect", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders TerminalPane in idle state when no wsUrl is provided", () => {
    render(<TerminalPane />);
    expect(screen.getByText("idle")).toBeInTheDocument();
  });

  it("reconnects WebSocket on close", () => {
    const instances = [];
    globalThis.WebSocket = class {
      constructor() {
        this.readyState = 1;
        this.send = vi.fn();
        this.close = vi.fn();
        instances.push(this);
      }
    };

    vi.useFakeTimers();
    const client = createReconnectingWebSocket("ws://localhost:8000/ws");
    expect(instances).toHaveLength(1);
    instances[0].onclose?.();
    vi.advanceTimersByTime(1000);
    expect(instances).toHaveLength(2);
    client.close();
    vi.useRealTimers();
  });
});
