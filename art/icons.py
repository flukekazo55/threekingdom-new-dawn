"""Model and render the interface icons, then pack them in one sheet for Godot.
blender -b art/guan_yu.blend --python-exit-code 1 -P art/icons.py
With art/zhang_fei.blend or art/zhao_yun.blend it makes the pictures that differ for that general.
Add -- NAME NAME to try a few: they go to .ai/tmp/icons and leave the sheet alone.
"""
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.ai/tmp/icons'
SHEET = ROOT / 'game/assets/interface/icons.png'
SIZE = 192
COLUMNS = 6
# The order here is the order in game/scripts/icons.gd.
ORDER = ['attack', 'skill', 'guard', 'dodge', 'dragon', 'potion',
         'blade', 'armor', 'pouch', 'gold', 'hero', 'map',
         'dummy', 'gear', 'heart', 'mask', 'salute', 'victory',
         'ready', 'hit', 'defeat']

ZHANG, ZHAO = (name in bpy.data.objects for name in ('ZhangFei', 'ZhaoYun'))
if ZHANG or ZHAO:
    # The order of SPEAR_ORDER in game/scripts/icons.gd.
    ORDER = ['attack', 'skill', 'quake' if ZHANG else 'charge', 'blade', 'hero', 'salute', 'victory', 'ready', 'hit', 'defeat']
    SHEET, COLUMNS = SHEET.with_name('icons_zhang_fei.png' if ZHANG else 'icons_zhao_yun.png'), 5
# Depth of the face, its bulge and half its width.
FACE = (.012, .228, .262) if ZHANG else (.02, .259, .299) if ZHAO else (.028, .199, .205)

scene = bpy.context.scene
for obj in scene.objects:
    obj.hide_render = True
stage = bpy.data.collections.new('Icon')
scene.collection.children.link(stage)


# --- materials ----------------------------------------------------------------
def rgb(value):
    c = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1.,)


def paint(value, metal=0., rough=.32, glow=0., coat=.5):
    name = f'icon {value} {metal} {rough} {glow}'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = rgb(value)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Emission Color'].default_value = rgb(value)
    p.inputs['Emission Strength'].default_value = glow
    return m


GOLD = paint('f5b62e', .75, .25)
BRONZE = paint('c07a2c', .7, .32)
STEEL = paint('dfe9ee', .6, .22)
JADE = paint('25b57a', 0, .15)
MINT = paint('8ff5cd', 0, .2, .45)
RED = paint('d42a22', 0, .22)
CRIMSON = paint('9c1a1c', 0, .3)
CREAM = paint('fff0cf', 0, .5)
WHITE = paint('ffffff', 0, .3)
INK = paint('1c1a20', 0, .35)
WOOD = paint('9a5a2c', 0, .5)
STRAW = paint('e9b95a', 0, .7)
LEATHER = paint('a4562a', 0, .45)
SKIN = paint('f7b98d', 0, .45)
FIRE = paint('ff8a1c', 0, .3, .6)
SKY = paint('49b4f2', 0, .12)
GREEN = paint('3f9a4a', 0, .5)
BLUE = paint('3d78d8', 0, .25)


# --- shapes. X is right, Z is up and the viewer stands at -Y. --------------------
def add(name, data, material=None, at=(0, 0, 0), turn=(0, 0, 0), size=(1, 1, 1)):
    obj = bpy.data.objects.new(name, data)
    stage.objects.link(obj)
    obj.matrix_world = Matrix.LocRotScale(Vector(at), Matrix.Identity(3).to_euler() if turn == (0, 0, 0) else euler(turn), Vector(size))
    if material:
        data.materials.append(material)
    return obj


def euler(turn):
    from mathutils import Euler
    return Euler(turn)


def lathe(rows, material, n=48, **place):
    """Spin (radius, height) rows around Z."""
    points = [(r * cos(a * 2 * pi / n), r * sin(a * 2 * pi / n), z) for r, z in rows for a in range(n)]
    faces = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(len(rows) - 1) for a in range(n)]
    faces += [tuple(reversed(range(n))), tuple(range((len(rows) - 1) * n, len(rows) * n))]
    mesh = bpy.data.meshes.new('lathe')
    mesh.from_pydata(points, [], faces)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    return add('lathe', mesh, material, **place)


