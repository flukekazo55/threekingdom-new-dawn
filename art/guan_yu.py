"""Build the SD general, his detachable guandao and the animation library in Blender.
Run from the repository root with blender -b --factory-startup --python-exit-code 1 -P art/guan_yu.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from motions import REST, PARENTS, bake_actions, vec
from atlas import (JADE, SILK, DARK, GOLD, LIGHT, BRONZE, RED, BLACK,
                   SKIN, BLUSH, INK, HAIR, PEARL, STEEL, GEM, BROWN,
                   DRAGON, SCALES, BROCADE, LEATHER, uv, paint)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.render.fps = 30
# Model-space axes match Godot: +Y up, +Z towards the starting camera.
TO_BLENDER = Matrix.Rotation(pi / 2, 4, 'X')


class Surface:
    def __init__(self):
        self.positions = []
        self.faces = []
        self.uv = []
        self.metal = []
        self.poles = []
        self.weights = {}

    def add(self, bone, color, rings, closed=True, mapping=None):
        first_face = len(self.faces)
        start = len(self.positions)
        n = len(rings[0])
        points = [vec(v) for ring in rings for v in ring]
        # Pinched ends of ellipsoids need a single shared vertex, not a cap.
        for row in (0,len(rings)-1):
            base = row*n
            if closed and max((p-points[base]).length for p in points[base:base+n]) < 1e-6:
                self.poles.extend(range(start+base,start+base+n))
        lo = min(p.y for p in points)
        height = max(.001, max(p.y for p in points) - lo)
        for i, p in enumerate(points):
            self.weights.setdefault(bone, []).append(len(self.positions))
            self.positions.append(TO_BLENDER @ p)
            u = (i % n) / (n - 1)
            v = (p.y - lo) / height
            if mapping:
                u, v = mapping(i // n, u)
            self.uv.append(uv(color, u, v))
        for j in range(len(rings) - 1):
            for i in range(n if closed else n - 1):
                a = start + j * n + i
                b = start + j * n + (i + 1) % n
                self.faces.append((a, b, b + n, a + n))
        if closed:
            end = len(self.positions)
            self.faces.extend([tuple(reversed(range(start, start+n))), tuple(range(end-n, end))])

        metal = color in (GOLD,LIGHT,BRONZE,GEM,STEEL)
        self.metal.extend([int(metal)] * (len(self.faces)-first_face))

    def finish(self, name, rig, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.positions, [], self.faces)
        mesh.update()
        for mat in materials:
            mesh.materials.append(mat)
        for polygon, index in zip(mesh.polygons,self.metal):
            polygon.material_index = index
        uv = mesh.uv_layers.new(name='Palette')
        for loop in mesh.loops:
            uv.data[loop.index].uv = self.uv[loop.vertex_index]
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        for bone, indices in self.weights.items():
            obj.vertex_groups.new(name=bone).add(indices, 1., 'REPLACE')
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bmesh.ops.remove_doubles(bm, verts=[bm.verts[i] for i in self.poles], dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        for polygon in mesh.polygons:
            polygon.use_smooth = len(polygon.vertices) <= 4
        obj.parent = rig
        obj.modifiers.new('Skin', 'ARMATURE').object = rig
        mesh.calc_loop_triangles()
        print(name, len(mesh.loop_triangles), 'triangles')


def lathe(bone, color, rows, n=12):
    # Rows describe an elliptical cross section at each height, optionally off-axis.
    rings = []
    for y, rx, rz, *shift in rows:
        x, z = shift if shift else (0, 0)
        rings.append([(x + rx * cos(i*tau/n), y, z + rz * sin(i*tau/n)) for i in range(n)])
    part.add(bone, color, rings)


def oval(bone, color, at, radii, n=8, cuts=4):
    x, y, z = at
    a, b, c = radii
    angles = [pi*(i/cuts-.5) for i in range(cuts + 1)]
    lathe(bone, color, [(y + b*sin(t), a*cos(t), c*cos(t), x, z) for t in angles], n)


def sweep(bone, color, points, radii, n=7):
    path = [vec(p) for p in points]
    rings = []
    axis = vec((0, 0, 1))
    for i, (point, radius) in enumerate(zip(path, radii, strict=True)):
        tangent = (path[min(i+1, len(path)-1)] - path[max(0, i-1)]).normalized()
        if abs(axis.dot(tangent)) > .98:
            axis = tangent.orthogonal()
        normal = tangent.cross(axis).normalized()
        axis = normal.cross(tangent).normalized()
        rings.append([point + radius * (cos(tau*j/n)*axis + sin(tau*j/n)*normal) for j in range(n)])
    part.add(bone, color, rings)


def panel(bone, color, center, half_width, rows, count=10, point=0., repeat=1.):
    """Rows wrap the torso or skirt. The centre of a pointed hem hangs lower."""
    layers = []
    for y,rx,rz in rows:
        ring = []
        for i in range(count+1):
            k = 2*i/count-1
            angle = center + k*half_width
            ring.append((rx*sin(angle), y - point*(1-abs(k)), rz*cos(angle)))
        layers.append(ring)
    part.add(bone, color, layers, False, lambda j,u:(u*repeat,j/(len(rows)-1)))


def cloth_tails():
    oval('head',JADE,(0,1.091,-.215),(.085,.052,.063),8)
    oval('head',SILK,(0,1.092,-.264),(.034,.05,.042),6,3)
    for s in [-1,1]:
        folds = []
        for x,y,z,width in [(.031,1.086,-.261,.023),(.043,1.022,-.273,.041),
                            (.057,.942,-.27,.054),(.077,.858,-.277,.058)]:
            row = []
            for i in range(7):
                t = i/3-1
                row.append((s*(x+t*width), y-.022*t, z+.009*cos(t*pi*1.7)))
            folds.append(row)
        part.add('scarf', JADE, folds, False)


def head():
    h = 'head'
    # A high, folded cloth crown over a close-fitting headband, without a plume.
    oval(h,INK,(0,1.013,-.05),(.212,.212,.192),12,5)
    lathe(h,SKIN,[(.825,.095,.108,0,.041),(.866,.16,.155,0,.038),
          (.926,.185,.182,0,.027),(1.005,.193,.188,0,.019),(1.114,.19,.18,0,.017),
          (1.205,.166,.164,0,.012)],20)
    crown = []
    for y,w,d,z in [(1.11,.185,.172,-.048),(1.22,.208,.19,-.053),
                    (1.34,.181,.164,-.071),(1.402,.149,.143,-.082),
                    (1.439,.112,.117,-.083),(1.446,.062,.086,-.083)]:
        ring = []
        for i in range(24):
            t = tau*i/24
            pleat = .012*cos(t*6+3*y) + .006*cos(9*t+4*y)
            ring.append(((w+pleat)*sin(t), y-.007*cos(4*t), z+(d+pleat)*cos(t)))
        crown.append(ring)
    part.add(h,JADE,crown)
    # The front folds fan out from the low knot at the nape.
    for j in range(3):
        wrap = []
        for step,r in [(0,-.009),(.022,.007),(.062,.002),(.084,-.015)]:
            ring = []
            for i in range(20):
                t = tau*i/20
                spread = (1+cos(t))*.5
                w = .222+r-j*.007
                z = (.231+r-.013*j)*cos(t)-.012
                y = 1.068 + .09*spread + (.006+.043*spread)*j + step*(.55+.45*spread)
                ring.append((w*sin(t),y+.014*sin(2*t-.6*j),z))
            wrap.append(ring)
        part.add(h,JADE if j!=1 else SILK,wrap)
    for offset, width, col in [(0,.043,GOLD),(.002,.006,BRONZE),(.039,.006,LIGHT)]:
        rings = []
        for row in (0,1):
            band = []
            for i in range(21):
                t = (i/20-.5)*3.75
                tuck = .037*(abs(t)/1.875)**9
                rim = .002 if col != GOLD else 0
                band.append(((.24+rim-tuck)*sin(t),1.099+offset+row*width+.066*cos(t),
                             (.25+rim-tuck)*cos(t)-.015))
            rings.append(band)
        part.add(h,col,rings,False)
    oval(h,GOLD,(0,1.203,.237),(.055,.063,.024),16,6)
    oval(h,GEM,(0,1.203,.251),(.037,.045,.021),16,6)
    oval(h,PEARL,(-.012,1.221,.271),(.007,.009,.004),6,3)
    cloth_tails()
    for s in [-1,1]:
        sweep(h,GOLD,[(s*x,y,z) for x,y,z in [(.046,1.183,.239),(.076,1.214,.229),
              (.103,1.216,.214),(.119,1.195,.206),(.106,1.184,.214),(.09,1.192,.224)]],
              [.012,.014,.014,.012,.01,.004],6)
        oval(h,SKIN,(s*.206,.992,.002),(.045,.073,.037),8,4)
        oval(h,BLUSH,(s*.213,.994,.029),(.023,.044,.01),7,3)
        sweep(h,INK,[(s*.174,1.138,.062),(s*.185,1.043,.073),(s*.181,.941,.083),
              (s*.158,.858,.117),(s*.164,.763,.138)], [.036,.029,.026,.039,.002])
        eye = 'eye.L' if s == 1 else 'eye.R'
        # Conform the iris and its glints to the same cheek as the eyelids.
        def face(x, y, lift=0.):
            return (s*x, y, .024+.19*(1-(x/.195)**2)**.5+lift)
        lids = [(.042,1.026,1.027),(.058,1.022,1.044),(.09,1.022,1.058),
                (.118,1.028,1.067),(.14,1.041,1.072),(.157,1.077,1.078)]
        part.add(eye,PEARL,[[face(x,a),face(x,b)] for x,a,b in lids],False)
        for color,r,lift in [(BROWN,.026,.004),(BLACK,.015,.008),(PEARL,.004,.011)]:
            strips = []
            for k in range(7):
                theta = pi*(k/6-.5)
                x = (.076 if color==PEARL else .086) + r*sin(theta)
                mid = 1.047 if color==PEARL else 1.042
                lo = max(1.023,mid-r*cos(theta))
                hi = min(1.017+x*.41,mid+r*cos(theta))
                strips.append([face(x,lo,lift),face(x,max(lo+.0002,hi),lift)])
            part.add(eye,color,strips,False)
        sweep(eye,BLACK,[face(x,b,.009) for x,a,b in lids]+[face(.165,1.1,.005)],
              [0,.004,.005,.005,.006,.004,0],5)
        sweep(eye,INK,[face(x,a,.003) for x,a,b in lids],[0,.002,.002,.003,.004,0],4)
        sweep(h,BLACK,[(s*x,y,z) for x,y,z in [(.017,1.083,.216),(.027,1.065,.219),
              (.041,1.065,.219),(.082,1.09,.205),(.128,1.123,.174),
              (.15,1.142,.153),(.167,1.176,.128)]],[0,.009,.013,.018,.019,.014,0],8)
    oval(h,SKIN,(0,1.004,.202),(.032,.051,.029),9)
    oval(h,SKIN,(0,.977,.22),(.043,.03,.037),12,5)
    for s in (-1,1):
        oval(h,SKIN,(s*.031,.972,.222),(.018,.016,.024),7,3)
        oval(h,BLUSH,(s*.028,.961,.239),(.008,.005,.006),5,3)
    sweep(h,BLUSH,[(-.054,.91,.212),(0,.92,.224),(.054,.91,.212)],[0,.007,0],6)
    # Taper the beard to the belt. Separate locks let light pick out the grain.
    lathe('beard',INK,[(.49,0,0,.027,.251),(.567,.061,.046,-.004,.255),
          (.67,.105,.067,-.008,.247),(.752,.133,.071,0,.224),
          (.829,.131,.062,0,.201),(.861,.089,.055,0,.193),
          (.887,.017,.014,0,.217)],14)
    for i in range(-3,4):
        x = .033*i
        d = abs(i)
        sweep('beard',INK if i%2 else HAIR,[(x*.82,.906-.024*d,.209),
            (x*.94,.843-.009*d,.241-.007*d),(x+.009,.768,.277-.012*d),
            (x-.009,.69,.298-.014*d),(x*.71-.019,.602+.014*d,.295-.014*d),
            (x*.44-.004,.54+.021*d,.273-.009*d),(.027+x*.29,.487+.031*d,.25)],
            [0,.027,.033,.03,.023,.014,0],6)
    for s in [-1,1]:
        sweep(h,BLACK,[(0,.945,.233),(s*.039,.945,.236),(s*.082,.927,.231),
            (s*.109,.891,.225),(s*.123,.828,.233),(s*.134,.766,.252),(s*.17,.704,.247)],
            [.007,.018,.021,.022,.018,.014,0],7)


def dragon_head(bone, at, forward, size):
    """Sculpted open-jawed guardian, facing away from the neck or along the blade."""
    base = vec(at)
    up = vec((0,1,0)) if bone != 'pole' else vec((1,0,0))
    out = vec(forward).normalized()
    side = up.cross(out).normalized()

    def pt(x,y,z):
        return base + size*(side*x + up*y + out*z)

    def bulb(color,location,radii,n=8):
        rings = []
        for a in (-pi/2,-.78,0,.78,pi/2):
            rings.append([pt(location[0]+radii[0]*cos(a)*cos(t), location[1]+radii[1]*sin(a),
                             location[2]+radii[2]*cos(a)*sin(t)) for t in [i*tau/n for i in range(n)]])
        part.add(bone,color,rings)

    def horn(color,path,widths):
        sweep(bone,color,[pt(*v) for v in path],[size*w for w in widths],5)

    bulb(GOLD,(0,0,0),(.095,.082,.1),7)
    bulb(BLACK,(0,-.042,.105),(.061,.034,.054),5)
    bulb(GOLD,(0,-.065,.094),(.069,.024,.068),7)
    bulb(GOLD,(0,-.006,.11),(.075,.038,.069))
    horn(LIGHT,[(0,.022,.079),(0,.066,.045),(0,.089,.002),(0,.103,-.046)],
         [.011,.019,.012,0])
    for s in [-1,1]:
        bulb(BRONZE,(s*.037,-.004,.169),(.012,.009,.008),4)
        bulb(BLACK,(s*.053,.023,.074),(.021,.013,.024),6)
        bulb(LIGHT,(s*.059,.024,.093),(.007,.008,.007),4)
        horn(GOLD,[(s*.014,.024,.084),(s*.05,.048,.067),(s*.088,.063,.024),
                   (s*.118,.091,-.034)],[.01,.023,.018,.001])
        horn(LIGHT,[(s*.043,.043,-.014),(s*.061,.075,-.035),
                    (s*.065,.117,-.083)],[.022,.014,.001])
        horn(GOLD,[(s*.061,-.021,.047),(s*.098,-.01,.006),(s*.114,.017,-.054)],
             [.021,.018,.001])
        horn(LIGHT,[(s*.035,-.032,.126),(s*.072,-.023,.109),(s*.084,-.003,.078),
                    (s*.101,.02,.062)],[.003,.008,.009,0])
        horn(GOLD,[(s*.047,-.053,.05),(s*.086,-.047,.034),(s*.114,-.029,-.018),
                   (s*.125,-.004,-.05)],[.012,.018,.011,0])
        horn(PEARL,[(s*.042,-.024,.143),(s*.04,-.052,.15)],[.009,.001])


def armor():
    lathe('spine', DARK, [(.431,.202,.149),(.556,.24,.169),(.72,.261,.184),
                           (.815,.233,.147),(.879,.134,.106)],16)
    # Curved lamellar breastplate and embroidered back panel replace the long cape.
    panel('spine',SCALES,0,1.42,[(.489,.227,.173),(.713,.268,.192),(.826,.216,.164)],14)
    panel('spine',DRAGON,pi,.94,[(.503,.235,.173),(.68,.27,.2),(.864,.218,.169)],16)
    for s in (-1,1):
        for center in [s*1.06,pi+s*.94]:
            panel('spine',GOLD,center,.041,[(.498,.237,.176),(.68,.271,.202),(.867,.221,.17)],2)
    lathe('spine', GOLD,[(.851,.16,.128),(.871,.157,.124)],14)
    # Raised side vents and a dipped, scalloped hem under the scale panels.
    for col, rows in [(JADE,[(.16,.357,.22),(.215,.353,.226),(.351,.278,.185),(.462,.217,.154)]),
                      (GOLD,[(.161,.363,.23),(.178,.362,.232)])]:
        rings = []
        for y,w,d in rows:
            ring = []
            for k in range(24):
                t = tau*k/24
                wave = (.035*abs(sin(t))+.012*cos(t*6))*max(0,1-(y-.18)/.2)
                ring.append((w*sin(t), y+wave, d*cos(t)))
            rings.append(ring)
        part.add('skirt',col,rings)

    for center in (0,pi):
        for s in (-1,1):
            panel('skirt',BROCADE,center+s*.79,.45,[(.207,.374,.249),(.294,.333,.222)],8)
            panel('skirt',GOLD,center+s*.456,.024,[(.167,.37,.244),(.449,.225,.162)],2)
        for k in [-1,0,1]:
            angle = center + k*1.01
            base = .328 if k else .273
            point = .026 if not k else .006
            panel('skirt',GOLD,angle,.5,[(base-.018,.333,.227),(.469,.235,.183)],8,point)
            panel('skirt',SCALES,angle,.448,[(base,.331,.232),(.466,.239,.188)],8,point,.61)
    lathe('pelvis',BROWN,[(.457,.237,.186),(.517,.237,.182)],18)
    for y in [.456,.515]:
        lathe('pelvis',BRONZE,[(y,.242,.193),(y+.007,.242,.193)],18)
    oval('pelvis',GOLD,(0,.492,.197),(.063,.048,.024))
    oval('pelvis',GEM,(0,.492,.215),(.04,.032,.018),12)
    for s in [-1,1]:
        oval('pelvis',GOLD,(s*.071,.49,.183),(.038,.03,.021),6,3)
    oval('pelvis',RED,(.145,.446,.176),(.044,.037,.036),7,3)
    for k in [-1,1]:
        sweep('sash',RED,[(.145,.445,.176),(.143,.386,.2),(.154+.013*k,.302,.233),
                          (.158+.031*k,.208+.023*k,.251)], [.018,.025,.032,.027],6)

    for side, s in [('L',1),('R',-1)]:
        a, f, hand = 'arm.'+side, 'forearm.'+side, 'hand.'+side
        leg, shin, boot = 'thigh.'+side, 'shin.'+side, 'foot.'+side
        top, elbow, wrist = REST[a], REST[f], REST[hand]
        sweep(a,JADE,[top,top.lerp(elbow,.66),elbow],[.09,.108,.084],10)
        oval(f,JADE,elbow,(.084,.082,.08),7,3)
        sweep(f,BROWN,[elbow,elbow.lerp(wrist,.68),elbow.lerp(wrist,.85)],[.077,.069,.061],9)
        for frac,radius in [(.09,.088),(.76,.071)]:
            sweep(f,GOLD,[elbow.lerp(wrist,frac),elbow.lerp(wrist,frac+.1)],[radius,radius],9)
        cuff = []
        tangent = (wrist-elbow).normalized()
        across = vec((0,0,1)).cross(tangent).normalized()
        for t,r in [(.19,.084),(.76,.072)]:
            cuff.append([elbow.lerp(wrist,t) + r*(across*cos(i*pi/10)+vec((0,0,1))*sin(i*pi/10))
                         for i in range(11)])
        part.add(f, LEATHER, cuff, False)
        oval(hand,SKIN,wrist,(.06,.066,.063),7,3)
        for i in [-1.5,-.5,.5,1.5]:
            oval(hand,SKIN,wrist + vec((i*.024,.005,.045)),(.015,.041,.025),5,3)
        oval(hand,SKIN,wrist+vec((-s*.042,.038,.016)),(.027,.037,.033),6,3)
        # Tiered pauldrons over the moving sleeves.
        x = s*.309
        def pauldron(y, w, d, angles):
            return [(x+w*sin(t),y+.024+.053*s*sin(t),d*cos(t)) for t in angles]

        around = [i*tau/16 for i in range(16)]
        part.add('spine',DARK,[pauldron(y,w,d,around) for y,w,d in
                 [(.63,.14,.153),(.74,.124,.14),(.785,.093,.108)]])
        part.add('spine',GOLD,[pauldron(y,.155,.165,around) for y in (.614,.638)])
        for face in (0,pi):
            angles = [face+i*pi/12 for i in range(-6,7)]
            rows = [pauldron(.637,.154,.163,angles),pauldron(.75,.13,.148,angles)]
            part.add('spine',SCALES,rows,False,lambda j,u:(u*.47,j*.52))
            for t in (face-.9,face+.9):
                trim = [t-.048,t+.048]
                part.add('spine',GOLD,[pauldron(.624,.158,.167,trim),
                                       pauldron(.763,.135,.154,trim)],False)
        dragon_head('spine',(s*.292,.81,.068),(s*.89,0,.49),1.03)
        sweep(leg,BROWN,[REST[leg],REST[shin]],[.111,.091],6)
        sweep(shin,BROWN,[REST[shin],REST[boot]],[.089,.059],7)
        sweep(shin,GOLD,[REST[shin].lerp(REST[boot],.4),REST[shin].lerp(REST[boot],.49)],[.084,.082],8)
        x = REST[boot].x
        lathe(boot,BROWN,[(.009,.116,.148,x,.036),(.064,.116,.15,x,.036),
                         (.107,.097,.13,x,.026),(.143,.084,.085,x,0)],12)
        lathe(boot,GOLD,[(.004,.118,.154,x,.037),(.024,.119,.155,x,.037)],12)
        sweep(boot,GOLD,[(x+s*.024,.02,.19),(x+s*.05,.06,.184),
                          (x+s*.033,.096,.161),(x-s*.013,.105,.133)],[.009,.013,.01,.002],6)

def dragon():
    def point(x,y=0,z=0):
        return REST['pole'] + vec((x,y,z))

    def rod(color,a,b,ra,rb):
        sweep('pole',color,[point(a),point(b)],[ra,rb],10)

    rod(DARK,-.552,.363,.024,.023)
    rod(GOLD,-.677,-.571,.001,.044)
    rod(BRONZE,-.572,-.506,.044,.028)
    for x in (-.557,-.507,-.307,-.073,.312,.345):
        rod(GOLD,x-.019,x+.019,.032,.032)
        rod(LIGHT,x+.009,x+.015,.034,.034)
    # Crescent with a bevel on each face, an engraved centre and a hooked spine.
    profile = [(.431,-.043,.049),(.508,-.083,.061),(.598,-.112,.056),(.671,-.114,.041),
               (.724,-.103,.053),(.781,-.08,.033),(.835,-.046,.027),
               (.877,-.008,.042),(.912,.039,.073),(.941,.128,.129)]
    for face in (-1,1):
        for low,high,a,b,color in [(0,.055,0,.004,PEARL),(.055,.253,.004,.014,STEEL),
                                   (.253,.935,.014,.012,DRAGON),(.935,1,.012,0,STEEL)]:
            rings = []
            for x,edge,spine in profile:
                w = spine-edge
                thickness = face*min(1,w*20)
                rings.append([point(x,edge+w*low,thickness*a),point(x,edge+w*high,thickness*b)])
            part.add('pole',color,rings,False,
                     lambda j,u: (u if face > 0 else 1-u,min(1.,max(0.,(profile[j][0]-.46)/.39))) if color==DRAGON
                     else (j/(len(profile)-1),u))
    sweep('pole',STEEL,[point(.604,.044),point(.646,.073),point(.68,.116),
                        point(.691,.153),point(.68,.18)],[.019,.021,.016,.009,.001],7)
    dragon_head('pole',point(.409), (0,-1,0),.94)
    anchor = REST['tassel']
    sweep('pole',GOLD,[point(.358,-.083),anchor],[.006,.005],6)
    oval('pole',GOLD,anchor,(.021,.024,.021),7,3)
    for i in range(-3,4):
        sweep('tassel',RED,[anchor,anchor+vec((-.045,.004*i,0)),
                         anchor+vec((-.108,.009*i,.01*cos(i))),
                         anchor+vec((-.171+.004*abs(i),.012*i,.012*sin(i)))],
              [.005,.008,.01,.007],5)


data = bpy.data.armatures.new('General')
rig = bpy.data.objects.new('General', data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name, pos in REST.items():
    bone = data.edit_bones.new(name)
    bone.head = TO_BLENDER @ pos
    bone.tail = bone.head + vec((0,0,.058))
    if name in PARENTS:
        bone.parent = data.edit_bones[PARENTS[name]]
        if name.startswith(('forearm.', 'shin.')):
            bone.parent.tail = bone.head
    if name.startswith('forearm.'):
        bone.tail = TO_BLENDER @ REST[name.replace('forearm.', 'hand.')]
    if name.startswith('shin.'):
        bone.tail = TO_BLENDER @ REST[name.replace('shin.', 'foot.')]
bpy.ops.object.mode_set(mode='OBJECT')
material = paint()
part = Surface()
head()
armor()
part.finish('GuanYu', rig, material)
part = Surface()
dragon()
part.finish('GreenDragon', rig, material)
bake_actions(rig, TO_BLENDER)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'guan_yu.blend'), compress=True)
out = HERE.parent / 'game/assets/heroes/guan_yu.glb'
out.parent.mkdir(parents=True, exist_ok=True)
result = bpy.ops.export_scene.gltf(
    filepath=str(out), export_format='GLB', export_yup=True,
    export_animation_mode='ACTIONS', export_force_sampling=True,
    export_animations=True, export_skins=True, export_frame_range=False,
    export_optimize_animation_size=True, export_leaf_bone=False)
assert result == {'FINISHED'}
