"""Render the exported model's rest-pose mesh from three sides and the weapon separately.
blender -b art/guan_yu.blend --python-exit-code 1 -P art/turnaround.py
"""
from pathlib import Path
from math import pi

import bpy
from mathutils import Matrix, Vector

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 20
scene.cycles.use_denoising = True
scene.render.resolution_x = 1900
scene.render.resolution_y = 850
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
output = Path(__file__).resolve().parents[1] / 'docs/screenshots/guan-yu-turnaround.png'
output.parent.mkdir(parents=True, exist_ok=True)
scene.render.filepath = str(output)
scene.view_settings.view_transform = 'Standard'
scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (.54,.55,.6)


def copy_mesh(name, transform):
    source = bpy.data.objects[name]
    source.hide_render = True
    obj = bpy.data.objects.new(name + ' view', source.data)
    scene.collection.objects.link(obj)
    obj.matrix_world = transform


for x, angle in [(-1.26,0),(-.17,pi),(.77,-pi/2)]:
    copy_mesh('GuanYu', Matrix.Translation((x,0,0)) @ Matrix.Rotation(angle,4,'Z'))
copy_mesh('GreenDragon', Matrix.Translation((1.42,0,.677)) @ Matrix.Rotation(pi,4,'Z')
          @ Matrix.Rotation(-pi/2,4,'Y') @ Matrix.Translation((0,.346,-.631)))
bpy.ops.object.camera_add(location=(0,-7,.802), rotation=(pi/2,0,0))
camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 3.84
scene.camera = camera
for xyz,power,size in [((-2.4,-3.5,4.8),335,4),((2.7,-2.7,1.3),125,3),((1,1,3.5),220,3)]:
    bpy.ops.object.light_add(type='AREA', location=xyz)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = 'DISK'
    light.data.size = size
    light.rotation_euler = (Vector((0,0,.7))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=12, location=(0,2,0),rotation=(pi/2,0,0))
paper = bpy.data.materials.new('Backdrop')
if bpy.app.version < (5,0,0):
    paper.use_nodes = True
tree = paper.node_tree
emission = tree.nodes.new('ShaderNodeEmission')
emission.inputs['Color'].default_value = (.984,.979,.97,1)
tree.links.new(emission.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
bpy.context.object.data.materials.append(paper)
bpy.ops.render.render(write_still=True)
