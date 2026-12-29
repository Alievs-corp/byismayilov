import { describe, expect, it } from "vitest";

import {
  downloadedPlan,
  filmRate,
  filmStride,
  filmWindow,
  nearestFrame,
} from "@/lib/motion/film-window";

describe("filmWindow", () => {
  it("holds every neighbouring frame on a slow scroll, most of them ahead", () => {
    const { order, stride } = filmWindow({
      position: 100.4,
      velocity: 10,
      direction: 1,
      count: 300,
      capacity: 20,
      held: () => true,
    });
    expect(stride).toBe(1);
    expect(order[0]).toBe(100);
    expect(order).toHaveLength(20);
    expect(new Set(order).size).toBe(20);
    for (let index = 96; index <= 110; index += 1) expect(order).toContain(index);
    expect(order.filter((index) => index > 100).length).toBeGreaterThan(
      order.filter((index) => index < 100).length * 2,
    );
  });

  it("puts the closest frames first in both directions", () => {
    const { order } = filmWindow({
      position: 50,
      velocity: -20,
      direction: -1,
      count: 300,
      capacity: 12,
      held: () => true,
    });
    expect(order.slice(0, 4)).toEqual([50, 49, 48, 51]);
  });

  it("aims a fast scroll ahead of the frame on screen, with a wider stride", () => {
    const { order, stride } = filmWindow({
      position: 40,
      velocity: 120,
      direction: 1,
      count: 300,
      capacity: 24,
    });
    expect(stride).toBe(2);
    expect(order[0]).toBe(40);
    expect(order[1]).toBe(50);
    expect(order[2]).toBe(52);
    expect(Math.max(...order)).toBeGreaterThan(40 + 24);
  });

  it("asks for the same frames from one step of a fast scroll to the next", () => {
    const options = { velocity: 160, direction: 1, count: 300, capacity: 24 };
    const first = filmWindow({ ...options, position: 100 });
    const next = filmWindow({ ...options, position: 102 });
    expect(first.stride).toBe(2);
    const ahead = (order: number[]) => order.filter((index) => index > 113);
    expect(ahead(first.order).every((index) => index % 2 === 0)).toBe(true);
    expect(ahead(next.order).every((index) => index % 2 === 0)).toBe(true);
  });

  it("keeps the last frames in reach at the end of the film", () => {
    const { order } = filmWindow({
      position: 296,
      velocity: 300,
      direction: 1,
      count: 300,
      capacity: 24,
    });
    expect(order).toContain(299);
  });

  it("stays inside the film at both ends", () => {
    const start = filmWindow({
      position: 0,
      velocity: -30,
      direction: -1,
      count: 300,
      capacity: 16,
      held: () => true,
    });
    expect(Math.min(...start.order)).toBe(0);
    expect(start.order.length).toBeGreaterThan(1);
    const end = filmWindow({
      position: 299,
      velocity: 30,
      direction: 1,
      count: 300,
      capacity: 16,
      held: () => true,
    });
    expect(Math.max(...end.order)).toBe(299);
    expect(end.order.every((index) => index >= 0 && index < 300)).toBe(true);
  });

  it("limits the stride to 1, 2 and 4, so a wider grid is always part of a denser one", () => {
    expect([0, 44, 89, -135, 179, 190, 5000].map((speed) => filmStride(speed))).toEqual([
      1, 1, 1, 2, 2, 4, 4,
    ]);
  });

  it("stays on one grid while a scroll slows down with a wide stride", () => {
    const ahead = [100, 101, 102, 103].flatMap((position) =>
      filmWindow({
        position,
        velocity: 60,
        direction: 1,
        count: 300,
        capacity: 24,
        previousStride: 2,
      }).order.slice(1),
    );
    expect(ahead.every((index) => index % 2 === 0)).toBe(true);
  });

  it("skips a frame off the grid on a wide stride unless it is decoded already", () => {
    const at = (position: number, direction: number, held: boolean) =>
      filmWindow({
        position,
        velocity: 120 * direction,
        direction,
        count: 300,
        capacity: 24,
        held: () => held,
      }).order[0];
    expect(at(101, 1, false)).toBe(102);
    expect(at(101, -1, false)).toBe(100);
    expect(at(101, 1, true)).toBe(101);
    expect(at(299, 1, false)).toBe(299);
  });

  it("keeps the stride while the speed wavers around a threshold", () => {
    let stride = 1;
    const seen = [80, 94, 86, 60, 50, 91, 70, 44].map((speed) => {
      stride = filmStride(speed, stride);
      return stride;
    });
    expect(seen).toEqual([1, 2, 2, 2, 2, 2, 2, 1]);
  });

  it("asks for frames behind only at rest, and keeps the decoded ones while moving", () => {
    const at = (velocity: number, held: (index: number) => boolean) =>
      filmWindow({ position: 100, velocity, direction: 1, count: 300, capacity: 20, held })
        .order.filter((index) => index < 100)
        .sort((a, b) => b - a);
    expect(at(0, () => false)).toEqual([99, 98, 97, 96, 95, 94]);
    expect(at(30, () => false)).toEqual([]);
    expect(at(30, (index) => index >= 98)).toEqual([99, 98]);
  });

  it("keeps a decoded frame the scroll is about to reach", () => {
    const held = new Set([101, 102, 103]);
    const { order } = filmWindow({
      position: 100,
      velocity: 60,
      direction: 1,
      count: 300,
      capacity: 12,
      held: (index) => held.has(index),
    });
    expect(order.slice(0, 4)).toEqual([100, 101, 102, 103]);
    expect(order).toHaveLength(12);
  });

  it.each([
    ["a steady scroll", [55, 56, 54, 55, 57]],
    ["a scroll that crosses the stride threshold", [82, 88, 94, 99, 91, 84]],
    ["a scroll that slows down and speeds up", [140, 110, 80, 55, 47, 62, 85, 110]],
    ["wheel steps without smoothing", [58, 104, 94, 88, 79, 71, 69, 62]],
  ])("decodes a frame once on %s", (_name, speeds) => {
    let position = 20;
    let stride = 1;
    let held = new Set<number>();
    let decodes = 0;
    const seen = new Set<number>();
    for (let step = 0; position < 260; step += 1) {
      const velocity = speeds[step % speeds.length]!;
      const next = filmWindow({
        position,
        velocity,
        direction: 1,
        count: 300,
        capacity: 36,
        previousStride: stride,
        held: (index) => held.has(index),
      });
      stride = next.stride;
      for (const index of next.order) {
        if (!held.has(index)) decodes += 1;
        seen.add(index);
      }
      held = new Set(next.order);
      position += velocity / 60;
    }
    expect(decodes / seen.size).toBeLessThan(1.1);
  });
});