def spline(points, count=8):
    p = [Vector(q) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(count):
            t = k / count
            out.append(.5 * ((2 * p[i]) + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def ball(at, radii, material, turn=(0, 0, 0)):
    radii = (radii,) * 3 if isinstance(radii, (int, float)) else radii
    return lathe([(max(sin(pi * i / 24), .001), -cos(pi * i / 24)) for i in range(25)], material, at=at, turn=turn, size=radii)


def rod(a, b, radius, material, end=None):
    a, b = Vector(a), Vector(b)
    end = radius if end is None else end
    long = (b - a).length
    e = min(radius, end, long / 2) * .35
    obj = lathe([(radius - e, 0), (radius, e), (end, long - e), (end - e, long)], material)
    obj.matrix_world = Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return obj


def tube(points, radii, material, smooth=True):
    """A round line. One radius, or one for each given point."""
    many = not isinstance(radii, (int, float))
    path = spline(points) if smooth else [Vector(p) for p in points]
    data = bpy.data.curves.new('tube', 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = 1
    data.bevel_resolution = 6
    data.use_fill_caps = True
    line = data.splines.new('POLY')
    line.points.add(len(path) - 1)
    for i, p in enumerate(path):
        line.points[i].co = (*p, 1)
        line.points[i].radius = float(np.interp(i / (len(path) - 1), np.linspace(0, 1, len(radii)), radii)) if many else radii
    line.use_smooth = True
    return add('tube', data, material)


def ring(at, radius, thick, material, turn=(pi / 2, 0, 0), flat=1.):
    n, k = 64, 16
    points = [((radius + thick * cos(b * 2 * pi / k)) * cos(a * 2 * pi / n), (radius + thick * cos(b * 2 * pi / k)) * sin(a * 2 * pi / n), thick * flat * sin(b * 2 * pi / k)) for a in range(n) for b in range(k)]
    faces = [(a * k + b, (a + 1) % n * k + b, (a + 1) % n * k + (b + 1) % k, a * k + (b + 1) % k) for a in range(n) for b in range(k)]
    mesh = bpy.data.meshes.new('ring')
    mesh.from_pydata(points, [], faces)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    return add('ring', mesh, material, at=at, turn=turn)


def plate(outline, thick, material, at=(0, 0, 0), bevel=.05, curved=True, turn=(0, 0, 0), holes=()):
    """A cushioned slab with this outline, facing the viewer."""
    data = bpy.data.curves.new('plate', 'CURVE')
    data.dimensions = '2D'
    data.fill_mode = 'BOTH'
    data.extrude = max(thick / 2 - bevel, .001)
    data.bevel_depth = bevel
    data.bevel_resolution = 5
    data.offset = -bevel
    for shape in (outline, *holes):
        path = [Vector((x, z, 0)) for x, z in shape]
        if curved:
            closed = [path[-1]] + path + path[:2]
            path = spline(closed)[8:-8 - 1]
        line = data.splines.new('POLY')
        line.points.add(len(path) - 1)
        for i, p in enumerate(path):
            line.points[i].co = (*p, 1)
        line.use_cyclic_u = True
    obj = add('plate', data, material)
    obj.matrix_world = Matrix.LocRotScale(Vector(at), euler(turn), None) @ Matrix.Rotation(pi / 2, 4, 'X')
    return obj


def circle(r, n=24, at=(0, 0)):
    return [(at[0] + r * cos(i * 2 * pi / n), at[1] + r * sin(i * 2 * pi / n)) for i in range(n)]


def star(at, r, material, points=4, inner=.36, thick=.12):
    return plate([(at[0] + r * (1 if i % 2 == 0 else inner) * sin(i * pi / points), at[2] + r * (1 if i % 2 == 0 else inner) * cos(i * pi / points)) for i in range(points * 2)],
                 thick, material, at=(0, at[1], 0), bevel=.03, curved=False)


def leaf(at, r):
    """The healer's herb."""
    x, y, z = at
    for i, turn in enumerate((-.75, .75, 0)):
        plate([(0, -r * .5), (r * .28, r * .2), (0, r), (-r * .28, r * .2)], .06, GREEN, at=(x, y - i * .02, z), bevel=.02, turn=(0, turn, 0))


def tassel(at, size, material=RED):
    x, y, z = at
    ball((x, y, z), size * .2, GOLD)
    for i in range(7):
        a = i * 2 * pi / 7
        tube([(x, y, z - size * .1), (x + size * .13 * cos(a), y + size * .13 * sin(a), z - size * .5), (x + size * .2 * cos(a), y + size * .2 * sin(a), z - size)],
             [size * .05, size * .1, size * .03], material)


# --- pieces of the game's own models ------------------------------------------------
def islands(mesh):
    group = list(range(len(mesh.vertices)))

    def find(i):
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i
    # Seams split the skin, so points in the same place belong together.
    seen = {}
    for v in mesh.vertices:
        spot = tuple(round(c, 5) for c in v.co)
        group[find(v.index)] = find(seen.setdefault(spot, v.index))
    for e in mesh.edges:
        group[find(e.vertices[0])] = find(e.vertices[1])
    out = {}
    for i in range(len(group)):
        out.setdefault(find(i), []).append(i)
    return out.values()


def carve(source, keep, move):
    """Copy the part of a mesh whose points pass `keep`, with every point moved."""
    old = source.data
    mesh = old.copy()
    drop = [not keep(v) for v in old.vertices]
    for v in mesh.vertices:
        v.co = move(v.co.copy())
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i, gone in enumerate(drop) if gone], context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    return add(source.name + ' part', mesh)


def guandao(at=(0, 0, 0), angle=pi / 4, size=1., reach=.62, flip=False):
    """The head of the general's own weapon. The shaft points along `angle` from the X axis."""
    source = bpy.data.objects['SerpentSpear' if ZHANG else 'DragonSpear' if ZHAO else 'GreenDragon']
    points = np.array([v.co for v in source.data.vertices])
    middle = points.mean(0)
    _, _, axes = np.linalg.svd(points - middle)
    local = (points - middle) @ axes.T
    # Every general's blade lies towards +X.
    if axes[0][0] < 0:
        axes[0] *= -1
        local[:, 0] *= -1
    top = local[:, 0].max()
    axes[2] = np.cross(axes[0], axes[1])
    centre = top - reach / 2
    spin = Matrix.Rotation(-angle, 4, 'Y')
    mirror = -1 if flip else 1

    def move(co):
        a, b, c = axes @ (np.array(co) - middle)
        return Vector(at) + spin @ Vector(((a - centre) * size, c * size * 1.5, b * size * mirror))
    return carve(source, lambda v: axes[0] @ (np.array(v.co) - middle) > top - reach, move)


def zhang(mood):
    """Zhang Fei's head. A mood replaces his eyes, brows and mouth."""
    source = bpy.data.objects['ZhangFei']
    mesh = source.data
    names = {g.index: g.name for g in source.vertex_groups}
    gone = set()
    if mood:
        for part in islands(mesh):
            spots = [mesh.vertices[i].co for i in part]
            if (all(.003 < abs(p.x) < .25 and .98 < p.z < 1.23 and p.y < -.04 for p in spots) and len(spots) < 60) or all(abs(p.x) < .1 and .84 < p.z < .938 and p.y < -.15 for p in spots):
                gone.update(part)

    def keep(v):
        bone = names[max(v.groups, key=lambda g: g.weight).group]
        return v.index not in gone and (bone in ('head', 'beard', 'scarf', 'jaw', 'lip', 'mouth', 'brow.L', 'brow.R') or not mood and bone[:4] in ('eye.', 'pupi'))
    # His face sits higher than Guan Yu's, for whom the moods are drawn.
    carve(source, keep, lambda p: Vector((p.x, p.y, p.z - 1.05)) * 2.75)


def zhao(mood):
    """Zhao Yun's head. Every part of his face hangs on its own bone, so a mood only leaves those bones out."""
    source = bpy.data.objects['ZhaoYun']
    names = {g.index: g.name for g in source.vertex_groups}

    def keep(v):
        bone = names[max(v.groups, key=lambda g: g.weight).group]
        return bone in ('head', 'scarf') or not mood and bone[:4] in ('eye.', 'pupi', 'brow', 'lip', 'mout')
    carve(source, keep, lambda p: Vector((p.x, p.y, p.z - 1.0)) * 2.75)


def general(mood):
    if ZHANG:
        return zhang(mood)
    if ZHAO:
        return zhao(mood)
    # Guan Yu's head with a shorter beard. A mood replaces his brows and eyelids.
    source = bpy.data.objects['GuanYu']
    mesh = source.data
    names = {g.index: g.name for g in source.vertex_groups}
    gone = set()
    if mood:
        for part in islands(mesh):
            spots = [mesh.vertices[i].co for i in part]
            if all(.02 < abs(p.x) < .168 and .955 < p.z < 1.06 and p.y < -.1 for p in spots) or all(abs(p.x) < .06 and .835 < p.z < .86 and p.y < -.18 for p in spots):
                gone.update(part)

    def keep(v):
        if v.index in gone or not v.groups:
            return False
        bone = names[max(v.groups, key=lambda g: g.weight).group]
        return bone in ('head', 'beard', 'lip', 'brow.L', 'brow.R')

    def move(p):
        z = p.z
        if z < .8:
            # Pull the long, windswept beard in, so the face fills the picture.
            p.x += (.8 - z) * .5
            z = .8 - (.8 - z) * .36
        elif z > 1.2:
            z = 1.2 + (z - 1.2) * .8
        return Vector((p.x, p.y, z - 1.01)) * 2.75
    carve(source, keep, move)


def spot(x, z, out=0.):
    """A place on the front of that face, in the face's own measure."""
    return Vector((x, -(FACE[0] + FACE[1] * max(0, 1 - (x / FACE[2]) ** 2) ** .5 + out), z - 1.01)) * 2.75


def stroke(points, width, material=INK, out=.008):
    tube([spot(x, z, out) for x, z in points], [width * .3] + [width] * (len(points) - 2 or 1) + [width * .3], material)


def eye(side, look=(0, 0)):
    p = spot(side * .092, .985, -.006)
    ball(p, (.115, .05, .15), INK, turn=(0, 0, side * .45))
    ball(p + Vector((-.03 + look[0], -.05, .055)), (.036, .02, .045), WHITE)
    ball(p + Vector((.035, -.045, -.05)), (.02, .015, .024), WHITE)


def laugh(wide=.062, tall=.062, top=.862):
    """An open mouth in front of the beard."""
    shape = [(-wide, top), (0, top + .004), (wide, top), (wide * .72, top - tall * .7), (0, top - tall), (-wide * .72, top - tall * .7)]
    y = -(sum(FACE[:2]) + .035) * 2.75
    plate([(x * 2.75, (z - 1.01) * 2.75) for x, z in shape], .06, CRIMSON, at=(0, y, 0), bevel=.025)
    ball((0, y - .02, (top - tall * .72 - 1.01) * 2.75), (wide * 1.3, .03, tall * .7), paint('ff8f86', 0, .3))


# --- the icons -------------------------------------------------------------------------
def attack():
    guandao(angle=pi * .27, size=2.6, reach=1.)
    tassel((-.42, -.3, -.5), .6)


def skill():
    for r, thick, at, colour in [(1.02, .24, 0, RED if ZHANG else paint('2f6fd6', 0, .3) if ZHAO else JADE), (.7, .18, -.14, FIRE if ZHANG else SKY if ZHAO else MINT)]:
        n = 40
        a = [-.75 + i * 2.5 / n for i in range(n + 1)]
        outer = [(r * cos(t), r * sin(t)) for t in a]
        inner = [(r * cos(t) - r * .42 * sin(pi * i / n) * cos(.5), r * sin(t) - r * .42 * sin(pi * i / n) * sin(.5)) for i, t in enumerate(a)]
        plate([(x - .12, z - .28) for x, z in outer + inner[-2:0:-1]], thick, colour, at=(0, at, 0), bevel=.03, curved=False)
    guandao(at=(-.42, -.35, -.42), angle=pi * .25, size=2.1, reach=.7)
    star((.62, -.4, .72), .26, WHITE)


def guard():
    t = (pi / 2, 0, 0)
    dome = [(.98 * cos(i * pi / 24), .26 * sin(i * pi / 24)) for i in range(12)] + [(.02, .26)]
    lathe([(.9, -.08)] + dome, RED, turn=t)
    ring((0, 0, 0), .95, .1, GOLD)
    ring((0, -.17, 0), .56, .05, GOLD)
    for i in range(8):
        a = i * pi / 4 + pi / 8
        ball((.75 * cos(a), -.17, .75 * sin(a)), .075, GOLD)
    # A beast's face is the boss.
    ball((0, -.24, 0), (.42, .22, .4), JADE)
    for s in (-1, 1):
        ball((s * .17, -.43, .1), (.1, .06, .1), GOLD)
        ball((s * .17, -.48, .09), .045, INK)
        tube([(s * .08, -.45, .2), (s * .22, -.42, .27), (s * .36, -.33, .22)], [.03, .055, .02], GOLD)
        tube([(s * .2, -.32, .3), (s * .32, -.36, .47), (s * .24, -.38, .58)], [.07, .05, .01], GOLD)
        ball((s * .06, -.47, -.05), .055, GOLD)
    ring((0, -.42, -.2), .15, .035, GOLD)


def dodge():
    boot = [(-.3, .95), (.32, .95), (.3, .2), (.42, -.12), (.82, -.28), (1.0, -.5), (.92, -.72), (-.32, -.72), (-.38, -.3), (-.3, .2)]
    plate(boot, .58, paint('2f7a52', 0, .35), at=(.08, 0, 0), bevel=.2)
    plate([(-.4, -.6), (.96, -.6), (1.02, -.72), (.96, -.88), (-.4, -.88), (-.46, -.74)], .66, CREAM, at=(.08, 0, 0), bevel=.08)
    plate([(-.38, 1.02), (.4, 1.02), (.42, .78), (-.4, .78)], .68, GOLD, at=(.08, 0, 0), bevel=.09)
    tube([(.02, -.34, -.32), (.2, -.36, -.02), (.42, -.35, -.2), (.3, -.36, -.36), (.62, -.34, -.42)], [.02, .05, .055, .05, .02], GOLD)
    # Three gusts stream behind the heel.
    for z, long, r in [(.5, .55, .075), (.02, .75, .095), (-.45, .5, .07)]:
        tube([(-.42, -.1, z), (-.42 - long * .5, -.1, z + .07), (-.42 - long, -.1, z - .02)], [r, r, .01], SKY)


def dragon():
    name, file = 'JadeDragon', 'jade_dragon'
    if name not in bpy.data.objects:
        with bpy.data.libraries.load(str(ROOT / f'art/{file}.blend')) as (_, there):
            there.objects = [name]
    source = bpy.data.objects[name]
    names = {g.index: g.name for g in source.vertex_groups}
    allowed = {'head', 'jaw'} | {f'spine_{i:02}' for i in range(2)}

    def keep(v):
        return bool(v.groups) and names[max(v.groups, key=lambda g: g.weight).group] in allowed
    head = np.array([v.co for v in source.data.vertices if keep(v)])
    low, high = head.min(0), head.max(0)
    size = 2.05 / (high[2] - low[2])
    middle = Vector((low + high) / 2)

    def move(p):
        p = (p - middle) * size
        # The whiskers would reach far outside the picture.
        if abs(p.x) > .75:
            p.x = (.75 + (abs(p.x) - .75) * .22) * (1 if p.x > 0 else -1)
        return spin @ p
    spin = Matrix.Rotation(-.5, 4, 'Z')
    carve(source, keep, move)
    ball((.62, -1.2, -.72), .24, FIRE)
    ring((.62, -1.2, -.72), .3, .035, GOLD)


def quake():
    """Spikes of rock break out of the ground, and the shout rings out above them."""
    rock, shade = paint('ead3ab', 0, .6), paint('a98a72', 0, .6)
    for x, high, wide, lean, y, colour in [(-.62, .95, .2, -.42, .1, shade), (.62, 1.0, .2, .42, .1, shade), (-.3, 1.3, .24, -.18, -.08, rock),
                                           (.34, 1.22, .24, .2, -.08, rock), (0, 1.62, .27, .02, -.3, rock)]:
        plate([(-wide, 0), (-wide * .8, high * .55), (-wide * .1, high), (wide * .55, high * .62), (wide, 0)], .3, colour, at=(x, y, -.82), bevel=.07, curved=False, turn=(0, lean, 0))
    # The split ground glows between the feet of the rocks.
    plate([(-1.02, -.8), (-.6, -.7), (-.3, -.78), (0, -.68), (.34, -.78), (.62, -.7), (1.02, -.8), (.5, -.98), (.18, -.9), (-.1, -1.02), (-.5, -.92)], .5, FIRE, at=(0, -.3, 0), bevel=.05, curved=False)
    for r, thick, colour in [(.3, .05, CREAM), (.56, .065, GOLD), (.84, .075, RED)]:
        n = 16
        arc = [(r * sin(a), .3, .18 + r * cos(a)) for a in [(-.33 + .66 * i / n) * pi for i in range(n + 1)]]
        tube(arc, [thick * min(1, .25 + 3 * min(i, n - i) / n) for i in range(n + 1)], colour)


def charge():
    """Seven lines of light cross into a star, with the spearhead flying out of it."""
    tips = [(cos(pi / 2 + i * 6 * pi / 7) * 1.05, sin(pi / 2 + i * 6 * pi / 7) * 1.05) for i in range(8)]
    for i, (one, two) in enumerate(zip(tips, tips[1:])):
        tube([(one[0], .25 + .03 * i, one[1]), (one[0] * .5 + two[0] * .5, .2, one[1] * .5 + two[1] * .5), (two[0], .25 + .03 * i, two[1])],
             [.015, .06, .015], paint('5aa6ff', 0, .3, .9) if i % 2 else paint('d8ecff', 0, .3, .9))
    guandao(at=(.12, -.35, .1), angle=pi * .25, size=2.3, reach=.8)
    star((-.62, -.5, .55), .24, WHITE)


GOURD = [(.02, -.92), (.36, -.9), (.6, -.72), (.69, -.42), (.6, -.12), (.38, .08), (.27, .19), (.33, .32), (.41, .48), (.38, .66), (.24, .8), (.14, .88), (.13, 1.0), (.02, 1.0)]


def gourd(at=(0, 0, 0), size=1., colour=None):
    x, y, z = at
    rows = [(p.x, p.y) for p in spline([(r, h, 0) for r, h in GOURD])]
    lathe([(max(r, .005), h) for r, h in rows], colour or paint('ee7a22', 0, .16), at=at, size=(size,) * 3)
    rod((x, y, z + .95 * size), (x, y, z + 1.17 * size), .15 * size, RED, .19 * size)
    ring((x, y, z + .2 * size), .29 * size, .075 * size, RED, turn=(0, 0, 0))


def potion():
    gourd(at=(0, 0, -.12))
    # A round jade seal hangs on the belly, a knot and tassel at the waist.
    rod((0, -.6, -.55), (0, -.74, -.56), .32, GOLD)
    rod((0, -.7, -.55), (0, -.79, -.56), .24, CREAM)
    leaf((0, -.8, -.56), .2)
    for s in (-1, 1):
        ball((.3 + s * .13, -.3, .12), (.14, .07, .1), RED, turn=(0, s * .5, 0))
    tassel((.36, -.42, .02), .55)


def blade():
    plate([(-.95, -.36), (.95, -.36), (.95, -.78), (-.95, -.78)], .75, paint('7f8f9c', 0, .7, coat=0), bevel=.1, curved=False)
    plate([(-1.02, -.74), (1.02, -.74), (1.02, -.95), (-1.02, -.95)], .9, WOOD, bevel=.05, curved=False)
    guandao(at=(.02, -.35, .18), angle=pi * .16, size=2.5, reach=.74)
    for x, z, r in [(.74, -.18, .27), (-.72, .5, .2), (.98, .2, .14)]:
        star((x, -.75, z), r, paint('ffe07a', 0, .3, .8))


def armor():
    body = [(-.42, .78), (-.2, .56), (.2, .56), (.42, .78), (.62, .6), (.58, .1), (.62, -.62), (0, -.72), (-.62, -.62), (-.58, .1), (-.62, .6)]
    plate(body, .62, paint('24523f', 0, .4), bevel=.2)
    # Overlapping golden scales, the way his coat is made.
    for row in range(5):
        z = .22 - row * .19
        for i in range(-3, 4):
            x = (i + (.5 if row % 2 else 0)) * .17
            if abs(x) < .56:
                ball((x, -.3 - .05 * (1 - x * x), z), (.1, .05, .135), GOLD, turn=(-.25, 0, 0))
    plate([(-.66, -.56), (.66, -.56), (.66, -.76), (-.66, -.76)], .74, RED, bevel=.08, curved=False)
    ball((0, -.4, -.66), (.17, .1, .15), GOLD)
    ball((0, -.36, .42), (.2, .12, .2), JADE)
    ring((0, -.38, .42), .21, .045, GOLD)
    for s in (-1, 1):
        for k, (r, colour) in enumerate([(.36, GOLD), (.32, RED), (.28, GOLD)]):
            ball((s * (.68 + k * .1), -.05, .56 - k * .19), (r, .36, .2), colour, turn=(0, s * .5, 0))
        tube([(s * .16, -.3, .62), (s * .3, -.22, .84), (s * .4, 0, .92)], .07, GOLD)


def pouch():
    for x, z, r, colour in [(-.33, .16, .62, paint('4aa564', 0, .18)), (.36, .1, .6, None)]:
        gourd(at=(x, .12, z), size=r, colour=colour)
    bag = [(.02, -.95), (.5, -.93), (.84, -.68), (.9, -.34), (.72, 0), (.56, .16), (.66, .34), (.6, .36), (.4, .18)]
    lathe([(p.x, p.y) for p in spline([(r, h, 0) for r, h in bag])], LEATHER, size=(1, .8, 1))
    ring((0, 0, .15), .58, .075, GOLD, turn=(0, 0, 0))
    plate([(-.3, 0), (0, .3), (.3, 0), (0, -.3)], .1, CREAM, at=(0, -.74, -.42), bevel=.04, curved=False)
    leaf((0, -.8, -.42), .2)
    tassel((.55, -.5, .06), .5)


def gold():
    n, k = 64, 24
    points, faces = [], []
    for i in range(k + 1):
        t = pi * i / k
        for a in range(n):
            u = a * 2 * pi / n
            x, y, z = sin(t) * cos(u), sin(t) * sin(u) * .6, -cos(t) * .42
            points.append((x * (1.05 if z > 0 else .9), y, z * (.6 if z > 0 else 1) + .62 * x * x * abs(x) ** .5 - .28))
    for i in range(k):
        for a in range(n):
            faces.append((i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a))
    mesh = bpy.data.meshes.new('ingot')
    mesh.from_pydata(points, [], faces)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    add('ingot', mesh, GOLD)
    ball((0, 0, .1), (.44, .42, .4), GOLD)
    star((.5, -.7, .5), .24, WHITE)


def hero():
    general(None)


def map():
    plate([(-.78, .62), (.78, .62), (.78, -.62), (-.78, -.62)], .1, CREAM, bevel=.03, curved=False)
    for s in (-1, 1):
        rod((s * .84, -.04, -.74), (s * .84, -.04, .74), .16, paint('e8cf95', 0, .5))
        for z in (-1, 1):
            rod((s * .84, -.04, z * .72), (s * .84, -.04, z * .84), .2, RED)
            ball((s * .84, -.04, z * .92), .11, GOLD)
    for x, h, colour in [(-.36, .62, GREEN), (.02, .42, JADE), (-.62, .34, JADE)]:
        plate([(x - h * .62, -.5), (x, -.5 + h), (x + h * .62, -.5)], .16, colour, at=(0, -.1, 0), bevel=.05, curved=False)
    plate([(-.45, .02), (-.36, .13), (-.27, .02), (-.36, -.03)], .18, WHITE, at=(0, -.12, 0), bevel=.03, curved=False)
    tube([(.1, -.09, -.45), (.32, -.09, -.3), (.2, -.09, -.12), (.46, -.09, .02)], .04, RED)
    rod((.46, -.12, 0), (.46, -.3, .58), .035, WOOD)
    plate([(.46, .58), (.46, .24), (.1, .42)], .1, RED, at=(0, -.3, 0), bevel=.03, curved=False)


def dummy():
    rod((0, 0, -1), (0, 0, -.3), .1, WOOD)
    rod((-.95, 0, .22), (.95, 0, .22), .12, STRAW)
    lathe([(.02, -.68), (.42, -.66), (.5, -.4), (.46, 0), (.52, .3), (.3, .44), (.02, .46)], STRAW)
    ball((0, 0, .68), (.34, .32, .33), STRAW)
    for z in (-.5, .36):
        ring((0, 0, z), .47, .05, RED, turn=(0, 0, 0))
    ring((0, 0, .76), .32, .065, RED, turn=(0, 0, 0))
    for s in (-1, 1):
        ring((s * .8, 0, .22), .12, .045, RED, turn=(0, pi / 2, 0))
        for i in range(5):
            a = i * 2 * pi / 5
            tube([(s * .9, .06 * cos(a), .22 + .06 * sin(a)), (s * 1.1, .13 * cos(a), .22 + .13 * sin(a))], [.045, .012], STRAW)
        rod((s * .12 - .05, -.32, .65), (s * .12 + .05, -.32, .75), .025, INK)
        rod((s * .12 + .05, -.32, .65), (s * .12 - .05, -.32, .75), .025, INK)
        tube([(.3, .1, .78), (.5, .1, .8 + s * .08), (.72, .05, .7 + s * .16)], [.03, .07, .02], RED)
    for r, colour, y in [(.36, WHITE, -.46), (.25, RED, -.5), (.12, GOLD, -.54)]:
        rod((0, -.4, -.1), (0, y - .02, -.1), r, colour)


def gear():
    n = 8
    shape = []
    for i in range(n):
        for a, r in [(-.3, .74), (-.2, 1.), (.2, 1.), (.3, .74)]:
            t = (i + a) * 2 * pi / n
            shape.append((r * sin(t), r * cos(t)))
    plate(shape, .4, GOLD, bevel=.08, curved=False, holes=[circle(.3)])
    ring((0, -.2, 0), .6, .05, RED)
    # A jade disc with a square eye, like an old coin.
    plate(circle(.44), .34, JADE, at=(0, -.12, 0), bevel=.08, holes=[[(-.13, -.13), (.13, -.13), (.13, .13), (-.13, .13)]], curved=False)
    ring((0, -.28, 0), .42, .035, GOLD)


def heart():
    shape = [(0, .5), (.3, .82), (.72, .78), (.95, .42), (.84, -.02), (.45, -.48), (0, -.88), (-.45, -.48), (-.84, -.02), (-.95, .42), (-.72, .78), (-.3, .82)]
    plate(shape, .62, RED, bevel=.28)
    ball((-.48, -.33, .42), (.17, .05, .1), WHITE, turn=(0, -.6, 0))


def mask():
    face = [(-.72, .62), (0, .8), (.72, .62), (.76, .05), (.5, -.6), (0, -.92), (-.5, -.6), (-.76, .05)]
    plate(face, .46, RED, bevel=.2)
    for s in (-1, 1):
        # The hooked brows and phoenix eyes of the stage Guan Yu.
        tube([(s * .1, -.27, .16), (s * .3, -.28, .4), (s * .62, -.2, .62)], [.05, .1, .02], INK)
        plate([(s * .12, .02), (s * .34, .17), (s * .62, .2), (s * .4, -.04)], .1, WHITE, at=(0, -.24, 0), bevel=.03)
        ball((s * .37, -.3, .08), (.09, .05, .09), INK)
        tube([(s * .08, -.27, -.32), (s * .3, -.28, -.26), (s * .5, -.2, -.42)], [.03, .055, .01], INK)
        tube([(s * .73, .05, .5), (s * 1.0, .05, .3), (s * .92, .05, -.1), (s * 1.04, .05, -.45)], [.06, .08, .07, .02], GOLD)
    ball((0, -.28, -.1), (.09, .1, .17), RED)
    ball((0, -.24, -.52), (.2, .07, .07), CRIMSON)
    plate([(-.8, .58), (-.45, .98), (-.2, .8), (0, 1.12), (.2, .8), (.45, .98), (.8, .58), (0, .72)], .5, GOLD, bevel=.08, curved=False)
    ball((0, -.3, .82), .12, JADE)


def salute():
    general('salute')
    for s in (-1, 1):
        stroke([(s * .045, .985), (s * .092, .962), (s * .145, .985)], .032)
        stroke([(s * .04, 1.04), (s * .09, 1.055), (s * .15, 1.045)], .03)
    # Fist in palm.
    ball((.02, -1.0, -.62), (.25, .2, .24), SKIN)
    for i in range(4):
        ball((-.12 + i * .095, -1.18, -.55 + .02 * (i % 2)), (.06, .07, .13), SKIN)
    ball((.24, -1.02, -.6), (.1, .2, .27), SKIN, turn=(0, .25, 0))
    for s in (-1, 1):
        rod((s * .3, -.9, -.72), (s * .72, -.7, -.98), .19, SKIN if ZHANG else paint('179a9c', 0, .4) if ZHAO else paint('2f8a55', 0, .4), .27)
        ring((s * .33, -.89, -.74), .17, .05, RED if ZHANG else GOLD, turn=(0, s * 1.0, 0))


def victory():
    general('victory')
    for s in (-1, 1):
        stroke([(s * .045, .965), (s * .092, 1.005), (s * .145, .965)], .036)
        stroke([(s * .05, 1.045), (s * .1, 1.066), (s * .15, 1.05)], .028)
    laugh(.075, .085, .868)


def ready():
    general('ready')
    for s in (-1, 1):
        eye(s)
        stroke([(s * .028, 1.022), (s * .09, 1.05), (s * .165, 1.078)], .05, out=.02)
    y = -(sum(FACE[:2]) + .035) * 2.75
    plate([(-.17, -.4), (.17, -.4), (.15, -.51), (-.15, -.51)], .08, WHITE, at=(0, y, 0), bevel=.025, curved=False)
    for x in (-.08, 0, .08):
        rod((x, y - .045, -.42), (x, y - .045, -.49), .008, INK)
    for x, size in [(-.86, .8), (.88, 1.)]:
        flame = [(-.16, 0), (-.2, .2), (-.06, .34), (-.04, .6), (.12, .38), (.2, .16), (.14, 0)]
        plate([(x + a * size, .32 + b * size) for a, b in flame], .2, FIRE, at=(0, -.1, 0), bevel=.06)


def hit():
    general('hit')
    for s in (-1, 1):
        stroke([(s * .15, 1.02), (s * .055, .985), (s * .15, .95)], .036)
    laugh(.05, .04, .855)
    ball((.62, -.62, -.02), (.12, .1, .15), SKY)
    lathe([(.1, 0), (.01, .22)], SKY, at=(.62, -.62, .06))
    star((-.72, -.55, .62), .36, paint('ffd23c', 0, .3, .5), points=5, inner=.45)


def defeat():
    general('defeat')
    for s in (-1, 1):
        for d in (-1, 1):
            stroke([(s * .095 - .036, .985 - d * .032), (s * .095, .985), (s * .095 + .036, .985 + d * .032)], .03)
        stroke([(s * .05, 1.062), (s * .1, 1.052), (s * .155, 1.022)], .028)
    y = -(sum(FACE[:2]) + .035) * 2.75
    tube([(-.14, y, -.5), (-.05, y, -.42), (.05, y, -.5), (.14, y, -.43)], .03, INK)
    # His strength drifts off.
    ball((.74, -.4, .66), (.2, .16, .22), WHITE)
    tube([(.72, -.4, .5), (.64, -.4, .28), (.74, -.4, .14)], [.14, .08, .01], WHITE)
    for s in (-1, 1):
        ball((.74 + s * .07, -.56, .69), (.03, .02, .045), INK)


# --- studio ------------------------------------------------------------------------------
def studio():
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    # Bright above and warm below gives metal something to reflect.
    world = scene.world = bpy.data.worlds.new('Icon studio')
    world.use_nodes = True
    tree = world.node_tree
    where = tree.nodes.new('ShaderNodeTexCoord')
    split = tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .3
    ramp.color_ramp.elements[0].color = (.22, .15, .1, 1)
    ramp.color_ramp.elements[1].position = .75
    ramp.color_ramp.elements[1].color = (.85, .92, 1, 1)
    remap = tree.nodes.new('ShaderNodeMath')
    remap.operation = 'MULTIPLY_ADD'
    remap.inputs[1].default_value = remap.inputs[2].default_value = .5
    back = next(n for n in tree.nodes if n.type == 'BACKGROUND')
    tree.links.new(where.outputs['Generated'], split.inputs[0])
    tree.links.new(split.outputs['Z'], remap.inputs[0])
    tree.links.new(remap.outputs[0], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], back.inputs[0])
    back.inputs[1].default_value = .62
    for at, power, size in [((-3, -4, 4.5), 330, 2.5), ((3.5, -3, 1), 90, 3), ((1.5, 3.5, 3), 420, 2)]:
        light = bpy.data.lights.new('key', 'AREA')
        light.energy = power
        light.shape = 'DISK'
        light.size = size
        obj = bpy.data.objects.new('key', light)
        scene.collection.objects.link(obj)
        obj.matrix_world = Matrix.Translation(at) @ (-Vector(at)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    camera = bpy.data.objects.new('Icon camera', bpy.data.cameras.new('Icon camera'))
    scene.collection.objects.link(camera)
    camera.data.type = 'ORTHO'
    scene.camera = camera
    return camera


def frame(camera, name):
    """Turn to a shared angle and fill the picture with whatever was built."""
    face = name in ('hero', 'mask', 'salute', 'victory', 'ready', 'hit', 'defeat')
    eye_at = Vector((-.22, -1, .1) if face else (-.42, -1, .36)) * 8
    turn = (-eye_at).to_track_quat('-Z', 'Y').to_matrix()
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    seen = []
    for obj in stage.objects:
        done = obj.evaluated_get(graph)
        mesh = done.to_mesh()
        seen += [turn.transposed() @ (done.matrix_world @ v.co) for v in mesh.vertices]
        done.to_mesh_clear()
    seen = np.array(seen)
    low, high = seen.min(0), seen.max(0)
    middle = (low + high) / 2
    camera.data.ortho_scale = max(high[0] - low[0], high[1] - low[1]) * 1.05
    camera.matrix_world = Matrix.Translation(turn @ Vector((middle[0], middle[1], high[2] + 5))) @ turn.to_4x4()


def pixels(path):
    image = bpy.data.images.load(str(path))
    data = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(data)
    bpy.data.images.remove(image)
    return data.reshape(SIZE, SIZE, 4)


wanted = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ORDER
WORK.mkdir(parents=True, exist_ok=True)
camera = studio()
for name in wanted:
    for obj in list(stage.objects):
        bpy.data.objects.remove(obj)
    globals()[name]()
    frame(camera, name)
    scene.render.filepath = str(WORK / f'{name}.png')
    bpy.ops.render.render(write_still=True)

if wanted == ORDER:
    rows = -(-len(ORDER) // COLUMNS)
    sheet = np.zeros((rows * SIZE, COLUMNS * SIZE, 4), np.float32)
    for i, name in enumerate(ORDER):
        row, column = rows - 1 - i // COLUMNS, i % COLUMNS
        sheet[row * SIZE:(row + 1) * SIZE, column * SIZE:(column + 1) * SIZE] = pixels(WORK / f'{name}.png')
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    image = bpy.data.images.new('icons', COLUMNS * SIZE, rows * SIZE, alpha=True)
    image.pixels.foreach_set(sheet.ravel())
    image.filepath_raw = str(SHEET)
    image.file_format = 'PNG'
    image.save()
print('ICONS', len(wanted))
