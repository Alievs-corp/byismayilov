const window = 45;
const slowMs = 21;
const step = 0.8;
const pauseMs = 120;

export type QualityGovernor = {
  readonly ratio: number;
  sample: (now: number) => boolean;
  rest: () => void;
};

export function qualityGovernor({
  highest,
  lowest,
}: {
  highest: number;
  lowest: number;
}): QualityGovernor {
  let ratio = highest;
  let last = Number.NaN;
  let gaps: number[] = [];

  return {
    get ratio() {
      return ratio;
    },
    sample(now) {
      const gap = now - last;
      last = now;
      if (Number.isNaN(gap) || gap > pauseMs) {
        gaps = [];
        return false;
      }
      gaps.push(gap);
      if (gaps.length < window) return false;
      const middle = [...gaps].sort((a, b) => a - b)[Math.floor(window / 2)] ?? 0;
      gaps = [];
      if (middle <= slowMs || ratio <= lowest) return false;
      ratio = Math.max(lowest, ratio * step);
      return true;
    },
    rest() {
      last = Number.NaN;
      gaps = [];
    },
  };
}
