import math
import random

from mathutils import Matrix, Vector

from shapes import (
    arch,
    arch_band,
    arch_line,
    box,
    cushion,
    facets,
    lathe,
    mask_shape,
    outline_wall,
    place,
    quad,
    rod,
    rounded,
    span,
    sphere,
    sprig,
    text,
    tub,
    tube,
    zone,
)

AISLE = -0.5
HALL_START = 6.3
HALL_END = 19.0
SPA = -4.3


def bottle(x, y, z, height, matrix, mat="bottle", cap="blush", radius=0.024):
    at = matrix @ Matrix.Translation((x, y, z))
    lathe([(radius, 0), (radius, height * 0.74), (radius * 0.55, height * 0.8)], mat, 12, at)
    lathe([(radius * 0.6, height * 0.8), (radius * 0.6, height)], cap, 10, at)


def carton(x, y, z, size, matrix, mat="label", band="kraft"):
    width, depth, height = size
    box((x, y, z + height / 2), size, mat, 0, 1, matrix)
    box((x, y - depth * 0.51, z + height * 0.45), (width * 0.62, depth * 0.03, height * 0.5), band, 0, 1, matrix)


def vase(matrix, seed, scale=1.0, height=0.34):
    at = matrix @ Matrix.Scale(scale, 4)
    lathe([(0.05, 0), (0.085, 0.03), (0.095, 0.09), (0.075, 0.15), (0.038, 0.175), (0.042, 0.205), (0.03, 0.2)], "ceramic", 24, at)
    sprig(at @ Matrix.Translation((0, 0, 0.18)), "leaf", "stem", seed, 11, height, 0.045)


def beige_chair(x, y, turn):
    at = place(x, y, 0, turn)
    tub(0.31, 0.45, 0.86, 0.66, "fabric-beige", 0.05, 120, 0.16, at, 2.5, 0.72, 16, 5, 0.42, 1)
    cushion((0.56, 0.56, 0.17), "fabric-beige", at @ Matrix.Translation((0, 0.02, 0.45)))
    lathe([(0.032, 0.03), (0.032, 0.36), (0.07, 0.38), (0.07, 0.4)], "bronze", 16, at)
    lathe([(0.27, 0), (0.27, 0.012), (0.25, 0.022), (0.04, 0.034)], "brass", 40, at)
    tube(rounded([(0.0, 0.0, 0.3), (0.24, 0.0, 0.29), (0.3, 0.1, 0.3)], 0.05), 0.011, "black", 6, at)


def black_chair(x, y, turn):
    at = place(x, y, 0, turn)
    tub(0.35, 0.46, 0.92, 0.72, "leather", 0.055, 130, 0.17, at, 2.7, 0.7, 16, 5, 0.52, 1)
    cushion((0.58, 0.56, 0.15), "leather", at @ Matrix.Translation((0, 0.03, 0.46)))
    tub(0.3, 0.3, 0.46, 0.46, "leather", 0.04, 120, 0.0, at, 2.7, 0.9, 12, 3, 0.4, 1)
    lathe([(0.034, 0.03), (0.034, 0.24), (0.026, 0.24), (0.026, 0.4)], "chrome", 16, at)
    lathe([(0.29, 0), (0.29, 0.012), (0.27, 0.024), (0.05, 0.036)], "chrome", 40, at)
    for side in (-1, 1):
        tube(rounded([(side * 0.09, 0.12, 0.36), (side * 0.11, 0.36, 0.17), (side * 0.11, 0.5, 0.16)], 0.06), 0.008, "chrome", 6, at)
    tube([(-0.15, 0.5, 0.16), (0.15, 0.5, 0.16)], 0.014, "chrome", 8, at)


