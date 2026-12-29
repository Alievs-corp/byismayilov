import io
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

FLOW_WIDTH = {"desktop": 960, "wide": 960, "mobile": 360}
GRID = 12
MARGIN = 8
ROUNDS = 30
STILL_PX = 1.0
WORKERS = 6

usage = "python scripts/hero-motion.py <film folder> [--write --version <n>]"


def option(name):
    if name not in sys.argv:
        return None
    index = sys.argv.index(name)
    return sys.argv[index + 1] if index + 1 < len(sys.argv) else None


def load(path, width):
    luma = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_GRAYSCALE)
    size = (width, round(luma.shape[0] * width / luma.shape[1]))
    return cv2.resize(luma, size, interpolation=cv2.INTER_AREA)


def similarity(job):
    first, second, width, native_width = job
    cv2.setNumThreads(1)
    before, after = load(first, width), load(second, width)
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(before, after, None)
    height = before.shape[0]
    rows, columns = np.mgrid[MARGIN : height - MARGIN : GRID, MARGIN : width - MARGIN : GRID]
    rows, columns = rows.ravel(), columns.ravel()
    detail = cv2.magnitude(cv2.Sobel(before, cv2.CV_32F, 1, 0), cv2.Sobel(before, cv2.CV_32F, 0, 1))
    detail = np.clip(cv2.blur(detail, (9, 9))[rows, columns], 0, 60)
    source = np.stack([columns, rows], 1).astype(np.float64)
    moved = flow[rows, columns].astype(np.float64)
    target = source + moved
    inside = (
        (target[:, 0] > 2)
        & (target[:, 0] < width - 3)
        & (target[:, 1] > 2)
        & (target[:, 1] < height - 3)
    )
    centre = np.array([width / 2, height / 2])
    source, target = (source - centre) / height, (target - centre) / height
    base = np.sqrt(detail) * inside + 1e-6
    weight = base
    to_px = height * native_width / width
    scale, shift, error = 1.0, np.zeros(2), np.zeros(len(source))
    for _ in range(ROUNDS):
        total = weight.sum()
        from_mean = (source * weight[:, None]).sum(0) / total
        to_mean = (target * weight[:, None]).sum(0) / total
        spread = source - from_mean
        scale = (weight * (spread * (target - to_mean)).sum(1)).sum()
        scale /= (weight * (spread**2).sum(1)).sum()
        shift = to_mean - scale * from_mean
        error = np.linalg.norm(target - (scale * source + shift), axis=1) * to_px
        limit = max(float(np.median(error[inside])) * 1.5, 0.5)
        weight = base / np.maximum(1, error / limit)
    raw = np.linalg.norm(moved, axis=1)[inside] * native_width / width
    return scale, shift[0], shift[1], np.median(raw), np.median(error[inside])


def measure(folder, name, tier, extension):
    paths = [os.path.join(folder, name, f"{index + 1:04d}.{extension}") for index in range(tier["count"])]
    width = FLOW_WIDTH[name]
    jobs = [(first, second, width, tier["width"]) for first, second in zip(paths, paths[1:])]
    with ProcessPoolExecutor(WORKERS) as pool:
        found = np.array(list(pool.map(similarity, jobs, chunksize=12)))
    print(
        f"{name}: a frame moves the picture by {np.median(found[:, 3]):.1f} px "
        f"(p90 {np.percentile(found[:, 3], 90):.1f}); after the warp "
        f"{np.median(found[:, 4]):.1f} px (p90 {np.percentile(found[:, 4], 90):.1f})"
    )
    return found


def gaussian(values, sigma):
    radius = int(np.ceil(sigma * 3))
    kernel = np.exp(-0.5 * (np.arange(-radius, radius + 1) / sigma) ** 2)
    return np.convolve(np.pad(values, radius, mode="edge"), kernel / kernel.sum(), mode="valid")


def ripple(pace, moved):
    speed = moved / np.diff(pace)
    ratio = speed / np.maximum(gaussian(speed, 3.0), 1e-3)
    return ratio[gaussian(moved, 3.0) >= STILL_PX].std()


def even(pace, moved):
    steps = np.diff(np.array(pace, dtype=float))
    smooth = gaussian(moved, 3.0)
    local = np.where(smooth < STILL_PX, 1.0, np.clip(moved / np.maximum(smooth, 1e-3), 0.6, 1.6))
    steps = gaussian(steps, 3.0) * local
    return np.concatenate([[0.0], np.cumsum(steps)]) * len(steps) / steps.sum()


def rounded(found):
    return [[round(float(scale), 5), round(float(x), 5), round(float(y), 5)] for scale, x, y in found[:, :3]]


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("--"):
        print(usage)
        sys.exit(1)
    folder = sys.argv[1]
    manifest_path = os.path.join(folder, "manifest.json")
    with io.open(manifest_path, encoding="utf-8") as file:
        manifest = json.load(file)
    tiers = manifest["tiers"]
    desktop = measure(folder, "desktop", tiers["desktop"], manifest["format"])
    manifest["motion"] = rounded(desktop)
    if "mobile" in tiers:
        manifest["mobileMotion"] = rounded(measure(folder, "mobile", tiers["mobile"], manifest["format"]))
    if "pace" in manifest:
        pace = even(manifest["pace"], desktop[:, 3])
        print(f"speed ripple: {ripple(np.array(manifest['pace']), desktop[:, 3]):.3f} -> {ripple(pace, desktop[:, 3]):.3f}")
        manifest["pace"] = [round(float(value), 3) for value in pace]
    if "--write" in sys.argv:
        version = option("--version")
        if version is None:
            sys.exit("--write needs --version")
        manifest["version"] = int(version)
        with io.open(manifest_path, "w", encoding="utf-8", newline="\n") as file:
            json.dump(manifest, file, separators=(",", ":"))
            file.write("\n")
        print(f"wrote {manifest_path}")


if __name__ == "__main__":
    main()
