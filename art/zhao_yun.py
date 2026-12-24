"""Build Zhao Yun, his dragon spear and his own fighting moves on Guan Yu's skeleton.
blender -b --factory-startup --python-exit-code 1 -P art/zhao_yun.py
He is sculpted with the townsfolk tools: smooth weights, vertex colours and their pattern atlas.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import motions
import townsfolk_kit as kit
from townsfolk_kit import HAIR, PLAIN, WEAVE, Person, curve, drape, ease, fist, patterns, rgb, shape

# A big boyish head on a slim body: everything above the neck is grown by GROW.
GROW, CHIN = 1.32, vec((0,.79,0))
big = lambda p:CHIN+(vec(p)-CHIN)*GROW+vec((0,.012,0))
# Weapon points along the shaft, measured from the grip: butt, blade root, tip.
BUTT, ROOT, TIP = -.86, .9, 1.44
REST = motions.REST
REST['head'], REST['beard'], REST['scarf'] = big((0,.8,0)), big((0,.8,.1)), big((0,1.14,-.02))
REST['jaw'], REST['lip'], REST['mouth'] = big((0,.85,.05)), big((0,.833,.19)), big((0,.833,.19))
# The two tails of his scarf hang from the nape.
REST['cape'] = vec((0,.765,-.12))
motions.CALM.update(mouth=.04,eye=1.)
EYE = (.097,.919)
for side,s in [('L',1),('R',-1)]:
    REST['eye.'+side] = big((EYE[0]*s,EYE[1],.18))
    REST['pupil.'+side] = big((EYE[0]*s,EYE[1],.19))
    REST['brow.'+side] = big((.1*s,.987,.18))
    REST['arm.'+side] = vec((.2*s,.722,.002))
    REST['forearm.'+side] = vec((.33*s,.57,.02))
REST['edge'] = REST['pole']+vec((TIP,0,0))
REST['heel'] = REST['pole']+vec((ROOT,0,0))
motions.BLADE_LIMITS = ((BUTT,0,0),(.62,-.1,0),(.62,.1,0),(.98,-.1,0),(.98,.1,0),(TIP,0,0))
kit.REST.clear(); kit.REST.update(REST)
kit.PARENTS.clear(); kit.PARENTS.update(motions.PARENTS)

READY = motions.READY
STAB = (0,.62,-86,15,-.085,-8,.2,.15)
# The recovery of the sweep is also the start of the dive. Keep the raised spear beyond the fringe.
HIGH = (62,.7,-8,-8,-.01,-6,.17)
# Thrusts of the flurry, each at its own angle, and the spear drawn back between them.
JAB = lambda yaw,angle:(angle,.61,yaw,14,-.08,-8,.19,.13)
BACK = lambda yaw:(3,.6,yaw,-2,-.07,-10,-.12,.02)
DASH = (0,.56,-88,31,-.1,-5,.2,.24)
motions.ACTIONS |= {
    # Two quick thrusts, a spinning sweep, a twist in the air that ends point down.
    'Attack': [(0,*READY),(4,4,.6,-38,-6,-.05,-12,-.15,-.03),(8,-2,.6,-84,12,-.08,-8,.15,.11),(10,1,.605,-60,3,-.07,-10,-.05,.05),(13,0,.62,-86,15,-.085,-8,.2,.15),(14,*STAB),(22,*READY)],
    'ReturnSlash': [(0,*STAB),(4,-6,.52,-64,10,-.09,-4,.08,.05,25),(11,8,.6,10,0,-.06,6,.14,0,325),(15,*HIGH,0,360),(24,*READY,0,360)],
    'Cleave': [(0,*HIGH),(7,78,.836,-12,-12,.03,-9,.243,-.03,-215),(11,68,.82,-20,-10,.03,2,.17,0,-350),(15,-10,.52,-80,20,-.09,-8,.14,.15,-360),(17,-13,.49,-86,22,-.1,-1,.155,.18,-360),
               (21,-13,.49,-84,21,-.095,-6,.14,.16,-360),(25,0,.5,-55,9,-.07,-4,.03,.05,-360),(31,*READY,0,-360)],
    # Hundred blossoms: a flurry of thrusts fanned out in front of him, then a deep lunge.
    'Skill': [(0,*READY),(7,10,.57,-16,-8,-.08,-10,-.1,-.03),(14,2,.6,-34,-9,-.08,-12,-.18,-.05),(17,*JAB(-72,4)),(19,*BACK(-66)),(21,*JAB(-114,-5)),(23,*BACK(-72)),(25,*JAB(-58,8)),
              (27,*BACK(-70)),(29,*JAB(-122,2)),(31,*BACK(-62)),(34,-2,.6,-90,20,-.1,-6,.22,.22),(37,-2,.59,-90,20,-.1,-6,.22,.22),(44,*READY)],
    # Carry the shaft lower in the bow and lift it to the side in the victory pose.
    'Salute': [(0,*motions.HOME),(9,38,.601,0,0,-.012,-7,.069),(17,31,.58,0,11,-.029,-12,.075),
               (26,31,.58,0,11,-.029,-12,.075),(39,*motions.HOME)],
    'Victory': [(0,*motions.HOME),(7,5,.505,17,8,-.071,3,0),(15,70,.725,-14,-9,.012,-6,.18),
                (26,67,.714,-8,-6,0,-6,.18),(38,69,.719,-5,-5,0,-4,.177),(55,*motions.HOME)],
    # His charge through the army. ultimate.gd starts it at 5.4: the spear goes up beside his face while he calls, he sinks at tick 31,
    # flies along the ground from 34 to 76, then stands with the spear held out while the light breaks out behind him.
    'Charge': [(0,*READY),(9,76,.8,4,-5,-.02,0,.29),(26,78,.82,2,-3,-.02,0,.3),(31,12,.5,-34,12,-.115,-8,-.15,-.05),(34,*DASH),(76,*DASH),(80,-6,.52,-14,6,-.1,2,.16,0),
               (85,-12,.57,12,-5,-.05,4,.23,0),(110,-12,.57,12,-6,-.045,4,.23,0),(128,*READY)],
}
# At rest he holds the spear a little lower, clear of his chin. His greaves need more room than Guan Yu's when he kneels.
CALM = (*motions.HOME[:1],.6,*motions.HOME[2:])
motions.ACTIONS = {name:[(k[0],*CALM) if k[1:] == motions.HOME else k for k in keys] for name,keys in motions.ACTIONS.items()}
motions.ACTIONS['Defeat'] = [(k[0],*k[1:5],k[5]+.025*(k[5] < -.1),*k[6:]) for k in motions.ACTIONS['Defeat']]

TEAL, DEEP, NAVY, INDIGO = rgb('108589'), rgb('0b5261'), rgb('17395c'), rgb('101f3b')
SILVER, WHITE, SHADE = rgb('c3cdd6'), rgb('f2f6fa'), rgb('36576a')
JADE, MINT, GEM = rgb('11a980'), rgb('70c58d'), rgb('25ac4a')
GREEN, FOREST = rgb('12bd62'), rgb('056341')
BLUE, SKY = rgb('254291'), rgb('098ce3')
SKIN = 'ffcf9f'
MANE, LOCK, COPPER, DARK = map(rgb, ('401915','914124','dc7640','3e170f'))


def hair(p):
    """Swept chestnut locks. Each section has a shaded edge, a copper ridge and a dark underside."""
    crest = lambda q: {'head':1-.45*ease(1.24,1.4,q.y),'scarf':.45*ease(1.24,1.4,q.y)}

    def strand(points, normal, tone=1., flat=.55, steps=10, bone='head', fine=False):
        # Transport the width across the sweep. A sharper ridge on the lit face breaks up the oval.
        rows = curve(points, steps)
        path = [vec(row[:3]) for row in rows]
        axis, rings = vec(normal), []
        section = [(-1,0),(-.68,.67),(-.25,1),(.22,.92),(.68,.68),(1,0),(.55,-.7),(-.55,-.7)]
        light = [.1,.49,1.23,.62,.8,.1,.38,.28]
        if fine:
            section = [(-1,0),(-.72,.65),(-.47,.83),(-.34,.91),(-.16,1),(.24,.92),(.41,.88),(.81,.5),(1,0),(.66,-.63),(0,-.92),(-.63,-.61)]
            light = [.055,.36,.78,1.75,.79,.46,1.24,.4,.06,.32,.48,.32]
        tints = []
        for j,(center,row) in enumerate(zip(path,rows)):
            t = j/(steps-1)
            tangent = (path[min(j+1,steps-1)]-path[max(0,j-1)]).normalized()
            side = tangent.cross(axis).normalized()
            axis = side.cross(tangent).normalized()
            r = max(0.,float(row[3]))
            rings.append([center + r*(side*x+axis*(flat*y)) for x,y in section])
            shade = ease(.03,.67,t)
            base = MANE*(1-shade)+LOCK*shade
            glint = ease(.29,.57,t)*ease(.78,.55,t)
            tints.append([tone*(base*k+COPPER*glint*max(0,k-.7)*.54) for k in light])
        p.grid(rings,lambda j,i,q:tints[j][i],bone,caps=(True,False))
        if fine:
            # Tapered reflections break across the ridge, following the lock when the crest sways.
            for col,start,end in [(3,.35,.68),(6,.49,.77)]:
                ribbon = []
                first, last = round(start*steps), round(end*steps)
                for j in range(first,last+1):
                    t = (j-first)/(last-first)
                    q = rings[j][col]
                    rim = q+(q-path[j]).normalized()*.0016
                    width = (rings[j][col+1]-q)*(.32*sin(pi*t))
                    ribbon.append([rim-width,rim+width])
                p.grid(ribbon,COPPER*.95,bone,closed=False)

    # Fill the crown behind the part. It slopes towards the nape under the longer locks.
    rings = []
    for j in range(9):
        row = []
        for i in range(32):
            a = tau*i/32-pi
            front = ease(1.35,.58,abs(a))
            low = .835+.266*front
            theta = (-.54+.64*front)*(1-j/8)+pi/2*j/8
            row.append((.265*sin(a)*cos(theta),low+(1.297-low)*sin(j*pi/16),
                        -.022+.218*cos(a)*cos(theta)))
        rings.append(row)
    p.grid(rings,lambda j,i,q:MANE*(.52+.48*j/8),'head',HAIR)

    for s in (-1,1):
        def sweep(rows, normal, *args, **kwargs):
            x,y,z = normal
            strand([(s*u,v,w,r) for u,v,w,r in rows],(s*x,y,z),*args,**kwargs)

        # Overlapping nape and temple layers. Only the tips fly out from the skull.
        for i in range(5):
            a = 1.28+i*.405
            rows = []
            for theta,y,r,w in [(-.19,1.15,.192,.056),(-.05,1.04,.228,.083),(.03,.92,.237,.065),(.13,.835,.216,.038),(.3,.795+.026*cos(i*2),.235,0)]:
                rows.append((r*sin(a+theta),y,r*cos(a+theta)-.012,w))
            sweep(rows,(sin(a),0,cos(a)),.66,.61,7)
        for i in range(5):
            a = 1.32+i*.406
            rows = []
            for theta,y,r,w in [(-.41,1.257,.09,.037),(-.21,1.195,.203,.084),(-.12,1.08,.258,.09),(-.04,.972,.267,.056),(.29,.891+.048*sin(i*2+s),.322,0)]:
                rows.append((r*sin(a+theta),y,r*cos(a+theta)-.015,w))
            sweep(rows,(sin(a),.48,cos(a)),.83,.48,10)
        # Low broad sweeps on the sides and back carry the crown into the raised tips.
        sweep([(.035,1.19,-.06,.06),(.108,1.248,-.135,.075),(.197,1.209,-.193,.064),
               (.266,1.174,-.198,.034),(.278,1.223,-.175,0)],(.38,.5,-1),.86)
        sweep([(.02,1.178,.035,.048),(.112,1.202,.063,.084),(.207,1.185,.076,.073),
               (.292,1.172,.062,.043),(.376,1.128 if s < 0 else 1.218,.055,0)],(.26,.25,1),1.11,.64,13,fine=True)
        if s > 0:
            sweep([(.086,1.159,.118,.04),(.191,1.186,.134,.056),(.273,1.175,.12,.046),
                   (.337,1.181,.104,.028),(.385,1.21,.092,0)],(.18,.12,1),1.12,.52,10)
        else:
            sweep([(.015,1.183,.098,.048),(.108,1.24,.111,.049),(.201,1.254,.117,.042),
                   (.269,1.292,.092,0)],(.22,.22,1),1.06,.61,10)
        sweep([(.05,1.154,.09,.042),(.154,1.135,.12,.074),(.248,1.077,.119,.056),
               (.298,1.033,.118,.029),(.37,.979 if s < 0 else 1.035,.11,0)],(.55,.1,1),.88,.52)
        sweep([(.068,1.17,.077,.048),(.195,1.109,.12,.074),(.252,1.01,.141,.058),
               (.263,.922,.133,.035),(.312,.851,.113,0)],(.45,.05,1),.95,.6,12)
        # Long curved forelock on one cheek, shorter flick above the spear hand.
        left = s < 0
        sweep([(.006,1.125,.176,.026),(.082,1.198,.167,.056),(.162,1.169,.168,.074),
               (.221,1.079,.154,.068),(.237,.969,.147,.063),
               (.24,.889,.141,.04),(.261,.784 if left else .851,.13,0)],
              (.15,.1,1),1.04,.68,15,fine=True)
        tip = [(.197,.884,.197,.046),(.164,.807,.194,.032),(.162,.744,.164,0)] if left else [
               (.219,.96,.2,.043),(.246,.911,.183,.026),(.281,.892,.166,0)]
        sweep([(.003,1.099,.194,.012),(.058,1.145,.21,.033),(.129,1.151 if left else 1.132,.22,.051),
               (.188,1.073,.213,.058),(.215,.99,.209,.052),*tip],
              (.14,0,1),1.18,.62,18,fine=True)
        # Wisps split from the broad locks along the temple.
        if left:
            sweep([(.123,1.128,.217,.012),(.156,1.084,.226,.021),(.174,1.008,.217,.015),
                   (.167,.945,.206,0)],(.1,.16,1),1.04,.51,11)
        else:
            sweep([(.068,1.12,.203,.017),(.121,1.101,.221,.026),(.158,1.05,.22,.019),
                   (.145,.985,.22,0)],(.1,.05,1),1.18,.58,11)

    strand([(-.038,1.23,-.151,.063),(.007,1.147,-.257,.079),(.03,1.047,-.297,.073),
            (.026,.949,-.313,.044),(-.03,.868,-.332,0)],(0,.3,-1),.91,.58,12,fine=True)

    # Offset, wind-bent tips grow from a single swirl above the middle of the band.
    strand([(-.03,1.155,.07,.045),(.066,1.217,.064,.079),(.105,1.291,.037,.055),
            (.1,1.355,.043,.024),(.138,1.392,.013,0)],(.12,.25,1),1.11,.75,13,crest,True)
    strand([(.044,1.164,.119,.026),(.075,1.226,.117,.049),(.136,1.283,.095,.04),
            (.153,1.356,.061,0)],(.3,.14,1),1.02,.62,11,crest)
    strand([(.019,1.112,.18,.012),(.023,1.207,.192,.055),(-.029,1.277,.164,.066),
            (-.092,1.318,.129,.04),(-.148,1.384,.105,0)],(-.2,.2,1),1.19,.68,15,crest,True)
    strand([(-.025,1.151,-.11,.042),(.033,1.246,-.147,.084),(.046,1.286,-.201,.048),
            (-.127,1.273,-.31,0)],(0,.85,-.62),.81,.63,10,crest)


def cloud(p, at, size, bone, turn=1):
    """An auspicious cloud in raised silver: three round lobes, each with its own curl. at(x,y,out) maps onto the armour."""
    for x,y,r,way in [(0,.1,.62,1),(-.74,-.22,.44,-1),(.74,-.22,.44,1)]:
        n = 9
        ring = lambda k,o:[at((x+cos(tau*i/n)*r*k)*size*turn,(y+sin(tau*i/n)*r*k)*size,o) for i in range(n)]
        p.add([at(x*size*turn,y*size,.011),*ring(.72,.0105),*ring(1,.001)],[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],
              lambda i,q:WHITE if i <= n else SILVER*.69,bone,metal=.25)
        curl = [at((x+way*cos(a)*r*(.8-.114*a))*size*turn,(y+sin(a)*r*(.8-.114*a))*size,.0125) for a in [5.8*j/7 for j in range(8)]]
        p.tube(curl,[.11*size*r/.62]*7+[0],SHADE,bone,4)


def eyes(p, s, side):
    """A flattened upper lid casts a shadow over a deep green iris with a pale lower crescent."""
    b, pupil = 'eye.'+side, 'pupil.'+side
    x, y = EYE
    flip = lambda pts:[(s*a,c) for a,c in pts]
    ink, fold = rgb('200e0b'), rgb('d58162')
    outline = [(.039,.932),(.06,.948),(.096,.956),(.145,.963),(.153,.948),(.15,.919),
               (.137,.897),(.116,.879),(.091,.872),(.071,.876),(.053,.891),(.043,.912)]
    shape(p,flip(outline),(s*x,y),rgb('fffdf5'),b,.002,.001)
    # All the iris bands share edges. Constrain the top to the slope of the lash.
    rings = []
    for r in (0.,.43,.57,.72,.89,1.):
        ring = []
        for i in range(20):
            a = tau*i/20
            u = .041*r*cos(a)
            v = min(.046*r*sin(a),.034+.165*u)
            ring.append(p.face(s*(x+u),y+.004+v,.007+.003*(1-r*r)))
        rings.append(ring)
    dark = rgb('071612')
    greens = [dark, dark, rgb('22572a'), rgb('62c14c'), rgb('199553'), rgb('09271c')]
    def iris(j, i, q):
        light = ease(y+.027,y-.029,q.y)
        return dark*(1-light)+greens[j]*light
    p.grid(rings,iris,pupil)
    p.patch(s*x+.015,y+.015,.008,.009,rgb('ffffff'),pupil,.013,.001,10)
    p.patch(s*x-.019,y-.024,.0038,.004,rgb('ecffdf'),pupil,.012,.001,7)
    lid = [(.032,.926),(.05,.944),(.079,.955),(.117,.961),(.146,.965),(.169,.971)]
    p.line(flip(lid),[.0006,.0055,.0085,.0105,.009,.0004],ink,b,.014,count=14)
    p.line(flip([(.154,.964),(.154,.94),(.145,.911)]),[.006,.003,.0004],ink,b,.008)
    p.line(flip([(.13,.887),(.112,.875),(.089,.87),(.067,.875)]),[.0004,.0015,.0016,.0005],ink,b,.005)
    p.line(flip([(.044,.958),(.081,.975),(.141,.981)]),[.0004,.0017,.0002],fold,b,.003)
    p.line(flip([(.034,.966),(.064,.985),(.106,1.003),(.159,1.015)]),
           [.001,.009,.0078,.0006],DARK*.66,'brow.'+side,.012,count=10)


def headband(p):
    # The navy band has a deep central point and one continuous jade arabesque.
    span = [i*.075 for i in range(-17,18)]
    def band(a,v,o=.016):
        low = .968+.055*min(1,abs(a)/.66)
        return p.scalp(a,low+(1.102-low)*v,o)
    p.grid([[band(a,v,o) for a in span] for v,o in [(0,0),(.02,.016),(.47,.019),(.98,.016),(1,0)]],
           lambda j,i,q:NAVY*(.38,.53,1.17,.52,.42)[j],'head',WEAVE,closed=False)
    for v in (.035,.96):
        p.tube([band(a,v,.019) for a in span],[.0057]*len(span),JADE,'head',7,metal=.22)
    for s in (-1,1):
        def scroll(points):
            q = curve(points,18)
            p.tube([band(s*a,v,.023) for a,v in q],[.0048]*len(q),JADE*1.2,'head',6,metal=.2)
        scroll([(.024,.69),(.14,.776),(.268,.789),(.39,.65),(.52,.49),(.69,.57),(.84,.84)])
        scroll([(.036,.36),(.14,.22),(.303,.2),(.418,.34),(.443,.49),(.386,.53),(.359,.436)])
        scroll([(.31,.19),(.433,.12),(.605,.24),(.695,.39),(.82,.475)])
    c = band(0,.54,.023)
    # Deep bezel, bright top edge, green glass and two reflections.
    for r,o,tint in [(.034,0,rgb('062a32')),(.03,.004,JADE),(.026,.008,rgb('054a27'))]:
        p.oval(c+vec((0,0,o)),(r,r,.009),tint,'head',17,7,metal=.28)
    p.oval(c+vec((0,0,.014)),(.023,.023,.013),
           lambda j,i,q:rgb('045024')+rgb('73f720')*ease(c.y+.012,c.y-.023,q.y),'head',19,8,metal=.15)
    for x,y,r in [(-.009,.009,.0047),(-.002,.015,.002)]:
        p.oval(c+vec((x,y,.026)),(r,r,r*.55),rgb('faffea'),'head',8,4)


def head(p):
    first = len(p.verts)
    def complexion(j,i,q):
        cheek = ease(.106,.166,abs(q.x))*ease(.065,0,abs(q.y-.877))*ease(.06,.13,q.z)
        shade = .43*cheek+.28*ease(.94,1.002,q.y)+.16*ease(.12,.195,abs(q.x))
        return p.skin*(1-shade)+rgb('f48969')*shade
    p.grid([[p.scalp(tau*i/32+pi,r[0]) for i in range(32)] for r in curve(p.skull,19)],complexion,'head')
    p.lathe([(.705,.058,.052,0),(.75,.053,.05,0),(.81,.056,.052,.01)],p.skin,
            lambda q:{'spine':1-ease(.74,.8,q.y),'head':ease(.74,.8,q.y)},14)
    for side,s in [('L',1),('R',-1)]:
        eyes(p,s,side)
        w,d,z = p.level(.94)
        p.oval((s*(w+.01),.93,z-.004),(.022,.042,.03),p.skin,'head',10,6)
    p.oval(p.face(0,.872,.002),(.004,.005,.0035),p.skin*1.02,'head',8,5)
    # Project a small lopsided smile onto the cheeks. The opening still follows the lip bone.
    smile = [(-.032,.833),(-.016,.829),(.009,.829),(.035,.836),(.045,.845)]
    p.line(smile,[.0004,.0022,.0027,.0025,.0004],p.lips,'lip',.005,12)
    upper = curve(smile,11)
    for tint,rows,off in [('651f21',(0,.35,.7,1),.0055),('fff8eb',(.05,.25),.0065),('fe8b77',(.61,.81,.93),.007)]:
        p.grid([[p.face(x,y-.029*k*sin(pi*i/10)**.65,off) for i,(x,y) in enumerate(upper)]
                for k in rows],rgb(tint),'mouth',closed=False)
    headband(p)
    hair(p)
    for i in range(first,len(p.verts)):
        p.verts[i] = big(p.verts[i])


def body(p):
    loose = lambda v,q:.25*ease(.42,.24,q.y)
    span = lambda a,b,n:[a+(b-a)*i/n for i in range(n+1)]
    # Navy undersuit, then teal plate over the chest with a silver edge.
    p.lathe([(y,w,d,z) for y,w,d,z in p.body],NAVY,p.torso,28,2.3,14,cell=WEAVE,shade=.22)
    def sheet(at, tint, n, m, cell=PLAIN, **kw):
        p.grid([[at(i/n,j/m) for i in range(n+1)] for j in range(m+1)],tint,p.torso,cell,closed=False,flutter=loose,**kw)
    def rim(at, path, r, tint=SILVER, out=.006, n=6):
        p.tube([at(u,v,out) for u,v in path],[r]*len(path),tint,p.torso,n,metal=.55,flutter=loose)
    # A folded plate with a cloud covers the right breast.
    plate = drape(p,lambda v:-1.32+.05*v,lambda v:-.12-.06*v,.735,lambda u:.6-.012*u,lambda v:.02+.014*sin(pi*v))
    sheet(plate,TEAL,9,5,shade=.33,metal=.12)
    rim(plate,[(0,0)]+[(0,v) for v in span(.2,1,4)]+[(u,1) for u in span(.1,1,8)]+[(1,v) for v in span(.8,0,4)],.0095)
    cloud(p,lambda x,y,o:plate(.63+x*4.2,.635-y*7,o+.006),.049,p.torso)
    # The fold of the shirt on the other side.
    lapel = drape(p,lambda v:.1+.05*v,lambda v:1.3,.735,lambda u:.625+.02*u,lambda v:.012+.012*v)
    sheet(lapel,INDIGO,8,4,WEAVE)
    rim(lapel,[(u,1) for u in span(0,1,8)],.006,JADE)
    # Under the arms and across the back the armour runs on in one piece.
    back = drape(p,lambda v:1.32,lambda v:tau-1.34,.72,lambda u:.585,lambda v:.014+.01*sin(pi*v))
    sheet(back,DEEP,14,4,metal=.12)
    rim(back,[(u,1) for u in span(0,1,14)],.008)
    # Skirt of armour: a teal plate in front, navy plates with clouds at the sides, one long plate behind.
    for (a0,a1),top,low,lift,tint,edge in [((1.05,tau-1.05),.5,.307,.098,DEEP,.01),((-.84,.84),.5,.329,.09,TEAL,.012),((.48,1.62),.505,.353,.108,NAVY,.011),((-1.62,-.48),.505,.353,.108,NAVY,.011)]:
        n = max(6,round((a1-a0)*6))
        middle = tint is TEAL
        at = drape(p,lambda v,a0=a0:a0-.05*v,lambda v,a1=a1:a1+.05*v,top,
                   lambda u,low=low,middle=middle:low-(.042 if middle else .026)*sin(pi*u),lambda v,lift=lift:.018+lift*v)
        def facets(j,i,q):
            ridge = .5+.5*cos(2*pi*(i/n-.46))
            return tint*(.67+.54*ridge)*(.66 if j in (0,6) else 1.)
        sheet(at,facets,n,6,WEAVE if tint is NAVY else PLAIN,shade=.18,metal=.1)
        rim(at,[(0,v) for v in span(0,1,5)]+[(u,1) for u in span(1/n,1,n-1)]+[(1,v) for v in span(.8,0,4)],edge)
        if tint is NAVY:
            cloud(p,lambda x,y,o:at(.5+x*3.1,.64-y*5,o+.008),.062,p.torso)
    # The belt draws down into a pointed silver clasp. Raised ribs carry a jade cabochon.
    p.wrap(.489,.534,.034,INDIGO,32,metal=.22)
    p.wrap(.492,.506,.042,SILVER,32,metal=.42)
    p.wrap(.525,.537,.04,SILVER,32,metal=.42)
    def clasp(u,v,out=0.):
        x = (u-.5)*.19
        return p.chest(x,.548-v*(.075+.056*(1-abs(2*u-1))),.057+out-.06*x*x)
    sheet(clasp,NAVY,8,4,metal=.22)
    for v,r in [(.97,.013),(.68,.006)]:
        rim(clasp,[(u,v) for u in span(0,1,8)],r,WHITE,.009)
    c = clasp(.5,.32,.008)
    p.oval(c,(.036,.034,.014),SILVER,p.torso,12,6,metal=.45)
    p.oval(c+vec((0,0,.009)),(.024,.022,.013),JADE,p.torso,10,6,metal=.28)
    scarf(p)


def scarf(p):
    """A thick green scarf in folds round the neck, and two broad tails that fly out behind him."""
    for y,r,d,t,k in [(.738,.147,.143,.039,.76),(.775,.144,.145,.036,1.)]:
        n = 19
        p.tube([vec((-r*sin(a),y+.015*sin(2*a+y*90)+.012*cos(a),.01-d*cos(a))) for a in [tau*i/n for i in range(n+1)]],
               [t*(1+.14*sin(tau*i/n*3+y*50)) for i in range(n+1)],
               lambda j,i,q,k=k:GREEN*k*(.56 if i%3 == 2 else 1.),'spine',10,cell=WEAVE)
    p.oval((0,.77,-.13),(.05,.044,.034),GREEN*.92,'spine',10,6)
    for s in (-1,1):
        weight = lambda q:{'spine':1-ease(-.12,-.2,q.z),'cape':ease(-.12,-.2,q.z)}
        # The two edges follow different arcs. One silk end lifts outward, the other turns back.
        neck = [(.01,.74,-.13, .055,.781,-.125),(.105,.669,-.2, .19,.743,-.22)]
        if s < 0:
            hem = [(.212,.516,-.28, .336,.636,-.27),(.319,.405,-.33, .49,.563,-.31),
                   (.43,.358,-.32, .662,.523,-.355),(.548,.323,-.29, .747,.457,-.336),
                   (.619,.253,-.242, .803,.381,-.241),(.584,.168,-.189, .78,.298,-.165)]
        else:
            hem = [(.218,.517,-.29, .326,.662,-.274),(.353,.436,-.37, .499,.535,-.305),
                   (.446,.365,-.394, .604,.414,-.304),(.468,.292,-.376, .634,.282,-.256),
                   (.38,.206,-.297, .581,.172,-.177),(.34,.105,-.214, .525,.121,-.119)]
        rings = []
        for j,row in enumerate(curve(neck+hem,20)):
            u = j/19
            a,b = vec(row[:3]),vec(row[3:])
            ring = []
            for i in range(11):
                t = i/10
                q = a.lerp(b,t)
                q.z += (.026*sin(t*7+u*4)+.012*sin(t*13-u*5))*ease(0,.35,u)
                q.y += (.043*sin(pi*t)+.028*sin(t*tau+.55))*ease(.68,1,u)
                q.x = s*(q.x-.028*sin(pi*t)*ease(.75,1,u))
                ring.append(q)
            rings.append(ring)
        def silk(j,i,q):
            light = .5+.5*sin(i*.7+j/19*4)
            shade = .24+.84*ease(0,7,j)*ease(21,15,j)
            return (FOREST*(1-light)+GREEN*light)*shade*(.42 if i in (0,10) else 1.3)
        p.grid(rings,silk,weight,WEAVE,closed=False,flutter=lambda v,q:.72*v**1.2)


def legs(p):
    p.legs(INDIGO*1.25,DEEP,rgb('dfe8ee'),big=1.1)
    for side,s in [('L',1),('R',-1)]:
        knee,foot = REST['shin.'+side], REST['foot.'+side]
        shin, boot = 'shin.'+side, 'foot.'+side
        # A pointed knee guard, silver round the edge, a cloud at its foot.
        def guard(x, y, o=0.):
            r = .098+.012*cos(x*1.4)
            cx = foot.x+(knee.x-foot.x)*ease(.12,.3,y)
            return vec((cx+(r+o)*sin(x),y,.004+(r+o)*cos(x)))
        top = lambda x:.268+.05*max(0,1-abs(x)/.8)
        turns = [-1.25+2.5*i/12 for i in range(13)]
        p.grid([[guard(x,.15+(top(x)-.15)*v,.012*sin(pi*v)) for x in turns] for v in (0,.25,.5,.75,1)],lambda j,i,q:TEAL*(.48+.78*sin(i*pi/12)**2),shin,closed=False,shade=.28,metal=.15)
        edge = [guard(-1.25,.15)]+[guard(x,top(x),.003) for x in turns]+[guard(-x,.15,.003) for x in turns]
        p.tube(edge,[.0088]*len(edge),SILVER,shin,6,metal=.55)
        cloud(p,lambda x,y,o:guard(x*8.6,.19+y,o+.015),.051,shin)
        # The greave below it, and a silver bow over the instep.
        ring = lambda a,y:vec((foot.x+.092*sin(a),y,-.002+.092*cos(a)))
        for y,r in [(.142,.0095),(.1,.0065)]:
            p.tube([ring(tau*i/16,y) for i in range(17)],[r]*17,SILVER,shin,6,metal=.5)
        c = vec((foot.x,.092,.102))
        for q in (-1,1):
            p.tube([c,c+vec((q*.028,.02,.004)),c+vec((q*.054,.006,-.01)),c+vec((q*.03,-.012,.002)),c],[.006,.012,.011,.01,.005],WHITE,boot,6,8,metal=.3)
        p.oval(c+vec((0,0,.004)),(.012,.012,.01),SILVER,boot,8,5,metal=.5)
        p.tube([vec((foot.x+.079*sin(a),.05,.036+.121*cos(a))) for a in turns],[.0085]*13,SILVER,boot,6,metal=.5)


def arms(p):
    for side,s in [('L',1),('R',-1)]:
        a,e,h = (REST[k+side] for k in ('arm.','forearm.','hand.'))
        weight = lambda q,side=side:p.arm_weight(side,q)
        p.tube([vec((s*.09,.728,0)),vec((s*.14,.735,0)),a,a.lerp(e,.4),a.lerp(e,.75),e,e.lerp(h,.35),e.lerp(h,.75),h],
               [.056,.07,.077,.072,.067,.062,.06,.052,.042],NAVY,weight,15,16,cell=WEAVE,shade=.1)
        # Round shoulder plate in two layers, silver on the edges.
        axis = (e-a).normalized()
        f = vec((0,0,1)); f = (f-axis*f.dot(axis)).normalized(); u = axis.cross(f).normalized()*-s
        def cap(b, t, r):
            return a+axis*t+u*(r*cos(b))+f*(r*sin(b))
        fan = [-1.75+3.5*i/12 for i in range(13)]
        for t0,t1,r0,r1,tint in [(.035,.125,.09,.108,DEEP),(-.05,.072,.045,.106,TEAL)]:
            p.grid([[cap(b,t0+(t1-t0)*v-.012*abs(b)*v,r0+(r1-r0)*v**.55) for b in fan] for v in (0,.2,.5,.8,1)],tint,weight,closed=False,metal=.15)
            p.tube([cap(b,t1-.012*abs(b),r1+.002) for b in fan],[.009]*13,SILVER,weight,6,metal=.55)
        cloud(p,lambda x,y,o:cap(.55+x*9,.022-y,.099+o),.026,weight,s)
        bone, d = 'forearm.'+side, (h-e).normalized()
        f = vec((s*.35,.1,1)); f = (f-d*f.dot(d)).normalized()
        v = f.cross(d).normalized()
        at = lambda t,x=0.,y=0.:e.lerp(h,t)+f*x+v*y
        cuff = lambda t0,t1,r0,r1,tint,m=0.:p.tube([at(t0),at(t0+.02),at(t1-.02),at(t1)],[r0*.8,r0,r1,r1*.8],tint,bone,20,metal=m)
        if side == 'L':
            # The gauntlet arm: a flared teal cuff, silver bands, three blue feathers fanned over the forearm.
            cuff(.08,.95,.076,.072,TEAL,.15)
            for t,r in [(.1,.08),(.84,.077)]:
                cuff(t,t+.11,r,r+.002,SILVER,.55)
            # As the elbow bends to meet the grip, the outside of the wrist turns towards the viewer.
            f = (-f*.88+v*.48).normalized()
            v = f.cross(d).normalized()
            for k,y in enumerate((-.052,0,.052)):
                root = at(.83,.076,y*.64)
                tip = at(-.19-.14*(k == 1),.128,y*1.86)
                mid = root.lerp(tip,.5)+f*.022
                p.tube([root,root.lerp(mid,.5)+f*.008,mid,tip],[.015,.039,.048,0],lambda j,i,q:SKY*(.52+.78*ease(0,4,j))*(1 if i%2 else .45),bone,8,9,flat=.32,axis=f)
                p.tube([root+f*.01,mid+f*.013,tip.lerp(mid,.25)+f*.008],[.003,.0035,.001],rgb('bfe0ff'),bone,4,6)
            fist(p,side,s,TEAL*.95,lambda j,i,q:SILVER if j >= 3 else TEAL*1.05)
        else:
            # The bare-fingered glove, laced at the wrist.
            cuff(.45,1.0,.064,.058,TEAL,.1)
            for t in (.47,.9):
                cuff(t,t+.07,.068,.066,SILVER,.5)
            fist(p,side,s,TEAL,lambda j,i,q:TEAL*1.05 if j < 1 else p.skin)


def spear():
    """A jade dragon bites a broad leaf of steel; blue horsehair behind it, a silver flame at the butt."""
    p = Person('DragonSpear','ffffff',[])
    at = lambda x,y=0.,z=0.:REST['pole']+vec((x,y,z))
    rod = lambda rows,tint,m=.6,n=14,**kw:p.tube([at(x) for x,_ in rows],[r for _,r in rows],tint,'pole',n,metal=m,axis=(0,1,0),**kw)
    rod([(-.56,.0225),(.6,.0225)],lambda j,i,q:BLUE*(.48+.89*abs(sin(tau*i/9))),.35)
    for x in (-.3,.36):
        rod([(x-.012,.0225),(x-.01,.0275),(x+.01,.0275),(x+.012,.0225)],SILVER)
    # Blade: columns run edge, bevel, body, inlay, body, bevel, edge.
    across = [-1,-.6,-.34,-.3,0,.3,.34,.6,1]
    thick = [0,.0165,.021,.0165,.02,.0165,.021,.0165,0]
    edge, steel, groove = rgb('eefaff'), rgb('879eb2'), rgb('334854')
    outline = curve([(.86,.03),(.9,.062),(.925,.104),(.96,.094),(1.06,.085),(1.18,.074),(1.3,.05),(1.38,.027),(TIP,0)],27)
    for face in (-1,1):
        rings = []
        for j,(x,w) in enumerate(outline):
            thin = 1-.8*ease(1.2,TIP,x)
            # The shoulders of the blade sweep back into barbs.
            rings.append([at(x-.06*abs(k)**3*max(0,1-abs(x-.925)/.05),w*k,face*t*thin) for k,t in zip(across,thick)])
        def tone(j, k, q):
            x = outline[j][0]
            inlay = ease(.93,.97,x)*ease(1.3,1.22,x)
            base = edge if k in (0,8) else steel*(1.28 if k == 1 else .73 if k == 7 else 1.)
            if k in (3,4,5):
                return steel+(DEEP*1.25-steel)*inlay
            return base+(groove-base)*(inlay if k in (2,6) else 0)*.7
        p.grid(rings,tone,'pole',closed=False,metal=.8)
        # Silver tongues over the root of the blade and a jade vein in the inlay.
        p.tube([at(.97,-.012,face*.021),at(1.03,.012,face*.022),at(1.1,-.01,face*.021),at(1.17,.006,face*.02),at(1.25,0,face*.017)],[.002,.0055,.006,.0045,0],MINT,'pole',5,11,metal=.3)
        for s in (-1,1):
            p.tube([at(.84,s*.03,face*.03),at(.92,s*.05,face*.026),at(1.0,s*.022,face*.026)],[.016,.013,0],SILVER,'pole',7,7,flat=.6,metal=.7)
        p.tube([at(.86,0,face*.034),at(.94,0,face*.032),at(1.04,0,face*.024)],[.018,.015,0],SILVER*1.1,'pole',7,7,flat=.6,metal=.7)
    # The dragon's head, the same on both faces of the blade.
    shell = [(.62,.03,.03),(.65,.056,.05),(.69,.074,.062),(.735,.077,.064),(.775,.064,.058),(.81,.05,.052),(.85,.048,.05),(.885,.045,.042),(.905,.03,.026)]
    rings = [[at(x,w*cos(tau*i/16),d*sin(tau*i/16)) for i in range(16)] for x,w,d in curve(shell,17)]
    p.grid(rings,lambda j,i,q:MINT*(.26+.84*abs(sin(tau*i/16))),'pole',caps=(True,True),metal=.12)
    pale, green = MINT*1.12, rgb('247558')
    for z in (-1,1):
        blob = lambda x,y,d,size,tint,n=10:p.oval(at(x,y,z*d),size,tint,'pole',n,6,metal=.1)
        blob(.855,0,.044,(.03,.034,.02),pale,12)
        blob(.79,0,.056,(.05,.018,.016),pale)
        blob(.71,0,.06,(.034,.02,.018),green)
        p.tube([at(.72,0,z*.07),at(.67,0,z*.088),at(.61,0,z*.074)],[.017,.015,0],MINT,'pole',7,6)
        for s in (-1,1):
            blob(.875,s*.017,.056,(.011,.0105,.0095),green,8)
            blob(.879,s*.018,.063,(.005,.0055,.004),rgb('1c5a3a'),6)
            # Slanted glaring eyes under heavy brows.
            blob(.765,s*.036,.052,(.02,.014,.013),rgb('fbfff2'),9)
            blob(.77,s*.034,.0625,(.007,.0065,.005),rgb('17301f'),7)
            p.tube([at(.785,s*.015,z*.067),at(.755,s*.034,z*.071),at(.725,s*.062,z*.058)],[.006,.0135,.004],green,'pole',7,7)
            # Horns sweep back and curl out, whiskers roll up beside them.
            p.tube([at(.7,s*.034,z*.048),at(.62,s*.064,z*.05),at(.53,s*.082,z*.034),at(.46,s*.118,z*.02)],[.015,.0155,.0115,0],rgb('86bb72'),'pole',8,10)
    for s in (-1,1):
        spiral = [(.8,.05),(.74,.1),(.66,.128),(.59,.128),(.56,.158),(.58,.186),(.612,.18),(.608,.16)]
        p.tube([at(x,s*y) for x,y in spiral],[.009,.0095,.0085,.0075,.0065,.0055,.0045,.001],MINT,'pole',6,18)
        for x,y,long,rise in [(.75,.06,.1,.075),(.71,.064,.11,.055),(.8,.048,.08,.06)]:
            p.tube([at(x,s*y),at(x-long*.45,s*(y+rise*.75)),at(x-long,s*(y+rise))],[.021,.016,0],green*1.1,'pole',7,6,flat=.55)
    # Silver leaves clasp the shaft behind the horsehair.
    for x,r in [(.5,.043),(.455,.039),(.41,.035)]:
        rod([(x-.052,.024),(x-.03,.03),(x,r),(x+.006,r*.72)],lambda j,i,q:SILVER*(1.12 if i%2 else .8),.6,12)
    p.tube([at(x) for x in (.66,.62,.57,.52,.48)],[.034,.056,.06,.048,.026],lambda j,i,q:BLUE*(.72+.4*(i%2)),'pole',16,8,cell=HAIR,axis=(0,1,0),flutter=lambda v,q:.3*v)
    for i in range(12):
        b = tau*i/12
        r = lambda x,k:at(x,k*cos(b),k*sin(b))
        p.tube([r(.64,.034),r(.57,.056),r(.48,.054),r(.385-.024*(i%3),.04+.016*(i%2))],[.012,.019,.0155,0],BLUE*(.85+.4*(i%2)),'pole',6,7,cell=HAIR,flutter=lambda v,q:.45*v)
    # Butt: layered silver leaves, a green jade ring, then a flame of silver petals.
    for x,r in [(-.52,.042),(-.56,.046),(-.6,.05)]:
        rod([(x+.05,.024),(x+.03,.03),(x,r),(x-.006,r*.72)],lambda j,i,q:SILVER*(1.12 if i%2 else .8),.6,12)
    rod([(-.615,.03),(-.622,.05),(-.645,.058),(-.668,.05),(-.675,.03)],GEM*.62,.25,18,count=7)
    p.oval(at(-.74),(.075,.034,.034),SILVER,'pole',12,7,metal=.65)
    for i in range(6):
        b = tau*i/6
        r = lambda x,k:at(x,k*cos(b),k*sin(b))
        long = BUTT if i%2 == 0 else -.82
        p.tube([r(-.672,.02),r(-.71,.05),r(-.765,.046),r(long,.012 if i%2 == 0 else .03)],[.014,.024,.019,0],lambda j,i,q:WHITE*(.72+.3*(i%2)),'pole',7,8,flat=.6,axis=(0,cos(b),sin(b)),metal=.6)
    return p


def person():
    p = Person('ZhaoYun',SKIN,[(.298,.166,.14,0),(.34,.172,.146,.002),(.43,.168,.142,.004),(.5,.162,.138,.006),(.58,.17,.142,.008),
               (.66,.182,.142,.006),(.72,.168,.122,.002),(.76,.12,.096,0),(.785,.08,.076,0)])
    p.lips = rgb('803525')
    p.skull = [(y,w*(1-.12*ease(.94,.81,y)),d,z) for y,w,d,z in p.skull]
    legs(p)
    body(p)
    arms(p)
    head(p)
    return p


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.fps = 30
    material = patterns()
    rig = kit.armature(scene)
    rig.name = rig.data.name = 'General'
    meshes = [person().finish(rig,material,scene,25000), spear().finish(rig,material,scene,5200)]
    motions.bake_actions(rig,kit.TO_BLENDER,meshes)
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'zhao_yun.blend'),compress=True)
    # The game paints him with the townsfolk atlas it already carries, so none is exported.
    result = bpy.ops.export_scene.gltf(
        filepath=str(HERE.parent/'game/assets/heroes/zhao_yun.glb'),export_format='GLB',export_yup=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_animations=True,export_skins=True,export_frame_range=False,export_image_format='NONE',
        export_optimize_animation_size=True,export_leaf_bone=False,export_vertex_color='ACTIVE')
    assert result == {'FINISHED'}
