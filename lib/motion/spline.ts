export type SplineKey = { at: number; value: readonly number[] };

export type Spline = (at: number, into: number[]) => number[];

function curvatures(at: number[], values: number[]) {
  const count = at.length;
  const upper = new Array<number>(count).fill(0);
  const right = new Array<number>(count).fill(0);
  for (let index = 1; index < count - 1; index += 1) {
    const before = at[index]! - at[index - 1]!;
    const after = at[index + 1]! - at[index]!;
    const slope =
      (values[index + 1]! - values[index]!) / after -
      (values[index]! - values[index - 1]!) / before;
    const pivot = 2 * (before + after) - before * upper[index - 1]!;
    upper[index] = after / pivot;
    right[index] = (6 * slope - before * right[index - 1]!) / pivot;
  }
  const result = new Array<number>(count).fill(0);
  for (let index = count - 2; index > 0; index -= 1) {
    result[index] = right[index]! - upper[index]! * result[index + 1]!;
  }
  return result;
}

export function spline(keys: readonly SplineKey[]): Spline {
  const at = keys.map((key) => key.at);
  const width = keys[0]?.value.length ?? 0;
  const values = Array.from({ length: width }, (_, axis) => keys.map((key) => key.value[axis]!));
  const bends = values.map((line) => curvatures(at, line));
  return (position, into) => {
    const clamped = Math.min(Math.max(position, at[0]!), at[at.length - 1]!);
    let index = 0;
    while (index < at.length - 2 && at[index + 1]! < clamped) index += 1;
    const step = at[index + 1]! - at[index]!;
    const b = (clamped - at[index]!) / step;
    const a = 1 - b;
    for (let axis = 0; axis < width; axis += 1) {
      const line = values[axis]!;
      const bend = bends[axis]!;
      into[axis] =
        a * line[index]! +
        b * line[index + 1]! +
        (((a * a * a - a) * bend[index]! + (b * b * b - b) * bend[index + 1]!) * step * step) / 6;
    }
    return into;
  };
}