def reception_arch(y, kind, chance):
    at = place(3.2, y, 0, -90)
    width, height = 1.16, 2.3
    arch_band(width, height, 0.1, -0.36, 0.0, "white", at, 28)
    if kind == "mirror":
        inner = arch(width - 0.18, height - 0.09, 28)
        outline_wall(inner, [], -0.05, -0.04, "mirror", at)
        arch_line(width - 0.24, height - 0.12, -0.07, 0.009, "led", at, 28)
        span((-width / 2, -0.4, 0.93), (width / 2, -0.05, 0.98), "white", 0.004, 1, at)
        return
    outline_wall(arch(width - 0.18, height - 0.09, 28), [], -0.03, 0, "white", at)
    levels = [0.18, 0.56, 0.95, 1.33, 1.72]
    for level in levels:
        span((-width / 2 + 0.05, -0.33, level - 0.045), (width / 2 - 0.05, -0.02, level), "white", 0, 1, at)
        span((-width / 2 + 0.1, -0.05, level - 0.055), (width / 2 - 0.1, -0.035, level - 0.045), "led-soft", 0, 1, at)
    vase(at @ Matrix.Translation((-0.27, -0.18, 1.72)), 5, 0.62, 0.24)
    lathe([(0.05, 0), (0.05, 0.02), (0.022, 0.05), (0.035, 0.12), (0.022, 0.17), (0.036, 0.23), (0.014, 0.26), (0.022, 0.29), (0.004, 0.32)], "blush", 16, at @ Matrix.Translation((0.3, -0.18, 1.72)))
    carton(0.12, -0.18, 1.72, (0.07, 0.06, 0.09), at)
    bottle(0.2, -0.16, 1.72, 0.17, at)
    for level in levels[:-1]:
        cursor = -0.4
        while cursor < 0.4:
            height = chance.uniform(0.1, 0.24)
            pick = chance.random()
            if pick < 0.5:
                bottle(cursor, -0.18 + chance.uniform(-0.04, 0.04), level, height, at, "bottle", chance.choice(["blush", "bottle", "brass"]), chance.uniform(0.018, 0.03))
            elif pick < 0.78:
                carton(cursor, -0.18, level, (chance.uniform(0.07, 0.1), 0.06, height), at)
            cursor += chance.uniform(0.085, 0.13)
    span((-0.33, -0.3, 0.18), (0.0, -0.08, 0.4), "kraft", 0.004, 1, at)


