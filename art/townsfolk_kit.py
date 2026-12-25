"""Shared sculpting tools for the townsfolk: smooth skinned surfaces, faces, hands and cloth.
Model space matches Godot: +Y up, +Z out of the face. Colours are linear vertex colours over a pattern atlas.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as vec

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motions import bend, frame, reach, squash, step

TO_BLENDER = Matrix.Rotation(pi/2, 4, 'X')
PLAIN, WEAVE, CLOUD, STRAW, HAIR, SCALE, CHECK, WOOD = range(8)
# Segment scale for the web budget. Raise towards 1 for close-up renders.
DETAIL = .64
REST = {'root': vec((0,0,0)), 'pelvis': vec((0,.418,0)), 'spine': vec((0,.486,0)),
        'head': vec((0,.79,0)), 'hair': vec((0,1.1,-.12))}
PARENTS = {'pelvis':'root', 'spine':'pelvis', 'head':'spine', 'hair':'head'}
# The face. The mouth hangs from the upper lip and opens by its height; the lip bone makes it round or wide.
for name, parent, at in [('jaw','head',(0,.85,.05)), ('lip','head',(0,.857,.19)), ('mouth','lip',(0,.857,.19))]:
    REST[name], PARENTS[name] = vec(at), parent
# Everybody else keeps the mouth shut at rest.
SMILERS = set()
SHUT = .04
for side, s in [('L',1),('R',-1)]:
    for name, parent, at in [('eye','head',(.092*s,.944,.19)), ('pupil','eye',(.089*s,.94,.195)), ('brow','head',(.1*s,1.026,.18)), ('arm','spine',(.185*s,.728,0)),
                             ('forearm','arm',(.282*s,.59,.012)), ('hand','forearm',(.35*s,.436,.03)),
                             ('thigh','pelvis',(.1*s,.39,0)), ('shin','thigh',(.112*s,.226,.015)),
                             ('foot','shin',(.118*s,.067,0))]:
        REST[f'{name}.{side}'] = vec(at)
        PARENTS[f'{name}.{side}'] = parent if parent in ('head','spine','pelvis') else f'{parent}.{side}'
REST['spin'] = vec((-.35,.8,.075))
PARENTS['spin'] = 'hand.R'


def rgb(value):
    c = np.array(list(bytes.fromhex(value)))/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


def ease(a, b, x):
    t = min(1, max(0, (x-a)/(b-a)))
    return t*t*(3-2*t)


def curve(points, count):
    """Catmull-Rom resampling. Rows may hold any number of values."""
    p = [np.array(v, dtype=float) for v in points]
    p = [2*p[0]-p[1], *p, 2*p[-1]-p[-2]]
    out = []
    for i in range(count):
        x = i/(count-1)*(len(p)-3)
        k = min(int(x), len(p)-4)
        t = x-k
        a, b, c, d = p[k:k+4]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out


def bulge(value, power):
    return (1 if value >= 0 else -1)*abs(value)**(2/power)


class Person:
    def __init__(self, name, skin, body, head=(1,1), puff=0.):
        self.name = name
        self.skin = rgb(skin)
        self.lips = rgb('a8453d')*.75+self.skin*.25
        self.blush = rgb('ff7f66')*.55+self.skin*.45
        self.verts, self.colors, self.weights, self.flow = [], [], [], []
        self.faces, self.loops = [], []
        self.body = [np.array(row, dtype=float) for row in body]
        self.skull = [(.772,0,0,.05),(.779,.082,.078,.042),(.802,.15+puff*.5,.137,.034),
                      (.845,.202+puff,.176,.024),(.9,.226+puff*.8,.194,.016),(.96,.231,.199,.01),
                      (1.03,.224,.196,.004),(1.09,.202,.18,-.002),(1.14,.158,.143,-.006),
                      (1.172,.092,.085,-.008),(1.182,0,0,-.008)]
        self.skull = [(y,w*head[0],d*head[1],z) for y,w,d,z in self.skull]

    # --- mesh assembly -------------------------------------------------
    def add(self, points, faces, color, weight, cell=PLAIN, uv=None, flutter=0., metal=0., shade=0.):
        start = len(self.verts)
        points = [vec(p) for p in points]
        low = min(p.y for p in points)
        high = max(p.y for p in points)
        for i, p in enumerate(points):
            tint = color(i,p) if callable(color) else color
            # A little baked occlusion towards the lower edge keeps large cloth areas lively.
            self.colors.append(tint*(1-shade*(1-(p.y-low)/max(.001,high-low))))
            self.weights.append(weight(p) if callable(weight) else {weight:1.})
            self.flow.append((flutter(i,p) if callable(flutter) else flutter, metal))
            self.verts.append(p)
        for f, face in enumerate(faces):
            self.faces.append(tuple(start+i for i in face))
            for k in range(len(face)):
                u,v = uv[f][k] if uv else (.5,.5)
                self.loops.append(((cell%4+.03+.94*u)/4, (cell//4+.03+.94*v)/2))

    def grid(self, rings, color, weight, cell=PLAIN, closed=True, caps=(False,False), flutter=0., **kw):
        n, m = len(rings[0]), len(rings)
        cols = n if closed else n-1
        faces, uv = [], []
        for j in range(m-1):
            for i in range(cols):
                a, b = j*n+i, j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
                uv.append([((i+x)/cols,(j+y)/(m-1)) for x,y in ((0,0),(1,0),(1,1),(0,1))])
        for cap, row in zip(caps,(0,m-1)):
            if cap:
                faces.append(tuple(row*n+i for i in range(n)))
                uv.append([(.5,.5)]*n)
        wave = (lambda i,p: flutter((i//n)/(m-1),p)) if callable(flutter) else flutter
        tint = (lambda i,p: color(i//n,i%n,p)) if callable(color) else color
        self.add([p for ring in rings for p in ring], faces, tint, weight, cell, uv, wave, **kw)

    def lathe(self, rows, color, weight, n=20, power=2., count=0, **kw):
        """Rows are y, half width, half depth and optional z/x shift."""
        n = max(6,round(n*DETAIL))
        if count:
            rows = curve(rows, count)
        rings = []
        for y,w,d,*shift in rows:
            z, x = [*shift,0,0][:2]
            rings.append([(x+max(0,w)*bulge(sin(tau*i/n),power), y, z+max(0,d)*bulge(-cos(tau*i/n),power))
                          for i in range(n)])
        self.grid(rings, color, weight, **kw)

    def oval(self, at, radii, color, weight, n=10, cuts=6, **kw):
        cuts = max(3,round(cuts*.8))
        rows = [(at[1]+radii[1]*sin(pi*(j/cuts-.5)), radii[0]*cos(pi*(j/cuts-.5)),
                 radii[2]*cos(pi*(j/cuts-.5)), at[2], at[0]) for j in range(cuts+1)]
        self.lathe(rows, color, weight, n, **kw)

    def tube(self, points, radii, color, weight, n=8, count=0, flat=1., axis=(0,0,1), droop=0., **kw):
        """A tapered sweep. flat squashes one radius; droop lets a sleeve hang below its arm."""
        n = max(4,round(n*DETAIL))
        if count:
            count = max(len(points),round(count*DETAIL))
            rows = curve([(*p,r) for p,r in zip(points,radii,strict=True)], count)
            points, radii = [r[:3] for r in rows], [max(0,r[3]) for r in rows]
        path, axis, rings = [vec(p) for p in points], vec(axis), []
        for i,(p,r) in enumerate(zip(path,radii,strict=True)):
            t = (path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            if abs(axis.dot(t)) > .97:
                axis = t.orthogonal()
            side = t.cross(axis).normalized()
            axis = side.cross(t).normalized()
            ring = []
            for k in range(n):
                q = side*cos(tau*k/n)*r + axis*sin(tau*k/n)*r*flat
                if droop:
                    q.y -= droop*(i/(len(path)-1))**2*max(0,-q.y)/max(r,.001)
                ring.append(p+q)
            rings.append(ring)
        self.grid(rings, color, weight, caps=(radii[0]>0,radii[-1]>0), **kw)

    def ribbon(self, points, widths, color, weight, across=(1,0,0), flutter=.8, count=9, cell=WEAVE, twist=None, **kw):
        rows = curve([(*p,w) for p,w in zip(points,widths,strict=True)], count)
        # twist turns the width axis along the ribbon, so a trailing end shows its face.
        side = lambda i: vec(across).lerp(vec(twist or across),i/(count-1)).normalized()
        rings = [[vec(r[:3])+side(i)*(k*max(.002,r[3])) for k in (-1,-.33,.33,1)] for i,r in enumerate(rows)]
        self.grid(rings, color, weight, cell, closed=False,
                  flutter=lambda v,p: flutter*v**1.2, **kw)

    # --- body ------------------------------------------------------------
    def row(self, y):
        ys = [r[0] for r in self.body]
        rows = curve(self.body, 60)
        return [np.interp(y,[r[0] for r in rows],[r[k] for r in rows]) for k in (1,2,3)] if ys else None

    def chest(self, x, y, off=0.):
        w,d,z = self.row(y)
        k = min(.98,abs(x)/w)
        return vec((x, y, z+d*(1-k**2.3)**(1/2.3)+off))

    def torso(self, p):
        """Robe weights glide from chest to hips, then share the hem between both legs."""
        up = ease(.42,.58,p.y)
        leg = .62*ease(.4,.2,p.y)
        side = ease(-.13,.13,p.x)
        return {'spine':up, 'pelvis':(1-up)*(1-leg), 'thigh.L':(1-up)*leg*side, 'thigh.R':(1-up)*leg*(1-side)}

    def robe(self, color, cell=WEAVE, folds=.012, hem=.35, n=28, count=15, trim=None, top=None):
        rows = curve(self.body, count)
        bottom, waist = rows[0][0], .44
        def ring(y,w,d,z,off=0.):
            k = max(0,(waist-y)/(waist-bottom))
            out = []
            for i in range(n):
                a = tau*i/n
                f = 1+folds/.2*k*cos(8*a+.5)
                out.append(((w*f+off)*bulge(sin(a),2.3), y, z+(d*f+off)*bulge(-cos(a),2.3)))
            return out
        sway = lambda v,p: hem*max(0,(waist-.06-p.y)/(waist-bottom))**1.3
        self.grid([ring(*r) for r in rows], color, self.torso, cell, flutter=sway, shade=.18)
        if trim is not None:
            y0 = bottom
            edge = [ring(y,*[np.interp(y,[r[0] for r in rows],[r[k] for r in rows]) for k in (1,2,3)],off)
                    for y,off in [(y0,-.012),(y0-.008,.012),(y0+.03,.014),(y0+.036,.0)]]
            self.grid(edge, trim, self.torso, metal=.25, flutter=sway)

    def wrap(self, y0, y1, off, color, n=28, **kw):
        """A rounded belt or trim that follows the body."""
        rows = []
        for y,o in [(y0,-.004),(y0+.004,off*.8),((y0+y1)/2,off),(y1-.004,off*.8),(y1,-.004)]:
            w,d,z = self.row(y)
            rows.append((y,w+o,d+o,z))
        self.lathe(rows, color, self.torso, n, 2.3, **kw)

    def band(self, path, width, color, off=.008, count=9, weight=None, **kw):
        """Flat trim laid on the chest. Path gives x,y in front view."""
        path = curve(path, count)
        rings = []
        for i,(x,y) in enumerate(path):
            dx,dy = path[min(i+1,count-1)]-path[max(0,i-1)]
            length = max(1e-6,(dx*dx+dy*dy)**.5)
            nx,ny = -dy/length*width, dx/length*width
            rings.append([self.chest(x+nx*k,y+ny*k,o) for k,o in [(-1,-.003),(-.8,off),(0,off*1.2),(.8,off),(1,-.003)]])
        self.grid(rings, color, weight or self.torso, closed=False, **kw)

    def collar(self, inner, trim, y=.545):
        """Crossed robe collar: the wearer's left side lies on top."""
        self.band([(-.078,.768),(-.055,.7),(.0,.628),(.062,y+.02)], .024, inner, .006)
        for s,off in [(-1,.009),(1,.014)]:
            self.band([(s*.092,.77),(s*.068,.695),(-s*.004,.61),(-s*.078,y)], .021, trim, off, metal=.1)

    def arm_weight(self, side, p):
        """Bend smoothly at shoulder and elbow, measured along the resting arm."""
        a,e = REST['arm.'+side], REST['forearm.'+side]
        t = (p-a).dot((e-a).normalized())/(e-a).length
        shoulder = ease(-.35,.3,t)
        fore = ease(.72,1.28,t)
        return {'spine':1-shoulder, 'arm.'+side:shoulder*(1-fore), 'forearm.'+side:shoulder*fore}

    def sleeve(self, side, color, trim, cell=WEAVE, wide=.07, droop=0., bare=False, inner=None, puff=.074):
        s = 1 if side == 'L' else -1
        a,e,h = (REST[k+side] for k in ('arm.','forearm.','hand.'))
        weight = lambda p: self.arm_weight(side,p)
        start = vec((s*.095,.735,-.002))
        if bare:
            end = e.lerp(h,.12)
            self.tube([start,a,a.lerp(e,.55),end],[.058,puff,puff*.98,puff*.9],color,weight,14,8,cell=cell)
            self.tube([a.lerp(e,.86),e.lerp(h,.16)],[puff*.98,puff*.95],trim,weight,14,4)
            self.tube([a.lerp(e,.8),e,e.lerp(h,.5),h],[.047,.046,.043,.034],self.skin,weight,12,7)
            return
        end = e.lerp(h,.86)
        flap = lambda v,p: .3*droop/.1*ease(.62,1.,v)
        self.tube([start,a,a.lerp(e,.5),e,e.lerp(h,.45),end],[.058,puff,puff*.95,puff*.93,(puff+wide)/2,wide],
                  color,weight,16,13,cell=cell,droop=droop,flutter=flap)
        lip = droop*.95
        self.tube([e.lerp(h,.74),e.lerp(h,.92)],[wide*.97,wide*1.06],trim,weight,16,3,droop=lip,metal=.2,
                  flutter=lambda v,p:.3*droop/.1)
        if inner is not None:
            self.tube([e.lerp(h,.6),e.lerp(h,.98)],[wide*.6,wide*.7],inner,weight,12,3)

    def hand(self, side, fist=False):
        s = 1 if side == 'L' else -1
        w, e = REST['hand.'+side], REST['forearm.'+side]
        bone = 'hand.'+side
        if fist:
            # Fingers close around a vertical grip in front of the palm.
            self.oval(w+vec((0,0,.012)),(.042,.044,.043),self.skin,bone,12,7)
            for i in range(4):
                y = .027-.018*i
                self.tube([w+vec((s*.03,y,.03)),w+vec((s*.012,y,.062)),w+vec((-s*.022,y,.054))],
                          [.012,.0135,.009],self.skin,bone,7,5)
            self.tube([w+vec((-s*.03,.024,.012)),w+vec((-s*.034,.036,.045)),w+vec((-s*.006,.041,.062))],
                      [.017,.014,.009],self.skin,bone,7,5)
            return
        d = (w-e).normalized()
        self.tube([w-d*.03,w+d*.012,w+d*.045,w+d*.075,w+d*.092],[.032,.041,.043,.032,0],self.skin,bone,12,8,flat=.72)
        self.tube([w+vec((-s*.022,-.002,.018)),w+vec((-s*.044,-.02,.036)),w+vec((-s*.043,-.044,.044))],
                  [.018,.015,.006],self.skin,bone,8,5)

    def legs(self, cloth, boot, sole, trim=None, bare=False, big=1., top=.05):
        for side,s in [('L',1),('R',-1)]:
            hip,knee,foot = (REST[k+side] for k in ('thigh.','shin.','foot.'))
            def weight(p, side=side, hip=hip, knee=knee, foot=foot):
                k = ease(knee.y+.05,knee.y-.05,p.y)
                f = ease(foot.y+.075,foot.y+.02,p.y)
                return {'thigh.'+side:1-k,'shin.'+side:k*(1-f),'foot.'+side:k*f}
            if bare:
                self.tube([hip+vec((0,.05,0)),hip.lerp(knee,.6),knee.lerp(foot,.25)],[.088,.093,.086],cloth,weight,12,7,cell=WEAVE)
                self.tube([knee,knee.lerp(foot,.55),foot+vec((0,.01,0))],[.058,.052,.04],self.skin,weight,10,6)
            else:
                self.tube([hip+vec((0,top,0)),hip.lerp(knee,.6),knee,knee.lerp(foot,.7),foot],[.09,.09,.08,.07,.06],cloth,weight,12,9,cell=WEAVE)
            x = foot.x
            # Rounded cloth boot in one surface, heel to raised toe.
            rows = []
            for y,w,d,z in [(.004,.058,.092,.03),(.012,.073,.112,.032),(.04,.076,.116,.034),(.07,.07,.1,.026),
                            (.1,.061,.073,.006),(.135,.06,.062,-.002),(.158,.064,.064,-.002)]:
                rows.append((y,w*big,d*big,z*big,x))
            if not bare:
                # The shaft stays outside the trouser leg tucked into it.
                rows[4:] = [(y,w*big,d*big,-.002,x) for y,w,d in [(.1,.076,.08),(.135,.079,.08),(.158,.081,.081)]]
            self.lathe(rows[:5] if bare else rows,boot,weight,16,2.2,caps=(True,False),shade=.15)
            self.lathe([(.002,.066*big,.104*big,.032,x),(.004,.079*big,.121*big,.033,x),(.022,.08*big,.122*big,.033,x),
                        (.026,.07*big,.11*big,.033,x)],sole,'foot.'+side,16,2.2)
            if trim is not None and not bare:
                self.lathe([(.143,.075*big,.075*big,-.002,x),(.146,.086*big,.086*big,-.002,x),(.162,.086*big,.086*big,-.002,x),
                            (.165,.07*big,.07*big,-.002,x)],trim,weight,14,metal=.4)

    # --- head --------------------------------------------------------------
    def level(self, y):
        rows = curve(self.skull, 80)
        return [float(np.interp(y,[r[0] for r in rows],[max(0,r[k]) if k<3 else r[k] for r in rows])) for k in (1,2,3)]

    def face(self, x, y, off=0.):
        w,d,z = self.level(y)
        k = min(.97,abs(x)/max(w,.001))
        return vec((x,y,z+d*(1-k**2.25)**(1/2.25)+off))

    def scalp(self, a, y, off=0.):
        """Point on the skull. a = 0 is the face, growing towards the wearer's left."""
        w,d,z = self.level(y)
        dome = ease(1.05,1.18,y)
        r = off*(1-.55*dome)
        return vec(((w+r)*bulge(sin(a),2.25), y+off*dome, z+(d+r)*bulge(cos(a),2.25)))

    def patch(self, x, y, rx, ry, color, bone='head', off=.002, dome=.002, n=14, tilt=0.):
        """A smooth oval painted onto the curve of the face."""
        points = [self.face(x,y,off+dome)]
        for r in (.6,1.):
            for i in range(n):
                a = tau*i/n
                u,v = rx*r*cos(a), ry*r*sin(a)
                points.append(self.face(x+u*cos(tilt)-v*sin(tilt), y+u*sin(tilt)+v*cos(tilt), off+dome*(1-r*r)))
        faces = [(0,1+i,1+(i+1)%n) for i in range(n)]
        faces += [(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)]
        self.add(points,faces,color,bone)

    def line(self, path, widths, color, bone='head', off=.003, count=8, n=6):
        self.tube([self.face(x,y,off) for x,y in curve(path,count)],[max(0,w[0]) for w in curve([(w,) for w in widths],count)],
                  color,bone,n)

    def head(self, iris='6b3f24', brow='2a1a18', brow_tilt=0., brow_size=1., lash=False, smile=1., open_mouth=False,
             eye=1., nose=1., narrow=0., out=0.):
        rows = curve(self.skull, 16)
        rings = [[self.scalp(tau*i/24+pi,r[0]) for i in range(24)] for r in rows]
        self.grid(rings, self.skin, 'head')
        # Neck joins the skull inside the collar.
        self.lathe([(.7,.07,.062,0),(.75,.064,.06,0),(.81,.07,.066,.01)],self.skin,
                   lambda p:{'spine':1-ease(.74,.8,p.y),'head':ease(.74,.8,p.y)},14)
        ink = rgb('20131a')
        for side,s in [('L',1),('R',-1)]:
            x,y = .092*s,.944
            b = 'eye.'+side
            h = .05*eye*(1-narrow)
            self.patch(x,y,.038*eye,h,rgb('fffdf6'),b,.0015,.002)
            self.patch(x-s*.003,y-.002,.03*eye,h*.86,rgb(iris)*.5,'pupil.'+side,.004,.0015)
            self.patch(x-s*.003,y-.013*eye,.024*eye,h*.52,rgb(iris)*1.7,'pupil.'+side,.0058,.001,12)
            self.patch(x-s*.003,y+.002,.016*eye,h*.5,ink,'pupil.'+side,.0072,.001,12)
            self.patch(x-s*.003+.01,y+.019*eye*(1-narrow),.0095*eye,.012*eye,rgb('ffffff'),'pupil.'+side,.0095,.001,10)
            self.patch(x-s*.003-.009,y-.021*eye*(1-narrow),.005*eye,.006*eye,rgb('ffffff'),'pupil.'+side,.009,.001,8)
            # Upper lid is the single strong stroke that frames each eye.
            lid = [(x-s*.041*eye,y+h*.42),(x-s*.026*eye,y+h*.88),(x,y+h*1.07),(x+s*.027*eye,y+h*.87),
                   (x+s*.044*eye,y+h*.36)]
            if lash:
                lid += [(x+s*.056*eye,y+h*.42)]
            self.line(lid,[.002,.0055,.007,.0075,.005]+([.001] if lash else []),ink,b,.005)
            t = brow_tilt
            self.line([(x-s*.036,y+.069-t*.018),(x-s*.012,y+.084-t*.006),(x+s*.02,y+.085+t*.008),(x+s*.045,y+.071+t*.014)],
                      [.003*brow_size,.0105*brow_size,.0095*brow_size,.001],rgb(brow),'brow.'+side,.004)
            self.patch(s*.139,.873,.03,.018,self.blush,'head',.0015,.001,12)
            # Ear with a softly folded shell.
            w,d,z = self.level(.94)
            self.oval((s*(w+.012),.937,z-.004),(.025,.045,.032),self.skin,'head',12,7)
            self.oval((s*(w+.026),.94,z+.004),(.013,.026,.018),self.blush,'head',8,5)
        self.oval(self.face(0,.905,.006),(.019*nose,.015*nose,.017*nose),self.skin*.97+self.blush*.03,'head',10,6)
        self.mouth(smile,open_mouth,out)

    def mouth(self, smile=1., open_mouth=False, out=0.):
        # One mouth for all: dark inside, teeth above, tongue below, hung from the line of the upper lip.
        y = .851 if open_mouth else .853
        if open_mouth:
            SMILERS.add(self.name)
            edge = [(-.04,y+.014),(-.02,y+.006),(0,y+.004),(.02,y+.006),(.04,y+.014)]
            self.line(edge,[.001,.003,.0035,.003,.001],self.lips*.6,'lip',.003+out)
        else:
            edge = [(-.032,y+.008*smile),(-.014,y-.001*smile),(0,y-.0035*smile),(.014,y-.001*smile),(.032,y+.008*smile)]
            self.line(edge,[.001,.0036,.0042,.0036,.001],self.lips*.62,'lip',.003+out)
        upper = curve(edge,11)
        def inside(k, wide, off):
            """A row across the open mouth: k runs from the upper lip to the lower."""
            return [self.face(x*wide,q-.03*k*max(0,1-(x/.041)**2)**.5,off+out) for x,q in upper]
        for color,rows,wide,off in [(rgb('6a1f22'),(0,.35,.7,1),.9,.0035),(rgb('fffaf0'),(.05,.26),.74,.0048),(rgb('ff8a7a'),(.6,.78,.95),.5,.0052)]:
            self.grid([inside(k,wide,off) for k in rows],color,'mouth',closed=False)

    def cap(self, color, limit, off=.02, cell=HAIR, n=24, count=8, top=1.182, **kw):
        """Hair or cloth fitted over the skull, with a rolled edge at limit(angle)."""
        rings = []
        for j in range(count):
            t = j/(count-1)
            ring = []
            for i in range(n):
                a = tau*i/n+pi
                a = a-tau if a > pi else a
                lo = limit(a)
                y = lo+(top-lo)*sin(max(0,(j-1)/(count-2))*pi/2)
                ring.append(self.scalp(a,y,-.004 if j == 0 else off))
            rings.append(ring)
        self.grid(rings,color,'head',cell,caps=(False,True),**kw)

    # --- finishing -----------------------------------------------------------
    def finish(self, rig, material, scene, limit=9000):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([TO_BLENDER @ v for v in self.verts],[],self.faces)
        mesh.materials.append(material)
        uv = mesh.uv_layers.new(name='Pattern')
        uv.data.foreach_set('uv',np.array(self.loops).ravel())
        flow = mesh.uv_layers.new(name='Flow')
        flow.data.foreach_set('uv',np.array([(self.flow[l.vertex_index][0],1-self.flow[l.vertex_index][1]) for l in mesh.loops]).ravel())
        tint = mesh.color_attributes.new('Color','FLOAT_COLOR','POINT')
        tint.data.foreach_set('color',np.array([[*np.clip(c,0,1),1] for c in self.colors],dtype=np.float32).ravel())
        obj = bpy.data.objects.new(self.name,mesh)
        scene.collection.objects.link(obj)
        for bone in REST:
            obj.vertex_groups.new(name=bone)
        for i,groups in enumerate(self.weights):
            groups = {k:v for k,v in groups.items() if v > .004}
            total = sum(groups.values())
            assert len(groups) <= 4, (self.name, groups)
            for bone,w in groups.items():
                obj.vertex_groups[bone].add([i],w/total,'REPLACE')
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        mesh.polygons.foreach_set('use_smooth',[len(p.vertices) <= 4 for p in mesh.polygons])
        obj.parent = rig
        obj.modifiers.new('Skin','ARMATURE').object = rig
        mesh.calc_loop_triangles()
        count = len(mesh.loop_triangles)
        print(self.name,count,'triangles')
        assert count <= limit, self.name
        return obj


