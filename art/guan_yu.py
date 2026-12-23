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
from atlas import (JADE, SILK, GOLD, LIGHT, BRONZE, RED, BLACK,
                   SKIN, BLUSH, INK, HAIR, PEARL, STEEL, BROWN,
                   DRAGON, SCALES, uv, paint)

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
        self.strip_uv = {}
        self.poles = []
        self.weights = {}
        self.cloth = {}

    def add(self, bone, color, rings, closed=True, mapping=None, strips=None):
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

        for i in range(len(self.faces)-first_face):
            tint = color
            if strips and i < (len(rings)-1)*n:
                row, col = divmod(i,n)
                tint = strips[col]
                self.strip_uv[first_face+i] = [uv(tint,(row+dx)/(len(rings)-1),v)
                                              for dx,v in [(0,0),(0,1),(1,1),(1,0)]]
            self.metal.append(int(tint in (GOLD,LIGHT,BRONZE,STEEL,SCALES)))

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
        for face,coords in self.strip_uv.items():
            for loop,coord in zip(mesh.polygons[face].loop_indices,coords,strict=True):
                uv.data[loop].uv = coord
        if self.cloth:
            # Second UV set: across the cloth and down it. The game's wind shader reads it.
            flow = mesh.uv_layers.new(name='Flow')
            for loop in mesh.loops:
                across, down = self.cloth[loop.vertex_index]
                flow.data[loop.index].uv = (across,1-down)
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        for bone, indices in self.weights.items():
            obj.vertex_groups.new(name=bone).add(indices, 1., 'REPLACE')
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bmesh.ops.remove_doubles(bm, verts=[bm.verts[i] for i in self.poles], dist=1e-6)
        if self.cloth:
            # An open sheet has no inside. Face it away from the wearer (+Y in Blender).
            bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.y < 0])
        else:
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


def ribbons():
    oval('head',SILK,(0,1.098,-.223),(.079,.06,.059),8)
    # Two ends of the headcloth stream out to the viewer's left.
    for j, color in enumerate((JADE,SILK)):
        folds = []
        for x,y,z,r in [(0,1.1,-.25,.025),(-.16,1.04,-.25,.052),
                        (-.24,.963,-.23,.064),(-.315,.929,-.216,.079),
                        (-.412,.926,-.215,.089),(-.485,.919,-.206,.094),
                        (-.541,.865,-.191,.093),(-.557,.812,-.181,.067),
                        (-.575,.73,-.149,.044),(-.614,.704,-.116,.003)]:
            folds.append([(x*(1-.105*j)+.012*t, y+r*t+j*.234*x,
                           z+.025*cos(pi*t)+j*.065) for t in [-1,-.5,0,.5,1]])
        part.add('scarf',color,folds,False)