def coffee_machine(at):
    box((0, 0, 0.27), (0.95, 0.5, 0.26), "white", 0.05, 3, at)
    box((0, 0.02, 0.42), (0.9, 0.44, 0.05), "chrome", 0.012, 2, at)
    box((0, -0.02, 0.09), (0.9, 0.48, 0.06), "chrome", 0.012, 2, at)
    box((0, 0.12, 0.16), (0.86, 0.1, 0.18), "black", 0.01, 1, at)
    for side in (-1, 1):
        outline_wall([(-0.3, 0.02), (-0.36, 0.3), (-0.26, 0.47), (0.26, 0.47), (0.32, 0.3), (0.2, 0.02), (0.1, 0.02), (0.14, 0.2), (-0.14, 0.2), (-0.2, 0.02)], [], -0.02, 0.02, "bottle", at @ place(side * 0.5, 0, 0, 90))
    for index in range(3):
        x = -0.28 + index * 0.28
        lathe([(0.04, 0.1), (0.045, 0.2)], "chrome", 16, at @ Matrix.Translation((x, -0.2, 0)))
        tube([(x, -0.2, 0.13), (x, -0.4, 0.11)], 0.014, "black", 8, at)
    for index in range(16):
        lathe([(0.026, 0), (0.036, 0.055)], "ceramic", 12, at @ Matrix.Translation((-0.38 + (index % 8) * 0.11, -0.06 + (index // 8) * 0.13, 0.445)))


def grinder(at):
    lathe([(0.09, 0), (0.09, 0.03), (0.05, 0.05), (0.055, 0.34)], "white", 24, at)
    box((0, 0, 0.42), (0.2, 0.2, 0.16), "white", 0.05, 3, at)
    lathe([(0.05, 0.5), (0.105, 0.68), (0.11, 0.74), (0.112, 0.76)], "bronze", 24, at)


def coffee_bar():
    low, high, front, back = 2.75, 5.15, 1.05, 1.8
    span((front, low, 0), (back, high, 1.08), "rock", 0.015, 1)
    span((front - 0.05, low - 0.05, 1.08), (back + 0.05, high + 0.02, 1.12), "counter-top", 0.004, 1)
    span((front - 0.38, low - 0.02, 0.68), (front + 0.02, high, 0.73), "white", 0.01, 1)
    span((front - 0.03, low, 0), (front, high, 0.68), "white", 0, 1)
    coffee_machine(place(1.42, 4.25, 1.12, 90))
    grinder(place(1.42, 5.0, 1.12, 90))
    for index in range(4):
        carton(0, 0, 0, (0.09, 0.07, 0.17), place(1.2, 3.62 - index * 0.12, 1.12, 90), "kraft", "label")
    span((2.6, 2.12, 0), (3.2, 5.3, 0.88), "white", 0.004, 1)
    span((2.55, 2.12, 0.88), (3.2, 5.3, 0.92), "marble-wall", 0.004, 1)
    for index, (height, radius) in enumerate([(0.18, 0.05), (0.14, 0.055), (0.24, 0.045), (0.16, 0.05), (0.2, 0.04)]):
        lathe([(radius, 0), (radius, height), (radius * 0.4, height + 0.02), (radius * 0.4, height + 0.05)], ["chrome", "bronze", "ceramic", "chrome", "black"][index], 20, place(2.85, 2.35 + index * 0.17, 0.92))
    for level in (1.5, 2.02):
        span((2.88, 2.12, level - 0.05), (3.2, 5.6, level), "white", 0.004, 1)
        span((3.14, 2.15, level - 0.062), (3.17, 5.58, level - 0.05), "led", 0, 1)
    for index in range(15):
        at = place(3.02, 2.34 + index * 0.205, 2.02, -90)
        box((0, 0, 0.115), (0.155, 0.1, 0.23), "kraft", 0.012, 1, at)
        box((0, 0, 0.245), (0.15, 0.05, 0.035), "kraft", 0.006, 1, at)
        box((0, -0.052, 0.1), (0.075, 0.004, 0.08), "label", 0, 1, at)
    for index in range(24):
        y = 2.25 + index * 0.115
        if index < 14:
            lathe([(0.034, 0), (0.038, 0.11)], "glass", 14, place(3.02, y, 1.5))
        else:
            lathe([(0.032, 0), (0.004, 0.012), (0.004, 0.08), (0.036, 0.13), (0.032, 0.19)], "glass", 14, place(3.02, y, 1.5))


def reception_desk():
    outer, inner = [], []
    for index in range(41):
        t = index / 40
        angle = math.radians(205 - 235 * t)
        outer.append((-0.55 + 1.75 * math.cos(angle), 0.55 + 1.35 * math.sin(angle)))
        inner.append((-0.55 + 1.42 * math.cos(angle), 0.55 + 1.02 * math.sin(angle)))
    flat = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for low, high, mat in ((0, 0.7, "concrete"), (0.7, 0.75, "concrete")):
        loop = [(x, y) for x, y in outer] + [(x, y) for x, y in inner[::-1]]
        outline_wall(loop, [], low, high, mat, flat, "desk")
    at = place(0.7, 0.42, 0.75, 0)
    vase(at @ Matrix.Translation((0.07, 0.03, 0)), 12, 1.1, 0.3)
    box((0.02, 0.0, 0.012), (0.24, 0.32, 0.024), "white", 0.002, 1, at)
    lathe([(0.075, 0.024), (0.075, 0.05)], "bronze", 28, at @ Matrix.Translation((-0.12, 0, 0)))
    sphere((-0.12, 0, 0.115), 0.068, "globe", (1, 1, 0.95), at)
    tube([(x - 0.12, 0, z + 0.03) for x, z in arch(0.17, 0.27, 16)], 0.007, "bronze", 8, at @ Matrix.Translation((-0.12, 0, 0)) @ place(turn=90) @ Matrix.Translation((0.12, 0, 0)))


def track(start, end, heads, z):
    start, end = Vector((*start, z)), Vector((*end, z))
    way = (end - start).normalized()
    middle = (start + end) / 2
    turn = math.degrees(math.atan2(way.y, way.x))
    box((0, 0, -0.008), ((end - start).length, 0.022, 0.016), "black", 0, 1, place(*middle, turn))
    for share in heads:
        at = place(*(start + (end - start) * share), turn)
        box((0, 0, -0.045), (0.34, 0.05, 0.055), "black", 0.004, 1, at)
        for index in range(9):
            box((-0.132 + index * 0.033, 0, -0.0735), (0.02, 0.03, 0.004), "led", 0, 1, at)


def strip(start, end, z, width=0.045):
    start, end = Vector(start), Vector(end)
    way = end - start
    turn = math.degrees(math.atan2(way.y, way.x))
    middle = (start + end) / 2
    box((0, 0, -0.004), (way.length + width, width, 0.008), "led", 0, 1, place(middle.x, middle.y, z, turn))


def reception(chance):
    zone("reception")
    top = 2.62
    quad([(-5.2, -3.4, 0), (3.2, -3.4, 0), (3.2, HALL_START, 0), (-5.2, HALL_START, 0)], "marble-floor", "floor")
    span((-5.2, -3.4, top), (3.4, HALL_START, top + 0.2), "ceiling")
    span((3.2, -3.4, 0), (3.4, HALL_START, top), "wall-beige")
    span((-5.2, -3.6, 0), (3.4, -3.4, top), "wall-beige")
    span((-5.4, -3.4, 0.4), (-5.35, -0.9, top), "window")
    span((-5.4, -3.4, 0), (-5.2, -0.9, 0.4), "wall-beige")
    span((-5.4, -0.9, 0), (-5.2, HALL_START, top), "wall-beige")
    span((0.35, -3.4, 0), (3.2, -2.05, top - 0.12), "wall-beige", 0.004, 1)
    sign = place(1.75, -1.78, 0, -168)
    box((0, 0, 1.3), (0.42, 0.05, 2.6), "sign-lit", 0, 1, sign)
    text("BY ISMAYILOV", 0.342, 0.012, "ink", sign @ place(0, -0.035, 1.6, 0, 90) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    for offset, kind in ((1.52, "mirror"), (0.36, "shelf"), (-0.8, "mirror")):
        reception_arch(offset, kind, chance)
    beige_chair(2.25, 1.42, 100)
    beige_chair(2.2, -0.74, 72)
    coffee_bar()
    reception_desk()
    track((0.55, 5.9), (0.55, 1.0), (0.2, 0.5, 0.82), top)
    track((1.75, 5.9), (1.75, 0.75), (0.16, 0.46, 0.62, 0.8), top)
    strip((-2.4, 0.42), (1.75, 0.42), top)
    strip((1.75, 0.42), (1.75, -0.5), top)
    strip((-1.2, -0.95), (0.9, -0.95), top)
    strip((0.9, -0.95), (0.9, -1.9), top)


def station(x, y, side, chance):
    at = place(x, y)
    width, height, depth = 1.36, 2.36, 0.92
    arch_band(width, height, 0.13, 0, depth, "arch-white", at, 26)
    arch_band(width - 0.26, height - 0.13, 0.05, 0.38, 0.46, "arch-white", at, 26)
    arch_line(width - 0.39, height - 0.195, 0.36, 0.009, "led", at, 26)
    span((-width / 2 + 0.1, 0.02, 0.8), (width / 2 - 0.1, 0.5, 0.87), "arch-white", 0.006, 1, at)
    if side > 0:
        outline_wall(arch(width - 0.3, height - 0.15, 26), [], 0.48, 0.52, "wall-white", at)
        for z in (1.72, 0.98):
            lathe([(0.22, 0), (0.22, 0.012)], "mirror", 40, at @ place(0.3, 0.475, z, 0, 90))
    else:
        span((0.36, 0.44, 0.87), (0.41, 0.5, 2.0), "black", 0, 1, at)
        lathe([(0.1, 0), (0.17, 0.07), (0.16, 0.075), (0.08, 0.02)], "ceramic", 24, at @ Matrix.Translation((0.12, 0.3, 0.87)))
        tube(rounded([(0.0, 0.4, 0.87), (0.0, 0.4, 1.08), (0.08, 0.34, 1.08)], 0.04), 0.012, "black", 8, at)
    black_chair(x + side * -0.02, y - 0.62, 180 + chance.uniform(-14, 14))
    if y < 12:
        black_chair(x + side * 0.12, y + 1.3, chance.uniform(-16, 16))


def bear(x, y, turn, scale):
    at = place(x, y, 0, turn, scale=scale)
    paint = "black-gloss"
    sphere((0, 0, 1.12), 0.24, paint, (1.08, 0.95, 0.92), at, 40)
    for side in (-1, 1):
        sphere((side * 0.2, 0, 1.34), 0.1, paint, (1, 0.55, 1), at, 28)
        sphere((side * 0.31, -0.02, 0.76), 0.11, paint, (0.8, 0.85, 1.5), at, 28)
        sphere((side * 0.36, -0.12, 0.55), 0.09, paint, (0.8, 1.1, 1.05), at, 24)
        lathe([(0.115, 0.02), (0.125, 0.1), (0.12, 0.36), (0.1, 0.42)], paint, 28, at @ Matrix.Translation((side * 0.135, 0, 0)))
        sphere((side * 0.135, -0.07, 0.06), 0.12, paint, (0.95, 1.4, 0.55), at, 28)
    sphere((0, -0.2, 1.06), 0.1, paint, (1.1, 0.7, 0.75), at, 28)
    sphere((0, -0.27, 1.09), 0.03, paint, (1.3, 0.8, 0.8), at, 16)
    lathe([(0.17, 0.4), (0.24, 0.46), (0.25, 0.7), (0.2, 0.88), (0.1, 0.93)], paint, 40, at)


def hall(chance):
    zone("hall")
    low, high = 2.78, 5.2
    left, right = -7.6, 3.4
    quad([(left, HALL_START, 0), (right, HALL_START, 0), (right, HALL_END + 0.12, 0), (left, HALL_END + 0.12, 0)], "checker", "floor")
    span((-3.0, HALL_START - 0.2, high), (right + 0.2, HALL_END + 0.2, high + 0.2), "ceiling")
    span((left, HALL_START - 0.1, low), (-3.0, HALL_END, low + 0.3), "ceiling")
    span((left, HALL_START - 0.1, low + 0.3), (left + 0.1, HALL_END, high), "wall-white")
    span((left, HALL_START, high), (-3.0, HALL_END, high + 0.2), "ceiling")
    span((-3.06, HALL_START, low + 0.3), (-3.03, 16.4, 4.1), "bronze")
    span((-3.08, HALL_START, 4.1), (-3.0, 16.4, 4.16), "black")
    span((left - 0.2, HALL_START - 0.4, 0), (left, HALL_END, high), "wall-grey")
    span((right, HALL_START, 0), (right + 0.2, HALL_END, high), "wall-white")
    span((-3.0, HALL_START - 0.2, 2.62), (right, HALL_START, high), "wall-white")
    span((-5.4, HALL_START - 0.2, 2.62), (-3.0, HALL_START - 0.1, high), "wall-white")
    span((left, HALL_START - 0.4, 0), (-5.2, HALL_START - 0.2, high), "wall-white")
    for y in (9.6, 14.0):
        span((2.75, y, 0), (right, y + 0.75, high), "wall-white", 0.01, 1)
    opening = [(x + SPA, z) for x, z in arch(4.5, 3.05, 40, 2.35)]
    copper_low, copper_high = AISLE - 1.05, AISLE + 1.05
    outer = [(left, 0), *opening, (right, 0), (right, high), (left, high)]
    outline_wall(outer, [], HALL_END, HALL_END + 0.3, "wall-grey")
    rim = arch(4.4, 3.0, 40, 2.3)
    outline_wall([(x, z) for x, z in arch(4.5, 3.05, 40, 2.35)] + rim[::-1], [], -0.012, 0.31, "white", place(SPA, HALL_END), "arch")
    at = place(AISLE, HALL_END, 0)
    arch_band(2.75, 4.75, 0.3, -0.2, 0.0, "marble-dark", at, 32)
    arch_band(2.17, 4.45, 0.09, -0.14, 0.0, "marble-dark", at, 32)

    def inside(x, z):
        return abs(x) < 1.0 and (z < 3.33 or math.hypot(x, z - 3.33) < 1.02)

    facets(copper_high - copper_low, 4.4, 54, 116, 0.055, "copper", at @ Matrix.Translation((0, -0.02, 0)), inside)
    text("BY ISMAYILOV", 0.88, 0.02, "sign-white", at @ place(0.3, -0.16, 2.2, 0, 90) @ Matrix.Rotation(math.radians(90), 4, "Z"), weight=0.004)
    for index, y in enumerate((7.9, 10.2, 12.5)):
        station(AISLE - 1.34, y, -1, chance)
        station(AISLE + 1.34, y, 1, chance)
    globes = [(-1.9, 8.6, 3.35), (-1.1, 9.8, 2.95), (0.75, 9.2, 3.2), (-1.45, 11.6, 3.1), (0.35, 11.2, 2.9), (0.95, 12.6, 3.3), (-0.95, 13.4, 3.45), (-2.0, 14.6, 3.0), (0.55, 15.0, 3.05)]
    for x, y, z in globes:
        sphere((x, y, z), 0.17, "globe", detail=28)
        rod((x, y, z + 0.16), (x, y, high), 0.004, "black", 5)
    box((AISLE + 0.05, 12.0, 4.0), (0.16, 6.0, 0.1), "black", 0.004, 1)
    box((AISLE + 0.05, 12.0, 3.945), (0.13, 5.96, 0.012), "led-soft", 0, 1)
    for x in (-4.0, -5.2, -6.4):
        strip((x, HALL_START + 0.5), (x, 17.8), low)
    span((-7.55, 9.2, 0), (-7.2, 9.3, low), "wall-grey")
    span((-7.55, 11.5, 0), (-7.2, 11.6, low), "wall-grey")
    for level in (0.55, 0.95, 1.35, 1.75, 2.15):
        span((-7.6, 9.3, level - 0.03), (-7.25, 11.5, level), "black")
        cursor = 9.45
        while cursor < 11.35:
            height = chance.uniform(0.14, 0.27)
            at = place(-7.42, cursor, level, 90)
            if chance.random() < 0.55:
                carton(0, 0, 0, (0.1, 0.07, height), at, "blush", "label")
            else:
                bottle(0, 0, 0, height, at, "bottle", "brass", 0.032)
            cursor += chance.uniform(0.13, 0.24)
    bear(-2.98, 7.75, 50, 1.12)
    for y in (12.6, 14.4):
        at = place(-6.4, y, 0, 90)
        tub(0.46, 0.4, 0.76, 0.62, "leather", 0.13, 110, 0.05, at, 3, 0.95, 14, 4, 0.08, 1)
        cushion((0.74, 0.76, 0.3), "leather", at @ Matrix.Translation((0, 0.03, 0.32)))


def glass_leaf(width, height, matrix, rows, handle):
    bar = 0.045
    for x in (0, width - bar):
        span((x, -0.02, 0.03), (x + bar, 0.02, height), "black", 0, 1, matrix)
    for level in rows:
        span((bar, -0.02, level - bar / 2), (width - bar, 0.02, level + bar / 2), "black", 0, 1, matrix)
    for low, high in zip(rows, rows[1:]):
        quad([(bar, 0, low), (width - bar, 0, low), (width - bar, 0, high), (bar, 0, high)], "frosted", "pane", matrix)
    span((width - 0.1, -0.05, 1.02), (width + 0.02, 0.05, 1.27), "black", 0.002, 1, matrix)


def partition(y):
    half, door, height = 2.05, 0.86, 2.95
    at = place(SPA, y, 0)
    rows = [0.05, 0.74, 1.42, 2.1, 2.9]
    for side in (-1, 1):
        edges = (door, 1.42, half)
        for x in edges:
            span((side * x - 0.03, -0.03, 0), (side * x + 0.03, 0.03, height if x != 1.42 else 2.12), "black", 0, 1, at)
        for level in rows[:4]:
            low, high = sorted((side * door, side * half))
            span((low, -0.028, level - 0.025), (high, 0.028, level + 0.025), "black", 0, 1, at)
        for low, high in zip(rows, rows[1:]):
            for first, last in zip(edges, edges[1:]):
                a, b = sorted((side * first, side * last))
                if high > 2.5 and first == door:
                    a, b = sorted((side * door, side * half))
                elif high > 2.5:
                    continue
                quad([(a, 0, low), (b, 0, low), (b, 0, high), (a, 0, high)], "frosted", "pane", at)
        curve = [(side * (door + 0.56 * math.cos(a)), 0, 2.1 + 0.42 * math.sin(a)) for a in [math.pi / 2 * i / 12 for i in range(13)]]
        tube(curve, 0.03, "black", 8, at)
        leaf = at @ place(side * door, -0.02, 0, -104 if side > 0 else -76)
        glass_leaf(0.72, 2.42, leaf, [0.05, 0.74, 1.36, 2.0, 2.4], side)
    for level in (2.45, height):
        span((-half, -0.03, level - 0.03), (half, 0.03, level + 0.03), "black", 0, 1, at)
    for x in (-door, 0, door):
        span((x - 0.025, -0.028, 2.45), (x + 0.025, 0.028, height), "black", 0, 1, at)
    for low, high in ((-door, 0), (0, door)):
        quad([(low, 0, 2.47), (high, 0, 2.47), (high, 0, height), (low, 0, height)], "frosted", "pane", at)


def treatment_bed(x, y):
    at = place(x, y)
    for low, high, z in ((-1.0, -0.44, 0.79), (-0.42, 0.38, 0.79), (0.4, 1.0, 0.8)):
        box(((low + high) / 2, 0, z), (high - low, 0.62, 0.13), "vinyl", 0.05, 4, at)
    box((-0.02, 0, 0.69), (0.62, 0.5, 0.1), "vinyl", 0.03, 3, at)
    lathe([(0.12, 0.4), (0.12, 0.66)], "chrome", 24, at)
    lathe([(0.23, 0.36), (0.25, 0.42), (0.2, 0.5), (0.2, 0.55)], "vinyl", 32, at)
    profile = [(0.78, 0.0), (0.8, 0.05), (0.72, 0.1), (0.46, 0.18), (0.3, 0.3), (0.24, 0.38)]
    lathe(profile, "vinyl", 40, at, True, 0.42)
    for side in (-1, 1):
        tube(rounded([(-0.36, side * 0.36, 0.84), (0.02, side * 0.38, 0.99), (0.46, side * 0.36, 0.83)], 0.12, 8), 0.034, "vinyl", 10, at)
        rod((0.3, side * 0.2, 0.68), (0.78, side * 0.2, 0.48), 0.012, "chrome", 8, at)
        rod((-0.3, side * 0.2, 0.68), (-0.78, side * 0.2, 0.48), 0.012, "chrome", 8, at)
    lathe([(0.2, -0.05), (0.27, 0.05), (0.28, 0.09), (0.25, 0.09), (0.17, 0.0)], "ceramic", 36, at @ Matrix.Translation((-1.16, 0, 0.78)), True, 0.95)
    tube(rounded([(-1.16, 0.2, 0.86), (-1.16, 0.2, 1.0), (-1.16, 0.08, 0.98)], 0.04), 0.014, "chrome", 8, at)


def spa(chance):
    zone("spa")
    left, right, top = -9.3, -0.6, 3.15
    door = 22.0
    back = 25.4
    quad([(-13.2, HALL_END + 0.12, 0), (right, HALL_END + 0.12, 0), (right, 27.4, 0), (-13.2, 27.4, 0)], "marble-floor", "floor")
    span((left, HALL_END + 0.3, top), (right, 27.4, top + 0.2), "ceiling")
    span((right, HALL_END + 0.3, 0), (right + 0.2, 27.4, top), "wall-grey")
    span((left - 0.2, HALL_END + 0.3, 0), (left, 20.9, top), "wall-grey")
    strip((-6.0, 20.6), (-2.6, 20.6), top)
    span((SPA - 2.7, door - 0.12, 0), (SPA - 2.08, door + 0.12, top), "wall-grey", 0.004, 1)
    span((SPA + 2.08, door - 0.12, 0), (SPA + 2.7, door + 0.12, top), "wall-grey", 0.004, 1)
    span((SPA - 2.1, door - 0.1, 2.98), (SPA + 2.1, door + 0.1, top), "wall-grey")
    span((SPA + 2.7, door - 0.08, 0), (right, door + 0.08, top), "wall-grey")
    partition(door)
    low, high = -6.35, -2.0
    span((low, back, 0), (right, back + 0.2, top), "wall-pink")
    span((high, door, 0), (high + 0.2, back, top), "wall-pink")
    count = 8
    width = (high - low) / count
    for index in range(count):
        a, b = low + index * width + 0.004, low + (index + 1) * width - 0.004
        span((a, back - 0.55, 0.08), (b, back, 0.84), "panel-pink", 0.003, 1)
        span((a, back - 0.36, 2.02), (b, back, 3.1), "panel-pink", 0.003, 1)
    span((low, back - 0.5, 0), (high, back, 0.08), "wood-red")
    span((low, back - 0.58, 0.85), (high, back, 0.9), "white", 0.004, 1)
    quad([(low, back - 0.02, 0.9), (high, back - 0.02, 0.9), (high, back - 0.02, 2.02), (low, back - 0.02, 2.02)], "marble-wall")
    span((low, back - 0.1, 2.0), (high, back - 0.07, 2.015), "led", 0, 1)
    at = place(SPA + 0.1, back - 0.3, 0.9)
    outline_wall([(-0.21, 0), (0.21, 0), (0.29, 0.16), (-0.29, 0.16)], [], -0.17, 0.17, "basin", at)
    tube(rounded([(0.05, 0.2, 0), (0.05, 0.2, 0.36), (0.05, 0.02, 0.36), (0.05, 0.02, 0.32)], 0.03), 0.018, "black", 8, at)
    for index in range(9):
        bottle(-6.05 + index * 0.1, back - 0.2 + (index % 2) * 0.06, 0.9, chance.uniform(0.14, 0.26), Matrix(), chance.choice(["bottle", "blush", "bronze"]), "brass", 0.03)
    span((-6.2, back - 0.3, 1.36), (-5.35, back - 0.02, 1.375), "bronze")
    for index in range(6):
        bottle(-6.1 + index * 0.14, back - 0.16, 1.375, chance.uniform(0.1, 0.18), Matrix(), "bottle", "blush", 0.026)
    span((low - 0.55, back - 0.62, 0), (low, back + 0.2, top), "wall-grey", 0.004, 1)
    span((low - 0.45, back - 0.66, 2.02), (low - 0.12, back - 0.62, 2.22), "black", 0.002, 1)
    span((-9.3, 26.15, 0), (low - 0.4, 26.3, top), "wall-pink")
    treatment_bed(-4.1, 24.1)
    nail_bar(chance)


def nail_bar(chance):
    centre, front = 23.55, -8.75
    facing = place(front, centre, 0, 90)
    depth = 2.75
    outer = [(-2.6, 0), *arch(3.3, 2.78, 44, 1.42)[:-1], (2.6, 1.36), (2.6, 3.15), (-2.6, 3.15)]
    outline_wall(outer, [], 0.0, 0.12, "wall-pink", facing)
    loop = arch(3.31, 2.785, 44, 1.42)[:-1]
    inner = arch(3.24, 2.75, 44, 1.39)[:-1]
    outline_wall(loop + inner[::-1], [], -0.008, 0.13, "edge-pink", facing, "arch")
    span((-2.65, 0.12, 0), (-2.45, depth, 3.0), "wall-pink", 0, 1, facing)
    span((-2.6, 0.1, 2.95), (2.9, depth + 0.1, 3.1), "wall-pink", 0, 1, facing)
    span((-2.6, depth, 0), (2.9, depth + 0.15, 3.0), "wall-pink", 0, 1, facing)
    plan = facing @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    outline_wall([(1.5, depth), (1.5, 0.95), (2.6, 0.0), (2.9, 0.0), (2.9, depth)], [], 0, 2.98, "wall-pink", plan)
    niche = facing @ place(1.496, 1.62, 0, -90)
    outline_wall(arch(0.8, 2.25, 28, 1.2), [], -0.004, 0.004, "wall-beige", niche)
    other = facing @ place(-2.446, 1.2, 0, 90)
    outline_wall(arch(0.8, 2.2, 28, 1.2), [], -0.004, 0.004, "wall-beige", other)
    shelf_low, shelf_high = 0.86, 1.44
    span((shelf_low - 0.05, depth - 0.42, 0), (shelf_low, depth, 2.95), "edge-pink", 0, 1, facing)
    levels = [0.36 + index * 0.245 for index in range(11)]
    for level in levels:
        span((shelf_low, depth - 0.4, level - 0.03), (shelf_high, depth, level), "white", 0, 1, facing)
        if level > 2.75:
            continue
        for column in range(3):
            for row, offset in ((0, -0.045), (0, 0.045), (1, 0)):
                x = shelf_low + 0.11 + column * 0.185 + offset
                z = level + 0.045 + row * 0.077
                towel(facing @ place(x, depth - 0.38, z, chance.uniform(-2, 2), 90))
    platform = arch_platform()
    flat = facing @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    outline_wall(platform(0.0), [], 0.07, 0.335, "wood-red", flat)
    outline_wall(platform(0.012), [], 0.335, 0.35, "brass", flat)
    outline_wall(platform(0.02), [], 0.35, 0.385, "marble-wall", flat)
    outline_wall(platform(-0.02), [], 0.052, 0.07, "brass", flat)
    outline_wall(platform(-0.05), [], 0.0, 0.052, "led-soft", flat)
    for x in (-1.06, 0.26):
        nail_chair(facing @ place(x, 2.12, 0))
        pedestal(facing @ place(x, 1.42, 0.385))
        side_table(facing @ place(x + (-0.56 if x < 0 else 0.6), 1.55, 0.385), -1 if x < 0 else 1)
        pouf(facing @ place(x + 0.02, 0.62, 0))
    neon_at = facing @ place(-0.44, depth - 0.045, 2.27)
    mask_shape(TEXTURES + "/neon.json", 2.15, 0.02, "neon", neon_at)


def arch_platform():
    def shape(grow):
        low, high, front, back, radius = -2.44, 0.92, 1.05, 2.75, 0.2
        points = [(low, back), (low, front - grow)]
        for index in range(9):
            angle = -math.pi / 2 + math.pi / 2 * index / 8
            points.append((high + grow - radius + radius * math.cos(angle), front - grow + radius + radius * math.sin(angle)))
        points.append((high + grow, back))
        return points

    return shape


def nail_chair(at):
    base = at @ Matrix.Translation((0, 0, 0.385))
    tub(0.53, 0.4, 0.9, 0.58, "fabric-red", 0.17, 92, 0.03, base, 2.15, 0.86, 18, 5, 0.04, 2)
    cushion((0.7, 0.74, 0.38), "fabric-red", base @ Matrix.Translation((0, -0.08, 0.27)))


def pedestal(at):
    lathe([(0.17, 0), (0.26, 0.05), (0.3, 0.15), (0.27, 0.15), (0.2, 0.05)], "ceramic", 40, at)
    for side in (-1, 1):
        tube(rounded([(side * 0.33, -0.12, 0), (side * 0.33, -0.12, 0.25), (side * 0.25, -0.12, 0.25)], 0.04), 0.012, "brass", 8, at)
    lathe([(0.062, -0.26), (0.068, -0.24), (0.068, 0.24), (0.062, 0.26)], "fabric-red", 20, at @ place(0, -0.12, 0.25, 90, 90))
    tube(rounded([(-0.38, -0.05, 0), (-0.38, -0.05, 0.36), (-0.2, 0.02, 0.36), (-0.2, 0.02, 0.32)], 0.04), 0.013, "brass", 8, at)


def side_table(at, side):
    tube(rounded([(0, 0, 0), (0, 0, 0.66), (side * -0.14, 0, 0.66)], 0.04), 0.01, "brass", 8, at)
    lathe([(0.15, 0.665), (0.15, 0.685)], "white", 32, at @ Matrix.Translation((side * -0.14, 0, 0)))


def pouf(at):
    lathe([(0.2, 0.12), (0.275, 0.13), (0.285, 0.2), (0.285, 0.44), (0.265, 0.5), (0.2, 0.525), (0, 0.53)], "fabric-sand", 48, at)
    lathe([(0.285, 0.1), (0.292, 0.11), (0.285, 0.125)], "brass", 48, at)
    for index in range(4):
        angle = math.pi / 4 + index * math.pi / 2
        x, y = 0.22 * math.cos(angle), 0.22 * math.sin(angle)
        rod((x, y, 0), (x, y, 0.11), 0.009, "brass", 8, at)


def towel(at):
    lathe([(0.0, 0.0), (0.012, 0.004), (0.016, 0.0), (0.028, 0.004), (0.032, 0.0), (0.042, 0.006), (0.044, 0.02), (0.044, -0.3)], "towel", 12, at)


TEXTURES = ""


def build(textures):
    global TEXTURES
    TEXTURES = textures
    chance = random.Random(7)
    reception(chance)
    hall(chance)
    spa(chance)
