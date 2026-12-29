const minGapMs = 5;

export function drawGate() {
  let last = Number.NEGATIVE_INFINITY;
  return (time: number) => {
    if (time - last < minGapMs) return false;
    last = time;
    return true;
  };
}
