import { existsSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { gunzipSync } from "node:zlib";

import { describe, expect, it } from "vitest";

import { qualityGovernor } from "@/lib/motion/quality";
import { verticalFov } from "@/lib/motion/salon-lens";
import { spline } from "@/lib/motion/spline";
import file from "@/public/hero/salon-scene/v2/scene.json";

const folder = join(process.cwd(), "public/hero/salon-scene/v2");
const widths = { position: 3, normal: 3, tile: 2, light: 2, colour: 3 };
const materials = file.materials as Record<
  string,
  { map?: string; shine?: number; mirror?: boolean }
>;

describe("salon scene files", () => {
  it("ships every texture the scene asks for", () => {
    const names = new Set(["glow-neon"]);
    for (const group of file.groups) {
      const material = materials[group.material];
      expect(material).toBeDefined();
      if (material?.map) names.add(`map-${material.map}`);
      if (material?.shine || material?.mirror) names.add(`env-${group.zone}`);
      if (group.kind !== "map") continue;
      names.add(`light-${group.zone}`);
      names.add(`light-${group.zone}-small`);
    }
    expect([...names].filter((name) => !existsSync(join(folder, `${name}.webp`)))).toEqual([]);
  });

  it("keeps every stream inside the geometry file", () => {
    const bytes = gunzipSync(readFileSync(join(folder, "scene.bin")));
    expect(bytes.length).toBe(file.bytes);
    for (const group of file.groups) {
      for (const [name, offset] of Object.entries(group.streams)) {
        const width = widths[name as keyof typeof widths];
        expect(offset + group.vertices * width * 2).toBeLessThanOrEqual(bytes.length);
      }
      const [offset, count] = group.index as [number, number];
      expect(offset + count * 4).toBeLessThanOrEqual(bytes.length);
    }
  });

  it("has light in every room", () => {
    for (const zone of ["reception", "hall", "spa"]) {
      expect(statSync(join(folder, `light-${zone}.webp`)).size).toBeGreaterThan(50_000);
    }
  });
});

describe("salon camera", () => {
  const path = spline(
    file.camera.keys.map((key) => ({ at: key.at, value: [...key.eye, ...key.look] })),
  );
  const at = (progress: number) => path(progress, []);

  it("passes through every key", () => {
    for (const key of file.camera.keys) {
      for (const [axis, value] of [...key.eye, ...key.look].entries()) {
        expect(at(key.at)[axis]).toBeCloseTo(value, 6);
      }
    }
  });

  it("moves without a jump in position or in speed", () => {
    const steps = 4000;
    const points = Array.from({ length: steps + 1 }, (_, index) => at(index / steps).slice(0, 3));
    const moves = points.slice(1).map((point, index) => {
      return Math.hypot(...point.map((value, axis) => value - points[index]![axis]!));
    });
    expect(Math.max(...moves)).toBeLessThan(0.02);
    const changes = moves.slice(1).map((move, index) => Math.abs(move - moves[index]!));
    expect(Math.max(...changes)).toBeLessThan(0.0002);
  });

  it("stays above the floor and below the ceiling", () => {
    for (let index = 0; index <= 500; index += 1) {
      const height = at(index / 500)[1]!;
      expect(height).toBeGreaterThan(1.3);
      expect(height).toBeLessThan(1.9);
    }
  });
});

describe("verticalFov", () => {
  it("keeps the film view on a wide screen and never crops its sides on a wider one", () => {
    expect(verticalFov(16 / 9, 36)).toBeCloseTo(36);
    expect(verticalFov(21 / 9, 36)).toBeLessThan(36);
  });

  it("opens up on a phone so a room still fits", () => {
    const fov = verticalFov(390 / 844, 36);
    const across = 2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (390 / 844));
    expect((across * 180) / Math.PI).toBeCloseTo(34);
  });
});

describe("qualityGovernor", () => {
  const play = (gap: number, frames: number) => {
    const quality = qualityGovernor({ highest: 2, lowest: 1 });
    for (let index = 0; index < frames; index += 1) quality.sample(index * gap);
    return quality.ratio;
  };

  it("keeps full sharpness while frames arrive in time", () => {
    expect(play(16.7, 600)).toBe(2);
  });

  it("lowers the resolution on a slow device, down to the limit", () => {
    expect(play(30, 60)).toBeCloseTo(1.6);
    expect(play(30, 2000)).toBe(1);
  });

  it("ignores a single pause", () => {
    const quality = qualityGovernor({ highest: 2, lowest: 1 });
    for (let index = 0; index < 400; index += 1) {
      quality.sample(index * 16 + Math.floor(index / 40) * 400);
    }
    expect(quality.ratio).toBe(2);
  });
});
