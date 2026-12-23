"""Build Zhang Fei, his serpent spear and his own fighting moves on Guan Yu's skeleton.
blender -b --factory-startup --python-exit-code 1 -P art/zhang_fei.py
He is sculpted with the townsfolk tools: smooth weights, vertex colours and their pattern atlas.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import motions
import townsfolk_kit as kit
from townsfolk_kit import HAIR, PLAIN, WEAVE, Person, curve, ease, patterns, rgb

# A big head on broad shoulders: everything above the neck is grown by GROW.
GROW, CHIN = 1.13, vec((0,.79,0))
big = lambda p:CHIN+(vec(p)-CHIN)*GROW+vec((0,.015,0))
# Weapon points along the shaft, measured from the grip: butt, blade root, the higher horn of the fork.
BUTT, ROOT, HORN = -.8, .74, (1.5,.1)
REST = motions.REST
REST['head'], REST['beard'], REST['scarf'] = big((0,.8,0)), big((0,.83,.14)), big((0,1.25,-.02))
REST['jaw'], REST['lip'], REST['mouth'] = big((0,.83,.05)), big((0,.897,.2)), big((0,.897,.2))
# He glares and grins at rest.
motions.CALM.update(mouth=1.,eye=1.)
for side,s in [('L',1),('R',-1)]:
    REST['eye.'+side] = big((.083*s,.981,.18))
    REST['pupil.'+side] = big((.076*s,.978,.19))
    REST['brow.'+side] = big((.09*s,1.03,.19))
    REST['arm.'+side] = vec((.246*s,.752,.004))
    REST['forearm.'+side] = vec((.368*s,.585,.024))
REST['edge'] = REST['pole']+vec((*HORN,0))
REST['heel'] = REST['pole']+vec((ROOT,0,0))
motions.BLADE_LIMITS = ((BUTT,0,0),(.7,-.255,0),(.7,.255,0),(1.1,-.12,0),(1.1,.12,0),(1.4,-.12,0),(*HORN,0))
kit.REST.clear(); kit.REST.update(REST)
kit.PARENTS.clear(); kit.PARENTS.update(motions.PARENTS)

READY = motions.READY
THRUST = (-3,.585,-82,12,-.075,-9,.09,.09)
HIGH = (50,.68,60,-9,-.02,3,.074)
motions.ACTIONS |= {
    # A lunging thrust, a backhand sweep, an overhead smash.
    'Attack': [(0,*READY),(6,6,.6,-46,-5,-.06,-14,-.13,-.04),(10,0,.605,-80,13,-.085,-10,.17,.11),
               (12,-1,.6,-83,14,-.085,-9,.17,.12),(14,*THRUST),(22,*READY)],
    'ReturnSlash': [(0,*THRUST),(4,-8,.5,-88,14,-.09,-6,-.05,.05),(9,3,.56,-14,6,-.07,12,.05,.03),
                    (13,20,.6,54,-4,-.035,14,.08,0),(15,*HIGH),(24,*READY)],
    'Cleave': [(0,*HIGH),(7,84,.8,14,-15,.02,0,.07,-.03),(11,79,.79,-24,-13,.035,2,.07,0),(15,14,.6,-72,14,-.07,-8,.08,.09),
               (17,-20,.47,-84,21,-.098,-8,.06,.12),(21,-17,.47,-82,19,-.095,-6,.06,.11),(25,-4,.5,-55,9,-.07,-4,.03,.05),(31,*READY)],
    # Gather, then one full whirl with the spear at arm's length.
    'Skill': [(0,*READY),(7,-4,.54,34,8,-.08,8,.04),(14,8,.6,62,-6,-.1,6,.1,0,0),(17,8,.62,40,0,-.05,0,.14,0,-14),
              (28,4,.62,-46,5,-.04,-6,.16,0,-346),(31,-4,.56,-78,12,-.085,-6,.1,.05,-360),(35,-2,.55,-80,9,-.07,-4,.05,.04,-360),(44,*READY,0,-360)],
    # The shout at Changban bridge. ultimate.gd starts it at 5.4: he leaps, stamps the butt of the spear into the ground at tick 35,
    # draws breath until 79 and lets go at 82. The shaft stands beside his face, never in front of it.
    'Roar': [(0,*READY),(9,24,.5,-10,28,-.094,0,.03),(14,80,.98,0,-10,0,0,.17),(22,90,1.1,0,-18,-.04,0,.19),(31,90,1.12,0,-12,-.06,0,.19),
             (35,90,.83,0,24,-.094,0,.19),(42,90,.83,0,26,-.094,0,.19),(54,90,.84,6,4,-.045,0,.24),(74,90,.87,12,-24,-.015,0,.27),(79,90,.87,13,-27,-.01,0,.27),
             (82,90,.83,-6,27,-.07,0,.27),(86,90,.83,-6,24,-.065,0,.27),(108,90,.83,-6,21,-.06,0,.27),(128,*READY)],
}

# The right fist flies out in the leap and grips again for the stamp; it lets go to draw breath and is flung out with the shout.
motions.FREE['Roar'] = [(0,0,-.3,.6,.3),(10,0,-.3,.6,.3),(18,1,-.5,.78,.06),(28,1,-.5,.82,.04),(34,0,-.3,.6,.3),(42,0,-.3,.6,.3),(56,1,-.36,.56,.24),(79,1,-.31,.63,.17),(83,1,-.5,.62,-.02),(108,1,-.49,.6,.0),(122,0,-.3,.6,.3),(128,0,-.3,.6,.3)]

# His armour hangs lower than Guan Yu's, so he kneels a little higher.
motions.ACTIONS['Defeat'] = [(k[0],*k[1:5],k[5]+.019*(k[5] < -.1),*k[6:]) for k in motions.ACTIONS['Defeat']]

GOLD, LIGHT, BRONZE = rgb('dc9220'), rgb('fbc850'), rgb('96541a')
STEEL, SHINE, GROOVE = rgb('8f99a3'), rgb('dfe7ec'), rgb('2c333b')
RED, WINE = rgb('d8261c'), rgb('8f1717')
SKIN = 'f0b684'
MANE, TIP, DARK = rgb('4f2214'), rgb('84401f'), rgb('3f190f')
ROBE, LEAF = rgb('21444e'), rgb('5a8232')
LINEN, CORD = rgb('efe0c2'), rgb('e6ddca')


def leaf(p, root, way, long, r, normal, k=1., bone='head', lift=.3, flat=.42, flick=.5, n=10, count=9):
    """One broad pointed lock, like the petal of an artichoke. normal is the side that faces out."""
    root, way, normal = vec(root), vec(way).normalized(), vec(normal).normalized()
    # The point flicks away from the head a little.
    path = [root,root+way*(long*.3)+normal*(r*lift),root+way*(long*.64)+normal*(r*lift*1.1),root+way*long+normal*(r*flick)]
    sides = max(4,round(n*kit.DETAIL))
    def tint(j, i, q):
        out = sin(tau*i/sides)
        return (MANE+(TIP-MANE)*max(0,out)*.5*ease(0,2,j))*k*(.62+.38*ease(-.9,.5,out))
    p.tube(path,[r*.7,r,r*.66,0],tint,bone,n,count,flat=flat,axis=normal)


def shape(p, points, middle, tint, bone, off, dome=.002):
    """A painted outline that follows the curve of the face."""
    n = len(points)
    rings = [p.face(*middle,off+dome)]
    for k in (.55,1.):
        rings += [p.face(middle[0]+(x-middle[0])*k,middle[1]+(y-middle[1])*k,off+dome*(1-k*k)) for x,y in points]
    p.add(rings,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],tint,bone)


def head(p):
    first = len(p.verts)
    # A tall square head: broad brow, straight cheeks, heavy jaw.
    p.skull = [(.772,0,0,.05),(.778,.09,.09,.04),(.8,.146,.142,.032),(.845,.18,.174,.022),(.9,.194,.188,.014),(.96,.197,.192,.01),(1.03,.196,.19,.005),
               (1.1,.186,.182,0),(1.16,.158,.156,-.006),(1.21,.116,.114,-.012),(1.25,.06,.06,-.016),(1.262,0,0,-.016)]
    p.grid([[p.scalp(tau*i/28+pi,r[0]) for i in range(28)] for r in curve(p.skull,16)],p.skin,'head')
    p.lathe([(.7,.08,.07,0),(.75,.074,.068,0),(.81,.08,.074,.01)],p.skin,lambda q:{'spine':1-ease(.74,.8,q.y),'head':ease(.74,.8,q.y)},14)
    ink, fold = rgb('24130f'), p.skin*rgb('d9a88c')
    for s,side in [(1,'L'),(-1,'R')]:
        b = 'eye.'+side
        flip = lambda pts:[(s*x,y) for x,y in pts]
        # Small glaring eyes: the lid is cut off straight by the brow.
        shape(p,flip([(.036,.985),(.062,.998),(.092,1.013),(.117,1.02),(.13,1.004),(.127,.976),(.108,.953),(.083,.945),(.057,.951),(.04,.966)]),(s*.083,.981),rgb('fffdf8'),b,.002)
        p.patch(s*.076,.978,.0225,.025,rgb('5b2a20'),'pupil.'+side,.0055,.001,14)
        p.patch(s*.076,.978,.0125,.0145,ink,'pupil.'+side,.0072,.001,12)
        p.patch(s*.076-.008,.988,.0062,.0066,rgb('ffffff'),'pupil.'+side,.009,.001,8)
        p.line(flip([(.033,.984),(.062,.999),(.092,1.014),(.119,1.022),(.133,1.004)]),[.003,.006,.0075,.007,.002],ink,b,.005)
        p.line(flip([(.133,1.004),(.129,.974),(.108,.951),(.083,.943),(.055,.95)]),[.002,.003,.003,.0028,.001],ink,b,.004)
        # Brows like dark wings, pressed onto the eyes and split at the ends.
        q = lambda x,y,o=.012:p.face(s*x,y,o)
        for path,r in [([q(.014,.978,.012),q(.05,1.001,.02),q(.098,1.032,.022),q(.142,1.075,.014),q(.168,1.128,.004)],[.01,.021,.027,.02,0]),
                       ([q(.09,1.03,.016),q(.122,1.066,.018),q(.138,1.124,.012)],[.016,.018,0]),
                       ([q(.11,1.03,.016),q(.15,1.046,.012),q(.184,1.082,.004)],[.016,.016,0])]:
            p.tube(path,r,lambda j,i,v:DARK*(.8+.35*(i%2)),'brow.'+side,9,9,flat=.55)
        p.line(flip([(.006,1.0),(.012,1.03)]),[.004,.001],fold,off=.002)
        p.line(flip([(.022,.965),(.03,.94),(.026,.925)]),[.001,.003,.001],fold,off=.001)
        # Moustache: two flat blades rising outwards.
        p.tube([q(.014,.905,.016),q(.04,.909,.028),q(.078,.915,.028),q(.112,.928,.022),q(.146,.95,.008)],[.007,.0135,.013,.009,0],
               lambda j,i,v:DARK*(.85+.3*(i%2)),'head',9,10,flat=.6)
    # Broad nose with wings.
    p.tube([p.face(0,.995,-.004),p.face(0,.965,.006),p.face(0,.94,.018)],[.012,.017,.022],p.skin,'head',12,5)
    p.oval(p.face(0,.93,.016),(.027,.021,.026),p.skin*1.02,'head',14,8)
    for s in (-1,1):
        p.oval(p.face(s*.025,.927,.007),(.015,.014,.015),p.skin*.97,'head',10,6)
    # A roar: plain white rows of teeth above and below the tongue.
    lips = curve([(-.076,.898),(-.05,.894),(0,.888),(.05,.894),(.076,.898),(.07,.868),(.05,.845),(0,.838),(-.05,.845),(-.07,.868),(-.076,.898)],25)[:-1]
    shape(p,[tuple(v) for v in lips],(0,.868),rgb('741a18'),'mouth',.003,.001)
    p.line([*lips,lips[0]],[.0042]*25,rgb('6f2a1e'),'mouth',off=.006,count=26,n=5)
    p.patch(0,.861,.04,.013,rgb('e8695c'),'mouth',off=.0062,dome=.002)
    def teeth(top, low):
        p.grid([[p.face(x,y(x),.0085) for x in [(-1+i/6)*.066 for i in range(13)]] for y in (top,low)],rgb('fffdf6'),'mouth',closed=False)
    teeth(lambda x:.8855+1.5*x*x,lambda x:.8725+1.9*x*x)
    teeth(lambda x:.8545+2.4*x*x,lambda x:.8425+2.9*x*x)
    # Hair pulled up over the skull, petals standing along the hairline.
    p.cap(MANE*.8,lambda a:1.112-.3*ease(.84,1.02,abs(a)),.016,PLAIN,36,8,1.262)
    for s in (-1,1):
        def grow(a, y, along, out, up, long, r, k=1., lift=.3):
            o, t = vec((s*sin(a),0,cos(a))), vec((s*cos(a),0,-sin(a)))
            leaf(p,p.scalp(s*a,y,.008),t*along+o*out+vec((0,up,0)),long,r,o+vec((0,.25*(up > 0),0)),k,lift=lift)
        for row in [(.17,1.106,.1,.16,1,.15,.04,1.12),(.45,1.1,.32,.12,1,.19,.046,1.02),(.7,1.092,.42,.26,1,.15,.046,1.12),(.92,1.08,.6,.4,1,.165,.05,1.05),
                    (.3,1.165,.05,-.3,1,.11,.044,.9),(.68,1.16,.15,-.2,1,.13,.046,.88),(1.15,1.16,.3,.1,1,.14,.05,.95),(1.7,1.17,.1,-.1,1,.1,.05,.85)]:
            grow(*row)
        # The mane frames the cheeks in rows, each petal pointing away from the face.
        for a,y,up,long,r in [(1.0,1.045,.5,.115,.044),(1.0,.985,.12,.095,.042),(1.0,.93,-.25,.11,.044),(1.0,.872,-.7,.1,.042)]:
            grow(a,y,.5,.62,up,long,r,1.1)
        for a,y,up,long,r in [(1.36,1.115,.95,.15,.054),(1.4,1.04,.4,.115,.052),(1.42,.97,.05,.14,.054),(1.42,.9,-.42,.12,.052),(1.36,.835,-1.,.13,.05)]:
            grow(a,y,.45,.62,up,long,r,.96)
        for a,y,up,long in [(1.9,1.11,.3,.13),(1.88,1.02,-.15,.145),(1.9,.94,-.55,.125),(1.88,.86,-1.,.15)]:
            grow(a,y,.4,.65,up,long,.055,.9)
        for a,y,long in [(2.2,1.17,.14),(2.75,1.18,.15),(2.4,1.09,.16),(2.42,.99,.17),(2.4,.89,.17),(2.9,1.08,.17),(2.88,.98,.16),(2.9,.87,.19)]:
            grow(a,y,.1,.45,-1,long,.058,.92 if a < 2.5 else 1.)
    # One lock has escaped over the forehead.
    leaf(p,p.face(.012,1.13,.012),(-.36,-1,.1),.115,.026,(0,.1,1),1.12,lift=.9,flat=.5)
    # Topknot: a gold crown band, then a flower of petals.
    crown = lambda q:{'head':1-.7*ease(1.22,1.3,q.y),'scarf':.7*ease(1.22,1.3,q.y)}
    p.lathe([(1.2,.12,.118,-.012),(1.235,.098,.096,-.016),(1.3,.09,.088,-.02)],MANE*.85,crown,20)
    p.lathe([(1.238,.09,.088,-.016),(1.24,.108,.106,-.016),(1.262,.112,.11,-.017),(1.285,.114,.112,-.018),(1.288,.095,.093,-.018)],GOLD,crown,28,metal=.55)
    for y,r in [(1.241,.11),(1.286,.116)]:
        p.lathe([(y-.006,r-.006,r-.008,-.017),(y,r+.004,r+.002,-.017),(y+.006,r-.006,r-.008,-.017)],LIGHT,crown,28,metal=.5)
    for s in (-1,1):
        rim = lambda a,y,o=.004:vec((s*(.113+o)*sin(a),y,-.017+(.111+o)*cos(a)))
        p.tube([rim(.06,1.256),rim(.26,1.256),rim(.5,1.27),rim(.62,1.296,.006),rim(.42,1.306,.008),rim(.3,1.29,.008)],[.004,.011,.013,.012,.009,.004],LIGHT,crown,8,9,metal=.55)
    c = vec((0,1.29,-.02))
    p.oval(c+vec((0,.045,0)),(.09,.062,.088),MANE*.85,crown,16,8)
    for count,turn,y,out,up,long,r,k in [(8,.39,.0,1,.42,.17,.052,1.0),(7,0,.02,.72,1,.17,.052,1.08),(5,.3,.05,.3,1,.15,.048,.98)]:
        for i in range(count):
            a = tau*i/count+turn
            o = vec((sin(a),0,cos(a)))
            leaf(p,c+o*.05*out+vec((0,y,0)),o*out+vec((0,up,0)),long,r,vec((0,out,0))+o*up,k,crown,lift=.35,flat=.5)
    # The beard climbs to the ears, leaves the mouth clear and hangs in broad petals.
    def hang(q):
        # It drops with the jaw round the mouth and stays on the cheeks beside the ears.
        loose, chin = .75*ease(.82,.7,q.y), ease(.93,.85,q.y)
        return {'beard':loose,'jaw':(1-loose)*chin,'head':(1-loose)*(1-chin)}
    rows = []
    for v in (0,.12,.35,.6,.85,1):
        ring = []
        for i in range(23):
            a = -1.32+2.64*i/22
            top = .83+.13*ease(.36,1.05,abs(a))
            y = top+(.71-top)*v
            q = p.scalp(a,max(.81,y),0)
            ring.append(vec((q.x*(1-.12*v),y,q.z-.02*v))+vec((sin(a),0,cos(a)))*(.03*sin(pi*min(1,v+.12))-.004))
        rows.append(ring)
    p.grid(rows,MANE*.75,hang,closed=False)
    for n,spread,y0,rise,long,r,off,k in [(8,.92,.752,.05,.125,.044,.012,.85),(9,1.08,.82,.09,.14,.043,.022,1.08)]:
        for i in range(n):
            u = -1+2*i/(n-1)
            a = u*spread
            q = p.scalp(a,max(.81,y0+rise*u*u),off)
            q.y = y0+rise*u*u
            leaf(p,q,(.42*u,-1,.1-.1*abs(u)),long*(1-.2*u*u)*(1+.24*(i%2)),r,(sin(a),.1,cos(a)),k,hang,lift=.55,flat=.5)
    leaf(p,p.face(0,.835,.012),(0,-1,.12),.1,.03,(0,.1,1),1.1,hang,lift=.6,flat=.5)
    for i in range(first,len(p.verts)):
        p.verts[i] = big(p.verts[i])


def drape(p, left, right, top, low, off):
    """A cloth surface round the waist: u runs from one edge to the other, v from the belt to the hem."""
    def at(u, v, out=0.):
        y = top+(low(u)-top)*v
        w,d,z = p.row(y)
        a = left(v)+(right(v)-left(v))*u
        o = off(v)+out
        return vec(((w+o)*sin(a),y,z+(d+o)*cos(a)))
    return at


def body(p):
    skin = p.skin
    # Bare chest and shoulders; the robe crosses to his left shoulder only.
    p.lathe([(y,w-.004,d-.004,z) for y,w,d,z in p.body if y > .5],skin,p.torso,26,2.3,12,shade=.1)
    top = lambda a:.6+.145*ease(-.3,.5,a)*ease(1.5,.8,a)+.1*ease(1.2,2.2,abs(a))
    rings = []
    for j in range(10):
        ring = []
        for i in range(32):
            a = tau*i/32-pi
            y = .54+(top(a)-.54)*j/9
            w,d,z = p.row(y)
            ring.append(vec(((w+.012)*kit.bulge(sin(a),2.3),y,z+(d+.012)*kit.bulge(cos(a),2.3))))
        rings.append(ring)
    p.grid(rings,ROBE,p.torso,WEAVE,shade=.15)
    for drop,r,tint in [(0,.0125,GOLD),(-.032,.006,LIGHT)]:
        p.tube([q+vec((0,drop,0)) for q in [*rings[-1],rings[-1][0]]],[r]*33,tint,p.torso,7,metal=.45)
    # Cream trousers close the hips under everything.
    p.lathe([(y,w-.008,d-.008,z) for y,w,d,z in [(y,*p.row(y)) for y in (.27,.34,.42,.5)]],LINEN*.9,p.torso,24,2.3,8,cell=WEAVE,shade=.25)
    loose = lambda v,q:.4*ease(.42,.2,q.y)
    def sheet(at, tint, n, m, out=0., **kw):
        p.grid([[at(i/n,j/m,out) for i in range(n+1)] for j in range(m+1)],tint,p.torso,closed=False,flutter=loose,**kw)
    def cord(at, path, r, tint, out=.006, n=6):
        p.tube([at(u,v,out) for u,v in path],[r]*len(path),tint,p.torso,n,metal=.45,flutter=loose)
    span = lambda a,b,n:[a+(b-a)*i/n for i in range(n+1)]
    # The robe is one cloth wrapped round his left side, falling to a point in front.
    wrap = drape(p,lambda v:-.62+.42*v,lambda v:3.5-.1*v,.48,lambda u:.128+.15*ease(0,.42,u)-.03*ease(.5,1,u),lambda v:.012+.075*v)
    sheet(wrap,ROBE,22,7,cell=WEAVE,shade=.12)
    hem = lambda v0,v1,u0,out:[[wrap(u,v,out) for u in span(u0,1,22)] for v in (v0,v1)]
    p.grid(hem(.915,1.012,0,.006),LEAF,p.torso,WEAVE,closed=False,flutter=loose)
    p.grid([[wrap(u,v,.006) for v in span(0,1,8)] for u in (-.004,.032)],LEAF,p.torso,WEAVE,closed=False,flutter=loose)
    cord(wrap,[(.036,v) for v in span(0,.9,7)]+[(u,.9) for u in span(.036,1,22)],.0075,GOLD,.009)
    cord(wrap,[(u,.66) for u in span(.036,1,20)],.0055,LIGHT,.009,5)
    # Key pattern between the two gold lines.
    steps = 17
    for i in range(steps):
        a, w = .045+.95*i/steps, .95/steps
        cord(wrap,[(a,.86),(a+w*.5,.7),(a+w,.86)],.0045,LIGHT,.008,4)
        cord(wrap,[(a+w*.3,.86),(a+w*.52,.79),(a+w*.72,.86)],.004,LIGHT,.008,4)
    # Golden scales hang over his right hip: real overlapping plates on a gold frame.
    plate = drape(p,lambda v:-1.95-.1*v,lambda v:-.78+.12*v,.47,lambda u:.262-.05*ease(.3,1,u),lambda v:.03+.09*v)
    sheet(plate,BRONZE,8,5,metal=.4)
    for j in range(5):
        for i in range(6-(j%2)):
            u, v = (i+.5+.5*(j%2))/6, .06+.165*j
            c = [plate(u+du*.105,v+dv,.007+.012*(dv > .1)) for du,dv in [(-1,0),(1,0),(1,.1),(.62,.18),(0,.235),(-.62,.18),(-1,.1)]]
            m = plate(u,v+.1,.021)
            p.add([m,*c],[(0,1+k,1+(k+1)%7) for k in range(7)],lambda q,_:LIGHT if q == 0 else GOLD*(.82 if q in (1,2) else 1.05),p.torso,metal=.5,flutter=.12)
    cord(plate,[(0,v) for v in span(0,1,5)]+[(u,1) for u in span(.12,1,7)]+[(1,v) for v in span(.8,0,4)],.0115,GOLD,.012,7)
    # Broad cream waist guard between two gold bands.
    p.lathe([(y,p.row(y)[0]+o,p.row(y)[1]+o,p.row(y)[2]) for y,o in [(.462,.0),(.466,.03),(.5,.036),(.56,.034),(.612,.03),(.617,0)]],LINEN,p.torso,30,2.3,cell=WEAVE,shade=.12)
    for y,h in [(.47,.011),(.612,.013)]:
        p.wrap(y-h,y+h,.041,GOLD,30,metal=.5)
    # Red rope belt, twisted.
    rope = []
    for i in range(57):
        a = tau*i/56
        w,d,z = p.row(.538)
        rope.append(vec(((w+.045)*kit.bulge(sin(a),2.3),.538+.0035*sin(a*28),z+(d+.045)*kit.bulge(cos(a),2.3))))
    p.tube(rope,[.0165+.0035*sin(i*pi) for i in range(57)],lambda j,i,q:RED*(.72 if (j+i)%3 == 0 else 1.),p.torso,9)
    # Gold ball buckle held between two red knots, one broad tassel.
    c = p.chest(0,.54,.05)
    p.oval(c,(.056,.05,.026),GOLD,p.torso,20,8,metal=.6)
    p.oval(c+vec((0,.002,.016)),(.04,.036,.026),LIGHT,p.torso,18,8,metal=.6)
    p.oval(c+vec((-.012,.014,.036)),(.01,.007,.006),rgb('fff4cf'),p.torso,8,4,metal=.4)
    for s in (-1,1):
        for y,r in [(.02,.02),(0,.024),(-.02,.02)]:
            p.tube([c+vec((s*.05,y*.5,.002)),c+vec((s*.078,y*1.2,.004)),c+vec((s*.108,y*.7,-.012))],[r*.6,r,r*.55],RED*(1 if y else 1.12),p.torso,9,6)
        p.oval(c+vec((s*.056,0,.002)),(.012,.028,.02),LIGHT,p.torso,10,6,metal=.55)
    p.grid([[c+vec((x*(.03+.034*v),-.045-.105*v,.004+.022*v-.012*x*x+.004*(i%2))) for i,x in enumerate(span(-1,1,12))] for v in (0,.3,.65,1)],
           lambda j,i,q:RED*(.72 if i%2 else 1.08),p.torso,closed=False,flutter=lambda v,q:.35*v)
    # Pale braided cord from the robe to a flower knot at his left side.
    k = p.chest(.148,.555,.056)
    braid = curve([p.chest(.108,.7,.03),p.chest(.128,.64,.05),k],9)
    for i,q in enumerate(braid[:-1]):
        p.oval(vec(q),(.0145,.0165,.0125),CORD*(1 if i%2 else .84),p.torso,8,5)
    for a in (.5,1.7,2.9,4.1,5.4):
        p.tube([k,k+vec((cos(a)*.034-sin(a)*.012,sin(a)*.034+cos(a)*.012,.012)),k+vec((cos(a)*.044+sin(a)*.012,sin(a)*.044-cos(a)*.012,.01)),k+vec((0,0,.006))],[.008,.012,.012,.007],CORD,p.torso,7,7)
    p.oval(k+vec((0,0,.014)),(.015,.015,.013),CORD*.86,p.torso,9,5)
    for dx,long in [(-.016,.085),(.018,.1)]:
        p.tube([k,k+vec((dx,-.045,.016)),k+vec((dx*1.4,-long,.02))],[.008,.012,.017],CORD,p.torso,7,5,flutter=lambda v,q:.4*v)
    # Wine gourd behind his right hip.
    g = vec((-.262,.4,-.02))
    p.oval(g,(.07,.066,.068),rgb('b8651c'),'pelvis',16,9)
    p.oval(g+vec((.012,.086,.006)),(.046,.042,.045),rgb('c97a28'),'pelvis',14,8)
    p.oval(g+vec((.008,.05,.004)),(.042,.016,.041),RED,'pelvis',14,5)


def legs(p):
    p.legs(LINEN*.9,rgb('2b2627'),rgb('efe2c8'),big=1.2)
    for side,s in [('L',1),('R',-1)]:
        hip,knee,foot = (REST[k+side] for k in ('thigh.','shin.','foot.'))
        def weight(q, side=side, knee=knee):
            k = ease(knee.y+.06,knee.y-.05,q.y)
            return {'thigh.'+side:1-k,'shin.'+side:k}
        # Baggy trousers gathered into the boot.
        n = 14
        rings = []
        for y,r,z in curve([(hip.y+.04,.088,0),(.33,.112,0),(.265,.128,.004),(.215,.125,.008),(.18,.104,.006),(.168,.08,.004)],9):
            x = foot.x+(hip.x-foot.x)*ease(.18,.4,y)
            f = .055*ease(.34,.22,y)
            rings.append([vec((x+r*(1+f*cos(5*tau*i/n))*sin(tau*i/n),y,z+r*(1+f*cos(5*tau*i/n))*cos(tau*i/n))) for i in range(n)])
        p.grid(rings,lambda j,i,q:LINEN*(1 if i%3 else .86),weight,WEAVE,shade=.2)
        # Gold cloud trim round the top of the boot, dipping to a scroll in front.
        ring = lambda a,y,o=0.:vec((foot.x+(.098+o)*sin(a),y,-.002+(.098+o)*cos(a)))
        p.tube([ring(tau*i/20,.178-.03*ease(.7,0,min(i,20-i)/20*tau)) for i in range(21)],[.0085]*21,GOLD,'shin.'+side,7,metal=.5)
        for q in (-1,1):
            p.tube([ring(q*.02,.148,.004),ring(q*.16,.125,.006),ring(q*.34,.12,.004),ring(q*.34,.142,.004),ring(q*.2,.143,.006)],[.007,.0085,.008,.006,.003],GOLD,'shin.'+side,7,9,metal=.5)


def arms(p):
    for side,s in [('L',1),('R',-1)]:
        a,e,h = (REST[k+side] for k in ('arm.','forearm.','hand.'))
        weight = lambda q,side=side:p.arm_weight(side,q)
        p.tube([vec((s*.12,.735,0)),vec((s*.18,.752,.0)),a+vec((s*.008,-.002,0)),a.lerp(e,.4),a.lerp(e,.72),e,e.lerp(h,.3),e.lerp(h,.7),h],
               [.07,.086,.09,.084,.076,.066,.072,.06,.048],p.skin,weight,16,17)
        bone, d = 'forearm.'+side, (h-e).normalized()
        f = vec((s*.35,.1,1)); f = (f-d*f.dot(d)).normalized()
        u = f.cross(d).normalized()
        at = lambda t,x=0.,y=0.:e.lerp(h,t)+f*x+u*y
        cuff = lambda t0,t1,r0,r1,tint,m=0.,cell=0:p.tube([at(t0),at(t0+.01),at(t1-.01),at(t1)],[r0*.8,r0,r1,r1*.8],tint,bone,22,metal=m,cell=cell)
        if side == 'L':
            # Dark cuff between gold lines, then red cloth down to the wrist.
            cuff(.02,.5,.092,.084,ROBE,0.,WEAVE)
            for t,r in [(.07,.096),(.43,.09)]:
                cuff(t,t+.06,r,r-.001,GOLD,.55)
            cuff(.48,.98,.09,.076,RED,0.,WEAVE)
            for t,r in [(.6,.0905),(.74,.0865)]:
                p.tube([at(t+.05*cos(b),r*cos(b),r*sin(b)) for b in [tau*j/16 for j in range(17)]],[.0055]*17,WINE,bone,5)
        else:
            # Armlet high on the arm, red folds at the elbow.
            ring = lambda t0,t1,r,tint,m=0.:p.tube([a.lerp(e,t0),a.lerp(e,t0+.02),a.lerp(e,t1-.02),a.lerp(e,t1)],[r*.8,r,r,r*.8],tint,weight,20,metal=m)
            ring(.3,.5,.096,GOLD,.55); ring(.48,.72,.092,rgb('1d2a2c'))
            for t,r in [(.72,.09),(.86,.096),(1.,.094)]:
                p.tube([a.lerp(e,t-.07),a.lerp(e,t),a.lerp(e,t+.07)],[r*.8,r,r*.8],RED*(.85+.15*(t > .8)),weight,18,5)
            # A golden dragon swallows the forearm: its jaw rests on the fist.
            blob = lambda t,x,y,size,tint,m=.6,n=14:p.oval(at(t,x,y),size,tint,bone,n,8,metal=m)
            cuff(.05,.9,.098,.084,GOLD,.6)
            blob(.36,.05,0,(.098,.088,.09),GOLD,.6,20)
            blob(.72,.075,0,(.078,.062,.074),LIGHT,.6,18)
            blob(.5,.105,0,(.034,.062,.038),LIGHT)
            for q in (-1,1):
                # Nostrils, eyes under heavy brows, cheeks.
                blob(.8,.142,q*.026,(.021,.018,.018),LIGHT); blob(.86,.153,q*.027,(.008,.008,.008),BRONZE,.3,8)
                blob(.47,.112,q*.058,(.026,.026,.026),rgb('e8741a'),.2); blob(.5,.13,q*.066,(.011,.012,.011),rgb('2a1208'),.1,8)
                p.tube([at(.62,.135,q*.03),at(.42,.148,q*.05),at(.26,.12,q*.088),at(.12,.085,q*.12)],[.012,.021,.018,0],LIGHT,bone,9,8,metal=.6)
                blob(.6,.05,q*.082,(.036,.034,.036),GOLD)
                # Horns sweep back past the elbow, flames behind the jaw.
                p.tube([at(.28,.1,q*.036),at(-.02,.15,q*.05),at(-.38,.165,q*.062),at(-.72,.135,q*.05)],[.025,.027,.019,0],LIGHT,bone,10,9,metal=.6)
                for t,x,y,long in [(.3,.03,.09,.075),(.5,.0,.092,.07),(.12,.06,.088,.085)]:
                    p.tube([at(t,x,q*y),at(t-.22,x+.01,q*(y+long*.55)),at(t-.55,x+.012,q*(y+long*.8))],[.02,.019,0],GOLD*1.08,bone,8,6,metal=.6)
            for j in range(7):
                b = -1.35+2.7*j/6
                p.tube([at(.9,.02+.088*cos(b),.082*sin(b)),at(1.1,.022+.09*cos(b),.084*sin(b))],[.012,0],rgb('fff6df'),bone,6)
            p.tube([at(.9,.02+.082*cos(b),.078*sin(b)) for b in [-1.6+3.2*j/10 for j in range(11)]],[.012]*11,LIGHT,bone,7,metal=.6)
        fist(p,side,s)


def fist(p, side, s):
    """Fingers wrapped round a shaft that runs along X."""
    c, bone = REST['hand.'+side], 'hand.'+side
    p.oval(c+vec((0,.008,-.006)),(.062,.055,.052),p.skin,bone,14,8)
    for i in range(4):
        x = (i-1.5)*.0285
        ring = [c+vec((x,.056*cos(b),.002+.058*sin(b))) for b in (-.3,.45,1.15,1.9,2.6)]
        p.tube(ring,[.015,.0185,.0185,.017,.012],p.skin,bone,8,7)
    p.tube([c+vec((-s*.03,.036,-.03)),c+vec((-s*.052,.052,.012)),c+vec((-s*.05,.034,.052))],[.02,.02,.014],p.skin,bone,8,6)


def spear():
    """The serpent spear: a winding forked blade out of a nest of golden snakes."""
    p = Person('SerpentSpear','ffffff',[])
    at = lambda x,y=0.,z=0.:REST['pole']+vec((x,y,z))
    rod = lambda rows,tint,m=.6,n=14,**kw:p.tube([at(x) for x,_ in rows],[r for _,r in rows],tint,'pole',n,metal=m,axis=(0,1,0),**kw)
    rod([(-.46,.0235),(.56,.0235)],STEEL,.8)
    # Blade: columns run edge, bevel, body, groove, body, bevel, edge.
    across = [-1,-.66,-.62,-.17,-.11,.11,.17,.62,.66,1]
    thick = [0,.018,.0185,.023,.013,.013,.023,.0185,.018,0]
    tone = [SHINE,SHINE*.9,STEEL,STEEL*1.12,GROOVE,GROOVE,STEEL*1.12,STEEL,SHINE*.9,SHINE]
    # The fork: a long horn on the back of the blade, a short one before it, a notch between.
    fork = [.055,.012,.008,-.024,-.022,.004,.01,.05,.056,HORN[0]-1.415]
    rows = 26
    def point(j, k, face):
        u = j/rows
        x = ROOT-.03+(1.415-ROOT+.03)*u
        wave = .04*sin((x-ROOT)/.33*tau)*ease(0,.2,u)*(1-.3*ease(.8,1,u))
        half = (.06+.016*ease(0,.25,u)-.012*ease(.45,.85,u))*(1+.42*ease(.86,1,u))
        lift = ease(.8,1,u)
        y = wave+half*across[k]+lift*.018
        return at(x+fork[k]*lift**2,y,face*thick[k]*(1-.75*ease(.9,1,u)))
    tip = point(rows,9,1)
    for face in (-1,1):
        blade = [[point(j,k,face) for k in range(10)] for j in range(rows+1)]
        p.grid(blade,lambda j,k,q:tone[k]+(STEEL-tone[k])*(ease(.8,.92,j/rows) if k in (4,5) else 0),'pole',closed=False,metal=.85)
    # Bring the long horn exactly to the socket the trail follows.
    move = at(*HORN)-tip
    start = len(p.verts)-2*(rows+1)*10
    for i in range(start,len(p.verts)):
        j,k = divmod((i-start)%((rows+1)*10),10)
        p.verts[i] = p.verts[i]+move*(ease(.78,1,j/rows)*ease(-.1,1,across[k]))
    # Guard: a beast's head swallowing the blade.
    shell = [(.5,.03,.03),(.52,.046,.042),(.55,.05,.046),(.585,.044,.04),(.61,.056,.05),(.655,.07,.058),(.7,.072,.056),(.74,.064,.046),(.79,.054,.034),(.815,.03,.024)]
    rings = [[at(x,w*cos(tau*i/16),d*sin(tau*i/16)) for i in range(16)] for x,w,d in curve(shell,14)]
    p.grid(rings,lambda j,i,q:GOLD*(.86+.2*(j%2)),'pole',caps=(True,True),metal=.6)
    for z in (-1,1):
        p.oval(at(.7,0,z*.05),(.034,.03,.022),LIGHT,'pole',12,6,metal=.6)
        p.oval(at(.745,0,z*.052),(.018,.022,.015),LIGHT,'pole',10,5,metal=.6)
        for s in (-1,1):
            p.oval(at(.688,s*.031,z*.056),(.0105,.0105,.0105),RED,'pole',8,5,metal=.2)
            p.tube([at(.7,s*.012,z*.066),at(.672,s*.034,z*.066),at(.65,s*.062,z*.046)],[.007,.012,.003],LIGHT,'pole',7,5,metal=.6)
            p.tube([at(.765,s*.018,z*.05),at(.8,s*.022,z*.046)],[.008,0],rgb('fff6df'),'pole',6)
            p.tube([at(.63,s*.018,z*.05),at(.585,s*.03,z*.052),at(.545,s*.02,z*.05)],[.012,.014,.004],LIGHT,'pole',7,6,metal=.6)
    # Three snakes rear up on either side.
    for s in (-1,1):
        for z,path in [(.016,[(.665,.05),(.652,.1),(.68,.138),(.725,.132),(.75,.155)]),
                       (-.012,[(.615,.045),(.6,.1),(.622,.142),(.655,.16),(.655,.195)]),
                       (.01,[(.56,.04),(.535,.085),(.545,.13),(.58,.148),(.575,.18)])]:
            q = curve([(x,s*y,z*(1+.8*i/4)) for i,(x,y) in enumerate(path)],11)
            r = [.0205-.0055*i/10 for i in range(11)]
            p.tube([at(*v) for v in q],r,lambda j,i,v:GOLD*(.85+.25*(j%2)),'pole',10,metal=.6)
            tipv, back = vec(q[-1]), vec(q[-3])
            d = (tipv-back).normalized(); n = vec((-d.y,d.x,0))
            tail = lambda a,b=0.,c=0.:at(*(tipv+d*a+n*b+vec((0,0,c))))
            p.tube([tail(-.012),tail(.006),tail(.024),tail(.042)],[.014,.0245,.02,.007],LIGHT,'pole',9,6,flat=.8,metal=.6)
            p.tube([tail(.002,-s*.008),tail(.034,-s*.017)],[.009,.003],GOLD,'pole',7,metal=.6)
            for c in (-1,1):
                p.oval(tail(.014,s*.007,c*.0145),(.0062,.0062,.0062),RED,'pole',4,3)
            p.tube([tail(.036,-s*.004),tail(.058,-s*.008)],[.0028,.0012],RED,'pole',4)
    # Red horsehair under the guard, combed back along the shaft.
    rod([(.522,.034),(.508,.04),(.49,.04),(.476,.032)],LIGHT,.6)
    p.tube([at(x) for x in (.49,.45,.39,.33,.285)],[.03,.05,.058,.05,.03],lambda j,i,q:RED*(.8+.3*(i%2)),'pole',18,8,cell=HAIR,axis=(0,1,0),flutter=lambda v,q:.3*v)
    for i in range(12):
        b = tau*i/12
        r = lambda x,k:at(x,k*cos(b),k*sin(b))
        p.tube([r(.47,.034),r(.39,.054),r(.31,.05),r(.235-.022*(i%3),.034+.012*(i%2))],[.012,.0185,.015,0],RED*(.88+.2*(i%2)),'pole',6,7,cell=HAIR,flutter=lambda v,q:.45*v)
    # Chased gold butt drawn to a point.
    rod([(-.44,.026),(-.446,.036),(-.462,.036),(-.468,.029)],LIGHT,.65)
    taper = [(-.47,.031),(-.5,.036),(-.56,.038),(-.62,.034),(-.68,.027),(-.74,.017),(BUTT,0)]
    rod(taper,GOLD,.6,16,count=14)
    for turn in (0,pi):
        p.tube([at(x,(r+.003)*cos(turn+b),(r+.003)*sin(turn+b)) for x,r,b in [(-.475-.028*k,.034 if k < 5 else .034-.0042*(k-4),k*.95) for k in range(10)]],
               [.004]+[.0085]*8+[.003],LIGHT,'pole',6,metal=.6)
    return p


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.fps = 30
    material = patterns()
    rig = kit.armature(scene)
    rig.name = rig.data.name = 'General'
    p = Person('ZhangFei',SKIN,[(.12,.215,.175,0),(.25,.212,.17,0),(.34,.21,.168,.002),(.43,.206,.166,.006),(.5,.2,.164,.01),(.58,.208,.168,.012),
               (.66,.228,.17,.008),(.72,.212,.146,.002),(.765,.16,.112,-.002),(.795,.1,.09,0),(.81,.085,.08,0)],puff=.01)
    legs(p)
    body(p)
    arms(p)
    head(p)
    meshes = [p.finish(rig,material,scene,23000), spear().finish(rig,material,scene,5000)]
    motions.bake_actions(rig,kit.TO_BLENDER,meshes)
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'zhang_fei.blend'),compress=True)
    # The game paints him with the townsfolk atlas it already carries, so none is exported.
    result = bpy.ops.export_scene.gltf(
        filepath=str(HERE.parent/'game/assets/heroes/zhang_fei.glb'),export_format='GLB',export_yup=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_animations=True,export_skins=True,export_frame_range=False,export_image_format='NONE',
        export_optimize_animation_size=True,export_leaf_bone=False,export_vertex_color='ACTIVE')
    assert result == {'FINISHED'}