def crown(h):
    # Domed silk cap and smaller peaked knot above the broad turban.
    lathe(h,JADE,[(1.226,.125,.13,0,-.046),(1.33,.149,.148,0,-.057),
                  (1.4,.138,.139,0,-.064),(1.45,.076,.09,0,-.071),
                  (1.466,.027,.05,0,-.075)],20)
    lathe(h,JADE,[(1.067,.201,.191),(1.125,.208,.212),(1.21,.219,.218),
                  (1.276,.177,.184),(1.326,.112,.127)],20)
    for j in range(2):
        rows = []
        for dy,r in [(0,-.012),(.022,.005),(.074,.003),(.096,-.014)]:
            row = []
            for i in range(20):
                t = i*tau/20
                w = .226+r-.014*j
                row.append((w*sin(t),1.071+dy+.06*j+.049*cos(t)+.013*sin(2*t-j),w*cos(t)))
            rows.append(row)
        part.add(h,JADE if j else SILK,rows)
    lathe(h,BRONZE,[(1.308,.152,.156,0,-.057),(1.326,.152,.156,0,-.057)],16)
    lathe(h,RED,[(1.307,.028,.034,0,.104),(1.337,.049,.055,0,.104),
                 (1.391,.037,.047,0,.092),(1.466,0,0,-.007,.094)],10)
    # The diadem dips to the brow at the centre. Raised gilt leaves fan out from there.
    for c,lo,hi in [(BRONZE,0,.122),(GOLD,.01,.112),(LIGHT,.016,.028)]:
        rows = []
        for v in (lo,hi):
            row = []
            for i in range(-12,13):
                t = 1.83*i/12
                r = .237+.003*(c!=BRONZE)+.002*(c==LIGHT)
                row.append((r*sin(t),1.063+.062*sin(abs(t)*1.76)+v,r*cos(t)))
            rows.append(row)
        part.add(h,c,rows,False)
    for s in (-1,1):
        for i in range(3):
            x = .014+.045*i
            def leaf(dx,dy):
                u = x+dx
                return (s*u,1.089+.014*i+dy,.255-2.32*u*u)
            sweep(h,GOLD,[leaf(0,0),leaf(.02,.043),leaf(.049,.071),
                          leaf(.065,.122),leaf(.058,.198-.026*i)],
                  [.012,.032,.031,.019,0],7)
            sweep(h,LIGHT,[vec(leaf(.001,.008))+vec((0,0,.016)),
                           vec(leaf(.02,.048))+vec((0,0,.031)),
                           vec(leaf(.05,.077))+vec((0,0,.029)),
                           vec(leaf(.064,.115))+vec((0,0,.012))],[0,.007,.006,0],5)
        for x in (.047,.091,.134):
            oval(h,LIGHT,(s*x,1.077+.31*x,.247-2.32*x*x),(.015,.015,.013),6,3)
    lathe(h,LIGHT,[(1.082,.009,.009,0,.265),(1.155,.046,.032,0,.264),
                   (1.2,.041,.025,0,.257),(1.305,0,0,0,.236)],8)
    oval(h,GOLD,(0,1.16,.292),(.021,.03,.009),7)
    oval(h,LIGHT,(0,1.169,.299),(.012,.017,.005),6,3)
    oval(h,GOLD,(0,1.073,.263),(.024,.022,.017),8)
    oval(h,PEARL,(-.006,1.082,.278),(.006,.007,.004),5,3)


def head():
    h = 'head'
    oval(h,INK,(0,.965,-.053),(.231,.227,.194),14,6)
    lathe(h,SKIN,[(.793,.087,.1,0,.045),(.824,.154,.156,0,.045),
          (.881,.194,.183,0,.034),(.947,.205,.199,0,.026),
          (1.042,.205,.199,0,.026),(1.128,.199,.182,0,.016)],24)
    crown(h)
    ribbons()
    for s in (-1,1):
        oval(h,SKIN,(s*.217,.929,.013),(.039,.061,.032),8)
        oval(h,BLUSH,(s*.224,.932,.033),(.021,.037,.014),7,3)
        sweep(h,INK,[(s*.182,1.129,.067),(s*.199,1.028,.08),(s*.193,.932,.085),
              (s*.18,.86,.1)], [.041,.027,.022,.03])
        # Tapered calligraphic lids and brows follow the round cheeks.
        def face(x,y,depth=0.):
            return (s*x,y,.026+.199*(1-(x/.205)**2)**.5+depth)
        eye = 'eye.L' if s == 1 else 'eye.R'
        sweep(h,BLACK,[face(x,y,.005) for x,y in [(.037,.967),(.056,.976),(.087,.98),
              (.12,.978),(.144,.977),(.16,.981)]],[0,.006,.009,.009,.006,0],6)
        sweep('brow.'+eye[-1],BLACK,[face(x,y,.006) for x,y in [(.026,.991),(.047,1.002),
              (.095,1.03),(.126,1.039),(.157,1.047)]],[0,.006,.009,.008,0],6)
        for x in [.107,.125,.143]:
            sweep(h,BLUSH,[face(x-.006,.929,.003),face(x+.006,.949,.003)],[.002,.003],4)
        sweep(h,INK,[(s*.012,.893,.226),(s*.048,.889,.234),(s*.086,.868,.231),
              (s*.121,.868,.213),(s*.146,.893,.187),(s*.15,.918,.176)],
              [.003,.015,.02,.016,.008,0],6)
        # Long phoenix eyes wait folded under the lids and open downwards.
        across = [i/8 for i in range(9)]
        lid = lambda u:.968+.013*sin(pi*min(1,u*1.3)/2)
        low = lambda u:.034*sin(pi*(.06+.88*u))**.75
        part.add(eye,PEARL,[[face(.043+.112*u,lid(u)-low(u)*k,.0035) for u in across] for k in (0,.5,1)],False)
        sweep(eye,BLACK,[face(.043+.112*u,lid(u)-low(u),.0045) for u in across],[0,.002,.003,.003,.003,.003,.003,.002,0],4)
        for color,size,off in [(BROWN,.0165,.0045),(BLACK,.0095,.0075)]:
            oval('pupil.'+eye[-1],color,face(.098,.9635,off),(size,size*1.05,.005),10,4)
        oval('pupil.'+eye[-1],PEARL,face(.098-s*.005,.97,.0125),(.0042,.0045,.002),6,3)
    # The open mouth hangs from the lip line: dark inside, teeth above and the tongue below.
    across = [-1+i/5 for i in range(11)]
    inside = lambda x,k,off=0.:(.041*x,.849-.004*x*x-.043*k*(1-x*x)**.5,.2235-.012*x*x-.014*k+off)
    part.add('mouth',INK,[[inside(x,k) for x in across] for k in (0,.35,.7,1)],False)
    part.add('mouth',PEARL,[[inside(.86*x,k,.002) for x in across] for k in (.02,.27)],False)
    part.add('mouth',BLUSH,[[inside(.62*x,k,.002) for x in across] for k in (.68,.8,.93)],False)
    sweep('lip',BROWN,[(-.05,.842,.213),(-.011,.851,.219),(.019,.849,.22),
                   (.045,.84,.213)],[0,.004,.004,0],5)
    sweep(h,BLUSH,[(-.012,.927,.227),(.003,.922,.23),(.016,.926,.226)],[0,.003,0],4)
    # A chest-wide beard hangs from the jaw and sweeps towards the trailing ribbons.
    lathe('beard',INK,[(.5,0,0,-.235,.236),(.545,.075,.03,-.196,.238),
          (.61,.146,.05,-.138,.236),(.69,.196,.062,-.075,.232),
          (.765,.203,.064,-.026,.216),(.803,.183,.05,-.004,.19),
          (.826,.165,.03,0,.168)],16)
    for i in range(-4,5):
        x = i*.041
        z = .23-.0042*i*i
        sweep('beard',HAIR if i%2 else INK,[(x,.812+.0034*i*i,z-.022),
              (x*1.07-.012,.768+.0016*i*i,z+.025),(x*1.1-.052,.705,z+.036),
              (x*.95-.118,.618,z+.03),(x*.8-.186,.545-.004*i,z+.02),
              (x*.72-.235,.482-.011*i+.012*cos(3*i),z+.004)],
              [.006,.032,.038,.032,.02,0],6)


