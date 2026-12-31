import gzip
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1 :]
WORK, OUT = ARGS[0].replace("\\", "/"), ARGS[1].replace("\\", "/")
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 256
ONLY = ARGS[3].split(",") if len(ARGS) > 3 else ["reception", "hall", "spa"]
SIZE = 2048
SMALL_EDGE = 0.24
RANGE = 1.3
EYES = {"reception": (2.4, 0.4, 1.4), "hall": (-0.5, 11.4, 1.7), "spa": (-7.2, 23.5, 1.5)}

with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as file:
    PALETTE = json.load(file)

scene = bpy.context.scene


def gpu():
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "OPTIX"
    preferences.get_devices()
    for device in preferences.devices:
        device.use = device.type == "OPTIX"
    scene.render.use_persistent_data = False
    scene.cycles.samples = SAMPLES
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 6
    scene.cycles.sample_clamp_indirect = 4


def longest(mesh):
    points = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", points)
    points = points.reshape(-1, 3)
    edges = np.empty(len(mesh.edges) * 2, np.int32)
    mesh.edges.foreach_get("vertices", edges)
    edges = edges.reshape(-1, 2)
    return float(np.linalg.norm(points[edges[:, 0]] - points[edges[:, 1]], axis=1).max())


def kind_of(item):
    spec = PALETTE[item.data.materials[0].name]
    if "light" in spec or "mirror" in spec:
        return "plain"
    if "floor" in spec:
        return "map"
    return "vertex" if longest(item.data) < SMALL_EDGE else "map"


def join(items, name):
    bpy.ops.object.select_all(action="DESELECT")
    for item in items:
        item.select_set(True)
    bpy.context.view_layer.objects.active = items[0]
    if len(items) > 1:
        bpy.ops.object.join()
    result = bpy.context.view_layer.objects.active
    result.name = name
    return result


def select(item):
    bpy.ops.object.select_all(action="DESELECT")
    item.select_set(True)
    bpy.context.view_layer.objects.active = item


def soften(light):
    peak = light.max(axis=-1, keepdims=True)
    knee, top = 0.72, RANGE
    room = top - knee
    curved = np.where(peak > knee, knee + room * (1 - np.exp(-(peak - knee) / room)), peak)
    return light * curved / np.maximum(peak, 1e-6)


def encode(light):
    value = np.clip(soften(light) / RANGE, 0, 1)
    return np.where(value <= 0.0031308, value * 12.92, 1.055 * value ** (1 / 2.4) - 0.055)


def lookouts():
    with open(os.path.join(HERE, "camera.json"), encoding="utf-8") as file:
        keys = json.load(file)["keys"]
    eyes = []
    for first, last in zip(keys, keys[1:]):
        for step in range(4):
            eyes.append(Vector(first["eye"]).lerp(Vector(last["eye"]), step / 4))
    eyes.append(Vector(keys[-1]["eye"]))
    return [eye for spot in eyes for eye in (spot, Vector((spot.x, spot.y, -spot.z)))]


def hide_unseen(items):
    vertices, polygons = [], []
    for item in items:
        if "floor" in PALETTE[item.data.materials[0].name]:
            continue
        start = len(vertices)
        vertices.extend(vertex.co.copy() for vertex in item.data.vertices)
        polygons.extend([start + index for index in polygon.vertices] for polygon in item.data.polygons)
    tree = BVHTree.FromPolygons(vertices, polygons)
    eyes = lookouts()
    chance = random.Random(1)
    removed = kept = 0

    def seen(point):
        for eye in eyes:
            way = point - eye
            distance = way.length
            hit = tree.ray_cast(eye, way / distance, distance - 0.004)
            if hit[0] is None:
                return True
        return False

    for item in items:
        spec = PALETTE[item.data.materials[0].name]
        if "floor" in spec or "glass" in spec:
            continue
        mesh = item.data
        mesh.calc_loop_triangles()
        visible = set()
        large = max((polygon.area for polygon in mesh.polygons), default=0) > 0.012
        if not large:
            continue
        for triangle in mesh.loop_triangles:
            if triangle.polygon_index in visible:
                continue
            a, b, c = (mesh.vertices[index].co for index in triangle.vertices)
            count = min(4 + int(triangle.area / 0.02), 160)
            for _ in range(count):
                u, v = chance.random(), chance.random()
                if u + v > 1:
                    u, v = 1 - u, 1 - v
                if seen(a + (b - a) * u + (c - a) * v):
                    visible.add(triangle.polygon_index)
                    break
        hidden = [polygon.index for polygon in mesh.polygons if polygon.index not in visible]
        removed += len(hidden)
        kept += len(visible)
        if hidden:
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[index] for index in hidden], context="FACES")
            bm.to_mesh(mesh)
            bm.free()
    print("HIDDEN", removed, "faces removed,", kept, "kept", flush=True)