def leaf(p, root, way, long, r, normal, mane, tip, k=1., bone='head', lift=.3, flat=.42, flick=.5, n=10, count=9):
    """One broad pointed lock, like the petal of an artichoke. normal is the side that faces out."""
    root, way, normal = vec(root), vec(way).normalized(), vec(normal).normalized()
    # The point flicks away from the head a little.
    path = [root,root+way*(long*.3)+normal*(r*lift),root+way*(long*.64)+normal*(r*lift*1.1),root+way*long+normal*(r*flick)]
    sides = max(4,round(n*DETAIL))
    def tint(j, i, q):
        out = sin(tau*i/sides)
        return (mane+(tip-mane)*max(0,out)*.5*ease(0,2,j))*k*(.62+.38*ease(-.9,.5,out))
    p.tube(path,[r*.7,r,r*.66,0],tint,bone,n,count,flat=flat,axis=normal)


def lock(p, points, normal, mane, tip, tone=1., flat=.55, steps=10, bone='head',
         section=((-1,0),(-.68,.67),(-.25,1),(.22,.92),(.68,.68),(1,0),(.55,-.7),(-.55,-.7)), light=(.72,.92,1.08,1.,.95,.72,.7,.7), **kw):
    """One thick swept strand of hair. Rows are x, y, z and half width."""
    # Transport the width across the sweep. A sharper ridge on the lit face breaks up the oval.
    rows = curve(points, steps)
    path = [vec(row[:3]) for row in rows]
    axis, rings = vec(normal), []
    tints = []
    for j,(center,row) in enumerate(zip(path,rows)):
        t = j/(steps-1)
        tangent = (path[min(j+1,steps-1)]-path[max(0,j-1)]).normalized()
        side = tangent.cross(axis).normalized()
        axis = side.cross(tangent).normalized()
        r = max(0.,float(row[3]))
        rings.append([center + r*(side*x+axis*(flat*y)) for x,y in section])
        shade = ease(.03,.67,t)
        base = mane*(1-shade)+tip*shade
        tints.append([tone*base*k for k in light])
    p.grid(rings,lambda j,i,q:tints[j][i],bone,caps=(True,False),**kw)


