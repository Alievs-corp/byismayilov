import json
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORK, OUT = sys.argv[1], sys.argv[2]
VERSION = int(sys.argv[3])
RANGE_KNEE = 0.72
TEXTURE_SIZE = {"checker": 1536, "marble-floor": 1536, "marble-wall": 1024}
RUNTIME = ("color", "light", "shine", "metal", "rough", "floor", "glass", "mirror", "flat")


def write(path, image, quality):
    cv2.imwrite(path, image, [cv2.IMWRITE_WEBP_QUALITY, quality])


def soften(light, top):
    peak = light.max(axis=-1, keepdims=True)
    room = top - RANGE_KNEE
    curved = np.where(peak > RANGE_KNEE, RANGE_KNEE + room * (1 - np.exp(-(peak - RANGE_KNEE) / room)), peak)
    return light * curved / np.maximum(peak, 1e-6)


def lightmap(name, top):
    light = np.load(f"{WORK}/bake/light-{name}.npy").astype(np.float32)
    light = np.log1p(np.minimum(light, 8) * 4)
    for _ in range(3):
        light = cv2.bilateralFilter(light, 9, 0.16, 3.0)
    light = np.expm1(light) / 4
    value = np.clip(soften(light, top) / top, 0, 1)
    coded = np.where(value <= 0.0031308, value * 12.92, 1.055 * value ** (1 / 2.4) - 0.055)
    noise = np.random.default_rng(3).random(coded.shape) - 0.5
    image = np.clip(coded * 255 + noise * 0.6, 0, 255).astype(np.uint8)[..., ::-1]
    write(f"{OUT}/light-{name}.webp", image, 90)
    half = cv2.resize(coded, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    write(f"{OUT}/light-{name}-small.webp", np.clip(half * 255 + 0.5, 0, 255).astype(np.uint8)[..., ::-1], 88)


def texture(name):
    image = cv2.imread(f"{WORK}/tex/{name}.png")
    size = TEXTURE_SIZE.get(name, 512)
    if image.shape[0] > size:
        image = cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)
    write(f"{OUT}/map-{name}.webp", image, 90)


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as file:
        palette = json.load(file)
    with open(os.path.join(HERE, "camera.json"), encoding="utf-8") as file:
        camera = json.load(file)
    with open(f"{WORK}/bake/groups.json", encoding="utf-8") as file:
        scene = json.load(file)
    used = {entry["material"] for entry in scene["groups"]}
    maps = sorted({palette[name]["map"] for name in used if "map" in palette[name]})
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(texture, maps))
        list(pool.map(lambda name: lightmap(name, scene["range"]), ("reception", "hall", "spa")))
    for name in ("reception", "hall", "spa"):
        write(f"{OUT}/env-{name}.webp", cv2.imread(f"{WORK}/bake/env-{name}.png"), 80)
    glow = cv2.imread(f"{WORK}/tex/neon-glow.png")
    write(f"{OUT}/glow-neon.webp", glow, 84)
    shutil.copyfile(f"{WORK}/web/scene.bin.gz", f"{OUT}/scene.bin")
    turned = lambda point: [point[0], point[2], round(-point[1], 4)]
    manifest = {
        "version": VERSION,
        "bytes": scene["bytes"],
        "range": scene["range"],
        "camera": {"fov": camera["fov"], "keys": [{"at": key["at"], "eye": turned(key["eye"]), "look": turned(key["look"])} for key in camera["keys"]]},
        "materials": {
            name: {**{key: palette[name][key] for key in RUNTIME if key in palette[name]}, **({"map": palette[name]["map"]} if "map" in palette[name] else {})}
            for name in sorted(used)
        },
        "groups": scene["groups"],
    }
    with open(f"{OUT}/scene.json", "w", encoding="utf-8", newline="\n") as file:
        json.dump(manifest, file, separators=(",", ":"))
        file.write("\n")
    total = 0
    for name in sorted(os.listdir(OUT)):
        size = os.path.getsize(f"{OUT}/{name}")
        total += 0 if "small" in name else size
        print(f"{size / 1024:8.0f} KB  {name}")
    print(f"desktop total {total / 1e6:.2f} MB")


main()