def bake_map(item, name):
    layer = item.data.uv_layers.new(name="light")
    item.data.uv_layers.active = layer
    select(item)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0018, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    image = bpy.data.images.new(f"light-{name}", SIZE, SIZE, float_buffer=True)
    for mat in item.data.materials:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        mat.node_tree.nodes.active = node
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=10, margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
    pixels = np.empty(SIZE * SIZE * 4, np.float32)
    image.pixels.foreach_get(pixels)
    if pixels.reshape(-1, 4)[:, :3].mean() < 0.02:
        sys.exit(f"the light map of {name} is empty")
    np.save(f"{WORK}/bake/light-{name}.npy", pixels.reshape(SIZE, SIZE, 4)[::-1, :, :3].astype(np.float16))


def bake_vertices(item):
    layer = item.data.color_attributes.new("light", "FLOAT_COLOR", "CORNER")
    item.data.color_attributes.active_color = layer
    select(item)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")


def panorama(name):
    data = bpy.data.cameras.new("panorama")
    data.type = "PANO"
    data.panorama_type = "EQUIRECTANGULAR"
    eye = bpy.data.objects.new("panorama", data)
    scene.collection.objects.link(eye)
    eye.location = EYES[name]
    eye.rotation_euler = (math.radians(90), 0, 0)
    scene.camera = eye
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    scene.cycles.samples = 96
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = f"{WORK}/bake/env-{name}.png"
    bpy.ops.render.render(write_still=True)
    scene.cycles.samples = SAMPLES


