import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

import { filmProgress, filmSettle, landOnFrame } from "@/lib/motion/film-steps";

function run(settle: ReturnType<typeof filmSettle>, targets: number[], start = 0, interval = 16) {
  return targets.map((target, index) => settle.goal(target, start + index * interval));
}

describe("filmProgress", () => {
  const box = { top: 100, height: 3500, stage: 700 };

  it("runs from the top of the film to the moment the stage lets go", () => {
    expect(filmProgress(0, box)).toBe(0);
    expect(filmProgress(100, box)).toBe(0);
    expect(filmProgress(1500, box)).toBe(0.5);
    expect(filmProgress(2900, box)).toBe(1);
    expect(filmProgress(9000, box)).toBe(1);
  });

  it("depends on the stage only, so a phone hiding its address bar cannot move the film", () => {
    const player = readFileSync(
      join(process.cwd(), "components/home/hero-film-player.tsx"),
      "utf8",
    );
    const tick = player.slice(
      player.indexOf("function filmAt("),
      player.indexOf("function createCanvas"),
    );
    expect(tick).toContain("filmProgress(y, box)");
    expect(tick).not.toMatch(/viewportHeight|innerHeight/);
  });
});

describe("landOnFrame", () => {
  it("leaves the film alone until the scroll is about to stop", () => {
    expect(landOnFrame(100, 110.4, 334)).toBe(100);
    expect(landOnFrame(108.9, 110.4, 334)).toBeCloseTo(108.9);
  });

  it("ends on a whole frame without a step after the scroll", () => {
    expect(landOnFrame(110.4, 110.4, 334)).toBe(110);
    expect(landOnFrame(110.6, 110.6, 334)).toBe(111);
    expect(landOnFrame(333, 333, 334)).toBe(333);
  });

  it.each([110.49, 110.5, 110.02])("never runs backwards on the way to %d", (final) => {
    let last = Number.NEGATIVE_INFINITY;
    for (let target = 105; target <= final; target += 0.01) {
      const goal = landOnFrame(target, final, 334);
      expect(goal).toBeGreaterThanOrEqual(last);
      last = goal;
    }
  });
});

describe("filmSettle", () => {
  it("follows the target while it moves", () => {
    const settle = filmSettle({ count: 300 });
    expect(run(settle, [10, 10.2, 10.4, 10.6])).toEqual([10, 10.2, 10.4, 10.6]);
  });

  it("comes to rest on the next whole frame in the direction of travel", () => {
    const settle = filmSettle({ count: 300 });
    run(settle, [10, 10.2, 10.4]);
    const held = run(
      settle,
      Array.from({ length: 12 }, () => 10.4),
      48,
    );
    expect(held.at(-1)).toBe(11);
    expect(settle.resting).toBe(11);
  });

  it("rests on the previous whole frame when scrolling backwards", () => {
    const settle = filmSettle({ count: 300 });
    run(settle, [12, 11.8, 11.6]);
    const held = run(
      settle,
      Array.from({ length: 12 }, () => 11.6),
      48,
    );
    expect(held.at(-1)).toBe(11);
  });

  it("snaps to the nearest frame when the target is almost on it", () => {
    const settle = filmSettle({ count: 300 });
    run(settle, [10, 10.05]);
    expect(
      run(
        settle,
        Array.from({ length: 12 }, () => 10.05),
        32,
      ).at(-1),
    ).toBe(10);
  });

  it("never steps back when scrolling resumes in the same direction", () => {
    const settle = filmSettle({ count: 300 });
    run(settle, [10, 10.2, 10.4]);
    run(
      settle,
      Array.from({ length: 12 }, () => 10.4),
      48,
    );
    const resumed = run(settle, [10.6, 10.8, 11.1, 11.3], 400);
    expect(resumed).toEqual([11, 11, 11.1, 11.3]);
  });

  it("releases the rest frame at once when the direction reverses", () => {
    const settle = filmSettle({ count: 300 });
    run(settle, [10, 10.2, 10.4]);
    run(
      settle,
      Array.from({ length: 12 }, () => 10.4),
      48,
    );
    expect(run(settle, [10.3], 400)).toEqual([10.3]);
  });
});
