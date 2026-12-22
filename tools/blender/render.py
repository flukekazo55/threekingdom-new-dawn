"""Called by tools/animation/check.py in a factory-startup Blender process."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

name, preset, output = sys.argv[sys.argv.index("--") + 1:]
settings = json.loads(Path(".ai/config/render-presets.json").read_text())[preset]
folder = Path(output)
if folder.parent != Path(".ai/tmp") or folder.is_symlink() or any(folder.iterdir()):
    raise ValueError("Expected an empty project preview folder")
scene = bpy.context.scene
action = bpy.data.actions[name]
bpy.data.objects["General"].animation_data.action = action
scene.frame_start, scene.frame_end = map(int, action.frame_range)
if scene.render.fps != settings["fps"]:
    raise ValueError("Match preset and action sample rates")
scene.render.engine = settings["engine"]
scene.cycles.samples = settings["samples"]
scene.cycles.use_denoising = True
scene.render.resolution_x = settings["width"]
scene.render.resolution_y = settings["height"]
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = str(folder.absolute() / "frame-####")
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("Preview")
scene.world.color = (.28, .34, .42)
target = Vector((0, 0, .85))
bpy.ops.object.camera_add(location=(.68, -5.8, 1.42))
scene.camera = bpy.context.object
scene.camera.rotation_euler = (target - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera.data.lens = 52
for xyz, energy, size in [((-2, -3, 4), 320, 4), ((3, -2, 2), 125, 3), ((1, 2, 4), 240, 3)]:
    bpy.ops.object.light_add(type="AREA", location=xyz)
    light = bpy.context.object
    light.data.energy = energy
    light.data.size = size
    light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.ops.render.render(animation=True)
