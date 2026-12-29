import { describe, expect, it } from "vitest";

import { drawGate } from "@/lib/motion/draw-gate";

function drawsPerSecond(refreshRate: number) {
  const due = drawGate();
  let draws = 0;
  for (let refresh = 0; refresh < refreshRate; refresh += 1) {
    if (due((refresh * 1000) / refreshRate)) draws += 1;
  }
  return draws;
}

describe("drawGate", () => {
  it.each([60, 90, 120, 144, 165])("draws on every refresh of a %i Hz screen", (rate) => {
    expect(drawsPerSecond(rate)).toBe(rate);
  });

  it("draws on every second refresh of a 240 Hz screen", () => {
    expect(drawsPerSecond(240)).toBe(120);
  });

  it("draws again after a pause", () => {
    const due = drawGate();
    expect(due(100)).toBe(true);
    expect(due(104)).toBe(false);
    expect(due(900)).toBe(true);
  });
});