def shape(p, points, middle, tint, bone, off, dome=.002):
    """A painted outline that follows the curve of the face."""
    n = len(points)
    rings = [p.face(*middle,off+dome)]
    for k in (.55,1.):
        rings += [p.face(middle[0]+(x-middle[0])*k,middle[1]+(y-middle[1])*k,off+dome*(1-k*k)) for x,y in points]
    p.add(rings,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],tint,bone)


def drape(p, left, right, top, low, off):
    """A cloth surface round the waist: u runs from one edge to the other, v from the belt to the hem."""
    def at(u, v, out=0.):
        y = top+(low(u)-top)*v
        w,d,z = p.row(y)
        a = left(v)+(right(v)-left(v))*u
        o = off(v)+out
        return vec(((w+o)*sin(a),y,z+(d+o)*cos(a)))
    return at


def fist(p, side, s, palm=None, finger=None):
    """Fingers wrapped round a shaft that runs along X. A glove brings its own colours."""
    palm, finger = (p.skin if c is None else c for c in (palm,finger))
    c, bone = REST['hand.'+side], 'hand.'+side
    p.oval(c+vec((0,.008,-.006)),(.062,.055,.052),palm,bone,14,8)
    for i in range(4):
        x = (i-1.5)*.0285
        ring = [c+vec((x,.056*cos(b),.002+.058*sin(b))) for b in (-.3,.45,1.15,1.9,2.6)]
        p.tube(ring,[.015,.0185,.0185,.017,.012],finger,bone,8,7)
    p.tube([c+vec((-s*.03,.036,-.03)),c+vec((-s*.052,.052,.012)),c+vec((-s*.05,.034,.052))],[.02,.02,.014],finger,bone,8,6)


