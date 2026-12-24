"""Render the general of the open file for the choice of heroes.
blender -b art/guan_yu.blend --python-exit-code 1 -P art/portraits.py
blender -b art/zhang_fei.blend --python-exit-code 1 -P art/portraits.py
blender -b art/zhao_yun.blend --python-exit-code 1 -P art/portraits.py
"""
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'game/assets/interface'
scene, rig = bpy.context.scene, bpy.data.objects['General']
who = Path(bpy.data.filepath).stem
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Standard'
world = scene.world = bpy.data.worlds.new('Studio')
world.use_nodes = True
back = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
back.inputs[0].default_value, back.inputs[1].default_value = (.75,.82,.95,1), .55
for at,power,size in [((-2.4,-3.5,4.2),300,2.5),((2.8,-2.6,1.2),80,3),((1.6,2.6,3.4),330,2)]:
    light = bpy.data.objects.new('light',bpy.data.lights.new('light','AREA'))
    light.data.energy, light.data.size = power, size
    scene.collection.objects.link(light)
    light.matrix_world = Matrix.Translation(at) @ (Vector((0,0,.8))-Vector(at)).to_track_quat('-Z','Y').to_matrix().to_4x4()
camera = scene.camera = bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
scene.collection.objects.link(camera)
camera.data.type = 'ORTHO'

rig.animation_data.action = bpy.data.actions['Idle']
scene.frame_set(7)
turn = Matrix.Rotation(radians(-8),4,'Z') @ Matrix.Rotation(radians(84),4,'X')
camera.matrix_world = Matrix.Translation((.03,0,.84)) @ turn @ Matrix.Translation((0,0,6))
# Leave room for the taller crest and the outer fold of the scarf.
camera.data.ortho_scale = 1.82 if who == 'zhao_yun' else 1.72
scene.render.resolution_x = scene.render.resolution_y = 448
scene.render.filepath = str(OUT/f'{who}.png')
bpy.ops.render.render(write_still=True)