def cape():
    # The high collar opens into a full cloak, swept towards the trailing ribbons.
    keys = [(.878,.213,0,-.146,.13,.006), (.817,.314,0,-.206,.141,.013),
            (.659,.409,-.025,-.269,.119,.022), (.472,.512,-.075,-.352,.154,.041),
            (.335,.618,-.08,-.431,.19,.048), (.222,.642,-.12,-.491,.24,.059)]
    rows, flow = [], []
    count = 14
    for j in range(count+1):
        # Enough evenly spaced rows for a wave to roll down the cloth.
        down = j/count
        y = keys[0][0]+(keys[-1][0]-keys[0][0])*down
        k = next(k for k in range(5) if y >= keys[k+1][0]-1e-6)
        u = (keys[k][0]-y)/(keys[k][0]-keys[k+1][0])
        width,cx,z,depth,fold = [a+(b-a)*u for a,b in zip(keys[k][1:],keys[k+1][1:])]
        ts = [(i-14)/14 for i in range(29)]
        rows.append([vec((cx+t*width,y+fold*(1.48*t*t-1.15*t+.42*cos(5*pi*t)),
                          z+depth*t*t+fold*cos(5*pi*t+.3))) for t in ts])
        flow.append([((t+1)/2,down) for t in ts])

    def sheet(color,rings,coords,mapping=None):
        start = len(part.positions)
        part.add('cape',color,rings,False,mapping)
        part.cloth.update(enumerate((c for row in coords for c in row),start))

    sheet(JADE,rows,flow,lambda j,u:(u,1-j/count))
    # Follow the centre folds with an embroidered dragon panel.
    embroidery = [[v+vec((0,0,-.006)) for v in row[8:21]] for row in rows[2:]]
    sheet(DRAGON,embroidery,[row[8:21] for row in flow[2:]],lambda j,u:(1-u,1-j/(count-2)))
    sheet(LIGHT,[rows[-1],[v+vec((0,-.016,0)) for v in rows[-1]]],[flow[-1]]*2)


