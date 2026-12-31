import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1 :]
OUT, WIDTH, SAMPLES = ARGS[0], int(ARGS[1]), int(ARGS[2])
INDICES = [int(value) for value in ARGS[3].split(",")]

with open(os.path.join(HERE, "camera.json"), encoding="utf-8") as file:
    PATH = json.load(file)

scene = bpy.context.scene
preferences = bpy.context.preferences.addons["cycles"].preferences
preferences.compute_device_type = "OPTIX"
preferences.get_devices()
for device in preferences.devices:
    device.use = device.type == "OPTIX"
data = bpy.data.cameras.new("eye")
eye = bpy.data.objects.new("eye", data)
scene.collection.objects.link(eye)
scene.camera = eye
data.sensor_fit = "VERTICAL"
data.angle = math.radians(PATH["fov"])
data.clip_start = 0.02
scene.render.resolution_x = WIDTH
scene.render.resolution_y = WIDTH * 9 // 16
scene.cycles.samples = SAMPLES
scene.render.use_persistent_data = True
scene.render.image_settings.file_format = "JPEG"
for index in INDICES:
    key = PATH["keys"][index]
    eye.location = key["eye"]
    eye.rotation_euler = (Vector(key["look"]) - Vector(key["eye"])).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = f"{OUT}/still-{index:02d}.jpg"
    bpy.ops.render.render(write_still=True)