def corners(item):
    mesh = item.data
    mesh.calc_loop_triangles()
    count = len(mesh.loop_triangles)
    loops = np.empty(count * 3, np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    slots = np.empty(count, np.int32)
    mesh.loop_triangles.foreach_get("material_index", slots)
    vertex = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", vertex)
    points = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", points)
    normals = np.empty(len(mesh.loops) * 3, np.float32)
    mesh.corner_normals.foreach_get("vector", normals)
    result = {"position": points.reshape(-1, 3)[vertex], "normal": normals.reshape(-1, 3)}
    for key in ("tile", "light"):
        layer = mesh.uv_layers.get(key)
        if layer:
            values = np.empty(len(mesh.loops) * 2, np.float32)
            layer.uv.foreach_get("vector", values)
            result[key] = values.reshape(-1, 2)
    colour = mesh.color_attributes.get("light")
    if colour:
        values = np.empty(len(mesh.loops) * 4, np.float32)
        colour.data.foreach_get("color", values)
        result["colour"] = values.reshape(-1, 4)[:, :3]
    return loops, slots, result


def turned(values):
    return np.stack([values[:, 0], values[:, 2], -values[:, 1]], 1)


class Pack:
    def __init__(self):
        self.parts = []
        self.length = 0

    def add(self, values, width):
        stream = values.reshape(-1, width)
        delta = np.diff(stream, axis=0, prepend=np.zeros((1, width), stream.dtype))
        planes = delta.T.astype(stream.dtype).tobytes()
        raw = np.frombuffer(planes, np.uint8).reshape(-1, stream.dtype.itemsize).T.tobytes()
        offset = self.length
        self.parts.append(raw)
        self.length += len(raw)
        return offset


def export(name, items, pack):
    groups = []
    for kind, item in items:
        loops, slots, data = corners(item)
        for slot, mat in enumerate(item.data.materials):
            chosen = loops.reshape(-1, 3)[slots == slot].ravel()
            if not len(chosen):
                continue
            spec = PALETTE[mat.name]
            position = turned(data["position"])[chosen]
            low, high = position.min(0), position.max(0)
            size = np.maximum(high - low, 1e-4)
            columns = [np.round((position - low) / size * 65535).astype(np.uint16)]
            names = [("position", 3)]
            if spec.get("shine"):
                columns.append(np.round((turned(data["normal"])[chosen] * 0.5 + 0.5) * 65535).astype(np.uint16))
                names.append(("normal", 3))
            tile = None
            if "map" in spec:
                uv = data["tile"][chosen]
                start = np.floor(uv.min(0))
                reach = np.maximum((uv - start).max(0), 1e-4)
                columns.append(np.round((uv - start) / reach * 65535).astype(np.uint16))
                names.append(("tile", 2))
                tile = [*reach.tolist()]
            if kind == "map":
                columns.append(np.round(np.clip(data["light"][chosen], 0, 1) * 65535).astype(np.uint16))
                names.append(("light", 2))
            if kind == "vertex":
                columns.append(np.round(encode(data["colour"][chosen]) * 255).astype(np.uint16))
                names.append(("colour", 3))
            table = np.concatenate(columns, 1)
            _, first, inverse = np.unique(table, axis=0, return_index=True, return_inverse=True)
            order = np.argsort(first)
            rank = np.empty(len(order), np.int64)
            rank[order] = np.arange(len(order))
            unique = table[first[order]]
            index = rank[inverse.ravel()].astype(np.uint32)
            entry = {"zone": name, "material": mat.name, "kind": kind, "vertices": len(unique), "low": low.round(5).tolist(), "size": size.round(5).tolist()}
            if tile:
                entry["tile"] = [round(value, 5) for value in tile]
            cursor = 0
            entry["streams"] = {}
            for key, width in names:
                entry["streams"][key] = pack.add(unique[:, cursor : cursor + width], width)
                cursor += width
            entry["index"] = [pack.add(index.reshape(-1, 1), 1), len(index)]
            groups.append(entry)
    return groups


def main():
    os.makedirs(f"{WORK}/bake", exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    gpu()
    zones = {}
    hide_unseen([item for item in bpy.data.objects if item.type == "MESH"])
    for name in ("reception", "hall", "spa"):
        sorted_items = {"map": [], "vertex": [], "plain": []}
        for item in list(bpy.data.collections[name].objects):
            if item.type == "MESH" and len(item.data.polygons):
                sorted_items[kind_of(item)].append(item)
        zones[name] = [(kind, join(items, f"{name}-{kind}")) for kind, items in sorted_items.items() if items]
    for name in ONLY:
        panorama(name)
    for mat in bpy.data.materials:
        spec = PALETTE[mat.name]
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED" and "mirror" not in spec:
                node.inputs["Metallic"].default_value = 0
                node.inputs["Alpha"].default_value = 1
    for name in ONLY:
        for kind, item in zones[name]:
            if kind == "map":
                bake_map(item, name)
            if kind == "vertex":
                bake_vertices(item)
        print("BAKED", name, flush=True)
    if len(ONLY) < 3:
        return
    pack = Pack()
    groups = [entry for name in zones for entry in export(name, zones[name], pack)]
    with open(f"{OUT}/scene.bin.gz", "wb") as file:
        file.write(gzip.compress(b"".join(pack.parts), 9, mtime=0))
    with open(f"{WORK}/bake/groups.json", "w", encoding="utf-8") as file:
        json.dump({"range": RANGE, "bytes": pack.length, "groups": groups}, file)
    print("EXPORTED", len(groups), "groups", pack.length, "bytes", sum(entry["index"][1] for entry in groups) // 3, "triangles", os.path.getsize(f"{OUT}/scene.bin.gz"), "gz")


main()
