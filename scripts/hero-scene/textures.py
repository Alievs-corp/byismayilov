import json
import os
import sys

import cv2
import numpy as np

OUT = sys.argv[1]
REFERENCE = sys.argv[2]
RNG = np.random.default_rng(22)


def noise(size, cells, octaves=5, falloff=0.5, seed=0):
    rng = np.random.default_rng(seed)
    total, amplitude, weight = np.zeros((size, size), np.float32), 1.0, 0.0
    for octave in range(octaves):
        count = cells * 2**octave
        if count > size // 2:
            break
        grid = np.pad(rng.random((count, count), dtype=np.float32), 3, mode="wrap")
        scale = size / count
        step = np.arange(size, dtype=np.float32) / scale + 3
        x, y = np.meshgrid(step, step)
        total += amplitude * cv2.remap(grid, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        weight += amplitude
        amplitude *= falloff
    return total / weight


def sample(field, x, y):
    size = field.shape[0]
    return cv2.remap(field, np.float32(x % size), np.float32(y % size), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def rgb(value):
    return np.array([int(value[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def mix(first, second, amount):
    return first + (second - first) * amount[..., None]


def save(name, image):
    data = np.clip(image * 255 + RNG.random(image.shape) - 0.5, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, f"{name}.png"), data[..., ::-1])


def veins(size, seed, direction=(1, 3), width=0.012, warp=0.16, keep=0.5):
    step = np.arange(size, dtype=np.float32) / size
    x, y = np.meshgrid(step, step)
    bend = (noise(size, 3, 6, 0.55, seed) - 0.5) * warp * 6
    phase = direction[0] * x + direction[1] * y + bend
    distance = np.abs((phase % 1) - 0.5)
    mask = np.clip(noise(size, 4, 4, 0.5, seed + 1) * 2.6 - keep * 2.4, 0, 1)
    thickness = width * (0.35 + 1.6 * noise(size, 6, 4, 0.5, seed + 2) ** 2)
    line = np.exp(-((distance / thickness) ** 2))
    halo = np.exp(-((distance / (thickness * 7)) ** 2)) * 0.28
    return np.clip(line + halo, 0, 1) * mask


def marble(size, base, vein, seed, strength=0.75, directions=((1, 2), (2, 3), (1, 5)), keep=0.46, bold=1.0):
    image = np.ones((size, size, 3), np.float32) * rgb(base)
    cloud = noise(size, 3, 6, 0.55, seed + 40) - 0.5
    image *= (1 + cloud * 0.09)[..., None]
    for index, direction in enumerate(directions):
        amount = veins(size, seed + index * 7, direction, 0.010 * bold / (index + 1), 0.15, keep + index * 0.05)
        image = mix(image, rgb(vein), amount * strength * (0.9 - index * 0.17))
    return image


def plaster(base, seed, contrast=0.12, size=1024):
    cloud = noise(size, 3, 7, 0.62, seed) - 0.5
    grain = noise(size, 90, 3, 0.7, seed + 9) - 0.5
    return np.ones((size, size, 3), np.float32) * rgb(base) * (1 + cloud * contrast + grain * contrast * 0.3)[..., None]


def tiled(image, tiles, colour, line=1.6):
    size = image.shape[0]
    step = (np.arange(size) + 0.5) / size * tiles % 1
    edge = np.minimum(step, 1 - step) * size / tiles
    seam = np.clip(1 - edge / line, 0, 1)
    amount = np.maximum(seam[None, :], seam[:, None]).astype(np.float32)
    return mix(image, rgb(colour), amount * 0.55)


def checker(size=2048, tiles=4):
    light = marble(size, "#e9ebee", "#8e949c", 5, 0.55)
    dark = marble(size, "#25272b", "#a9adb3", 71, 0.5, ((2, 1), (3, 2), (5, 1)))
    cell = np.arange(size) * tiles // size
    pick = ((cell[None, :] + cell[:, None]) % 2).astype(np.float32)
    image = np.where(pick[..., None] > 0.5, dark, light)
    return tiled(image, tiles, "#4a4c50", 1.4)


def fabric(base, seed, contrast=0.35, size=512):
    fine = noise(size, 128, 2, 0.8, seed) - 0.5
    cloud = noise(size, 4, 4, 0.5, seed + 3) - 0.5
    return np.ones((size, size, 3), np.float32) * rgb(base) * (1 + fine * contrast + cloud * 0.12)[..., None]


def rock(size=1024):
    height = noise(size, 5, 7, 0.6, 201)
    dx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=5, borderType=cv2.BORDER_REPLICATE)
    dy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=5, borderType=cv2.BORDER_REPLICATE)
    shade = 0.95 + np.tanh((dx + dy) * 0.9 / (dx + dy).std() * 0.5) * 0.07
    return np.ones((size, size, 3), np.float32) * rgb("#f5f3f1") * shade[..., None]


def frosted(width=512, height=512, seed=300):
    heat = cv2.GaussianBlur(noise(width, 2, 3, 0.5, seed), (0, 0), 18)
    heat = np.clip((heat - 0.35) * 2.4, 0, 1)
    rise = np.linspace(0, 1, height, dtype=np.float32)[:, None] * np.ones((1, width), np.float32)
    image = mix(np.ones((height, width, 3), np.float32) * rgb("#dfbdb4"), rgb("#d98a80"), heat * 0.6)
    image = mix(image, rgb("#f0d9c0"), np.clip(rise * 1.6 - 0.8, 0, 1) * 0.8)
    return image


def outlines(mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    height, width = mask.shape
    kernel = np.exp(-0.5 * (np.arange(-9, 10) / 3.5) ** 2)
    kernel /= kernel.sum()
    loops = []
    for contour in contours:
        points = contour[:, 0].astype(np.float64)
        if len(points) < 24:
            continue
        smooth = [np.convolve(np.pad(points[:, axis], 9, mode="wrap"), kernel, mode="valid") for axis in (0, 1)]
        kept = np.stack(smooth, 1)[:: max(1, min(7, len(points) // 12))]
        loops.append([[round((x - width / 2) / width, 5), round((height / 2 - y) / width, 5)] for x, y in kept])
    with open(os.path.join(OUT, "neon.json"), "w", encoding="utf-8") as file:
        json.dump(loops, file)


def neon():
    image = cv2.imread(REFERENCE)
    scale = image.shape[1] / 1600
    box = [int(value * scale) for value in (440, 520, 970, 700)]
    crop = image[box[1] : box[3], box[0] : box[2]].astype(np.float32)
    crop = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    core = cv2.GaussianBlur(crop.min(axis=2), (0, 0), 1.6)
    local = core - cv2.GaussianBlur(core, (0, 0), 26)
    mask = ((core > 172) & (local > 18)).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for index in range(1, count):
        if stats[index, cv2.CC_STAT_AREA] < 90:
            mask[labels == index] = 0
    outlines(mask)
    glow = cv2.copyMakeBorder(mask.astype(np.float32), 180, 180, 180, 180, cv2.BORDER_CONSTANT)
    soft = cv2.GaussianBlur(glow, (0, 0), 14) * 0.9 + cv2.GaussianBlur(glow, (0, 0), 48) * 1.1
    soft = cv2.resize(np.clip(soft, 0, 1), (512, round(512 * glow.shape[0] / glow.shape[1])), interpolation=cv2.INTER_AREA)
    save("neon-glow", soft[..., None] * rgb("#e85fd0"))
    print("neon", mask.shape, glow.shape, mask.mean())


def main():
    os.makedirs(OUT, exist_ok=True)
    if "--neon" in sys.argv:
        neon()
        return
    save("plaster-beige", plaster("#c9bfb8", 11))
    save("plaster-grey", plaster("#a9a49f", 21))
    save("plaster-pink", plaster("#dbb9b5", 31, 0.11))
    save("plaster-white", plaster("#eceef2", 41, 0.035))
    save("concrete", plaster("#b3aaa7", 51, 0.1))
    save("marble-floor", tiled(marble(2048, "#ece7e3", "#7d6c67", 101, 1.0, ((1, 2), (1, 3), (2, 3), (1, 4)), 0.34, 1.7), 3, "#c4bdb8"))
    save("marble-wall", marble(1024, "#ece4e0", "#5f4f4f", 131, 1.0, ((1, 2), (1, 3), (2, 5)), 0.34, 1.6))
    save("marble-dark", marble(1024, "#2c2e33", "#8d9299", 151, 0.6))
    save("checker", checker())
    save("fabric-red", fabric("#7a3a3a", 171, 0.5))
    save("fabric-sand", fabric("#cdb3a4", 181, 0.3))
    save("fabric-beige", fabric("#d6ccc0", 191, 0.18))
    save("rock", rock())
    save("frosted", frosted())
    neon()


main()