describe("filmRate", () => {
  it("asks a slow decoder for fewer frames, so the stride widens earlier", () => {
    const slow = filmRate(40, 2);
    const quick = filmRate(16, 2);
    expect(slow).toBeLessThan(quick);
    expect(filmStride(70, 1, slow)).toBe(2);
    expect(filmStride(70, 1, quick)).toBe(1);
  });

  it("stays within sensible limits", () => {
    expect(filmRate(0, 2)).toBe(120);
    expect(filmRate(5000, 2)).toBe(30);
  });
});

describe("nearestFrame", () => {
  it("measures from the position between two frames", () => {
    expect(nearestFrame([10, 12], 11.4, 10)).toBe(12);
  });

  it("picks the frame closest to the position", () => {
    expect(nearestFrame([10, 14, 20], 13.4, null)).toBe(14);
  });

  it("breaks a tie towards the frame on screen", () => {
    expect(nearestFrame([10, 12], 11, 9)).toBe(10);
    expect(nearestFrame([10, 12], 11, 13)).toBe(12);
  });

  it("returns null when nothing is decoded", () => {
    expect(nearestFrame([], 5, null)).toBeNull();
  });
});

describe("downloadedPlan", () => {
  it("keeps downloaded frames in order", () => {
    expect(downloadedPlan([10, 11, 9, 12], () => true, 10)).toEqual([10, 11, 9, 12]);
  });

  it("stands in the nearest downloaded frame for one that has not arrived", () => {
    const has = (index: number) => index % 4 === 0;
    expect(downloadedPlan([10, 11, 9, 13], has, 10)).toEqual([12, 8]);
  });

  it("leaves out a frame with nothing downloaded nearby", () => {
    expect(downloadedPlan([50, 51], (index) => index === 0, 50)).toEqual([]);
  });
});
