"""Build what Zhao Yun's charge leaves behind: his shape in full flight, a shard of light and a plum petal.
blender -b art/zhao_yun.blend --python-exit-code 1 -P art/lances.py
lance_spirit.gd places and paints the pieces.
"""
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector as vec

HERE = Path(__file__).resolve().parent
scene, rig = bpy.context.scene, bpy.data.objects['General']
rig.animation_data.action = bpy.data.actions['Charge']
scene.frame_set(56)
graph = bpy.context.evaluated_depsgraph_get()
verts, faces = [], []
for name, keep in [('ZhaoYun', .5), ('DragonSpear', 1)]:
    mesh = bpy.data.meshes.new_from_object(bpy.data.objects[name].evaluated_get(graph))
    copy = bpy.data.objects.new(name+' copy', mesh)
    scene.collection.objects.link(copy)
    thin = copy.modifiers.new('Thin', 'DECIMATE')
    thin.ratio = keep
    bpy.context.view_layer.update()
    thinned = copy.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    start = len(verts)
    verts += [v.co.copy() for v in thinned.vertices]
    faces += [tuple(start+i for i in p.vertices) for p in thinned.polygons]
for thing in list(scene.objects):
    bpy.data.objects.remove(thing)
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)


def finish(name, verts, faces, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.polygons.foreach_set('use_smooth', [smooth]*len(mesh.polygons))
    scene.collection.objects.link(bpy.data.objects.new(name, mesh))
    print(name, sum(len(p.vertices)-2 for p in mesh.polygons), 'triangles')


finish('Phantom', verts, faces)
# A spearhead of light one metre tall, standing on its butt.
rows = [(0, .012), (.55, .016), (.6, .05), (.68, .042), (1, 0)]
finish('Lance', [vec((cos(tau*i/4)*r, sin(tau*i/4)*r*.5, z)) for z, r in rows for i in range(4)],
       [(j*4+i, j*4+(i+1) % 4, j*4+4+(i+1) % 4, j*4+4+i) for j in range(4) for i in range(4)], False)
# A cupped petal with a notch at its end.
outline = [(0, -.5), (.34, -.16), (.4, .2), (.16, .5), (0, .38), (-.16, .5), (-.4, .2), (-.34, -.16)]
finish('Petal', [vec((0, 0, 0)), *(vec((x, y, .5*(x*x+y*y))) for x, y in outline)], [(0, 1+i, 1+(i+1) % 8) for i in range(8)])
bpy.ops.export_scene.gltf(filepath=str(HERE.parent/'game/assets/spirits/lances.glb'), export_format='GLB', export_yup=True,
                          export_animations=False, export_texcoords=False, export_materials='NONE')
