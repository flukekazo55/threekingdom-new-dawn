"""Build the jade dragon spirit as one skinned mesh for the ultimate cutscene.
blender -b --factory-startup --python-exit-code 1 -P art/jade_dragon.py
The rest pose lies straight: nose towards +Z, spine running down -Z, +Y up (Godot axes).
"""
from math import cos, exp, pi, sin, tau
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
TO_BLENDER = Matrix.Rotation(pi/2, 4, 'X')
LENGTH = 4.8
STEP = .12
BONES = round(LENGTH/STEP) + 1
LEGS = {'leg_FL': (1, .95), 'leg_FR': (-1, .95), 'leg_BL': (1, 2.75), 'leg_BR': (-1, 2.75)}
JAW = vec((0, -.05, .0))
WHITE = (.985, .5)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene


def rgb(value):
    c = np.array(list(bytes.fromhex(value)))/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


JADE, TEAL, MINT = rgb('35d096'), rgb('129a80'), rgb('7ff0c4')
CREAM, GOLD, AMBER = rgb('fff0c0'), rgb('ffc23d'), rgb('fa8c34')
INK, WINE, ROSE, PEARL = rgb('0b1a20'), rgb('6d1426'), rgb('ff8f86'), rgb('ffffff')

verts, faces, colors, uvs, weights = [], [], [], [], []


def along(p):
    """Blend each point between the two nearest spine bones; the neck follows the head."""
    d = -p.z
    if d < .1:
        return {'head': 1.}
    k = min(max(d/STEP, 0), BONES-1.001)
    i = int(k)
    spine = {f'spine_{i:02}': 1-(k-i), f'spine_{i+1:02}': k-i}
    h = max(0, 1-(d-.1)/.3)
    h = h*h*(3-2*h)
    if h:
        spine = {name: w*(1-h) for name, w in spine.items()}
        spine['head'] = h
    return spine


def add(points, polygons, paint, bone=None, mapping=None):
    start = len(verts)
    for i, p in enumerate(points):
        p = vec(p)
        verts.append(p)
        colors.append(paint(i, p) if callable(paint) else paint)
        uvs.append(mapping[i] if mapping else WHITE)
        weights.append({bone: 1.} if bone else along(p))
    faces.extend(tuple(start+i for i in f) for f in polygons)


def ball(at, size, color, bone='head', turn=None, n=14, cuts=8):
    points, polys = [], []
    for j in range(cuts+1):
        t = pi*(j/cuts-.5)
        for i in range(n):
            a = tau*i/n
            p = vec((size[0]*cos(t)*cos(a), size[1]*sin(t), size[2]*cos(t)*sin(a)))
            points.append(vec(at) + (turn @ p if turn else p))
    for j in range(cuts):
        for i in range(n):
            polys.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
    add(points, polys, color, bone)


def eyeball(at, turn, n=24):
    """Concentric bands around the gaze give the iris and pupil crisp round edges."""
    points, polys, tints = [], [], []
    for a, b, inner, outer in [(0, .3, INK, INK), (.3, .56, INK, INK), (.56, .74, AMBER, GOLD),
                               (.74, .92, GOLD, GOLD), (.92, 1.0, WINE, WINE), (1.0, 1.3, PEARL, PEARL), (1.3, 1.65, PEARL, PEARL)]:
        k = len(points)
        for t, tint in ((a, inner), (b, outer)):
            for i in range(n):
                q = tau*i/n
                points.append(vec(at)+turn @ vec((.075*sin(t)*cos(q), .083*sin(t)*sin(q), .062*cos(t))))
                tints.append(tint)
        polys += [(k+i, k+n+i, k+n+(i+1) % n, k+(i+1) % n) for i in range(n)]
    add(points, polys, lambda i, p: tints[i], 'head')


def curve(points, count):
    """Catmull-Rom resampling keeps horns, whiskers and locks free of kinks."""
    p = [vec(v) for v in points]
    p = [2*p[0]-p[1], *p, 2*p[-1]-p[-2]]
    out = []
    for k in range(count):
        x = k/(count-1)*(len(p)-3)
        i = min(int(x), len(p)-4)
        t = x-i
        a, b, c, d = p[i:i+4]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out


