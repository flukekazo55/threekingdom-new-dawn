"""Check the evaluated skinned meshes, including loose cloth, on every authored frame."""
import bpy
import numpy as np

scene = bpy.context.scene
rig = bpy.data.objects['General']
objects = [bpy.data.objects[name] for name in ('GuanYu', 'GreenDragon')]
assert bpy.data.images['JadeAndGold'].packed_file, 'Missing packed atlas'
assert len(bpy.data.actions) == 14, 'Incomplete motion library'
positions = {}
for obj in objects:
    assert all(len(v.groups) == 1 and abs(v.groups[0].weight - 1) < .001
               for v in obj.data.vertices), f'Invalid skin weights on {obj.name}'
    positions[obj.name] = np.empty((len(obj.data.vertices), 3), dtype=np.float32)

graph = bpy.context.evaluated_depsgraph_get()
frames = 0
for action in bpy.data.actions:
    rig.animation_data.action = action
    lowest = {obj.name: float('inf') for obj in objects}
    start, end = action.frame_range
    for frame in range(int(start), int(end) + 1):
        scene.frame_set(frame)
        frames += 1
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
    print(action.name, ' '.join(f'{key} {h:.4f} m' for key, h in lowest.items()))
print(f'Checked {frames} frames, {len(bpy.data.actions)} actions')