def patterns(swap=None):
    """Original pale patterns, multiplied by vertex colour in the game. swap replaces cells by index."""
    size = 256
    v,u = np.indices((size,size))/size
    rng = np.random.default_rng(88)
    cells = [np.ones((size,size)) for _ in range(8)]
    cells[WEAVE] = .93+.035*np.sin(u*tau*56)*np.sin(v*tau*56)+.035*np.sin(u*tau*7+.8*np.sin(v*tau))
    cloud = np.full((size,size),.86)
    for cy in range(4):
        for cx in range(4):
            x,y = (u*4-cx-.5-.0)*2, (v*4-cy-.5)*2
            r,a = np.hypot(x,y), np.arctan2(y,x)
            spiral = np.abs(((r*4.2-a/tau*(1 if (cx+cy)%2 else -1))%1)-.5)
            cloud = np.where((r<.8)&(spiral<.17),1.,cloud)
    cells[CLOUD] = cloud
    cells[STRAW] = .82+.13*np.sign(np.sin(u*tau*32))*np.sign(np.sin(v*tau*16))+.05*np.sin(v*tau*16)
    cells[HAIR] = .84+.1*np.sin(u*tau*26+np.sin(v*7))+.06*np.sin(u*tau*61)
    col = (u*10+.5*(np.floor(v*8)%2))%1-.5
    row = v*8%1
    cells[SCALE] = np.where(row < .1+1.5*col**2,.5,.82+.18*row)
    cells[CHECK] = .8+.1*(np.sin(u*tau*12)>0)+.1*(np.sin(v*tau*12)>0)
    cells[WOOD] = .86+.08*np.sin(v*tau*10+1.5*np.sin(u*tau*2))+.05*np.sin(v*tau*37)
    atlas = np.ones((size*2,size*4,4),dtype=np.float32)
    for i,cell in enumerate(cells):
        cell = (swap or {}).get(i,cell)
        tile = np.clip(cell+rng.normal(0,.008,cell.shape),0,1)
        atlas[i//4*size:(i//4+1)*size, i%4*size:(i%4+1)*size,:3] = tile[...,None]
    image = bpy.data.images.new('TownPatterns',width=size*4,height=size*2,alpha=False)
    image.pixels.foreach_set(atlas.ravel())
    image.update()
    image.pack()
    mat = bpy.data.materials.new('Townsfolk')
    mat.use_backface_culling = False
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = .82
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tint = tree.nodes.new('ShaderNodeVertexColor')
    tint.layer_name = 'Color'
    blend = tree.nodes.new('ShaderNodeMix')
    blend.data_type, blend.blend_type = 'RGBA','MULTIPLY'
    blend.inputs['Factor'].default_value = 1
    tree.links.new(tex.outputs['Color'],blend.inputs['A'])
    tree.links.new(tint.outputs['Color'],blend.inputs['B'])
    tree.links.new(blend.outputs['Result'],bsdf.inputs['Base Color'])
    return mat


def armature(scene):
    data = bpy.data.armatures.new('Townsfolk')
    rig = bpy.data.objects.new('Townsfolk',data)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,at in REST.items():
        bone = data.edit_bones.new(name)
        bone.head = TO_BLENDER @ at
        bone.tail = bone.head+vec((0,0,.058))
        if name in PARENTS:
            bone.parent = data.edit_bones[PARENTS[name]]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def solve(phase, walk=False, lean=0., turn=0., nod=0., look=0., tilt=0., bob=.004, blink=0., hands=None, spin=0.,
          gait='Stroll', low=0., stance=0.):
    """Whole-body pose. hands maps L/R to (target, grip rotation or None). stance puts the left foot forward."""
    breath = sin(phase)
    if walk:
        low = -.02+.011*cos(2*phase-.4)
        pelvis = frame(REST['pelvis'],8*breath,offset=(.017*cos(phase),low,0))
        spine = pelvis @ frame(REST['spine'],-13*breath+turn,2.5+lean+cos(2*phase),-1.8*cos(phase))
    else:
        pelvis = frame(REST['pelvis'],turn*.3,offset=(.006*sin(phase),-.006+low,0))
        spine = pelvis @ frame(REST['spine'],turn*.7,lean,.6*breath,(0,bob*breath,0))
    head = spine @ frame(REST['head'],look-(turn*.6 if not walk else -5*breath),nod-lean*.6+.8*breath,tilt)
    result = {'root':Matrix.Identity(4),'pelvis':pelvis,'spine':spine,'head':head,
              'hair':head @ frame(REST['hair'],3*sin(phase-.9),(5 if walk else 2)*sin((2 if walk else 1)*phase-1.1))}
    for s,side in [(1,'L'),(-1,'R')]:
        eye = 'eye.'+side
        result[eye] = (head @ Matrix.Translation(REST[eye]) @ Matrix.Diagonal((1,max(.09,1-blink),1,1))
                       @ Matrix.Translation(-REST[eye]))
        a,e,h = (f'{k}.{side}' for k in ('arm','forearm','hand'))
        if hands and side in hands:
            target, grip = hands[side]
        else:
            swing = (sin(phase)*-s if walk else 0)
            target, grip = vec((s*(.325 if walk else .33),.44+.02*abs(swing),.05+.14*swing)), None
        target = spine @ vec(target)
        shoulder = spine @ REST[a]
        shoulder.y += min(.03,max(0,target.y-shoulder.y)*.25)
        limit = .168*2*1.04
        if (target-shoulder).length > limit:
            target = shoulder+(target-shoulder).normalized()*limit
        elbow = bend(shoulder,target,.169,spine.to_3x3() @ vec((s*.8,-.75,-.35)))
        result[a] = reach(REST[a],REST[e],shoulder,elbow)
        result[e] = reach(REST[e],REST[h],elbow,target)
        if grip is None:
            result[h] = result[e]
        else:
            result[h] = Matrix.Translation(target) @ spine.to_3x3().to_4x4() @ grip @ Matrix.Translation(-REST[h])
        thigh,shin,boot = (f'{k}.{side}' for k in ('thigh','shin','foot'))
        foot,pitch = REST[boot].copy(),0.
        if walk:
            travel,lift,pitch = step(phase/tau+(0 if s == 1 else .5),gait)
            foot.z += travel
            foot.y += lift
            foot.x -= s*.02
        else:
            foot.z += s*stance
        hip = pelvis @ REST[thigh]
        knee = bend(hip,foot,.1655,vec((.15*s,0,1)))
        result[thigh] = reach(REST[thigh],REST[shin],hip,knee,uniform=True)
        result[shin] = reach(REST[shin],REST[boot],knee,foot,uniform=True)
        result[boot] = frame(REST[boot],0,pitch,0,foot-REST[boot])
    result['spin'] = result['hand.R'] @ frame(REST['spin'],0,0,spin)
    return result


def bake(rig, clips):
    """clips maps an action name to (frames, pose function over 0..1)."""
    rig.animation_data_create()
    inverse = TO_BLENDER.inverted()
    rest = {bone.name:bone.matrix_local.copy() for bone in rig.data.bones}
    for name,(length,pose) in clips.items():
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        rig.animation_data.action = action
        previous = {}
        for t in range(length+1):
            transforms = pose(t/length)
            head = transforms['head']
            # A horse has no face bones.
            if 'jaw' in rest:
                for part in ('jaw','lip','brow.L','brow.R'):
                    transforms[part] = head
                transforms['mouth'] = head if name.split('_')[0] in SMILERS else head @ squash(REST['mouth'],SHUT)
                for side in 'LR':
                    transforms['pupil.'+side] = transforms['eye.'+side]
            for bone in rig.pose.bones:
                key = bone.name
                delta = transforms[key]
                if bone.parent:
                    delta = transforms[bone.parent.name].inverted() @ delta
                bone.matrix_basis = rest[key].inverted() @ TO_BLENDER @ delta @ inverse @ rest[key]
                quat = bone.rotation_quaternion
                if key in previous and quat.dot(previous[key]) < 0:
                    quat.negate()
                previous[key] = quat.copy()
                for path in ('location','rotation_quaternion','scale'):
                    bone.keyframe_insert(data_path=path,frame=t+1,group=key)
