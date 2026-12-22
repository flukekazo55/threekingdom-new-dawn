"""Render three rest views and the blade, or pass -- --portrait for the idle pose.
blender -b art/guan_yu.blend --python-exit-code 1 -P art/turnaround.py
"""
from pathlib import Path
from math import pi
import sys

import bpy
from mathutils import Matrix, Vector

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 20
scene.cycles.use_denoising = True
portrait = '--portrait' in sys.argv
scene.render.resolution_x = 1080 if portrait else 1900
scene.render.resolution_y = 1080 if portrait else 850
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
filename = 'guan-yu-portrait.png' if portrait else 'guan-yu-turnaround.png'
output = Path(__file__).resolve().parents[1] / 'docs/screenshots' / filename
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


if portrait:
    rig = bpy.data.objects['General']
    rig.animation_data.action = bpy.data.actions['Idle']
    scene.frame_set(6)
else:
    for x, angle in [(-1.32,0),(-.12,pi),(.94,-pi/2)]:
        for name in ('GuanYu', 'Cloak'):
            copy_mesh(name, Matrix.Translation((x,0,0)) @ Matrix.Rotation(angle,4,'Z'))
    copy_mesh('GreenDragon', Matrix.Translation((1.75,0,.677)) @ Matrix.Rotation(pi,4,'Z')
              @ Matrix.Rotation(-pi/2,4,'Y') @ Matrix.Translation((0,.346,-.631)))
bpy.ops.object.camera_add(location=(0,-7,.89), rotation=(pi/2,0,0))
camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 4.24
if portrait:
    camera.location = (.046,-6,.98)
    camera.rotation_euler = (Vector((.046,0,.73))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale = 1.765
scene.camera = camera
for xyz,power,size in [((-2.4,-3.5,4.8),335,4),((2.7,-2.7,1.3),125,3),((1,1,3.5),220,3)]:
    bpy.ops.object.light_add(type='AREA', location=xyz)
    light = bpy.context.object
    light.data.energy = power * (.73 if portrait else 1.)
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
if portrait:
    # Seamless studio sweep with a real ground contact shadow.
    bpy.context.object.hide_render = True
    surface = bpy.data.meshes.new('Sweep')
    curve = [(-7,0),(.9,0),(1.25,.08),(1.54,.32),(1.69,.63),(1.72,1),(1.72,3)]
    surface.from_pydata([(x,y,z) for y,z in curve for x in (-5,5)], [],
                        [(i,i+1,i+3,i+2) for i in range(0,2*len(curve)-2,2)])
    for polygon in surface.polygons:
        polygon.use_smooth = True
    studio = bpy.data.objects.new('Studio sweep',surface)
    scene.collection.objects.link(studio)
    backdrop = bpy.data.materials.new('Pale celadon')
    backdrop.diffuse_color = (.24,.345,.316,1.)
    surface.materials.append(backdrop)
bpy.ops.render.render(write_still=True)
