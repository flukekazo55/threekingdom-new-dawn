"""Build Lu Bu on the townsfolk skeleton, with his moves on foot and in the saddle of Red Hare.
blender -b --factory-startup --python-exit-code 1 -P art/lu_bu.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

from mathutils import Matrix, Vector as vec
from mathutils.bvhtree import BVHTree
import bmesh
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bandits import FRET, L, R, shift, track
import townsfolk_kit as kit
from hulao import GRIP, carry, export, stage
from motions import bend, frame, reach
from townsfolk import blinks, turn
from townsfolk_kit import CHECK, HAIR, PLAIN, REST, SCALE, WEAVE, WOOD, Person, curve, ease, lock, rgb, shape, solve

GOLD, LIGHT = rgb('d18a25'), rgb('ebb844')
RED, WINE, CLOAK = rgb('d0201f'), rgb('741519'), rgb('b41c1c')
NAVY, NIGHT, BLUE, ICE = rgb('24366c'), rgb('161d38'), rgb('2f529c'), rgb('7fa6c9')
STEEL, EDGE, HIDE = rgb('8d97a5'), rgb('eaf1f6'), rgb('38262a')
LILAC, BONE, PURPLE = rgb('a99bb8'), rgb('f7f3f0'), rgb('4a22b0')
MANE, TIP, INK = rgb('5e2a17'), rgb('9c5430'), rgb('1d1413')
# The cloak hangs from here on the spare bone and is swung by the moves.
CAPE = vec((0,.7,-.17))
LOW, HIGH = -.4, .9
kit.DETAIL = .74
# A big head on a small body. Everything above the chin grows, and so do the bones of the face.
GROW, CHIN = 1.13, vec((0,.79,0))
big = lambda q:CHIN+(vec(q)-CHIN)*GROW
for name in ('hair','jaw','lip','mouth','eye.L','eye.R','pupil.L','pupil.R','brow.L','brow.R'):
    REST[name] = big(REST[name])
# He plants his feet wide apart.
for side,s in (('L',1),('R',-1)):
    for name,x in (('thigh',.122),('shin',.152),('foot',.178)):
        REST[f'{name}.{side}'].x = s*x
# The eyes are drawn for a round face and squeezed onto his.
SLIM = .9
# Heavy arms and fists for his size.
FIST = 1.3


def bulge(x):
    return (1 if x >= 0 else -1)*abs(x)**.6


def swirl(p, at, u, v, size, color, bone, way=1, turns=1.35, r=.17):
    """A curl of cast gold in the plane of u and v: thick outside, thin at its heart."""
    path = []
    for k in range(13):
        t = k/12
        a = way*tau*turns*t
        path.append(vec(at)+(vec(u)*cos(a)+vec(v)*sin(a))*size*(1-.8*t))
    p.tube(path,[size*r*w for w in (.35,.8,1.1,1.2,1.2,1.2,1.15,1.1,1.05,1,.95,.9,.8)],color,bone,6,metal=.55)


def rope(p, path, r, color, bone, count=30, lay=5., loose=0.):
    """Three strands twisted round each other."""
    spine = [vec(q[:3]) for q in curve(path,count)]
    for n in range(3):
        strand = []
        for k,q in enumerate(spine):
            t = (spine[min(k+1,count-1)]-spine[max(0,k-1)]).normalized()
            side = t.cross(vec((0,0,1))).normalized()
            a = tau*(n/3+lay*k/(count-1))
            strand.append(q+(side*cos(a)+t.cross(side)*sin(a))*r*.55)
        p.tube(strand,[r*.62]*count,color*(1-.13*n),bone,6,cell=HAIR,flutter=lambda v,q:loose*v)


def paint(p):
    """Paint light and shade into the vertex colours: gold runs from brown to pale yellow, everything darkens in its folds."""
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in p.verts]
    for f in p.faces:
        if len(set(f)) > 2 and not bm.faces.get([verts[i] for i in f]):
            bm.faces.new([verts[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    rng = np.random.default_rng(3)
    rays = [vec(r).normalized() for r in rng.normal(size=(28,3))]
    sun = vec((-.3,.8,.5)).normalized()
    brown, pale = rgb('8a4310'), rgb('ffe48c')
    for i,v in enumerate(verts):
        if any(k.split('.')[0] in ('eye','pupil','brow','lip','mouth') for k in p.weights[i]):
            continue
        n, c = v.normal, p.colors[i]
        hits = sum(tree.ray_cast(v.co+n*.004,r if r.dot(n) > 0 else -r,.15)[0] is not None for r in rays)/len(rays)
        t = .5+.5*n.dot(sun)
        if np.allclose(c,p.skin,atol=.02):
            # Warm shadows and a soft blush keep the pale face alive.
            blush = .22*max(0,1-((abs(v.co.x)-.125)/.06)**2-((v.co.y-.89)/.042)**2)*(v.co.z > .08)
            p.colors[i] = (c+(p.blush-c)*blush)*(1-.26*hits*np.array((.3,.85,1.)))
            continue
        if p.flow[i][1] > .39 and c[0] > 2.5*c[2]:
            c = brown+(c-brown)*ease(0,.5,t)+(pale-c)*.5*ease(.62,1,t)
        else:
            c = c*(.62+.62*t)*(1-(1-t)*np.array((0,.16,.06)))
        p.colors[i] = c*(1-.62*hits)
    bm.free()


def halberd(p):
    """The sky-piercer: a long ridged spear point, and on each side a crescent moon, its back to the shaft and its horns outwards."""
    g = R+GRIP
    first = len(p.verts)
    at = lambda x,y,z:g+vec((x,y,z))
    p.tube([at(0,LOW+(HIGH-LOW)*k/8,0) for k in range(9)],[.0195]*9,WINE*.8,'hand.R',9,cell=WOOD)
    for y in (LOW+.02,-.16,.24):
        p.tube([at(0,y-.028,0),at(0,y+.028,0)],[.027,.027],GOLD,'hand.R',10,metal=.6)
    p.tube([at(0,LOW-.12,0),at(0,LOW-.04,0),at(0,LOW,0)],[0,.03,.027],STEEL,'hand.R',9,metal=.6)
    # A gold socket runs up through the crescents to the root of the point.
    mid, top = HIGH-.03, HIGH+.16
    p.tube([at(0,y,0) for y in (HIGH-.26,HIGH-.22,HIGH-.17,HIGH+.1,HIGH+.13,top,top+.03)],[.022,.037,.027,.025,.04,.036,.02],GOLD,'hand.R',10,metal=.65)
    # The point: narrow at the neck, widest low down, a dark ridge between two bright edges.
    rings = []
    for y,w in [(0,.02),(.035,.034),(.085,.07),(.13,.074),(.25,.05),(.36,.026),(.44,.001)]:
        d = .019*min(1,w/.03)
        rings.append([at(x,top+y,z) for x,z in ((0,-w),(d*.55,-w*.6),(d,0),(d*.55,w*.6),(0,w),(-d*.55,w*.6),(-d,0),(-d*.55,-w*.6))])
    p.grid(rings,lambda j,i,q:EDGE if i in (0,4) else STEEL*(1.3 if i%4 == 2 else .8),'hand.R',metal=.75,caps=(True,False))
    for s in (-1,1):
        # The moon: a round back against the bars, a hollow edge facing out, the upper horn longer than the lower.
        rings = []
        for k in range(17):
            a = (k/16*2-1)*1.32
            y = mid+.235*sin(a)/sin(1.32)*(1.16 if a > 0 else .94)
            open_ = (1-cos(a))/(1-cos(1.32))
            outer, back = .17+.085*open_, .075+.18*open_
            wide, thick = outer-back, .013*min(1,(outer-back)/.05)
            rings.append([at(x,y,s*(back+wide*w)) for x,w in ((0,1),(thick*.5,.7),(thick,.25),(0,0),(-thick,.25),(-thick*.5,.7))])
        p.grid(rings,lambda j,i,q:EDGE*1.05 if i == 0 else EDGE*.8 if i in (1,5) else STEEL*.75,'hand.R',metal=.75)
        for y in (-.07,.07):
            p.tube([at(0,mid+y,0),at(0,mid+y,s*.1)],[.0125,.0125],GOLD*1.1,'hand.R',8,metal=.65)
            p.oval(at(0,mid+y,s*.1),(.02,.02,.022),LIGHT,'hand.R',8,5,metal=.6)
    # Red horsehair under the blades.
    for k in range(7):
        a = tau*k/7
        out = vec((sin(a),0,cos(a)))
        c = at(0,HIGH-.235,0)
        p.tube([c+out*.02,c+out*.062+vec((0,-.06,0)),c+out*.055+vec((0,-.22,0))],[.015,.026,0],RED*(1-.12*(k%2)),'hand.R',6,cell=HAIR,flutter=lambda v,q:.5*v)
    for i in range(first,len(p.verts)):
        p.verts[i] = g+Matrix.Rotation(-.9,3,'Y') @ (p.verts[i]-g)


def pauldron(p, side, s):
    """A broad pointed plate of scales with a gold rim, a gold boss and two horns on top of it."""
    # Shared with the chest, so it does not roll under the chin when he reaches across.
    bone = lambda q:{'spine':.5,'arm.'+side:.5}
    a,e = REST['arm.'+side],REST['forearm.'+side]
    d = (e-a).normalized()
    out = (vec((s,.0,0))-d*(s*d.x)).normalized()
    fore = d.cross(out).normalized()
    fore = fore if fore.z > 0 else -fore
    k = 1.24 if s < 0 else .98
    def at(u, w, lift=0.):
        """u goes round the arm from back to front, w from the neck to the hem."""
        b = 1.5*u
        long = -.075+.075*w+(.165-.06*abs(u)**1.2)*w
        r = .088+.026*w+.03*w*w+lift
        return a+d*long*k+(out*cos(b)+fore*sin(b))*r*(.5+.5*k)
    us = [k/5-1 for k in range(11)]
    ws = (0,.25,.5,.75,1)
    p.grid([[at(u,w) for u in us] for w in ws],NAVY*1.15,bone,SCALE,closed=False,metal=.4)
    p.grid([[at(u,w,-.012) for u in us] for w in ws],NIGHT,bone,closed=False)
    rim = [at(-1,w,.002) for w in ws]+[at(u,1,.002) for u in us[1:-1]]+[at(1,w,.002) for w in ws[::-1]]
    p.tube(rim,[.0165]*len(rim),GOLD,bone,7,metal=.55)
    c = at(.35,.66,.012)
    swirl(p,c,d,(out*sin(.52)-fore*cos(.52)),.05*k,LIGHT,bone,s,r=.26)
    top = a+out*.08*k-d*.03
    p.oval(top,(.062*k,.05*k,.062*k),LIGHT*.95,bone,12,6,metal=.55)
    for j in range(5):
        b = tau*j/5
        p.oval(top+out*.028*k+(d*cos(b)+fore*sin(b))*.043*k,(.022*k,.021*k,.022*k),LIGHT if j%2 else GOLD*1.15,bone,7,4,metal=.55)
    for z,long in ((.03,.135),(-.032,.115)):
        root = top+vec((s*.012,.02,z))
        p.tube([root,root+vec((s*.045,long*.5*k,z*.2)),root+vec((s*.062,long*k,z*.5))],[.027*k,.021*k,0],LIGHT,bone,8,6,metal=.4)


def lu_bu():
    p = Person('Lubu','ffcfa6',[(.22,.236,.206,0),(.31,.208,.182,.002),(.41,.166,.15,.004),(.48,.142,.136,.006),(.58,.155,.148,.01),
               (.67,.174,.146,.006),(.735,.14,.108,0),(.77,.086,.077,0),(.782,.074,.07,0)])
# A long face: narrow cheeks running down to a pointed chin.
    p.skull = [(.756,0,0,.07),(.761,.03,.04,.072),(.78,.056,.084,.061),(.815,.096,.127,.046),(.86,.138,.163,.029),(.91,.172,.188,.015),(.965,.19,.197,.009),(1.03,.199,.196,.004),
               *((y,w*.93,d,z) for y,w,d,z in p.skull[7:])]
    p.legs(NIGHT,NAVY,NIGHT,trim=GOLD,big=1.24)
    for side in 'LR':
        # A gold crescent lies over each instep.
        f = REST['foot.'+side]
        for s in (-1,1):
            p.tube([f+vec((0,.036,.128)),f+vec((s*.042,.054,.104)),f+vec((s*.078,.086,.05)),f+vec((s*.064,.118,.052))],[.017,.018,.014,0],LIGHT,'foot.'+side,6,7,metal=.5)
    p.robe(NIGHT*1.25,WEAVE,trim=GOLD,folds=.022,hem=.35,n=30,count=13)
    # The breastplate scowls: heavy brows above, a mouth full of scales below.
    rows = []
    for y,o in [(.514,.004),(.518,.026),(.56,.032),(.63,.03),(.69,.023),(.735,.014),(.745,0)]:
        w,d,z = p.row(y)
        rows.append((y,w+o,d+o,z))
    p.lathe(rows,NAVY,p.torso,30,2.3,metal=.35)
    p.wrap(.44,.53,.012,NAVY*1.05,cell=SCALE,metal=.4)
    p.wrap(.512,.526,.035,GOLD,metal=.55)
    on = lambda x,y,off=.03:p.chest(x,y,off)
    for s in (-1,1):
        p.oval(on(s*.085,.641,.02),(.04,.017,.02),BLUE,p.torso,10,5,metal=.35)
        p.tube([on(s*.02,.628),on(s*.055,.644,.036),on(s*.1,.668,.036),on(s*.14,.662,.03)],[.009,.016,.015,.004],BLUE*.8,p.torso,7,9,metal=.35)
    for s in (-1,1):
        rib = [on(s*x,y,.03) for x,y in ((.03,.712),(.085,.706),(.138,.685),(.152,.63),(.142,.57),(.128,.535))]
        p.tube(rib,[.004,.01,.0125,.012,.0105,.005],BLUE*.95,p.torso,7,14,metal=.35)
    lips = [on(.108*bulge(cos(tau*k/20)),.568+.042*bulge(sin(tau*k/20)),.03) for k in range(21)]
    p.grid([[on(.1*x,.568+.036*y,.029) for x in (-1,-.6,-.2,.2,.6,1)] for y in (-1,0,1)],NIGHT*.7,p.torso,closed=False)
    p.tube(lips,[.0145]*21,BLUE*.85,p.torso,6,metal=.35)
    for row,y in enumerate((.552,.584)):
        for k in range(7-row):
            x = (k-(6-row)/2)*.027
            p.oval(on(x,y,.031),(.0135,.018,.013),(BLUE*1.35 if k%2 else BLUE*1.1),p.torso,6,4,metal=.4)
    # Gorget of studded plates, a pale blue roll below it.
    p.lathe([(.7,.142,.112,.0),(.75,.142,.125,.008),(.792,.156,.142,.014),(.796,.138,.124,.014)],LILAC,'spine',22,metal=.15)
    for k in range(-3,4):
        b = k*.42
        p.tube([vec((.147*sin(b),.722,.004+.121*cos(b))),vec((.153*sin(b),.785,.013+.138*cos(b)))],[.0035,.0035],LILAC*.45,'spine',4)
        if k < 3:
            b += .21
            p.oval(vec((.15*sin(b),.757,.012+.133*cos(b))),(.0105,.0105,.009),LILAC*1.35,'spine',7,4,metal=.4)
    p.tube([vec((.17*sin(b),.722-.036*cos(b),.008+(.158 if cos(b) > 0 else .1)*cos(b))) for b in [tau*k/24+pi for k in range(25)]],[.023]*25,rgb('6d8ab4'),'spine',8,metal=.2)
    # A little white cat skull on a cord.
    c = on(0,.637,.062)
    for s in (-1,1):
        p.tube([vec((s*.062,.715,.186)),vec((s*.05,.69,.194)),c+vec((s*.016,.02,.002))],[.003,.003,.003],LILAC*.5,'spine',5)
        p.tube([c+vec((s*.022,.012,0)),c+vec((s*.031,.045,-.002))],[.015,0],BONE,'spine',6)
        p.oval(c+vec((s*.0155,.002,.016)),(.0095,.009,.006),PURPLE,'spine',7,4)
    p.oval(c,(.038,.027,.019),BONE,'spine',12,6); p.oval(c+vec((0,-.02,.003)),(.02,.014,.016),BONE*.94,'spine',9,5)
    # Tassets: scales in front, pale blue plates on the hips.
    for a0,a1,low,tint,cell in ((.36,1.0,.25,NAVY*1.1,SCALE),(1.06,2.1,.225,rgb('5d7da8'),PLAIN),(2.2,4.08,.25,NAVY*1.1,SCALE),(4.18,5.22,.225,rgb('5d7da8'),PLAIN),(5.28,5.92,.25,NAVY*1.1,SCALE)):
        panel = []
        for y,o in [(.46,.022),((.46+low)/2,.05),(low,.082)]:
            w,d,z = p.row(y)
            panel.append([])
            for k in range(8):
                a, dip = a0+(a1-a0)*k/7, .028*(1-abs(k/3.5-1)) if y == low else 0
                panel[-1].append(vec(((w+o)*sin(a),y-dip,z+(d+o)*cos(a))))
        p.grid(panel,tint,p.torso,cell,closed=False,flutter=lambda v,q:.1*v,metal=.4)
        p.tube([panel[0][0],panel[1][0],*panel[2],panel[1][-1],panel[0][-1]],[.0145]*12,GOLD,p.torso,7,metal=.55,flutter=.08)
        if cell == PLAIN:
            # A gold chevron on each hip plate.
            for v in (.42,.62):
                mark = lambda k,v:panel[1][k].lerp(panel[2][k],v)+(panel[2][k]-vec((0,panel[2][k].y,0))).normalized()*.008
                p.tube([mark(2,v-.2),mark(3,v+.02),mark(4,v+.02),mark(5,v-.2)],[.006,.009,.009,.006],GOLD,p.torso,6,metal=.55,flutter=.05)
    # A pleated apron with a zigzag hem.
    cloth = []
    for y,o in [(.44,.034),(.34,.066),(.225,.09)]:
        w,d,z = p.row(y)
        cloth.append([vec(((w+o)*sin(a),y-(.03*(k%2) if y < .25 else 0),z+(d+o)*cos(a)+.012*(k%2)*(y < .4))) for k,a in enumerate([-.33+.66*k/8 for k in range(9)])])
    p.grid(cloth,lambda j,i,q:rgb('566a92')*(1.12 if i%2 else .72),p.torso,closed=False,flutter=lambda v,q:.35*v)
    p.tube([q+vec((0,0,.004)) for q in cloth[2]],[.0075]*9,GOLD,p.torso,6,metal=.55,flutter=.35)
    p.wrap(.425,.49,.036,NAVY*.9,metal=.3)
    p.wrap(.468,.486,.043,GOLD,metal=.6)
    c = p.chest(0,.462,.056)
    p.oval(c,(.04,.04,.03),PURPLE,p.torso,12,7,metal=.3)
    p.oval(c+vec((-.012,.015,.025)),(.01,.009,.006),BONE,p.torso,6,4)
    for s in (-1,1):
        swirl(p,p.chest(s*.08,.452,.058),(-s*.4,-1,0),(-s,.35,0),.044,GOLD*1.1,p.torso,1,1.2,.32)
        p.tube([p.chest(s*.055,.418,.052),p.chest(s*.04,.385,.056)],[.013,.011],GOLD*1.1,p.torso,6,metal=.55)
    for side,s in [('L',1),('R',-1)]:
        fist(p,side,s)
        cuff(p,side,s)
        pauldron(p,side,s)
    rows = []
    for v in (0,.15,.35,.6,.82,1):
        y = .765-.6*v
        wide = .16+.19*ease(0,.7,v)
        # Torn into long points at the hem.
        rows.append([vec((wide*x,y-(.045*(k%2) if v == 1 else 0),-.165-.075*ease(0,.35,v)-.06*v+.075*x*x*(1-.4*v)+.016*v*cos(x*9))) for k,x in enumerate([-1+k/7 for k in range(15)])])
    hang = lambda q:{'spine':1-ease(.72,.58,q.y),'spin':ease(.72,.58,q.y)}
    p.grid(rows,lambda j,i,q:CLOAK*(1-.12*(i%2)),hang,WEAVE,closed=False,flutter=lambda v,q:.75*v**1.3)
    p.tube([vec((.17*sin(a),.752+.012*cos(a),-.01-.125*cos(a))) for a in [-1.7+3.4*k/14 for k in range(15)]],[.028]*15,CLOAK*.9,'spine',9,cell=WEAVE)
    # The hilt of a spare sword looks over his right shoulder.
    lay = lambda t:vec((.2,.4,-.335)).lerp(vec((-.31,.98,-.25)),t)
    p.tube([lay(0),lay(.02),lay(.7),lay(.74)],[0,.026,.029,.029],NIGHT*1.2,'spine',8,flat=.55,metal=.2)
    p.tube([lay(.74),lay(.77)],[.045,.045],GOLD,'spine',9,metal=.6)
    p.tube([lay(.77),lay(.93)],[.017,.017],HIDE,'spine',8,cell=CHECK)
    p.tube([lay(.925),lay(.94),lay(.965),lay(.985)],[.02,.028,.026,.012],LIGHT,'spine',9,metal=.6)
    first = len(p.verts)
    visage(p)
    hair(p)
    helmet(p)
    for i in range(first,len(p.verts)):
        p.verts[i] = big(p.verts[i])
    halberd(p)
    paint(p)
    return p


def fist(p, side, s):
    """A closed fist round an upright grip. The forearm comes in along z, the thumb is on top and the palm looks inwards."""
    w, bone = REST['hand.'+side], 'hand.'+side
    at = lambda x,y,z:w+GRIP+(vec((s*x,y,z))-GRIP)*FIST
    skin = p.skin
    # Wrist and the back of the hand, flat and widest at the knuckles.
    p.tube([at(.002,-.002,-.034),at(.004,-.002,-.006),at(.013,-.002,.022),at(.017,-.002,.05),at(.016,-.002,.064)],[.026,.029,.037,.041,.034],skin,bone,12,9,flat=.52,axis=(1,0,0))
    # The ball of the thumb and the heel of the palm fill the inside.
    p.oval(at(-.012,.012,.02),(.021*FIST,.024*FIST,.026*FIST),skin,bone,9,6)
    p.oval(at(-.01,-.02,.02),(.018*FIST,.02*FIST,.024*FIST),skin,bone,9,6)
    # What the curled fingers hold when there is no shaft in them.
    p.oval(at(-.002,0,.054),(.024*FIST,.031*FIST,.025*FIST),skin*.9,bone,9,6)
    # Four fingers: out from the knuckle, across the front and back into the palm.
    for i,(y,k) in enumerate(((.03,1.),(.0095,1.06),(-.011,1.),(-.0305,.86))):
        z = .004*(1.06-k)*10
        p.tube([at(.02,y,.056),at(.019,y,.075-z),at(.002,y*.98,.088-z),at(-.019,y*.96,.083-z),at(-.03,y*.95,.062),at(-.022,y*.95,.042)],
               [.0135*k*FIST*q for q in (.8,1.,.98,.98,.9,.65)],skin*(1 if i%2 else .95),bone,8,11)
    # The thumb lies over the first two fingers.
    p.tube([at(-.008,.034,.014),at(-.026,.036,.04),at(-.041,.022,.066),at(-.031,.006,.09)],[.016*FIST,.0165*FIST,.015*FIST,.011*FIST],skin,bone,9,9)


def cuff(p, side, s):
    """A dark sleeve in a wide blue cuff with gold bands and a curl on the outside."""
    a,e,h = (REST[k+side] for k in ('arm.','forearm.','hand.'))
    p.tube([vec((s*.09,.728,0)),a,a.lerp(e,.5),e,e.lerp(h,.5)],[.07,.093,.094,.085,.072],NIGHT*1.15,lambda q:p.arm_weight(side,q),14,10,cell=WEAVE)
    bone, d = 'forearm.'+side, (h-e).normalized()
    out = vec((s,.25,.55)); out = (out-d*out.dot(d)).normalized()
    p.tube([e.lerp(h,t) for t in (.06,.1,.5,.8,.84)],[.066,.088,.086,.095,.066],NAVY*1.15,bone,16,metal=.35)
    for t,r in ((.12,.092),(.78,.1)):
        p.tube([e.lerp(h,t-.05),e.lerp(h,t-.03),e.lerp(h,t+.03),e.lerp(h,t+.05)],[r*.85,r,r,r*.85],GOLD,bone,16,metal=.55)
    swirl(p,e.lerp(h,.45)+out*.09,-d,out.cross(d)*s,.044,LIGHT,bone,1,r=.28)


def visage(p):
    """The face of the card: ivory skin, long slanted eyes under heavy lids, crimson shadow, a thin sulky mouth."""
    p.grid([[p.scalp(tau*i/32+pi,r[0]) for i in range(32)] for r in curve(p.skull,20)],p.skin,'head')
    p.lathe([(.7,.07,.062,0),(.75,.064,.06,0),(.81,.07,.066,.01)],p.skin,lambda q:{'spine':1-ease(.74,.8,q.y),'head':ease(.74,.8,q.y)},14)
    upper = curve([(.036,.916),(.056,.934),(.086,.949),(.118,.962),(.15,.972)],13)
    lower = curve([(.036,.916),(.058,.904),(.09,.9),(.124,.917),(.15,.972)],13)
    lid = lambda x,edge:float(np.interp(x,[q[0] for q in edge],[q[1] for q in edge]))
    for side,s in (('L',1),('R',-1)):
        b, pupil = 'eye.'+side, 'pupil.'+side
        flip = lambda pts:[(s*q[0]*SLIM,q[1]) for q in pts]

        def disc(x, y, rx, ry, top, low, off):
            """Part of the iris, cut off by the lids and lit from below."""
            rows = []
            for j in range(9):
                v = 1-j/4
                half = rx*max(0,1-v*v)**.5
                rows.append([p.face(s*q*SLIM,min(max(y+ry*v,lid(q,lower)+.001),lid(q,upper)),off) for q in (x+half*k/4 for k in range(-4,5))])
            p.grid(rows,lambda j,i,q:top+(low-top)*(j/8)**1.4,pupil,closed=False)

        # Crimson shadow round the outer corner, then the white of the eye, shaded under the lid.
        shape(p,flip([(.112,.966),(.145,.984),(.184,1.006),(.176,.968),(.158,.936),(.132,.91),(.108,.898),(.128,.925)]),(s*.15*SLIM,.955),rgb('b8221f'),b,.001,.001)
        p.grid([[p.face(s*x0*SLIM,y1+(y0-y1)*k/4,.0025) for x0,y1,y0 in ((q[0],q[1],lid(q[0],lower)) for q in upper)] for k in range(5)],
               lambda j,i,q:rgb('fffaf4')*(.72,.9,1,1,1)[j],b,closed=False)
        disc(.091,.926,.0275,.034,rgb('24060a'),rgb('6e1216'),.0045)
        disc(.091,.922,.0225,.0255,rgb('5a0b10'),rgb('ee3f2a'),.006)
        disc(.091,.927,.0085,.0165,INK,INK,.0075)
        p.patch(s*.091*SLIM-.0105,.938,.0062,.0062,rgb('ffffff'),pupil,.0095,.001,10)
        p.patch(s*.091*SLIM+.0105,.912,.0032,.0034,rgb('ffe9dc'),pupil,.009,.001,8)
        # One heavy stroke for the lashes, flicked out at the end.
        p.line(flip([(.026,.905),(.052,.934),(.086,.952),(.12,.966),(.152,.977),(.188,1.0)]),[.0006,.0062,.0088,.0095,.0088,.0004],INK,b,.007,count=14)
        p.line(flip([(.153,.97),(.141,.937),(.123,.914),(.09,.899)]),[.0046,.0036,.0024,.0004],INK,b,.004)
        p.line(flip([(.018,.94),(.05,.964),(.1,.993),(.172,1.036)]),[.005,.0135,.0125,.0005],MANE*.22,'brow.'+side,.011,count=12)
        for i in range(3):
            c = .112+.016*i
            p.line(flip([(c-.004,.872+.004*i),(c+.005,.889+.004*i)]),[.002,.0006],rgb('e2806c'),'head',.002,4)
        p.patch(s*.0075,.884,.0028,.0018,rgb('c98268'),'head',.002,.0005,6)
    p.lips = rgb('8a3d30')
    first = len(p.verts)
    p.mouth(-.95)
    for q in p.verts[first:]:
        # A smaller mouth than the townsfolk have, still on the curve of the chin.
        x, y = q.x*.9, .853+(q.y-.853)*.8
        q.xyz = x, y, p.face(x,y).z+q.z-p.face(q.x,q.y).z


def hair(p):
    """A wild mane of sharp blades: swept up behind the helmet, ragged down the back, long locks beside the face."""
    p.cap(MANE,lambda a:1.08-.14*ease(.9,1.3,abs(a))-.12*ease(1.5,2.4,abs(a)),.018)
    def blade(path, normal, tone=1., steps=8, flat=.55, bone='head', loose=0.):
        # A ridge down the middle, one side in the light and the other in the shade.
        lock(p,path,normal,MANE,TIP,tone,flat,steps,bone,section=((-1,0),(-.12,1),(.12,1),(1,0),(0,-.6)),light=(1.3,1.45,.8,.66,.5),flutter=lambda v,q:loose*v**1.4)
    def strand(rows, tone, s=1):
        path = [(*p.scalp(s*a,y,o),w) for a,y,o,w in rows]
        a = s*rows[2][0]
        blade(path,(sin(a),.1,cos(a)),tone,9,.5)
    def spike(root, tip, w, tone, rise=.05, **kw):
        """From the scalp to a tip in the air, bent upwards on the way."""
        root, tip = vec(root), vec(tip)
        m = root.lerp(tip,.45)-vec((0,rise,0))+vec((tip.x-root.x,0,tip.z-root.z))*.12
        blade([(*root,w*.75),(*root.lerp(m,.6),w),(*m,w*.92),(*m.lerp(tip,.55),w*.5),(*tip,0)],(m-vec((0,1.0,-.02))).cross((tip-root).cross(m-vec((0,1.0,-.02)))),tone,**kw)
    # The mane swings on the spare bone of the hair and streams in the wind like his cloak.
    tail = lambda q:{'head':1-ease(1.02,.72,q.y),'hair':ease(1.02,.72,q.y)}
    for s in (-1,1):
        # Swept up and out behind the cheek plates, long and short in turn.
        for x,y,z,w,tone in ((.17,1.5,-.03,.062,1.05),(.265,1.475,-.07,.066,.9),(.345,1.37,-.09,.066,1.1),(.375,1.24,-.14,.058,.88),(.43,1.17,-.13,.06,1.05),(.38,1.05,-.16,.054,.86),(.4,.94,-.14,.056,1.0),(.33,.83,-.14,.05,.85)):
            c = vec((x,y-1.04,z*.6)).normalized()
            spike((s*c.x*.15,1.04+c.y*.1,-.05),(s*x,y,z),w*1.3,tone,loose=.3)
        # The back of the head in three ragged tiers.
        for y0,y1,out,w,angles in ((.88,.655,.46,.066,(1.95,2.4,2.9)),(1.0,.79,.42,.07,(1.8,2.2,2.65,3.05)),(1.13,1.02,.33,.07,(2.0,2.45,2.95))):
            for k,a in enumerate(angles):
                o = out*(1+.09*(-1)**k)
                spike((s*.17*sin(a),y0+.05,.16*cos(a)),(s*o*sin(a-.12),y1+.035*(-1)**k,o*cos(a-.12)),w*1.2,.95-.12*(k%2),-.05,bone=tail,loose=.75)
        # Long locks run down in front of the cheek plates and cut into the cheeks.
        strand([(.58,1.18,.045,.03),(.74,1.09,.058,.04),(.82,1.0,.05,.033),(.84,.92,.042,.024),(.7,.82,.05,0)],1.12,s)
        strand([(.8,1.17,.03,.035),(.95,1.09,.04,.045),(1.02,1.02,.034,.034),(1.0,.94,.03,0)],.8,s)
        # A short fringe that stops well above the brows.
        for a,out,low,w,tone in ((.5,.74,1.044,.038,.9),(.32,.52,1.028,.04,1.12),(.13,.27 if s > 0 else .16,1.004 if s > 0 else 1.016,.036,1.2 if s > 0 else .95)):
            strand([(a*.8,1.19,.05,w*.9),(a,1.135,.07,w),(a+(out-a)*.45,1.085,.074,w*.8),(out,low,.062,0)],tone,s)


def helmet(p):
    """Blue cheek plates with fat gold curls, a faceted brow plate and a pair of tall horns."""
    def plate(a, y, off):
        # Above the temples the plates stand straight up instead of following the skull.
        return p.scalp(a,min(y,1.04),off)+vec((sin(a)*.3*max(0,y-1.04),max(0,y-1.04),0))
    shape_ = [(.82,.92,1.1,.03),(.86,.86,1.34,.044),(.92,.9,1.5,.052),(.98,.97,1.62,.055),(1.04,1.0,1.7,.056),(1.1,1.08,1.7,.058),(1.17,1.2,1.64,.06),(1.25,1.42,1.5,.064)]
    for s in (-1,1):
        rows = [[plate(s*(a0+(a1-a0)*k/4),y,off) for k in range(5)] for y,a0,a1,off in shape_]
        p.grid(rows,lambda j,i,q:BLUE*(.62+.09*j),'head',closed=False,metal=.3)
        p.grid([[q-vec((s*.012,0,0)) for q in r] for r in rows],NIGHT,'head',closed=False)
        edge = [r[0] for r in rows]+[r[-1] for r in rows[::-1]]+[rows[0][0]]
        p.tube(edge,[.012]*len(edge),GOLD,'head',7,metal=.55)
        # A fat curl hangs along the cheek, and another sweeps in over the brow.
        p.tube([p.scalp(s*a,y,o) for a,y,o in ((1.13,1.05,.082),(1.07,1.085,.08),(.97,1.06,.064),(.95,1.0,.062),(.97,.94,.062),(.9,.885,.06),(.88,.84,.056),(.98,.806,.056),(1.12,.815,.06),(1.2,.855,.064),(1.12,.885,.066),(1.05,.866,.066))],
               [.007,.013,.016,.017,.018,.02,.022,.021,.018,.014,.011,.007],LIGHT,'head',9,30,flat=.8,metal=.45)
        p.tube([p.scalp(s*a,y,o) for a,y,o in ((1.0,1.0,.068),(.95,1.014,.064),(.9,1.02,.056),(.86,1.018,.046))],[.013,.016,.012,0],LIGHT,'head',8,10,flat=.75,metal=.45)
        # Horns, ribbed near the root.
        ribs = lambda j,i,q:LIGHT*(.74 if q.y < 1.33 and j%2 else 1.04)
        p.tube([vec(q) for q in ((s*.094,1.13,.19),(s*.104,1.2,.2),(s*.12,1.28,.192),(s*.138,1.36,.168),(s*.146,1.445,.13))],[.04,.039,.033,.022,0],ribs,'head',10,16,metal=.4)
        low = .6 if s > 0 else .7
        rope(p,[(s*.06,1.13,-.16),(s*.1,1.27,-.17),(s*.17,1.345,-.18),(s*.24,1.27,-.215),(s*.268,1.08,-.275),(s*.262,.87,-.3),(s*.25,low,-.305)],.036,RED,
             lambda q:{'head':ease(1.0,1.2,q.y)*ease(.27,.17,abs(q.x)),'hair':1-ease(1.0,1.2,q.y)*ease(.27,.17,abs(q.x))},loose=.24)
        e = vec((s*.25,low,-.305))
        p.tube([e+vec((0,.022,0)),e-vec((0,.022,0))],[.047,.047],GOLD,'hair',10,metal=.5,flutter=.24)
        p.tube([e-vec((0,.01,0)),e-vec((0,.06,0)),e-vec((0,.14,.01))],[.032,.044,0],RED*.85,'hair',9,cell=HAIR,flutter=lambda v,q:.24+.2*v)
    # The crown of the helmet and its faceted brow plate.
    p.oval((0,1.165,.075),(.112,.145,.125),NAVY,'head',18,9,metal=.3)
    front = lambda x,y,o=0.:vec((x,y+.022,.298-.38*(y-1.06)-1.5*x*x+o))
    outline = [(0,1.05),(.074,1.1),(.078,1.18),(.044,1.245),(-.044,1.245),(-.078,1.18),(-.074,1.1)]
    n = len(outline)
    peak = front(0,1.165,.034)
    for i in range(n):
        (x0,y0),(x1,y1) = outline[i], outline[(i+1)%n]
        tone = 1.55-.95*ease(-.05,.05,(x0+x1)/2)+.25*ease(1.12,1.24,(y0+y1)/2)
        p.add([front(x0,y0),front(x1,y1),peak],[(0,1,2)],BLUE*tone,'head',metal=.35)
    for s in (-1,1):
        p.tube([front(s*x,y,.006) for x,y in ((0,1.04),(.04,1.066),(.082,1.094),(.087,1.14),(.088,1.18))],[.021,.02,.021,.019,.018],GOLD,'head',9,metal=.55)
        p.tube([front(s*x,y,.008) for x,y in ((.084,1.13),(.105,1.108),(.132,1.112),(.142,1.138),(.124,1.155),(.111,1.139))],[.014,.018,.018,.016,.013,.008],GOLD,'head',8,18,metal=.55)
        p.tube([front(s*x,y,.006) for x,y in ((.088,1.17),(.05,1.255),(0,1.262))],[.017,.0165,.0165],GOLD,'head',8,metal=.55)


# --- moves -------------------------------------------------------------------------

def cloak(pose, back, sway=0.):
    pose['spin'] = pose['spine'] @ frame(CAPE,sway,back,0)
    return pose


# The empty left fist hangs beside his thigh, in line with the forearm.
FREE = vec((.335,.47,.1)), turn(-6,62,42)


def hold(a):
    """Halberd upright beside him, the left arm at ease."""
    return {'R':((-.365,.5+.006*sin(a),.13),turn(0,6,17)),'L':FREE}


def seize(hands, k):
    """Bring the left fist from his side to where hands wants it."""
    at,grip = hands['L']
    hands['L'] = (FREE[0].lerp(vec(at),k),FREE[1].to_quaternion().slerp(grip.to_quaternion(),k).to_matrix().to_4x4())
    return hands


def idle(t):
    a = tau*t
    return cloak(solve(a,low=-.014,stance=.04,turn=6+2*sin(a),lean=-3+sin(a),look=-4+5*sin(a),nod=3,tilt=-4+1.5*sin(a),blink=blinks(t,.35,.8),hands=hold(a)),4+3*sin(a),3*sin(a+1))


def run(t):
    a = tau*t
    return cloak(solve(a,walk=True,gait='Walk',lean=12,nod=-8,hands=carry((-.27,.56+.012*cos(2*a),.02),turn(-22,-30,30),0) | {'L':((.32,.52,.08-.1*sin(a)),turn(-10,42+12*sin(a),30))}),32+5*cos(2*a),4*sin(a))


def sweep(t):
    # The halberd travels a wide half circle at the height of the belt.
    x,y,z,yaw,pitch,twist,lean,low,lunge,gap = track(t,[
        (0,-.35,.5,.13,0,6,6,-3,-.004,0,.0),(.24,-.33,.6,.0,-88,70,-40,-2,-.03,-.03,.22),(.4,-.32,.62,-.06,-118,78,-56,-4,-.04,-.05,.22),
        (.475,-.17,.58,.28,-20,84,-8,8,-.055,.1,.22),(.55,.08,.56,.32,64,84,42,8,-.055,.12,.2),(.66,.14,.58,.24,104,80,56,5,-.05,.1,.2),
        (.78,.12,.58,.24,98,78,50,3,-.04,.08,.2),(1,-.35,.5,.13,0,6,6,-3,-.004,0,.0)])
    hands = carry((x,y,z),turn(yaw,pitch,0),max(.02,gap))
    seize(hands,ease(0,.2,gap))
    return cloak(shift(solve(0,low=low,stance=.05+max(0,lunge)*.7,turn=twist,lean=lean,look=-twist*.6,nod=-lean*.3,hands=hands),(0,0,lunge*.6)),14+20*max(0,lunge)*6,-twist*.3)


# The stabs as seconds into the clip of two; lu_bu.gd strikes at the same moments.
STABS = (.6,1.0,1.4)


def thrust(t):
    # Three stabs, each one step further.
    s = t*2
    out = sum(ease(k-.13,k-.01,s)*(1-ease(k+.08,k+.24,s)) for k in STABS)
    draw = ease(0,.3,s)*(1-ease(1.62,2,s))
    x,y,z = -.35+.12*draw+.1*out,.5+.07*draw+.02*out,.13-.24*draw+.42*out
    lunge = -.05*draw+.2*out
    hands = carry((x,y,z),turn(12*draw-10*out,6+68*draw,9*(1-draw)),.3-.1*out)
    seize(hands,ease(0,.5,draw))
    return cloak(shift(solve(0,low=-.004-.035*draw-.02*out,stance=.04+.05*draw+.1*out,turn=6-42*draw+44*out,lean=-3+3*draw+16*out,look=30*draw-32*out,nod=-6*out,hands=hands),(0,0,lunge*.6)),10+22*out,0)


def leap(t):
    # Down, up over everyone's heads, and the halberd comes down with him at 1.0 s of 1.8.
    x,y,z,yaw,pitch,roll,lean,low,up,tucked = track(t,[
        (0,-.35,.5,.13,0,6,9,-3,-.004,0,0),(.13,-.28,.6,.06,-20,-20,16,20,-.1,0,0),(.2,-.2,.84,.06,-8,-40,6,2,-.03,.12,.3),(.36,-.08,1.03,.03,0,-62,0,-16,0,.95,1),
        (.47,-.07,1.03,.03,0,-66,0,-14,0,.7,.8),(.555,-.06,.56,.35,0,52,0,24,-.09,0,0),(.62,-.06,.53,.34,0,50,0,30,-.105,0,0),(.8,-.06,.54,.34,0,52,0,26,-.095,0,0),(1,-.35,.5,.13,0,6,9,-3,-.004,0,0)])
    hands = carry((x,y,z),turn(yaw,pitch,roll),.24)
    seize(hands,ease(0,.1,t)*ease(1,.86,t))
    pose = solve(0,low=low,stance=.05+.06*ease(.45,.56,t)*(1-ease(.85,1,t)),lean=lean,nod=-lean*.4,hands=hands)
    # In the air the knees come up.
    for side,s in (('L',1),('R',-1)):
        foot = pose['foot.'+side] @ REST['foot.'+side]
        legs(pose,side,s,foot.lerp(vec((s*.15,.2,-.04 if s < 0 else .12)),tucked),8*tucked)
    return cloak(shift(pose,(0,up,0)),6+52*tucked,0)


def roar(t):
    k,c = track(t,[(0,0,0),(.25,0,1),(.44,1,0),(.8,1,0),(1,0,0)])
    shake = k*sin(tau*9*t)
    return cloak(solve(0,low=-.045*c-.01*k,stance=.04+.07*max(k,c),turn=6-6*k+1.5*shake,lean=-3+20*c-10*k,nod=2+8*c-14*k,look=-4+2*shake,
                       hands=seize({'R':((-.35-.03*k,.5+.06*c+.3*k,.13-.06*k),turn(-24*k,6+16*c-12*k,9+14*k)),'L':((.39,.79,.1),turn(10,-72,0))},k)),6+22*k,2*shake)


def dazed(t):
    a,k = tau*t, ease(0,.12,t)*ease(1,.88,t)
    return cloak(solve(a,low=-.04*k,stance=.05,turn=6+8*k*sin(2*a),lean=-3+18*k,nod=12*k,look=10*k*sin(2*a+.6),tilt=8*k*sin(2*a),blink=.7*k,
                       hands={'R':((-.35+.05*k,.5+.08*k,.13+.08*k),turn(0,6-6*k,9-5*k)),'L':((.335-.04*k,.47,.1+.05*k),turn(-6-8*k,62-10*k,42))}),4,6*k*sin(2*a))


def yield_(t):
    # One knee, both fists on the planted halberd, head down.
    k = ease(0,.45,t)
    breath = sin(tau*2*t)*k
    pose = solve(0,low=-.004-.125*k,stance=.04+.05*k,turn=6-6*k,lean=-3+20*k+breath,nod=16*k,look=-4+4*k,blink=.6*k,
                 hands=seize(carry((-.35+.27*k,.5+.235*k,.13+.17*k),turn(0,6-22*k,9*(1-k)),.09),ease(0,.7,k)))
    # The right knee goes to the ground behind him.
    foot = vec((-.13,.067+.105*k,-.04-.2*k))
    legs(pose,'R',-1,foot,60*k,vec((-.1,-.5,1)))
    return cloak(pose,6*k,0)


def legs(pose, side, s, foot, pitch=0., hint=None):
    """Move one foot and bend the leg to reach it."""
    thigh,shin,boot = (f'{k}.{side}' for k in ('thigh','shin','foot'))
    hip = pose['pelvis'] @ REST[thigh]
    knee = bend(hip,foot,.1655,hint or vec((.15*s,0,1)))
    pose[thigh] = reach(REST[thigh],REST[shin],hip,knee,uniform=True)
    pose[shin] = reach(REST[shin],REST[boot],knee,foot,uniform=True)
    pose[boot] = frame(REST[boot],0,pitch,0,foot-REST[boot])


def saddle(pose, back=62., sway=0.):
    """Astride: knees out, boots in the stirrups, the cloak over the horse's back."""
    for side,s in (('L',1),('R',-1)):
        legs(pose,side,s,vec((s*.29,.14,.12)),-6,vec((s*.5,.35,1)))
    return cloak(pose,back,sway)


