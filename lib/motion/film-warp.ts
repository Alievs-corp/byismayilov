export type Size = { width: number; height: number };

export type Step = [scale: number, x: number, y: number];

export type Similarity = { scale: number; x: number; y: number };

export type Rect = { x: number; y: number; width: number; height: number };

export const identity: Similarity = { scale: 1, x: 0, y: 0 };

function compose(first: Similarity, second: Similarity): Similarity {
  return {
    scale: first.scale * second.scale,
    x: second.scale * first.x + second.x,
    y: second.scale * first.y + second.y,
  };
}

function invert(value: Similarity): Similarity {
  return { scale: 1 / value.scale, x: -value.x / value.scale, y: -value.y / value.scale };
}

export function travel(steps: Step[] | null, from: number, to: number): Similarity {
  if (!steps || from === to) return identity;
  if (to < from) return invert(travel(steps, to, from));
  let result = identity;
  let at = from;
  while (at < to - 1e-6) {
    const index = Math.floor(at + 1e-6);
    const end = Math.min(index + 1, to);
    const step = steps[index];
    const fraction = end - at;
    if (step) {
      result = compose(result, {
        scale: step[0] ** fraction,
        x: step[1] * fraction,
        y: step[2] * fraction,
      });
    }
    at = end;
  }
  return result;
}

function within(value: number, min: number, max: number) {
  return value < min ? min : value > max ? max : value;
}

export function place(frame: Size, canvas: Size, warp: Similarity, cover: boolean): Rect {
  let fit = Math.max(canvas.width / frame.width, canvas.height / frame.height);
  if (Math.abs(fit - 1) < 0.01) fit = 1;
  const baseWidth = Math.round(frame.width * fit);
  const baseHeight = Math.round(frame.height * fit);
  const left = Math.round((canvas.width - baseWidth) / 2);
  const top = Math.round((canvas.height - baseHeight) / 2);
  if (warp === identity) return { x: left, y: top, width: baseWidth, height: baseHeight };
  const scale = cover
    ? Math.max(warp.scale, canvas.width / baseWidth, canvas.height / baseHeight)
    : warp.scale;
  const width = baseWidth * scale;
  const height = baseHeight * scale;
  const x = left + (baseWidth - width) / 2 + warp.x * baseHeight;
  const y = top + (baseHeight - height) / 2 + warp.y * baseHeight;
  if (!cover) return { x, y, width, height };
  return {
    x: within(x, canvas.width - width, 0),
    y: within(y, canvas.height - height, 0),
    width,
    height,
  };
}

export function covers(rect: Rect, canvas: Size) {
  return (
    rect.x <= 0.5 &&
    rect.y <= 0.5 &&
    rect.x + rect.width >= canvas.width - 0.5 &&
    rect.y + rect.height >= canvas.height - 0.5
  );
}
