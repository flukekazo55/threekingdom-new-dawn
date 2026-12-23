"""Build what Zhang Fei's shout does to the ground: two stone spikes, a loose rock and the cracks between them.
blender -b --factory-startup --python-exit-code 1 -P art/quake.py
Everything is painted by vertex; quake_spirit.gd places and moves the pieces.
"""
from math import cos, hypot, pi, sin, tau
from pathlib import Path
from random import Random

import bmesh
import bpy
from mathutils import Vector as vec, noise

HERE = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def rgb(value):
    c = [v/255 for v in bytes.fromhex(value)]
    return vec([v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c])


SAND, STONE, SLATE, SOIL, EMBER = rgb('fff0cf'), rgb('bfae9c'), rgb('75706f'), rgb('4b4144'), rgb('ff8a2c')
HOT, LAVA, CHAR = rgb('ffe05a'), rgb('ff4a0c'), rgb('2c1a1c')


def finish(name, bm, colour, bevel=0.):
    mesh = bpy.data.meshes.new(name)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES', profile=.7)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    layer = bm.loops.layers.float_color.new('Paint')
    for f in bm.faces:
        for loop in f.loops:
            loop[layer] = (*colour(loop.vert, f), 1)
    bm.to_mesh(mesh)
    bm.free()
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    paint = bpy.data.materials.get('Quake') or bpy.data.materials.new('Quake')
    mesh.materials.append(paint)
    mesh.color_attributes.active_color_index = mesh.color_attributes.render_color_index = 0
    print(name, sum(len(p.vertices)-2 for p in mesh.polygons), 'triangles')


def stone(v, f):
    """Pale chiselled tops over darker beds of rock; the foot still glows from below."""
    z = v.co.z
    bed = .5 + .5*sin(z*19 + v.co.x*3)
    c = SLATE.lerp(STONE, .35+.65*bed).lerp(SAND, max(0, min(1, (z-.2)*1.3)) * .8 + max(0, f.normal.z) * .25)
    c = c.lerp(SOIL, max(0, .22-z)*2.2)
    return c.lerp(EMBER, max(0, min(1, (.16-z)*4)) * .8)


def spike(name, seed, sides, rings, extra):
    """A shard of the ground one metre high: `rings` are height, width and depth, `extra` a smaller shard beside it."""
    rng = Random(seed)
    bm = bmesh.new()
    for offset, size, lean in [(vec((0, 0, 0)), 1, 0), *extra]:
        turns = [(k + rng.uniform(-.24, .24))/sides*tau for k in range(sides)]
        last = None
        for i, (z, w, d) in enumerate(rings):
            loop = []
            for a in turns:
                r = rng.uniform(.9, 1.1)
                # The top is broken off at a slant.
                slant = .16*cos(a - 1) if i == len(rings)-1 else 0
                p = vec((cos(a)*w*r + .07*z, sin(a)*d*r, z + slant))*size
                loop.append(bm.verts.new(p + offset + vec((lean*p.z, 0, 0))))
            if last:
                for k in range(sides):
                    bm.faces.new((last[k], last[(k+1) % sides], loop[(k+1) % sides], loop[k]))
            last = loop
        bm.faces.new(last)
    finish(name, bm, stone, .014)


def rock():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.5)
    for v in bm.verts:
        v.co *= 1 + .5*noise.noise(v.co*2.3)
        v.co.z *= .8
    finish('Rock', bm, lambda v, f: SLATE.lerp(SAND, .05+.45*max(0, f.normal.z)+.2*noise.noise(v.co*4)), .03)


def crack():
    """Jagged arms run out of the foot of the spear. Across each: scorched edge, hot core, scorched edge."""
    rng = Random(208)
    bm = bmesh.new()
    heat = {}

    def arm(at, angle, length, width, level):
        steps = max(3, round(length/.3))
        path, a = [vec(at)], angle
        for i in range(steps):
            a = angle + rng.uniform(-.62, .62)*(1 if i else .3)
            path.append(path[-1] + vec((cos(a), sin(a)))*length/steps*rng.uniform(.75, 1.25))
        rows = []
        for i, p in enumerate(path):
            way = (path[min(i+1, steps)] - path[max(i-1, 0)]).normalized()
            side = vec((-way.y, way.x))
            w = width*(1-i/steps)**.7 + .004
            row = []
            for k in (-1.45, -1, 0, 1, 1.45):
                q = p + side*w*k*rng.uniform(.8, 1.2)
                row.append(bm.verts.new((q.x, q.y, .004*level + 0)))
                heat[row[-1]] = CHAR if abs(k) > 1 else HOT.lerp(LAVA, min(1, (.9 if k else 0) + .5*i/steps))
            rows.append(row)
        for one, two in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((one[k], one[k+1], two[k+1], two[k]))
        if level < 2:
            for i in range(1, steps):
                if rng.random() < .4:
                    arm(path[i], angle + rng.choice((-1, 1))*rng.uniform(.5, 1.1), length*rng.uniform(.22, .42), width*.5*(1-i/steps)**.5, level+1)
    for k in range(9):
        arm((0, 0), (k + rng.uniform(-.25, .25))/9*tau, rng.uniform(2.6, 3.7), rng.uniform(.075, .11), 0)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    finish('Crack', bm, lambda v, f: heat[v])


spike('Spike', 3, 6, [(-.3, .34, .26), (.05, .31, .23), (.45, .22, .17), (.8, .13, .1), (1, .045, .04)], [(vec((.24, .06, 0)), .56, .34)])
spike('Slab', 8, 5, [(-.3, .42, .2), (.05, .4, .19), (.5, .35, .15), (.82, .25, .11), (.94, .15, .07)], [(vec((-.3, -.08, 0)), .5, -.3)])
rock()
crack()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'quake.blend'))
bpy.ops.export_scene.gltf(filepath=str(HERE.parent/'game/assets/spirits/quake.glb'), export_format='GLB', export_yup=True,
                          export_animations=False, export_texcoords=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