def lock(points, width, low, high, bone='head', flat=1., side=(1, 0, 0), n=6, count=7, root=.55):
    """Tapered solid strand. Flat below one squeezes it across the side axis."""
    path = curve(points, count)
    ring, polys = [], []
    for k, p in enumerate(path):
        u = k/(count-1)
        tangent = (path[min(k+1, count-1)]-path[max(k-1, 0)]).normalized()
        x = vec(side)-tangent*tangent.dot(vec(side))
        x.normalize()
        y = tangent.cross(x)
        r = width*(root+(1-root)*sin(pi*min(1, u*1.6)*.5))*(1-u**2.2)+.0008
        ring += [p+r*(flat*cos(tau*i/n)*x+sin(tau*i/n)*y) for i in range(n)]
    for k in range(count-1):
        for i in range(n):
            polys.append((k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i))
    polys += [tuple(range(n)), tuple(reversed(range((count-1)*n, count*n)))]
    add(ring, polys, lambda i, p: low+(high-low)*min(1, (i//n)/(count-1)*1.15), bone)


def sculpt(parts, paint, bone, voxel, triangles):
    """Fuse overlapping forms into one skin so no primitive seams remain."""
    bm = bmesh.new()
    for at, size, *turn in parts:
        spin = Matrix.Rotation(turn[0], 4, turn[1]) if turn else Matrix()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1,
                                  matrix=Matrix.Translation(at) @ spin @ Matrix.Diagonal((*size, 1)))
    mesh = bpy.data.meshes.new('clay')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('clay', mesh)
    scene.collection.objects.link(obj)
    remesh = obj.modifiers.new('fuse', 'REMESH')
    remesh.mode, remesh.voxel_size = 'VOXEL', voxel
    smooth = obj.modifiers.new('soften', 'SMOOTH')
    smooth.factor, smooth.iterations = .5, 9
    graph = bpy.context.evaluated_depsgraph_get()
    count = sum(len(p.vertices)-2 for p in obj.evaluated_get(graph).data.polygons)
    shrink = obj.modifiers.new('budget', 'DECIMATE')
    shrink.ratio = min(1, triangles/count)
    graph.update()
    skin = obj.evaluated_get(graph).data
    add([v.co.copy() for v in skin.vertices], [tuple(p.vertices) for p in skin.polygons], paint, bone)
    bpy.data.objects.remove(obj)


def mix(a, b, t):
    return a+(b-a)*min(1, max(0, t))


def head():
    def skin(i, p):
        base = mix(JADE, TEAL, (p.y-.12)*3.4-.1)
        base = mix(base, MINT, .75*exp(-((abs(p.x)-.17)**2+(p.y+.0)**2+(p.z-.12)**2)/.008))
        lip = mix(base, CREAM, (-.035-p.y)*28+max(0, p.z-.2)*1.2)
        blush = exp(-((abs(p.x)-.2)**2+(p.y+.02)**2+(p.z-.13)**2)/.0032)
        return mix(lip, ROSE, 1.1*blush)
    parts = [((0, .06, -.03), (.235, .205, .235)), ((0, -.005, -.2), (.185, .18, .2)),
             ((0, .012, .23), (.158, .092, .19)), ((0, .042, .355), (.125, .072, .088))]
    for s in (-1, 1):
        parts += [((s*.145, -.018, .07), (.115, .1, .135)),
                  ((s*.068, .088, .375), (.05, .042, .05)),
                  ((s*.105, -.022, .3), (.068, .05, .105)),
                  ((s*.12, .205, .125), (.1, .036, .075), -s*-.5, 'Z')]
    sculpt(parts, skin, 'head', .0125, 2600)
    # Lower jaw, tongue and mouth lining open together on one bone.
    sculpt([((0, -.125, .16), (.128, .042, .2)), ((0, -.125, .3), (.095, .042, .075)),
            ((0, -.115, .02), (.15, .06, .12))],
           lambda i, p: mix(CREAM, GOLD, (-.13-p.y)*9), 'jaw', .0125, 700)
    ball((0, -.094, .17), (.108, .017, .185), WINE, 'jaw')
    ball((0, -.082, .2), (.06, .016, .13), ROSE, 'jaw')
    ball((0, -.058, .16), (.115, .02, .2), WINE)
    for s in (-1, 1):
        # Big glossy eyes under a slanted brow: sweet up close, stern from afar.
        gaze = vec((s*.55, .1, 1)).normalized()
        turn = vec((0, 0, 1)).rotation_difference(gaze).to_matrix()
        eye = vec((s*.138, .108, .158))
        ball(eye, (.083, .088, .062), INK, turn=turn, n=18, cuts=8)
        eyeball(eye+gaze*.008, turn)
        ball(eye+gaze*.064+turn @ vec((-.026, .03, 0)), (.019, .021, .01), PEARL, turn=turn, n=12, cuts=6)
        ball(eye+gaze*.066+turn @ vec((.022, -.026, 0)), (.009, .01, .006), PEARL, turn=turn, n=8, cuts=4)
        lock([(s*.04, .142, .262), (s*.1, .182, .247), (s*.175, .222, .17), (s*.24, .28, .06), (s*.27, .33, -.05)],
             .036, GOLD, AMBER, flat=.62, side=(0, 1, 0), n=10, count=12)
        ball((s*.071, .098, .419), (.021, .014, .012), INK, n=10, cuts=6)
        # Fangs and small side teeth.
        lock([(s*.088, -.04, .35), (s*.093, -.085, .358), (s*.09, -.128, .35)], .021, PEARL, CREAM, count=6, root=1)
        lock([(s*.121, -.045, .27), (s*.124, -.09, .272)], .013, PEARL, CREAM, n=6, count=4, root=1)
        lock([(s*.072, -.1, .32), (s*.075, -.055, .33)], .013, PEARL, CREAM, 'jaw', n=6, count=4, root=1)
        # Branched antlers.
        lock([(s*.09, .22, -.02), (s*.13, .33, -.07), (s*.2, .43, -.17), (s*.22, .52, -.31), (s*.19, .6, -.41)],
             .04, AMBER, CREAM, n=10, count=16, root=1)
        lock([(s*.165, .385, -.12), (s*.235, .46, -.09), (s*.265, .54, -.1)], .026, GOLD, CREAM, count=8, root=1)
        lock([(s*.215, .47, -.23), (s*.285, .53, -.26), (s*.315, .6, -.32)], .021, GOLD, CREAM, count=8, root=1)
        # Leaf ears.
        lock([(s*.19, .13, -.04), (s*.31, .19, -.1), (s*.42, .21, -.21)], .068, JADE, MINT, flat=.35, side=(0, .5, 1), n=10)
        lock([(s*.2, .137, -.022), (s*.3, .19, -.075), (s*.38, .205, -.155)], .038, ROSE, MINT, flat=.35, side=(0, .5, 1))
        # Flame mane sweeps back around the cheeks.
        for k in range(7):
            a = .22+k*.43
            x, y = s*sin(a), cos(a)
            long = .43-.024*k
            lock([(x*.17, y*.17+.03, -.08), (x*.27, y*.25+.03, -.2), (x*.31, y*.29+.045, -.2-long*.5),
                  (x*.27, y*.27+.1, -.2-long)], .07-.003*k, AMBER, GOLD,
                 flat=.5, side=(x, y, 0), n=7, count=7)
        for k in range(4):
            a = .5+k*.7
            x, y = s*sin(a), cos(a)
            lock([(x*.15, y*.15, -.2), (x*.23, y*.23, -.36), (x*.25, y*.24+.03, -.56), (x*.21, y*.21+.06, -.7)],
                 .064, AMBER, GOLD, flat=.45, side=(x, y, 0), n=7, count=7)
        # Long whiskers and a small chin beard.
        lock([(s*.12, .0, .37), (s*.22, -.03, .39), (s*.32, .0, .31), (s*.41, .06, .17), (s*.5, .07, .0), (s*.6, .02, -.16), (s*.71, .03, -.3)],
             .018, GOLD, CREAM, side=(0, 1, 0), n=5, count=26, root=1)
        lock([(s*.03, -.15, .3), (s*.055, -.23, .28), (s*.05, -.29, .2)], .036, AMBER, GOLD, 'jaw', flat=.6)
    lock([(0, -.15, .32), (0, -.25, .31), (0, -.33, .22)], .042, AMBER, GOLD, 'jaw', flat=.6)


def radius(d):
    return float(np.interp(d, [0, .4, 1., 1.9, 2.8, 3.7, 4.4, LENGTH],
                           [.165, .165, .196, .192, .17, .115, .06, .02]))


def body():
    n, rings = 18, 112
    points, mapping, polys = [], [], []
    for j in range(rings+1):
        d = .1+(LENGTH-.1)*j/rings
        r = radius(d)
        for i in range(n+1):
            a = tau*i/n+pi
            belly = max(0, -cos(a))**4
            # Shallow overlapping belly plates break the lower silhouette.
            ridge = 1+.035*belly*(1-2*((d/.075) % 1))
            points.append((r*sin(a)*.95, r*cos(a)*1.04*ridge, -d))
            mapping.append((.94*i/n, d/.6))
    for j in range(rings):
        for i in range(n):
            a = j*(n+1)+i
            polys.append((a, a+1, a+n+2, a+n+1))
    add(points, polys, lambda i, p: mix(PEARL, rgb('b8fff0'), (-p.z-2.6)/2), mapping=mapping)
    # A flowing crest of overlapping blades runs down the whole back.
    d = .42
    while d < 4.42:
        r = radius(d)
        h = .06+.62*r
        lock([(0, r*.86, -d+.05), (0, r+h*.55, -d-.02), (0, r+h*.95, -d-.12), (0, r+h*1.02, -d-.12-h*.65)],
             .05+.17*r, mix(AMBER, GOLD, .3), CREAM, None, flat=.27, n=6, count=5, root=.95)
        d += .045+.42*r
    # Tail flame.
    for k in range(9):
        a = tau*k/8
        x, y, long = (0, 0, .72) if k == 8 else (sin(a), cos(a), .42+.1*(k % 2))
        z = -LENGTH+.22
        lock([(x*.02, y*.02, z), (x*.12, y*.14, z-.14), (x*.12, y*.16, z-long*.62), (x*.03, y*.1, z-long)],
             .062, AMBER, GOLD, f'spine_{BONES-1:02}', flat=.5, side=(x, y, 0) if k < 8 else (1, 0, 0))


def limbs():
    for name, (s, d) in LEGS.items():
        back = 'B' in name
        m = .92 if back else 1.
        z = -d
        hip = vec((s*.12, -.05, z))
        knee = hip+vec((s*.17, -.13, -.13))*m
        paw = knee+vec((s*.01, -.17, .13))*m
        skin = lambda i, p, paw=paw: mix(JADE, MINT, .35+(paw.y+.09-p.y)*7)
        parts = [(hip, (.115*m, .125*m, .15*m))]
        parts += [(hip.lerp(knee, t), (.088*m-.022*t,)*3) for t in (.25, .5, .75, 1)]
        parts += [(knee.lerp(paw, t), (.064*m,)*3) for t in (.25, .5, .75)]
        parts += [(paw+vec((0, -.005, .03)), (.085*m, .056*m, .09*m))]
        toes = [(-.062, .085), (0, .11), (.062, .085)]
        parts += [(paw+vec((x, -.018, dz)), (.034, .034, .05)) for x, dz in toes]
        sculpt(parts, skin, name, .012, 520)
        for x, dz in toes:
            tip = paw+vec((x, -.015, dz+.035))
            lock([tip, tip+vec((x*.15, .004, .045)), tip+vec((x*.2, -.042, .088))], .025, GOLD, CREAM, name, n=7, count=6, root=1)
        spur = paw+vec((-s*.05, -.01, -.045))
        lock([spur, spur+vec((0, -.01, -.045)), spur+vec((0, -.045, -.07))], .02, GOLD, CREAM, name, n=6, count=5, root=1)
        for k in (-1, 0, 1):
            lock([knee+vec((0, .02, .02)), knee+vec((s*.05, .035+.05*k, -.1)), knee+vec((s*.045, .08+.07*k, -.25+.03*abs(k)))],
                 .042, AMBER, GOLD, name, flat=.5, n=7, count=8)


def scales():
    """Tileable glazed scales on the back and broad plates under the belly."""
    size = 512
    v, u = np.indices((size, size))/size
    around = u/.94
    rows, cols = 8, 14
    row = np.floor(v*rows)
    x = (around*cols+.5*(row % 2)) % 1-.5
    y = v*rows-row
    tile = np.zeros((size, size, 3))
    srgb = lambda h: np.array(list(bytes.fromhex(h)))/255
    top = 1-np.abs(around-.5)*2
    shade = np.clip((top-.25)*1.5, 0, 1)[..., None]
    base = srgb('35d39a')*(1-shade)+srgb('0b7f70')*shade
    # The free edge of each scale points to the tail and laps over the next row.
    lip = .97-1.25*x*x
    inside = np.clip((lip-y)*18, 0, 1)[..., None]
    glow = np.exp(-((lip-y-.13)/.09)**2)[..., None]
    fall = (.8+.28*y)[..., None]
    tile[:] = base*fall*inside+base*.52*(1-inside)
    tile += (srgb('b5ffd9')-tile)*glow*.55
    belly = np.clip((.27-top)*30, 0, 1)[..., None]
    p = v*rows % 1
    plate = srgb('ffe9ac')*(1-.24*p)[..., None]
    plate = np.where((p > .9)[..., None], srgb('c9782f'), plate)
    tile = tile*(1-belly)+plate*belly
    edge = np.exp(-((top-.27)/.022)**2)[..., None]
    tile += (srgb('e9a33a')-tile)*edge*.75
    tile[u > .95] = 1
    image = bpy.data.images.new('JadeScales', size, size, alpha=False)
    image.pixels.foreach_set(np.dstack([np.clip(tile, 0, 1), np.ones((size, size))]).astype(np.float32).ravel())
    image.pack()
    mat = bpy.data.materials.new('JadeScales')
    tree = mat.node_tree
    bsdf = tree.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = .42
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tint = tree.nodes.new('ShaderNodeVertexColor')
    tint.layer_name = 'Color'
    blend = tree.nodes.new('ShaderNodeMix')
    blend.data_type, blend.blend_type = 'RGBA', 'MULTIPLY'
    blend.inputs['Factor'].default_value = 1
    tree.links.new(tex.outputs['Color'], blend.inputs['A'])
    tree.links.new(tint.outputs['Color'], blend.inputs['B'])
    tree.links.new(blend.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


head()
body()
limbs()
data = bpy.data.armatures.new('Dragon')
rig = bpy.data.objects.new('Dragon', data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
rest = {'head': vec((0, 0, 0)), 'jaw': JAW}
rest |= {f'spine_{i:02}': vec((0, 0, -i*STEP)) for i in range(BONES)}
rest |= {name: vec((s*.12, -.05, -d)) for name, (s, d) in LEGS.items()}
# Flat hierarchy: the game places every bone along the flight path itself.
for name, at in rest.items():
    bone = data.edit_bones.new(name)
    bone.head = TO_BLENDER @ at
    bone.tail = bone.head+vec((0, 0, .08))
bpy.ops.object.mode_set(mode='OBJECT')
mesh = bpy.data.meshes.new('JadeDragon')
mesh.from_pydata([TO_BLENDER @ v for v in verts], [], faces)
mesh.materials.append(scales())
layer = mesh.uv_layers.new(name='Scales')
layer.data.foreach_set('uv', np.array([uvs[loop.vertex_index] for loop in mesh.loops]).ravel())
tint = mesh.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
tint.data.foreach_set('color', np.array([[*c, 1] for c in colors], dtype=np.float32).ravel())
obj = bpy.data.objects.new('JadeDragon', mesh)
scene.collection.objects.link(obj)
for name in rest:
    obj.vertex_groups.new(name=name)
for i, groups in enumerate(weights):
    for name, w in groups.items():
        if w > .001:
            obj.vertex_groups[name].add([i], w, 'REPLACE')
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(mesh)
bm.free()
mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
obj.parent = rig
obj.modifiers.new('Skin', 'ARMATURE').object = rig
mesh.calc_loop_triangles()
count = len(mesh.loop_triangles)
print('JadeDragon', count, 'triangles', len(rest), 'bones')
assert count <= 24000
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'jade_dragon.blend'), compress=True)
out = HERE.parent/'game/assets/spirits/jade_dragon.glb'
out.parent.mkdir(parents=True, exist_ok=True)
result = bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_yup=True, export_animations=False,
                                   export_skins=True, export_vertex_color='ACTIVE')
assert result == {'FINISHED'}
