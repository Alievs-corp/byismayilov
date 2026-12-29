export type FilmBox = { top: number; height: number; stage: number };

export function filmProgress(y: number, box: FilmBox) {
  const progress = (y - box.top) / Math.max(box.height - box.stage, 1);
  return Math.min(Math.max(progress, 0), 1);
}

const landingFrames = 1.5;

export function landOnFrame(target: number, final: number, count: number) {
  const frame = Math.min(Math.max(Math.round(final), 0), count - 1);
  const left = Math.min(Math.abs(final - target) / landingFrames, 1);
  const pull = 1 - left * left * (3 - 2 * left);
  return target + (frame - final) * pull;
}

export type FilmSettleOptions = {
  count: number;
  restDelay?: number;
  snapNear?: number;
  moved?: number;
};

export type FilmSettle = {
  goal: (target: number, now: number) => number;
  readonly resting: number | null;
};

export function filmSettle({
  count,
  restDelay = 140,
  snapNear = 0.12,
  moved = 1e-4,
}: FilmSettleOptions): FilmSettle {
  let last = Number.NaN;
  let movedAt = Number.NEGATIVE_INFINITY;
  let direction = 1;
  let resting: number | null = null;

  function restFor(target: number) {
    const base = Math.floor(target);
    const fraction = target - base;
    let frame = direction >= 0 ? base + 1 : base;
    if (fraction < snapNear) frame = base;
    else if (fraction > 1 - snapNear) frame = base + 1;
    return Math.min(Math.max(frame, 0), count - 1);
  }

  function goal(target: number, now: number) {
    if (Number.isNaN(last) || Math.abs(target - last) > moved) {
      if (!Number.isNaN(last)) direction = target > last ? 1 : -1;
      last = target;
      movedAt = now;
      if (resting !== null) {
        const ahead = direction > 0 ? target < resting : target > resting;
        if (ahead) return resting;
        resting = null;
      }
      return target;
    }
    if (resting === null && now - movedAt >= restDelay) resting = restFor(target);
    return resting ?? target;
  }

  return {
    goal,
    get resting() {
      return resting;
    },
  };
}