def ride(t):
    a = tau*t
    hands = {'R':((-.37,.54+.006*sin(a),.12),turn(-6,10,16)),'L':((.13,.52,.24),turn(-40,30,0))}
    return saddle(solve(a,low=0,turn=-6+2*sin(a),lean=1+sin(a),look=6+5*sin(a),nod=1,blink=blinks(t,.3,.75),hands=hands),58+3*sin(a),2*sin(a))


def ride_charge(t):
    a = tau*t
    return saddle(solve(a,low=0,turn=-16,lean=20+2*sin(a),look=16,nod=-12,hands=carry((-.26,.56+.008*sin(a),.12),turn(8,58,0),.3)),74+6*sin(a),5*sin(a))


def ride_sweep(t):
    # Out of the saddle to the right, over the horse's neck and down on the left.
    x,y,z,yaw,pitch,twist,lean = track(t,[
        (0,-.37,.54,.12,-6,10,-6,1),(.24,-.34,.72,.0,-80,52,-38,-4),(.36,-.33,.78,-.04,-108,60,-52,-6),
        (.44,-.18,.7,.26,-30,92,-14,8),(.52,.06,.64,.32,52,100,30,12),(.62,.14,.62,.26,100,94,50,8),(.76,.12,.62,.25,94,88,44,5),(1,-.37,.54,.12,-6,10,-6,1)])
    hands = carry((x,y,z),turn(yaw,pitch,16*(1-ease(0,.2,t)*ease(1,.85,t))),.22)
    if t < .1 or t > .92:
        hands['L'] = ((.13,.52,.24),turn(-40,30,0))
    return saddle(solve(0,low=0,turn=twist,lean=lean,look=-twist*.6,nod=-lean*.3,hands=hands),58,-twist*.2)


def ride_hit(t):
    a,k = tau*t, ease(0,.1,t)*ease(1,.85,t)
    return saddle(solve(a,low=0,turn=-6+6*k*sin(2*a),lean=1-14*k,nod=8*k,look=6*(1-k),tilt=8*k*sin(2*a),blink=.7*k,
                        hands={'R':((-.37,.54+.12*k,.12-.05*k),turn(-6,10-20*k,16+14*k)),'L':((.13,.52,.24),turn(-40,30,0))}),58-14*k,0)


CLIPS = {'Idle':(90,idle),'Run':(32,run),'Sweep':(48,sweep),'Thrust':(60,thrust),'Leap':(54,leap),'Roar':(51,roar),'Hit':(45,dazed),'Fall':(60,yield_),
         'Ride':(90,ride),'RideCharge':(16,ride_charge),'RideSweep':(45,ride_sweep),'RideHit':(45,ride_hit)}

if __name__ == '__main__':
    scene, material, rig = stage()
    lu_bu().finish(rig,material,scene,24000)
    export(rig,{f'Lubu_{name}':move for name,move in CLIPS.items()},'lubu')
