import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import rooms

ARGS = sys.argv[sys.argv.index("--") + 1 :]
WORK = ARGS[0].replace("\\", "/")

with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as file:
    PALETTE = json.load(file)

LIGHTS = [
    ("area", (-1.2, 1.2, 2.56), (0, 0, 0), (5.5, 6.0), 225, "#eaf0f6"),
    ("area", (2.0, 0.4, 2.56), (0, 0, 0), (1.4, 4.2), 60, "#eaeff5"),
    ("area", (-5.0, -2.1, 1.5), (0, 90, 0), (1.8, 2.2), 30, "#cfdcff"),
    ("area", (-0.4, 12.5, 5.15), (0, 0, 0), (5.0, 12.0), 420, "#eef3ff"),
    ("area", (3.3, 11.0, 2.8), (0, 90, 180), (3.6, 9.0), 28, "#e9f0ff"),
    ("area", (-5.3, 12.0, 2.74), (0, 0, 0), (3.6, 11.0), 105, "#eef3ff"),
    ("spot", (-0.5, 15.2, 4.9), (38, 0, 0), 70, 380, "#fff1e6"),
    ("area", (-4.3, 20.6, 3.1), (0, 0, 0), (3.6, 0.6), 60, "#ffe9d6"),
    ("spot", (-6.7, 20.7, 3.1), (0, 0, 0), 80, 70, "#ffdcb8"),
    ("spot", (-1.9, 20.7, 3.1), (0, 0, 0), 80, 70, "#ffdcb8"),
    ("area", (-4.0, 23.9, 3.1), (0, 0, 0), (3.6, 1.6), 52, "#fff0e4"),
    ("area", (-4.2, 25.05, 1.99), (0, 0, 0), (4.2, 0.12), 11, "#fff3ea"),
    ("spot", (-7.0, 23.5, 3.1), (0, 0, 0), 95, 240, "#fbeff0"),
    ("spot", (-7.4, 25.2, 3.1), (0, 14, 0), 90, 160, "#fbeeee"),
    ("spot", (-7.4, 21.8, 3.1), (0, 14, 0), 90, 160, "#fbeeee"),
    ("spot", (-10.75, 23.13, 2.9), (0, 20, 0), 46, 170, "#ffe6cc"),
    ("spot", (-9.7, 22.5, 2.92), (0, 0, 0), 95, 190, "#fbeff0"),
    ("spot", (-9.7, 24.1, 2.92), (0, 0, 0), 95, 190, "#fbeff0"),
    ("spot", (-10.2, 25.1, 2.92), (0, 0, 0), 80, 110, "#ffe0c8"),
    ("area", (-11.3, 23.13, 2.08), (0, 90, 0), (0.45, 1.6), 1.6, "#ff5fe0"),
]


