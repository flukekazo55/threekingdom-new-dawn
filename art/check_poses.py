"""Check the evaluated skinned meshes, including loose cloth, on every authored frame."""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
rig = bpy.data.objects['General']
BUDGETS = {'GuanYu': 8000, 'Cloak': 1500, 'GreenDragon': 2400, 'ZhangFei': 23000, 'SerpentSpear': 4600, 'ZhaoYun': 25000, 'DragonSpear': 5200}
objects = [bpy.data.objects[name] for name in BUDGETS if name in bpy.data.objects]
# Zhang Fei and Zhao Yun are painted by the shader of the townsfolk, have soft joints and one more clip.
spear = next((name for name in ('SerpentSpear','DragonSpear') if name in bpy.data.objects), None)
assert spear or bpy.data.images['JadeAndGold'].packed_file, 'Missing packed atlas'
assert len(bpy.data.actions) == (16 if spear else 15), 'Incomplete motion library'
positions = {}
for obj in objects:
    assert all((spear or len(v.groups) == 1) and abs(sum(g.weight for g in v.groups) - 1) < .001
               for v in obj.data.vertices), f'Invalid skin weights on {obj.name}'
    obj.data.calc_loop_triangles()
    triangles = len(obj.data.loop_triangles)
    budget = BUDGETS[obj.name]
    assert 0 < triangles <= budget, f'{obj.name} has {triangles} triangles (budget {budget})'
    print(obj.name, triangles, 'triangles')
    positions[obj.name] = np.empty((len(obj.data.vertices), 3), dtype=np.float32)

# Test the actual steel in bind space. The blade and trail sockets share the pole transform.
weapon = bpy.data.objects[spear or 'GreenDragon']
pole_group = weapon.vertex_groups['pole'].index
steel = [v.co for v in weapon.data.vertices if v.groups[0].group == pole_group]
# The heel of a spear is only where its trail begins, inside the head of the beast.
for socket in ('edge',) if spear else ('edge', 'heel'):
    tip = rig.data.bones[socket].head_local
    assert min((v-tip).length for v in steel) < .0001, f'{socket} socket misses the blade'

# The long locks can catch either end of the spear even when both grips are correct.
if spear == 'DragonSpear':
    hero = bpy.data.objects['ZhaoYun']
    head_group = hero.vertex_groups['head'].index
    head = {v.index for v in hero.data.vertices if any(g.group == head_group for g in v.groups)}
    hair_and_face = [t.vertices[:] for t in hero.data.loop_triangles if head.issuperset(t.vertices)]
    spear_faces = [t.vertices[:] for t in weapon.data.loop_triangles]
    assert hair_and_face and hero.matrix_world == weapon.matrix_world

graph = bpy.context.evaluated_depsgraph_get()
frames = 0
strides = {'Stroll': (.8, .5), 'Walk': (1.84, 7/32), 'Run': (2.4, 4/24)}
drift = 0.0
contacts = 0
for action in bpy.data.actions:
    rig.animation_data.action = action
    lowest = {obj.name: float('inf') for obj in objects}
    start, end = action.frame_range
    for frame in range(int(start), int(end) + 1):
        scene.frame_set(frame)
        frames += 1
        if action.name in strides:
            length, stance = strides[action.name]
            cycle = (frame - start) / (end - start)
            for side, center in [('L', 0.), ('R', .5)]:
                phase = (cycle - center + .5) % 1. - .5
                if abs(phase) <= stance * .5:
                    # +Z travel in author space is -Y in Blender.
                    ankle = rig.pose.bones['foot.' + side].head
                    drift = max(drift, abs(ankle.y - length * phase))
                    contacts += 1
        for obj in objects:
            posed = obj.evaluated_get(graph)
            xyz = positions[obj.name]
            posed.data.vertices.foreach_get('co', xyz.ravel())
            assert np.isfinite(xyz).all(), f'{action.name} frame {frame} has invalid vertices'
            z = posed.matrix_world[2]
            height = xyz @ np.array(z[:3], dtype=np.float32) + z[3]
            minimum = float(height.min())
            lowest[obj.name] = min(lowest[obj.name], minimum)
            if minimum < -.001:
                vertex = obj.data.vertices[int(height.argmin())]
                bone = obj.vertex_groups[vertex.groups[0].group].name
                raise AssertionError(f'{action.name} frame {frame}, {bone} below floor at {minimum:.4f} m')
        if spear == 'DragonSpear':
            skull = BVHTree.FromPolygons(positions[hero.name], hair_and_face, all_triangles=True)
            shaft = BVHTree.FromPolygons(positions[weapon.name], spear_faces, all_triangles=True)
            assert not skull.overlap(shaft), f'{action.name} frame {frame}, spear intersects Zhao Yun’s head'
    print(action.name, ' '.join(f'{key} {h:.4f} m' for key, h in lowest.items()))
print(f'Checked {frames} frames, {len(bpy.data.actions)} actions')

assert contacts >= 50 and drift < .001, f'Planted foot drift {drift} over {contacts} samples'
print(f'Checked {contacts} planted ankle samples, max longitudinal drift {drift:.7f} m')