def armor():
    lathe('spine',BROWN,[(.432,.196,.148),(.64,.243,.167),(.797,.217,.138),
                         (.872,.149,.113)],16)
    panel('spine',GOLD,0,1.08,[(.55,.246,.184),(.63,.262,.196),(.7,.266,.2),(.8,.206,.152)],10)
    lathe('spine',GOLD,[(.812,.196,.142),(.838,.176,.13)],16)
    for y,w,d in [(.538,.244,.184)]:
        lathe('spine',LIGHT,[(y,w,d),(y+.014,w,d)],16)
    for s in (-1,1):
        sweep('spine',BRONZE,[(s*x,y,z) for x,y,z in [(.05,.58,.187),(.115,.583,.174),
              (.176,.612,.151),(.19,.66,.145),(.162,.697,.165),(.121,.686,.18),
              (.118,.65,.18),(.147,.643,.168)]],[.006,.011,.013,.013,.012,.011,.009,0],5)
        # Rolled edge down each side of the plate.
        sweep('spine',LIGHT,[(s*x,y,z) for x,y,z in [(.217,.548,.088),(.232,.63,.094),
              (.235,.7,.096),(.183,.8,.074)]],[.011,.013,.013,.009],5)
    # Split red robe under the gold hip plates and the dark centre tabard.
    for color,rows in [(RED,[(.168,.394,.248),(.244,.39,.245),(.35,.302,.192),(.465,.21,.155)]),
                       (BRONZE,[(.158,.4,.253),(.178,.398,.253)])]:
        rings = []
        for y,w,d in rows:
            ring = []
            for k in range(24):
                t = tau*k/24
                wave = (.047*abs(sin(t))+.016*cos(t*6))*max(0,1-(y-.18)/.2)
                ring.append((w*sin(t),y+wave,d*cos(t)))
            rings.append(ring)
        part.add('skirt',color,rings)
    panel('skirt',BROWN,0,.44,[(.194,.425,.275),(.286,.4,.27),(.356,.347,.239),(.466,.23,.189)],8,.038)
    panel('skirt',GOLD,0,.44,[(.188,.432,.284),(.21,.429,.282)],8,.038)
    for s in (-1,1):
        panel('skirt',LIGHT,s*.44,.029,[(.191,.433,.282),(.293,.413,.279),(.355,.354,.243),(.46,.236,.191)],2)
        sweep('skirt',GOLD,[(s*.092,.187,.278),(s*.074,.222,.278),(s*.038,.24,.273),
                           (s*.026,.283,.272)],[.002,.012,.015,0],5)
        for angle in (.84,1.79,2.73):
            for color,half,rows in [
                (BRONZE,.47,[(.29,.427,.268),(.463,.242,.188)]),
                (LIGHT,.444,[(.301,.43,.273),(.46,.247,.192)]),
                (BROWN,.405,[(.424,.306,.226),(.452,.268,.208)]),
                (SCALES,.42,[(.314,.436,.286),(.421,.316,.234)])]:
                panel('skirt',color,s*angle,half,rows,6,.032,.49)
    lathe('pelvis',BROWN,[(.454,.244,.189),(.524,.242,.186)],18)
    for y in [.451,.522]:
        lathe('pelvis',GOLD,[(y,.25,.195),(y+.01,.25,.195)],18)
    # Taotie mask buckle, fangs and a swinging pair of ribbons.
    oval('pelvis',GOLD,(0,.492,.202),(.089,.066,.035),10)
    for s in (-1,1):
        sweep('pelvis',LIGHT,[(0,.489,.233),(s*.048,.524,.229),(s*.1,.527,.197),
              (s*.13,.55,.166)],[.01,.018,.014,0],6)
        oval('pelvis',BROWN,(s*.04,.488,.23),(.017,.009,.009),6,3)
        sweep('pelvis',LIGHT,[(s*.04,.466,.23),(s*.033,.423,.234)],[.012,0],6)
        sweep('sash',RED,[(.145,.445,.176),(.148,.383,.22),(.175+.025*s,.311,.245),
                          (.2+.04*s,.243+.021*s,.262)],[.015,.021,.022,0],5)
    oval('pelvis',LIGHT,(0,.47,.23),(.034,.018,.018),7,3)

    for side, s in [('L',1),('R',-1)]:
        a, f, hand = 'arm.'+side, 'forearm.'+side, 'hand.'+side
        leg, shin, boot = 'thigh.'+side, 'shin.'+side, 'foot.'+side
        top, elbow, wrist = REST[a], REST[f], REST[hand]
        sweep(a,JADE,[top,top.lerp(elbow,.66),elbow],[.09,.108,.084],10)
        oval(f,JADE,elbow,(.084,.082,.08),7,3)
        sweep(f,JADE,[elbow,elbow.lerp(wrist,.35),elbow.lerp(wrist,.58)],[.08,.085,.07],9)
        sweep(f,RED,[elbow.lerp(wrist,.5),elbow.lerp(wrist,.86)],[.076,.064],9)
        for frac,radius in [(.47,.081),(.8,.069)]:
            sweep(f,GOLD,[elbow.lerp(wrist,frac),elbow.lerp(wrist,frac+.08)],[radius,radius],9)
        oval(hand,SKIN,wrist,(.06,.066,.063),7,3)
        for i in [-1.5,-.5,.5,1.5]:
            oval(hand,SKIN,wrist + vec((i*.024,.005,.045)),(.015,.041,.025),5,3)
        oval(hand,SKIN,wrist+vec((-s*.042,.038,.016)),(.027,.037,.033),6,3)
        # Two scaled shoulder guards with rolled rims hang close over the green sleeves.
        for j in range(2):
            rows = []
            for u,r in [(0,.105),(.5,.158),(1,.175)]:
                rows.append([(s*(.185+.05*j+.2*u+.03*cos(a)),.95-.058*j-.105*u*u+.03*cos(a),
                              r*sin(a)) for a in (pi*(k/8-.5) for k in range(9))])
            part.add('spine',SCALES,rows,False,lambda row,u:(.49*u,.25+.25*(2-row)))
            sweep('spine',LIGHT,rows[-1][::2],[.004,.013,.015,.013,.004],5)
        sweep('spine',GOLD,[(s*.25,.95,.09),(s*.285,.972,.108),(s*.335,.972,.1),
                            (s*.365,1.02,.08)],[.018,.024,.017,0],6)
        sweep(leg,BROWN,[REST[leg],REST[shin]],[.111,.091],6)
        sweep(shin,BROWN,[REST[shin],REST[boot]],[.089,.059],7)
        sweep(shin,GOLD,[REST[shin].lerp(REST[boot],.4),REST[shin].lerp(REST[boot],.49)],[.084,.082],8)
        x = REST[boot].x
        lathe(boot,BROWN,[(.009,.116,.148,x,.036),(.064,.116,.15,x,.036),
                         (.107,.097,.13,x,.026),(.143,.084,.085,x,0)],12)
        lathe(boot,GOLD,[(.004,.118,.154,x,.037),(.024,.119,.155,x,.037)],12)
        sweep(boot,GOLD,[(x+s*.024,.02,.19),(x+s*.05,.06,.184),
                          (x+s*.033,.096,.161),(x-s*.013,.105,.133)],[.009,.013,.01,.002],6)

