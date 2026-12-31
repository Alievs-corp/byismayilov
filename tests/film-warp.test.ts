import { describe, expect, it } from "vitest";

import { covers, identity, place, travel, type Step } from "@/lib/motion/film-warp";

const pan: Step[] = Array.from({ length: 10 }, () => [1, 0.05, 0]);
const dolly: Step[] = Array.from({ length: 10 }, () => [1.02, 0, 0]);
const frame = { width: 1920, height: 1080 };
const canvas = { width: 1920, height: 960 };

describe("travel", () => {
  it("moves nothing without steps or without a distance", () => {
    expect(travel(null, 2, 3)).toBe(identity);
    expect(travel(pan, 4, 4)).toBe(identity);
  });

  it("follows a pan by the fraction of the step", () => {
    expect(travel(pan, 2, 2.5).x).toBeCloseTo(0.025);
    expect(travel(pan, 2, 5).x).toBeCloseTo(0.15);
  });

  it("goes back the way it came", () => {
    const there = travel(dolly, 3, 4.4);
    const back = travel(dolly, 4.4, 3);
    expect(there.scale * back.scale).toBeCloseTo(1);
    expect(travel(pan, 5, 4.5).x).toBeCloseTo(-0.025);
  });
});

describe("place", () => {
  it("puts a resting frame on whole pixels at its own size", () => {
    expect(place(frame, { width: 1901, height: 913 }, identity, false)).toEqual({
      x: -9,
      y: -83,
      width: 1920,
      height: 1080,
    });
  });

  it("shifts a warped frame and leaves an edge open for the frame behind it", () => {
    const rect = place(frame, canvas, travel(pan, 2, 2.5), false);
    expect(rect.x).toBeCloseTo(27);
    expect(covers(rect, canvas)).toBe(false);
  });

  it("covers the canvas when no other frame can fill the edge", () => {
    for (const warp of [travel(pan, 2, 4), travel(pan, 4, 2), travel(dolly, 5, 3)]) {
      expect(covers(place(frame, canvas, warp, true), canvas)).toBe(true);
    }
  });
});
