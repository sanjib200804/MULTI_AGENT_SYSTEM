import { describe, it, expect } from "vitest";

describe("Vitest setup", () => {
  it("runs unit tests in jsdom", () => {
    expect(1 + 1).toBe(2);
    expect(typeof window).toBe("object");
  });
});
