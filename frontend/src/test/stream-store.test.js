import { describe, it, expect } from "vitest";
import { parseSseFrames } from "../lib/stream";
import { useAppStore } from "../stores/useAppStore";

describe("SSE parser & Zustand store", () => {
  it("parses complete SSE frames and preserves remainder", () => {
    const input =
      'data: {"type":"token","delta":"Hello"}\n\n' +
      'data: {"type":"plan.update","steps":[]}\n\n' +
      'data: {"type":"token","delta":"par';

    const { events, remainder } = parseSseFrames(input);
    expect(events).toHaveLength(2);
    expect(events[0]).toEqual({ type: "token", delta: "Hello" });
    expect(events[1]).toEqual({ type: "plan.update", steps: [] });
    expect(remainder).toBe('data: {"type":"token","delta":"par');
  });

  it("updates Zustand store state", () => {
    const store = useAppStore.getState();
    store.setRightPaneTab("diff");
    expect(useAppStore.getState().rightPaneTab).toBe("diff");
    expect(useAppStore.getState().rightPaneOpen).toBe(true);

    store.setCommandPaletteOpen(true);
    expect(useAppStore.getState().commandPaletteOpen).toBe(true);
  });
});