def linear(value):
    parts = [int(value[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    return [part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]


def shade(name, spec):
    mat = bpy.data.materials.get(name)
    if mat is None:
        return
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    colour = None
    if "map" in spec:
        colour = tree.nodes.new("ShaderNodeTexImage")
        colour.image = bpy.data.images.load(f"{WORK}/tex/{spec['map']}.png", check_existing=True)
        layer = tree.nodes.new("ShaderNodeUVMap")
        layer.uv_map = "tile"
        tree.links.new(layer.outputs["UV"], colour.inputs["Vector"])
    if "light" in spec:
        shader = tree.nodes.new("ShaderNodeEmission")
        shader.inputs["Strength"].default_value = spec["light"]
        slot = shader.inputs["Color"]
        value = spec.get("tint", spec.get("color", "#ffffff"))
    else:
        shader = tree.nodes.new("ShaderNodeBsdfPrincipled")
        slot = shader.inputs["Base Color"]
        value = spec.get("color", "#ffffff")
        shiny = "shine" in spec or "floor" in spec or "mirror" in spec
        shader.inputs["Roughness"].default_value = spec.get("rough", 0.12 if shiny else 0.85)
        shader.inputs["Metallic"].default_value = spec.get("metal", 0)
        shader.inputs["Specular IOR Level"].default_value = 0.5 if shiny else 0.15
        if "glass" in spec:
            shader.inputs["Alpha"].default_value = spec["glass"]
    if colour:
        tree.links.new(colour.outputs["Color"], slot)
    else:
        slot.default_value = (*linear(value), 1)
    tree.links.new(shader.outputs[0], output.inputs["Surface"])


def tile_uv(item):
    mesh = item.data
    layer = mesh.uv_layers.get("tile") or mesh.uv_layers.new(name="tile")
    spec = PALETTE[mesh.materials[0].name]
    if spec.get("fit"):
        flat = [vertex.co for vertex in mesh.vertices]
        low = [min(point[axis] for point in flat) for axis in (0, 2)]
        high = [max(point[axis] for point in flat) for axis in (0, 2)]
        for loop in mesh.loops:
            point = mesh.vertices[loop.vertex_index].co
            layer.data[loop.index].uv = [(point[axis] - low[i]) / max(high[i] - low[i], 1e-4) for i, axis in enumerate((0, 2))]
        return
    scale = 1 / spec.get("meters", 1)
    turn = math.radians(spec.get("turn", 0))
    cosine, sine = math.cos(turn), math.sin(turn)
    for polygon in mesh.polygons:
        normal = polygon.normal
        axis = max(range(3), key=lambda index: abs(normal[index]))
        for index in polygon.loop_indices:
            x, y, z = mesh.vertices[mesh.loops[index].vertex_index].co
            u, v = ((y, z), (x, z), (x, y))[axis]
            layer.data[index].uv = ((u * cosine - v * sine) * scale, (u * sine + v * cosine) * scale)


def flatten():
    graph = bpy.context.evaluated_depsgraph_get()
    for item in [entry for entry in bpy.data.objects if entry.type == "MESH"]:
        matrix = item.matrix_world.copy()
        if item.modifiers:
            mesh = bpy.data.meshes.new_from_object(item.evaluated_get(graph), depsgraph=graph)
            item.modifiers.clear()
            item.data = mesh
        item.data.transform(matrix)
        if matrix.determinant() < 0:
            item.data.flip_normals()
        item.matrix_world = Matrix()
        if not PALETTE[item.data.materials[0].name].get("fit"):
            item.data.update()
        tile_uv(item)


def light(kind, position, rotation, size, power, colour):
    data = bpy.data.lights.new("light", kind.upper())
    data.energy = power
    data.color = linear(colour)
    if kind == "area":
        data.shape = "RECTANGLE"
        data.size, data.size_y = size
    else:
        data.spot_size = math.radians(size)
        data.spot_blend = 0.9
        data.shadow_soft_size = 0.08
    item = bpy.data.objects.new("light", data)
    item.location = position
    item.rotation_euler = [math.radians(value) for value in rotation]
    item.visible_camera = False
    item.visible_glossy = False
    bpy.context.scene.collection.objects.link(item)


def devices(scene):
    scene.render.engine = "CYCLES"
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "OPTIX"
    preferences.get_devices()
    for device in preferences.devices:
        device.use = device.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPTIX"
    scene.view_settings.view_transform = "Standard"


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("world")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.95, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.05
    rooms.build(f"{WORK}/tex")
    for name, spec in PALETTE.items():
        shade(name, spec)
    missing = [mat.name for mat in bpy.data.materials if mat.name not in PALETTE]
    if missing:
        sys.exit(f"materials without a palette entry: {missing}")
    flatten()
    for entry in LIGHTS:
        light(*entry)
    devices(scene)
    for collection in bpy.data.collections:
        count = sum(len(item.data.loop_triangles) or len(item.data.polygons) * 2 for item in collection.objects if item.type == "MESH")
        print("ZONE", collection.name, len(collection.objects), "objects", count, "triangles")
    bpy.ops.wm.save_as_mainfile(filepath=f"{WORK}/scene.blend")


main()
