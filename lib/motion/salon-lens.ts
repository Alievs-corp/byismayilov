const filmAspect = 16 / 9;
const narrowestView = 34;

const radians = (degrees: number) => (degrees * Math.PI) / 180;
const degrees = (value: number) => (value * 180) / Math.PI;

export function verticalFov(aspect: number, fov: number) {
  const base = Math.tan(radians(fov) / 2);
  if (aspect >= filmAspect) return degrees(2 * Math.atan((base * filmAspect) / aspect));
  return degrees(2 * Math.atan(Math.max(base, Math.tan(radians(narrowestView) / 2) / aspect)));
}