def guandao():
    def point(x,y=0,z=0):
        return REST['pole'] + vec((x,y,z))

    def rod(color,rows,n=10):
        sweep('pole',color,[point(x) for x,_ in rows],[radius for _,radius in rows],n)

    def curl(color,profile,widths,z=0,n=5):
        sweep('pole',color,[point(x,y,z) for x,y in profile],widths,n)

    # Outline traced from the user's reference photo in pixels. Each row joins the
    # cutting edge to the back, so the hooked spur and scalloped notch are one solid.
    def trace(px,py):
        return vec(((190-py)*.004+.44,(px-277)*.004,0))
    outline = [((260,192),(296,192)),((259.5,179),(298,172)),((259,167),(300,154)),
               ((258.3,157),(303,138)),((257.8,149),(306,126)),((257.3,141),(311,114)),
               ((257,135),(322,100.5)),((256.6,130),(304,104.5)),((256.2,121),(294,109)),
               ((256,114),(291.5,105.5)),((255.8,107),(293,101.5)),((255.6,100),(300,94)),
               ((255.4,93),(301.5,89.5)),((255.2,86),(308,84)),((255,79),(310,79)),
               ((255,69),(316,71)),((257,54),(316,55)),((262,42),(317.5,42)),
               ((271,32),(320,32)),((283,24.5),(323,24)),((298,18),(326.5,18)),
               ((313,13.7),(329,14)),((331,11),(331,11))]
    rings = []
    for edge,back in outline:
        a,b = trace(*edge),trace(*back)
        w = (b-a).length
        across = (b-a).normalized() if w else vec((0,0,0))
        thick = min(1,w*7)
        # Skewed rows near the spur still give the honed edge an even width.
        lean = max(.4,across.y)
        side = [(0,0),(min(.034/lean,.24*w),.013),(min(.056/lean,.4*w),.019),(w-min(.018,.12*w),.019),(w,.006)]
        rings.append([REST['pole']+a+across*d+vec((0,0,z*thick))
                      for d,z in side+[(d,-z) for d,z in side[:0:-1]]])
    # Plain polished steel: a bright honed edge, then an even grey body.
    first = len(part.faces)
    part.add('pole',STEEL,rings)
    n = len(rings[0])
    for j in range(len(rings)-1):
        for i in range(n):
            color,v = (PEARL,.7) if i in (0,n-1) else (STEEL,.93) if i in (1,n-2) else (STEEL,.2)
            part.strip_uv[first+j*n+i] = [uv(color,(j+d)/(len(rings)-1),v) for d in (0,0,1,1)]

    # Flat gilt socket and guard plate, with flames licking up both faces of the blade.
    def block(color,rows):
        part.add('pole',color,[[point(x,c+w*cos(k*tau/12),d*sin(k*tau/12)) for k in range(12)]
                               for x,c,w,d in rows])
    block(LIGHT,[(.252,0,.082,.056),(.262,0,.092,.062),(.276,0,.092,.062),(.286,0,.082,.056)])
    block(GOLD,[(.286,0,.068,.046),(.33,0,.071,.045),(.38,.002,.074,.042),(.42,.004,.076,.036),(.45,.006,.074,.026)])
    for s in (-1,1):
        for y,tip,lean in [(-.05,.51,-.012),(-.02,.475,.004),(.014,.525,.012),(.052,.555,.02)]:
            curl(GOLD,[(.4,y),(.44,y-.006),(.475,y+lean*.4),(tip,y+lean)],[.02,.021,.014,0],.024*s)
        # Raised cloud scroll on the socket.
        curl(LIGHT,[(.305,-.045),(.345,-.05),(.385,-.03),(.395,.005),(.372,.03),(.342,.022),(.342,-.002)],
             [.004,.01,.012,.012,.011,.009,0],.045*s)
        curl(LIGHT,[(.3,.0),(.312,.035),(.35,.055),(.4,.05)],[.003,.01,.01,0],.041*s)

    # Steel shaft between two gilt grips carved in low relief.
    rod(STEEL,[(-.32,.026),(.09,.026)])
    for lo,hi in [(.075,.252),(-.475,-.3)]:
        rows = [(lo,.03),(lo+.004,.038),(lo+.018,.038),(lo+.022,.031)]
        for k in range(4):
            x = lo+.03+(hi-lo-.06)*k/4
            rows += [(x+.008,.036),(x+.022,.031)]
        rows += [(hi-.022,.031),(hi-.018,.038),(hi-.004,.038),(hi,.03)]
        rod(GOLD,rows)
        for phase in (0,pi):
            turns = [(lo+.028+(hi-lo-.056)*k/9,phase+k*.95) for k in range(10)]
            sweep('pole',LIGHT,[point(x,.034*cos(t),.034*sin(t)) for x,t in turns],[.003]+[.007]*8+[.003],4)
    # Leaf-shaped spear point at the butt.
    part.add('pole',GOLD,[[point(x,w*cos(k*tau/8),d*sin(k*tau/8)) for k in range(8)]
             for x,w,d in [(-.468,.03,.03),(-.49,.03,.026),(-.505,.046,.026),(-.518,.05,.026),
                           (-.535,.04,.026),(-.585,.034,.022),(-.64,.017,.012),(-.677,0,0)]])
    for s in (-1,1):
        curl(LIGHT,[(-.5,0),(-.57,0),(-.65,0)],[.009,.008,0],.022*s,4)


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
cape()
part.finish('Cloak', rig, material)
part = Surface()
guandao()
part.finish('GreenDragon', rig, material)
bake_actions(rig, TO_BLENDER, [bpy.data.objects[name] for name in ('GuanYu','Cloak','GreenDragon')])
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
