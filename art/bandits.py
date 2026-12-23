"""Build the three Yellow Turban bandits and their leader Zhang Jiao on the townsfolk skeleton, with their fighting moves.
blender -b --factory-startup --python-exit-code 1 -P art/bandits.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from townsfolk import blinks, knot, turn
from townsfolk_kit import (CHECK, CLOUD, HAIR, REST, SCALE, WEAVE, WOOD,
                           Person, armature, bake, curve, ease, patterns, rgb, solve)

GOLD, CREAM, YELLOW, OCHRE = rgb('e0a63c'), rgb('ffeccb'), rgb('ffc21f'), rgb('c98512')
IRON, EDGE, DARK, RED = rgb('5d6470'), rgb('e6edf2'), rgb('2b2226'), rgb('b9302a')
LEATHER, HIDE = rgb('6d4029'), rgb('4a2c20')
R, L = REST['hand.R'], REST['hand.L']
# The bandits wear no straw, so that atlas cell holds the key-fret woven into Zhang Jiao's trims.
FRET = 3


def fret():
    unit = np.array([[int(c) for c in row] for row in ('0000000','0111110','0100000','0111110','0000010','0111110')])
    v,u = np.indices((256,256))
    return np.where(unit[(v*48//256)%6,u*7//256],1.,.07)


def track(t, rows):
    """Eased interpolation. Each row is a time followed by any number of values."""
    for a,b in zip(rows,rows[1:]):
        if t <= b[0]:
            k = ease(a[0],b[0],t)
            return [x+(y-x)*k for x,y in zip(a[1:],b[1:],strict=True)]
    return list(rows[-1][1:])


def turban(p, lift=0., tails=1.):
    """Cloth wound round the head in overlapping rolls, tied behind the wearer's left ear."""
    p.cap(OCHRE,lambda a:1.045+lift,.03,cell=WEAVE)
    for k,(y,off,tilt,size) in enumerate([(1.068,.03,.02,.034),(1.1,.036,-.028,.036),(1.136,.034,.03,.036),(1.168,.026,-.02,.034)]):
        path = [p.scalp(tau*i/20,min(1.178,y+lift+tilt*sin(tau*i/20+k)),off) for i in range(21)]
        p.tube(path,[size]*21,YELLOW*(1-.05*(k%2)),'head',9,flat=.62,cell=WEAVE)
    p.oval((0,1.205+lift,-.01),(.1,.036,.09),YELLOW,'head',14,6,cell=WEAVE)
    at = p.scalp(2.2,1.09+lift,.05)
    knot(p,at,YELLOW,'head',.034,[[(.05,-.05,-.04),(.1*tails,-.2*tails,-.1)],[(.01,-.07,-.06),(.02,-.27*tails,-.13)]],.036,.95)


def rags(p, color, hem, n=9, drop=.05):
    """Torn hem: long uneven points hanging below a robe."""
    w,d,z = p.row(hem+.02)
    for k in range(n):
        a = tau*k/n+.2
        long = drop*(1+.5*sin(k*2.7))
        for y0,y1 in [(hem+.03,hem-long)]:
            c = vec((w*sin(a),0,z+d*cos(a)))
            side = vec((cos(a),0,-sin(a)))*.072
            p.grid([[c*1.0+side*s*q+vec((0,y,0)) for s in (-1,0,1)] for y,q in ((y0,1.),((y0+y1)/2,.72),(y1,.08))],
                   color,p.torso,WEAVE,closed=False,flutter=lambda v,q:.35*v)


def vest(p, color, trim, lo, gap=.3, cell=WEAVE):
    """Open sleeveless jacket with a rolled edge."""
    rings = []
    for y,o in [(lo,.022),(lo+.08,.023),(.47,.022),(.56,.022),(.65,.022),(.71,.02),(.75,.012)]:
        w,d,z = p.row(y)
        g = gap+.14*ease(.55,.75,y)
        rings.append([((w+o)*sin(g+(tau-2*g)*k/22),y,z+(d+o)*cos(g+(tau-2*g)*k/22)) for k in range(23)])
    p.grid(rings,color,p.torso,cell,closed=False,flutter=lambda v,q:.2*ease(.42,.3,q.y))
    for s in (0,-1):
        p.tube([r[s] for r in rings],[.013]*len(rings),trim,p.torso,7,cell=HAIR)


def scar(p, points):
    p.line(points,[.001,.0045,.0045,.001],p.skin*.55+RED*.25,off=.004)


def shaft(p, n, bone):
    """An arrow along +Z from its nock."""
    p.tube([n,n+vec((0,0,.44))],[.0065,.0065],rgb('c99a58'),bone,6)
    p.tube([n+vec((0,0,.43)),n+vec((0,0,.445)),n+vec((0,0,.51))],[.008,.021,0],EDGE,bone,6,metal=.7)
    for s in (0,2*pi/3,4*pi/3):
        side = vec((cos(s),sin(s),0))*.034
        p.grid([[n+vec((0,0,z)),n+vec((0,0,z))+side*w] for z,w in [(.02,.6),(.035,1),(.09,.9),(.12,.1)]],YELLOW,bone,closed=False)


def stubble(p, color, top=.862, wide=1.):
    p.lathe([(.775,.07*wide,.07,.052),(.79,.125*wide,.105,.048),(.812,.168*wide,.128,.044),(.838,.192*wide,.118,.044),
             (top,.19*wide,.07,.05)],color,'head',20,2.1,8,cell=HAIR)


# --- the cast -------------------------------------------------------------------

def soldier():
    """Foot bandit: lean and scarred, one shoulder plate and a broad notched sabre."""
    cloth = rgb('8c6b45')
    p = Person('Soldier','d99a6c',[(.24,.236,.2,0),(.33,.216,.184,0),(.43,.188,.16,0),(.5,.19,.165,.004),(.6,.206,.174,.01),
               (.68,.196,.15,.004),(.735,.142,.11,0),(.77,.085,.076,0),(.782,.074,.07,0)])
    p.legs(rgb('4c4038'),HIDE,rgb('b98a50'),trim=CREAM*.7,big=1.04)
    p.robe(cloth,WEAVE,folds=.02,hem=.35)
    rags(p,cloth*.86,.24)
    p.collar(CREAM*.8,rgb('5e4128'),.56)
    vest(p,LEATHER,rgb('c9a878'),.34)
    p.wrap(.425,.482,.03,YELLOW,cell=WEAVE)
    knot(p,p.chest(.07,.452,.04),YELLOW,p.torso,.024,[[(.02,-.07,.03),(.035,-.19,.04)],[(-.02,-.06,.03),(-.025,-.15,.04)]],.024,.8)
    for side,s in [('L',1),('R',-1)]:
        p.sleeve(side,cloth,rgb('5e4128'),bare=True,puff=.076)
        p.hand(side,side == 'R')
        a,e,h = (REST[k+side] for k in ('arm.','forearm.','hand.'))
        p.tube([e.lerp(h,.3),e.lerp(h,.36),e.lerp(h,.84),e.lerp(h,.9)],[.05,.058,.05,.042],CREAM*.82,
               lambda q,side=side:p.arm_weight(side,q),12,cell=CHECK)
    # Iron plate on the sword arm, strapped across the chest.
    a,e = REST['arm.R'],REST['forearm.R']
    d = (e-a).normalized()
    p.tube([a-d*.05+d*.15*u for u in (0,.15,.45,.8,1)],[.03,.082,.106,.112,.1],IRON,'arm.R',18,cell=SCALE,metal=.55)
    p.tube([a+d*.09,a+d*.095,a+d*.11,a+d*.115],[.1,.116,.116,.1],GOLD,'arm.R',16,metal=.6)
    p.band([(-.15,.72),(-.05,.65),(.06,.58),(.15,.5)],.019,HIDE,.036,9)
    p.head('5a3a22','2f1c16',.95,1.55,smile=-1.1,eye=.92,narrow=.2,nose=1.1)
    p.cap(rgb('2f1c16'),lambda a:1.06-.12*ease(.8,1.2,abs(a))-.1*ease(1.5,2.4,abs(a)),.012)
    turban(p)
    stubble(p,p.skin*.62,.85)
    p.line([(-.036,.846),(-.012,.855),(.012,.855),(.036,.844)],[.001,.0055,.0055,.001],rgb('4a1d1a'),off=.024)
    scar(p,[(-.15,.985),(-.125,.94),(-.115,.89),(-.09,.86)])
    # Sabre: the spine is straight, the edge swells towards a clipped point.
    g = R+vec((0,0,.052))
    p.tube([g+vec((0,-.075,0)),g+vec((0,.07,0))],[.016,.0155],HIDE,'hand.R',9,cell=CHECK)
    p.tube([g+vec((0,-.112+.034*cos(q),.034*sin(q))) for q in [tau*k/12 for k in range(13)]],[.0095]*13,GOLD,'hand.R',7,axis=(1,0,0),metal=.7)
    p.oval(g+vec((0,.078,.008)),(.034,.013,.052),GOLD,'hand.R',14,5,metal=.7)
    rings = []
    for y,back,edge in [(.08,-.026,.03),(.18,-.027,.036),(.3,-.028,.048),(.42,-.028,.064),(.5,-.026,.076),(.545,-.02,.066),(.59,-.012,.036),(.625,.0,.004)]:
        mid = back*.2+edge*.35
        rings.append([g+vec(q) for q in ((.0085,y,back),(.0085,y,mid),(0,y,edge),(-.0085,y,mid),(-.0085,y,back))])
    p.grid(rings,lambda j,i,q:EDGE if i == 2 else IRON*1.7,'hand.R',metal=.75,caps=(True,True))
    p.tube([g+vec((0,-.14,0)),g+vec((.01,-.19,-.02)),g+vec((.02,-.27,-.03))],[.012,.02,.012],RED,'hand.R',7,cell=HAIR,flutter=lambda v,q:.6*v)

    def ready(a):
        return {'R':((-.33,.53+.008*sin(a),.17),turn(-38,34,-14)),'L':((.31,.56,.14+.008*sin(a)),None)}
    def idle(t):
        a = tau*t
        return solve(a,low=-.022,stance=.045,turn=-10+3*sin(a),lean=5,look=8+7*sin(a),nod=-4,blink=blinks(t,.3,.72),hands=ready(a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=11,nod=-7,hands={'R':((-.36,.6+.02*cos(2*a),.02),turn(-30,-28,-20))})
    def attack(t):
        # Hand R (x y z), blade yaw/pitch/roll, body turn, lean, crouch, lunge.
        x,y,z,yaw,pitch,roll,twist,lean,low,lunge = track(t,[
            (0,-.33,.53,.17,-38,34,-14,-10,5,-.022,0),(.3,-.33,.93,-.04,-10,-46,-16,-34,-9,-.03,-.03),
            (.43,-.32,.96,-.06,-8,-54,-18,-38,-11,-.036,-.04),(.5,-.05,.62,.33,8,80,10,18,13,-.045,.1),
            (.56,.08,.45,.28,20,108,24,36,14,-.05,.13),(.7,.07,.45,.27,18,105,22,32,12,-.045,.12),(1,-.33,.53,.17,-38,34,-14,-10,5,-.022,0)])
        return shift(solve(0,low=low,stance=.045+lunge*.7,turn=twist,lean=lean,look=-twist*.35,nod=-lean*.4,blink=0,
                     hands={'R':((x,y,z),turn(yaw,pitch,roll)),'L':((.33,.6,-.02-.1*lunge),None)}),(0,0,lunge*.6))
    return p,{'Idle':(90,idle),'Run':(32,run),'Attack':(42,attack),**falls(ready)}


def shield():
    """Shield bandit: a barrel of a man behind a painted tiger shield, with an iron-studded club."""
    cloth = rgb('6d5a49')
    p = Person('Shield','c98a60',[(.22,.262,.226,0),(.32,.262,.23,.01),(.42,.262,.236,.024),(.52,.262,.238,.03),(.61,.252,.215,.022),
               (.69,.212,.162,.008),(.745,.14,.108,0),(.782,.088,.08,0)],head=(1.07,1.04),puff=.03)
    p.legs(rgb('3b332f'),HIDE,rgb('a8793f'),trim=GOLD*.8,big=1.14)
    p.robe(cloth,WEAVE,folds=.014,hem=.3,n=22,count=10)
    rags(p,cloth*.82,.22,10,.045)
    # Leather breastplate with iron studs over the belly.
    rows = []
    for y,o in [(.45,.004),(.456,.022),(.53,.026),(.62,.026),(.69,.022),(.735,.014),(.742,0)]:
        w,d,z = p.row(y)
        rows.append((y,w+o,d+o,z))
    p.lathe(rows,LEATHER,p.torso,28,2.3,cell=SCALE)
    for y in (.52,.6,.675):
        for x in (-.13,-.045,.045,.13):
            p.oval(p.chest(x,y,.028),(.015,.015,.012),GOLD,p.torso,9,4,metal=.65)
    p.wrap(.41,.482,.036,YELLOW,cell=WEAVE)
    p.oval(p.chest(0,.446,.036),(.056,.046,.018),IRON*1.4,p.torso,16,6,metal=.6)
    p.oval(p.chest(0,.446,.052),(.03,.026,.01),GOLD,p.torso,12,5,metal=.7)
    # Fur mantle: overlapping tufts round the shoulders.
    for row,(y,r,n) in enumerate([(.735,.205,12),(.772,.165,10)]):
        for k in range(n):
            a = tau*(k+.5*row)/n
            c = vec((r*1.12*sin(a),y,r*.86*cos(a)))
            out = vec((sin(a),-.62,cos(a)*.85)).normalized()
            p.tube([c-out*.045,c+out*.02,c+out*.075,c+out*.115],[.032,.05,.035,0],rgb('8a6a4c')*(1-.16*((k+row)%2)),'spine',7,cell=HAIR)
    for side in 'LR':
        p.sleeve(side,cloth,rgb('4b3a2e'),bare=True,puff=.09)
        p.hand(side,True)
        e,h = REST['forearm.'+side],REST['hand.'+side]
        p.tube([e.lerp(h,.28),e.lerp(h,.34),e.lerp(h,.82),e.lerp(h,.88)],[.056,.068,.06,.05],IRON,
               lambda q,side=side:p.arm_weight(side,q),14,metal=.5)
    beard = rgb('2a1a16')
    p.head('4a2e1c','2a1a16',.85,1.9,smile=-.8,eye=.86,narrow=.24,nose=1.5)
    p.cap(beard,lambda a:1.05-.13*ease(.75,1.15,abs(a))-.1*ease(1.5,2.4,abs(a)),.014)
    turban(p,.004,.8)
    # Bristling beard in separate locks under a heavy moustache.
    p.lathe([(.735,0,0,.12),(.745,.07,.05,.12),(.775,.14,.09,.115),(.812,.19,.105,.105),(.845,.212,.08,.095),(.868,.2,.03,.09)],
            beard,'head',22,2.,9,cell=HAIR)
    for k in range(-4,5):
        a = k*.27
        c = vec((.165*sin(a),.79+.012*abs(k),.075+.13*cos(a)))
        p.tube([c+vec((0,.03,0)),c+vec((.03*sin(a),-.035,.02)),c+vec((.075*sin(a),-.095+.008*abs(k),.03*cos(a)))],[.03,.028,0],beard*1.25,'head',7,cell=HAIR)
    for s in (-1,1):
        p.tube([p.face(s*.004,.882,.012),p.face(s*.04,.88,.026),p.face(s*.09,.858,.026),p.face(s*.135,.85,.02)],[.008,.021,.017,.001],beard*1.25,'head',8,9,cell=HAIR)
    p.oval((0,.838,.192),(.03,.0085,.009),rgb('6a1f1c'),'head',10,4)
    # Club: a hardwood head bound in iron and ringed with studs.
    g = R+vec((0,0,.052))
    p.tube([g+vec((0,-.1,0)),g+vec((0,.14,0))],[.018,.02],HIDE,'hand.R',9,cell=CHECK)
    p.oval(g+vec((0,-.105,0)),(.028,.022,.028),IRON,'hand.R',10,5,metal=.6)
    p.lathe([(g.y+y,r,r,g.z,g.x) for y,r in [(.13,.022),(.16,.042),(.26,.062),(.38,.074),(.45,.066),(.48,.03),(.484,0)]],
            rgb('7b4a2b'),'hand.R',16,2.,7,cell=WOOD)
    for y,r in [(.17,.05),(.45,.071)]:
        p.lathe([(g.y+y-.014,r*.9,r*.9,g.z,g.x),(g.y+y-.012,r+.007,r+.007,g.z,g.x),(g.y+y+.012,r+.007,r+.007,g.z,g.x),
                 (g.y+y+.014,r*.9,r*.9,g.z,g.x)],IRON,'hand.R',16,metal=.6)
    for j,(y,r) in enumerate([(.23,.056),(.305,.066),(.38,.073)]):
        for k in range(6):
            a = tau*(k+.5*(j%2))/6
            out = vec((sin(a),.12,cos(a)))
            c = g+vec((r*sin(a),y,r*cos(a)))
            p.tube([c-out*.012,c+out*.012,c+out*.05],[.019,.017,0],EDGE,'hand.R',6,metal=.7)
    # Shield: domed lacquer boards with a snarling tiger.
    c = L+vec((0,.02,.085))
    def dish(r,a,up=0.):
        return c+vec((r*sin(a),r*cos(a),.075*(1-(r/.29)**2)+up))
    def disc(radii,color,up=0.,metal=0.,cell=WOOD):
        p.grid([[dish(r,tau*k/24,u+up) for k in range(24)] for r,u in radii],color,'hand.L',cell,metal=metal)
    disc([(.262,-.012),(.0,-.02)],HIDE)
    disc([(.27,0),(.14,.0),(.0,0)],rgb('b3352a'))
    p.tube([dish(.276,tau*k/24) for k in range(25)],[.021]*25,IRON,'hand.L',7,metal=.6)
    for k in range(10):
        p.oval(dish(.276,tau*(k+.5)/10,.018),(.013,.013,.01),GOLD,'hand.L',8,4,metal=.7)
    def paint(x,y,rx,ry,color,up,tilt=0.,point=0.):
        """A raised painted shape. point pinches both ends."""
        rings = []
        for q in (1.,.02):
            ring = []
            for k in range(12):
                a = tau*k/12
                u,v = rx*q*cos(a), ry*q*sin(a)*(1-point*abs(cos(a))**1.5)
                X,Y = x+u*cos(tilt)-v*sin(tilt), y+u*sin(tilt)+v*cos(tilt)
                r = min(.268,(X*X+Y*Y)**.5)
                ring.append(c+vec((X,Y,.075*(1-(r/.29)**2)+up+.007*(1-q))))
            rings.append(ring)
        p.grid(rings,color,'hand.L')
    amber, ink = rgb('ffb02e'), rgb('241318')
    paint(0,-.012,.19,.178,amber,.004)
    for s in (-1,1):
        paint(s*.145,.135,.05,.05,amber,.005); paint(s*.145,.135,.027,.027,ink,.011)
        paint(s*.08,.035,.056,.038,CREAM,.011,s*.3,.3); paint(s*.074,.03,.022,.027,ink,.019)
        paint(s*.078,.092,.07,.02,ink,.012,s*.42,.5)
        paint(s*.158,-.01,.036,.0105,ink,.011,-s*.25,.7); paint(s*.153,-.055,.036,.0105,ink,.011,s*.1,.7)
        paint(s*.05,-.07,.05,.034,CREAM,.011)
    for x,y,w,tilt in [(0,.142,.032,pi/2),(-.036,.137,.025,1.9),(.036,.137,.025,1.24)]:
        paint(x,y,w,.0105,ink,.012,tilt,.6)
    paint(0,-.032,.032,.021,ink,.02); paint(0,-.122,.082,.034,rgb('5c1015'),.013)
    for s in (-1,1):
        for x,y,h in [(.052,-.116,-.046),(.05,-.142,.03)]:
            q = vec((s*x,y,0)); z = .075*(1-(q.length/.29)**2)+.02
            p.tube([c+q+vec((0,-h*.35,z)),c+q+vec((0,h*.65,z))],[.0125,0],CREAM,'hand.L',6)

    up = lambda a:((.1,.6+.006*sin(a),.3),turn(-8,-4,0))
    rest = lambda a:{'L':((.24,.52+.006*sin(a),.25),turn(16,-4,0)),'R':((-.37,.5,.1),turn(-20,8,-26))}
    def idle(t):
        a = tau*t
        return solve(a,low=-.018,stance=.04,turn=4*sin(a),lean=3,look=6*sin(a),nod=-3,blink=blinks(t,.4,.8),hands=rest(a))
    def block(t):
        a = tau*t
        return solve(a,low=-.05,stance=.07,turn=-14,lean=11,look=12,nod=-9,blink=0,hands={'L':up(a),'R':((-.36,.6,-.02),turn(-10,-30,-24))})
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=9,nod=-6,hands={'L':up(2*a),'R':((-.37,.58,-.02),turn(-10,-34,-24))})
    def attack(t):
        x,y,z,pitch,roll,twist,lean,low,lunge,lx,lz = track(t,[
            (0,-.37,.5,.1,8,-26,0,3,-.018,0,.24,.25),(.32,-.32,.96,-.03,-36,-12,-32,-9,-.024,-.03,.27,.2),
            (.45,-.31,.98,-.05,-44,-12,-36,-12,-.03,-.04,.28,.18),(.53,-.06,.6,.34,78,6,22,14,-.05,.1,.32,.02),
            (.58,.0,.5,.3,98,10,30,16,-.05,.12,.33,.0),(.74,.0,.5,.3,96,10,27,14,-.045,.11,.33,.0),(1,-.37,.5,.1,8,-26,0,3,-.018,0,.24,.25)])
        return shift(solve(0,low=low,stance=.05+lunge*.6,turn=twist,lean=lean,look=-twist*.35,nod=-lean*.4,
                     hands={'R':((x,y,z),turn(0,pitch,roll)),'L':((lx,.52,lz),turn(30,-4,0))}),(0,0,lunge*.6))
    return p,{'Idle':(90,idle),'Block':(60,block),'Run':(32,run),'Attack':(45,attack),**falls(rest)}


def archer():
    """Archer: masked and hooded in patched green, with a horn bow and a full quiver."""
    cloth, mask = rgb('55683a'), rgb('8f2c2a')
    p = Person('Archer','e0a57a',[(.27,.226,.192,0),(.35,.202,.174,0),(.43,.168,.146,0),(.5,.166,.146,.003),(.6,.184,.156,.008),
               (.68,.18,.138,.003),(.735,.134,.104,0),(.77,.082,.074,0),(.782,.072,.068,0)],head=(.98,.99))
    p.legs(rgb('5a4a3a'),LEATHER,rgb('c99a58'),trim=YELLOW*.8)
    p.robe(cloth,WEAVE,trim=rgb('37451f'),folds=.016,hem=.4)
    p.collar(CREAM*.85,rgb('37451f'),.57)
    # Patches with visible stitches.
    for x,y,color in [(-.09,.36,'b98a50'),(.1,.6,'7c5a34')]:
        p.band([(x,y+.04),(x,y),(x,y-.04)],.036,rgb(color),.012,4,cell=CHECK)
    p.wrap(.425,.475,.022,YELLOW,cell=WEAVE)
    knot(p,p.chest(-.08,.45,.034),YELLOW,p.torso,.021,[[(-.02,-.07,.02),(-.03,-.18,.03)],[(.02,-.05,.02),(.03,-.13,.03)]],.02,.8)
    p.band([(.13,.73),(.04,.65),(-.05,.57),(-.13,.49)],.017,HIDE,.018,9)
    for side in 'LR':
        p.sleeve(side,cloth,rgb('37451f'),wide=.052,puff=.068)
        p.hand(side,True)
        e,h = REST['forearm.'+side],REST['hand.'+side]
        p.tube([e.lerp(h,.3),e.lerp(h,.36),e.lerp(h,.86),e.lerp(h,.92)],[.058,.068,.06,.05],LEATHER,
               lambda q,side=side:p.arm_weight(side,q),12)
        for u in (.45,.72):
            p.tube([e.lerp(h,u-.03),e.lerp(h,u+.03)],[.069,.067],CREAM*.8,lambda q,side=side:p.arm_weight(side,q),12)
    p.head('4d6b2e','33211a',.8,1.2,smile=0,eye=1.02,narrow=.2)
    p.cap(rgb('33211a'),lambda a:1.045+.02*cos(9*a)*ease(1.,.6,abs(a))-.11*ease(.7,1.1,abs(a))-.12*ease(1.5,2.4,abs(a)),.016)
    turban(p,.012,1.15)
    # Mask: one cloth over the nose, knotted behind, with a loose point in front.
    rings = []
    for y,o in [(.778,.006),(.795,.016),(.835,.018),(.875,.019),(.902,.018),(.908,.004)]:
        rings.append([p.scalp(tau*i/26+pi,y+(.018*max(0,cos(tau*i/26+pi))**3 if y > .87 else 0),o) for i in range(26)])
    p.grid(rings,mask,'head',WEAVE)
    p.grid([[vec((x*w,y,.17+z-.05*abs(x)*w/.12)) for x in (-1,-.5,0,.5,1)] for y,w,z in [(.81,.12,.0),(.765,.095,.015),(.71,.05,.02),(.665,.004,.012)]],
           mask*.88,'head',WEAVE,closed=False,flutter=lambda v,q:.35*v)
    # Quiver over the right shoulder, fletchings up.
    q0,q1 = vec((.06,.42,-.2)),vec((-.12,.8,-.215))
    p.tube([q0,q0.lerp(q1,.05),q0.lerp(q1,.95),q1],[.045,.056,.066,.06],LEATHER,'spine',12,cell=CHECK)
    for u in (.1,.9):
        p.tube([q0.lerp(q1,u-.03),q0.lerp(q1,u+.03)],[.066,.07],GOLD,'spine',12,metal=.4)
    d = (q1-q0).normalized()
    for k in range(5):
        c = q1+vec((.034*cos(tau*k/5),0,.034*sin(tau*k/5)))
        p.tube([c,c+d*.13],[.006,.006],rgb('b98a50'),'spine',5)
        for s in (0,pi/2):
            side = vec((cos(s+k),0,sin(s+k)))*.024
            p.grid([[c+d*y-side*w,c+d*y+side*w] for y,w in [(.045,.3),(.06,1),(.12,1),(.138,.4)]],[CREAM,YELLOW][k%2],'spine',closed=False)
    # Recurved horn bow. The middle of the string rides on the spare hair bone.
    g = L+vec((0,0,.05))
    p.tube([g+vec((0,-.055,0)),g+vec((0,.055,0))],[.021,.021],HIDE,'hand.L',9,cell=CHECK)
    for s in (-1,1):
        p.tube([g+vec((0,s*y,z)) for y,z in [(.045,.0),(.14,.016),(.26,-.03),(.35,-.095),(.41,-.115),(.455,-.085)]],
               [.019,.021,.019,.015,.012,.007],lambda j,i,q:rgb('8a4a22') if j < 11 else CREAM,'hand.L',9,14,flat=.7)
        p.tube([g+vec((0,s*y,z)) for y,z in [(.18,.007),(.215,-.008)]],[.024,.0235],YELLOW,'hand.L',9)
    nock = g+vec((0,0,-.112))
    for s in (-1,1):
        p.tube([g+vec((0,s*.41,-.112)),nock],[.0035,.0035],CREAM,
               lambda q:{'hair':1.} if abs(q.y-nock.y) < .02 else {'hand.L':1.},4)
    # The nocked arrow rides on the spare spin bone.
    n = REST['spin']
    shaft(p,n,'spin')

    def aim(pose, draw, shown):
        """Carry the string, and the arrow while it is still on it."""
        still = pose['hand.L'] @ nock
        pull = pose['hand.R'] @ (R+vec((0,.0,.055)))
        at = still.lerp(pull,draw)
        pose['hair'] = Matrix.Translation(at-nock)
        way = (pose['hand.L'] @ (g+vec((.0,.022,0))) - at).normalized()
        face = vec((0,0,1)).rotation_difference(way).to_matrix().to_4x4()
        pose['spin'] = Matrix.Translation(at) @ face @ Matrix.Scale(max(.001,shown),4) @ Matrix.Translation(-n)
        return pose
    rest = lambda a:{'L':((.32,.5+.006*sin(a),.17),turn(24,18,18)),'R':((-.29,.47,.12),turn(0,20,0))}
    def idle(t):
        a = tau*t
        return aim(solve(a,low=-.012,stance=.03,turn=6*sin(a),lean=2,look=12*sin(a),nod=-2,blink=blinks(t,.2,.66),hands=rest(a)),0,0)
    def run(t):
        a = tau*t
        return aim(solve(a,walk=True,gait='Walk',lean=10,nod=-7,hands={'L':((.33,.5,.14),turn(24,30,18))}),0,0)
    def attack(t):
        lx,ly,lz,yaw,pitch,rx,ry,rz,twist,draw,shown = track(t,[
            (0,.32,.5,.17,24,18,-.29,.47,.12,0,0,0),(.12,.2,.66,.28,8,4,-.03,.68,.2,-8,0,1),
            (.2,.02,.72,.36,0,0,0,.725,.27,-12,1,1),(.42,-.06,.735,.36,0,0,-.1,.745,.09,-24,1,1),
            (.555,-.06,.735,.36,0,0,-.1,.745,.08,-25,1,1),(.572,-.06,.735,.37,0,0,-.2,.75,.02,-28,0,0),
            (.74,-.04,.72,.36,0,2,-.25,.7,.02,-24,0,0),(1,.32,.5,.17,24,18,-.29,.47,.12,0,0,0)])
        body = turn(-twist)
        return aim(solve(0,low=-.03,stance=.06*ease(0,.2,t)*ease(1,.8,t),turn=twist,lean=1,look=-twist,nod=0,
                   hands={'L':(body @ vec((lx,ly,lz)),body @ turn(yaw,pitch,0)),'R':(body @ vec((rx,ry,rz)),body @ turn(0,20,0))}),draw,shown)
    moves = falls(rest)
    for name,(length,pose) in list(moves.items()):
        moves[name] = (length,lambda t,pose=pose:aim(pose(t),0,0))
    return p,{'Idle':(90,idle),'Run':(32,run),'Attack':(42,attack),**moves}


def slip(p, at, bone, w=.05, h=.16, down=vec((0,-1,0)), across=vec((1,0,0)), out=vec((0,0,1)), flutter=.5):
    """A paper talisman hung by its top edge, with a red seal and strokes on both faces."""
    at = vec(at)
    p.grid([[at+across*(w*x)+down*(h*v) for x in (-1,-.4,.4,1)] for v in (0,.33,.66,1)],rgb('ffd24a'),bone,closed=False,
           flutter=lambda v,q:flutter*v)
    for face in (-1,1):
        mark = lambda x,y,a,b,color=RED: p.grid([[at+across*(w*(x+s*a))+down*(h*(y+t*b))+out*(.004*face) for s in (-1,1)] for t in (-1,1)],
                                              color,bone,closed=False,flutter=lambda v,q:flutter*(y+(v*2-1)*b))
        mark(0,.13,.62,.045); mark(0,.52,.11,.3); mark(0,.36,.55,.032); mark(0,.56,.42,.032); mark(0,.86,.45,.06)


def spade(p, at, size, bone, side=vec((1,0,0)), up=vec((0,1,0)), gem=None):
    """An upright spade in open goldwork, the badge on the crown and the staff."""
    at = vec(at)
    outline = [(0,0),(.16,.1),(.5,.08),(.62,.36),(.44,.66),(.16,.86),(0,1.12)]
    loop = curve(outline+[(-x,y) for x,y in outline[-2::-1]],19)
    p.tube([at+side*(x*size)+up*(y*size) for x,y in loop],[size*.12]*19,GOLD,bone,7,metal=.7)
    p.oval(at+up*(size*.44),(size*.2,size*.24,size*.16),GOLD if gem is None else gem,bone,10,6,metal=.7 if gem is None else .2)


def zhang():
    """Zhang Jiao, General of Heaven: shaggy brown mane and beard, spade crown, black coat with gold key-fret, red prayer beads."""
    coat, brown, bark, pale = rgb('2b2324'), rgb('8a5a30'), rgb('553216'), rgb('cfc5c0')
    mane, tip, bead = rgb('57351c'), rgb('936036'), rgb('dc2a1c')
    p = Person('Zhang','eeb58a',[(.1,.272,.232,0),(.2,.252,.214,0),(.32,.226,.192,.004),(.43,.204,.174,.006),(.5,.204,.174,.008),
               (.6,.21,.17,.01),(.68,.2,.148,.004),(.735,.146,.11,0),(.77,.086,.077,0),(.782,.074,.07,0)],puff=.006)
    p.legs(bark,coat,GOLD*.8,trim=GOLD,big=1.06)
    p.robe(brown,WEAVE,trim=GOLD,folds=.024,hem=.55)
    # Long black coat, open in front, its lapels and hem woven with gold key-fret.
    rings, inner = [], []
    for y,o in [(.125,.034),(.2,.03),(.3,.027),(.42,.025),(.52,.025),(.62,.025),(.7,.022),(.752,.014)]:
        w,d,z = p.row(y)
        g = .5-.16*ease(.3,.75,y)
        at = lambda a,o,w=w,d=d,z=z,y=y:vec(((w+o)*sin(a),y,z+(d+o)*cos(a)))
        rings.append([at(g+(tau-2*g)*k/26,o) for k in range(27)])
        inner.append([[at(s*(g+u),o+.007) for u in (.015,.16,.31)] for s in (1,-1)])
    loose = lambda v,q:.5*ease(.42,.15,q.y)
    p.grid(rings,coat,p.torso,WEAVE,closed=False,flutter=loose)
    for s in (0,1):
        strip = [r[s] for r in inner]
        p.grid(strip,GOLD,p.torso,FRET,closed=False,flutter=loose,metal=.3)
        for k in (0,2):
            p.tube([r[k] for r in strip],[.009]*len(strip),GOLD,p.torso,6,metal=.5,flutter=loose)
    for a0,a1 in ((.86,2.0),(2.0,pi),(pi,tau-2.0),(tau-2.0,tau-.86)):
        w,d,z = p.row(.15)
        p.grid([[vec(((w+.041)*sin(a),y,z+(d+.041)*cos(a))) for y in (.128,.158,.188)] for a in [a0+(a1-a0)*k/7 for k in range(8)]],
               GOLD,p.torso,FRET,closed=False,flutter=loose,metal=.3)
    # Pale crossed collar and a broad tied sash.
    p.collar(brown*.8,pale*.9,.55)
    p.wrap(.415,.482,.03,pale,cell=WEAVE)
    p.wrap(.44,.457,.036,GOLD,metal=.4)
    at = p.chest(0,.452,.05)
    for s in (-1,1):
        p.oval(at+vec((s*.046,.006,0)),(.044,.03,.022),pale,p.torso,12,6,cell=WEAVE)
        p.ribbon([at,at+vec((s*.028,-.09,.016)),at+vec((s*.045,-.21,.03))],[.018,.03,.036],pale*.94,p.torso,flutter=.6)
    p.oval(at+vec((0,.004,.012)),(.02,.024,.02),pale*.9,p.torso,10,6)
    # A gold spade and a tassel on either lapel.
    for s in (-1,1):
        c = p.chest(s*.118,.565,.045)
        spade(p,c,.044,p.torso)
        p.oval(c+vec((0,-.012,0)),(.012,.012,.012),GOLD,p.torso,8,5,metal=.6)
        p.tube([c+vec((0,-.018,0)),c+vec((0,-.034,.002)),c+vec((s*.004,-.095,.006))],[.009,.014,.02],pale,p.torso,9,cell=HAIR,flutter=lambda v,q:.4*v)
    # Hanging black sleeves over brown ones, fret round each cuff.
    for side in 'LR':
        p.sleeve(side,coat,bark,WEAVE,wide=.104,droop=.1,inner=brown)
        p.hand(side,True)
        e,h = REST['forearm.'+side],REST['hand.'+side]
        along = (h-e).normalized(); u = along.cross(vec((0,0,1))).normalized(); v = u.cross(along).normalized()
        for half in (0,1):
            turnings = []
            for k in range(9):
                a = pi*(half+k/8)
                q = (u*cos(a)+v*sin(a))*.111
                q.y -= .098*max(0,-q.y)/.111
                turnings.append([e.lerp(h,t)+q for t in (.5,.63,.76)])
            p.grid(turnings,GOLD,lambda q,side=side:p.arm_weight(side,q),FRET,closed=False,flutter=.2,metal=.3)
    # Warm, sure of himself: dark eyes, heavy brows, a grin under the whiskers.
    p.head('4a2a16','3a2212',.95,1.75,open_mouth=True,eye=.96,narrow=.12,nose=1.1)
    p.line([(-.031,.858),(0,.8505),(.031,.858)],[.003,.0058,.003],rgb('fffaf0'),'mouth',off=.0055)
    lock = lambda path,r,k=1.,bone='head':p.tube(path,r,lambda j,i,q:mane*k*(1-ease(0,3.4,j))+tip*ease(0,3.4,j),bone,7,8,cell=HAIR,flat=.62)
    def tuft(a, y, long, r, rise, swirl=0., k=1.):
        """One thick pointed lock, rooted under the surface and curling at its tip."""
        root = p.scalp(a,y,-.012)
        out = vec((sin(a),0,cos(a))); side = vec((cos(a),0,-sin(a)))
        lock([root,root+out*(long*.45)+vec((0,rise*.25,0))+side*(swirl*.3),root+out*(long*.85)+vec((0,rise*.65,0))+side*(swirl*.7),
              root+out*long+vec((0,rise,0))+side*swirl],[r,r*.92,r*.5,0],k)
    p.cap(mane,lambda a:1.075-.1*ease(.7,1.0,abs(a))-.17*ease(1.35,2.1,abs(a)),.022)
    for s in (-1,1):
        for a,y,long,r,rise,swirl in [(1.02,1.06,.1,.04,.03,.03),(1.28,1.03,.15,.052,.035,.02),(1.75,1.05,.15,.054,.05,.0),(2.3,1.05,.13,.054,.04,.02),(2.85,1.04,.12,.054,.03,.02),
                (1.36,.955,.15,.05,-.035,.02),(1.85,.96,.16,.056,-.03,.0),(2.4,.95,.14,.056,-.05,.0),(2.9,.95,.12,.054,-.06,.0),
                (1.7,.87,.13,.05,-.08,.0),(2.2,.86,.13,.052,-.1,.0),(2.75,.86,.11,.052,-.11,.0)]:
            tuft(s*a,y,long,r,rise,s*swirl)
    # The beard climbs to the ears, leaves the mouth clear and breaks into points below.
    rows = []
    for v in (0,.12,.3,.5,.72,.9,1):
        ring = []
        for i in range(19):
            a = -1.72+3.44*i/18
            top = .818+.135*ease(.24,1.35,abs(a))
            full = sin(pi*min(1,v*1.25+.04))**.6 if v < .8 else .55*(1-v)/.2
            y = top+(.7-top)*v
            q = p.scalp(a,max(.8,y),0)
            ring.append(vec((q.x*(1-.22*ease(.5,1,v)),y,q.z-.05*ease(.6,1,v)))+vec((sin(a),0,cos(a)))*(.05*full-.004))
        rows.append(ring)
    chin = lambda q:{'jaw':ease(.95,.85,q.y),'head':1-ease(.95,.85,q.y)}
    p.grid(rows,lambda j,i,q:mane*(.95+.12*(i%2)),chin,HAIR,closed=False)
    for x,y,z,dx,dy,r in [(0,.735,.185,0,-.135,.05),(-.06,.745,.18,-.02,-.115,.046),(.06,.745,.18,.02,-.115,.046),(-.115,.77,.15,-.05,-.1,.044),(.115,.77,.15,.05,-.1,.044),
            (-.165,.81,.1,-.075,-.075,.042),(.165,.81,.1,.075,-.075,.042),(-.03,.785,.205,-.012,-.1,.036),(.034,.785,.205,.016,-.095,.036),
            (-.195,.865,.06,-.085,-.045,.04),(.195,.865,.06,.085,-.045,.04),(-.095,.815,.185,-.035,-.085,.034),(.095,.815,.185,.035,-.085,.034)]:
        lock([(x,y,z),(x+dx*.35,y+dy*.4,z+.018),(x+dx*.8,y+dy*.75,z+.012),(x+dx*1.25,y+dy,z-.004)],[r*.9,r,r*.6,0],1.,chin)
    for s in (-1,1):
        lock([p.face(s*.004,.886,.008),p.face(s*.045,.884,.024),p.face(s*.1,.872,.03),vec((s*.17,.878,.2)),vec((s*.235,.9,.165))],[.008,.018,.016,.01,0])
        lock([p.face(s*.012,.88,.008),p.face(s*.05,.868,.02),p.face(s*.092,.846,.03),vec((s*.15,.835,.2))],[.006,.013,.011,0],.9)
    # Crown: a rolled band, an ingot on the brow and five spades.
    band = lambda a,y,o:p.scalp(a,y,o)
    p.grid([[band(tau*i/24,y,o) for i in range(24)] for y,o in [(1.078,.03),(1.082,.046),(1.1,.05),(1.118,.046),(1.122,.03)]],GOLD,'head',metal=.65)
    for y in (1.078,1.124):
        p.tube([band(tau*i/24,y,.046) for i in range(25)],[.0085]*25,YELLOW,'head',6,metal=.7)
    p.tube([vec((x,1.112+y,.232+z)) for x,y,z in [(-.105,.05,-.03),(-.082,.012,-.012),(-.04,-.006,.004),(0,-.01,.008),(.04,-.006,.004),(.082,.012,-.012),(.105,.05,-.03)]],
           [.008,.028,.036,.038,.036,.028,.008],YELLOW,'head',14,metal=.7)
    p.oval((0,1.143,.236),(.056,.04,.04),YELLOW,'head',16,8,metal=.7)
    for a,size in [(0,.1),(.86,.098),(-.86,.098),(2.1,.08),(-2.1,.08)]:
        out = vec((sin(a),0,cos(a)))
        root = band(a,1.12,.045)+(vec((0,.052,-.012)) if a == 0 else vec((0,.0,0)))
        spade(p,root,size,'head',vec((cos(a),0,-sin(a))),(vec((0,1,0))+out*(.1 if a == 0 else .42)).normalized())
    # Dark staff with gold joints, a spade round a red pearl, and two paper slips.
    g = R+vec((0,0,.052))
    top, bottom = .6, -.5
    p.tube([g+vec((0,bottom+(top-bottom)*k/9,0)) for k in range(10)],[.0165]*10,rgb('4a2a1c'),'hand.R',9,cell=WOOD)
    for k in range(9):
        y = bottom+.05+(top-bottom-.08)*k/8
        p.lathe([(g.y+y-.012,.014,.014,g.z,g.x),(g.y+y,.025,.025,g.z,g.x),(g.y+y+.012,.014,.014,g.z,g.x)],GOLD if k%2 else rgb('6d3a1c'),'hand.R',10,metal=.5*(k%2))
    p.lathe([(g.y+top-.02,.016,.016,g.z,g.x),(g.y+top,.034,.034,g.z,g.x),(g.y+top+.03,.02,.02,g.z,g.x)],GOLD,'hand.R',12,metal=.7)
    c = g+vec((0,top+.02,0))
    spade(p,c,.2,'hand.R',gem=bead)
    for x in (-.1,.1):
        p.tube([c+vec((x,.03,0)),c+vec((x*1.05,-.03,0))],[.005,.005],RED,'hand.R',4)
        slip(p,c+vec((x*1.05,-.03,0)),'hand.R',.034,.13)
    # Prayer beads on their own bone, so they hang straight whatever the hand does.
    m = L+vec((0,0,.05))
    for k in range(15):
        a = tau*k/15
        p.oval(m+vec((.066*sin(a),-.085+.092*cos(a),.004*(k%2))),(.0195,.0195,.0195),bead,'spin',9,6,metal=.25)
    p.oval(m+vec((0,-.2,0)),(.014,.018,.014),GOLD,'spin',9,5,metal=.7)
    for x in (-.018,.018):
        p.tube([m+vec((x*.3,-.21,0)),m+vec((x,-.24,.002)),m+vec((x*1.7,-.3,0))],[.007,.016,0],CREAM,'spin',7,cell=HAIR,flat=.5,flutter=lambda v,q:.4*v)

    def beads(pose, still=1., sway=0.):
        """The loop swings from the fist. still = 0 ties it rigidly to the hand, for a body on the ground."""
        at = pose['hand.L'] @ m
        free = pose['root'].to_quaternion() @ (turn(0,0,sway).to_quaternion())
        free = pose['hand.L'].to_quaternion().slerp(pose['spine'].to_quaternion() @ free if still < 1 else free,still)
        pose['spin'] = Matrix.Translation(at) @ free.to_matrix().to_4x4() @ Matrix.Translation(-m)
        return pose

    def hold(a):
        return {'R':((-.33,.545+.006*sin(a),.17),turn(-6,2,-3)),'L':((.25,.625+.006*sin(a),.2),turn(-16,-14,8))}
    def idle(t):
        a = tau*t
        return solve(a,low=-.004,stance=.03,turn=5+3*sin(a),lean=2+1.2*sin(a),look=5*sin(a),nod=-3,blink=blinks(t,.35,.8),hands=hold(a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=6,nod=-4,hands={'R':((-.34,.6+.012*cos(2*a),.13),turn(-6,-10,-6)),'L':((.3,.52,.1-.05*sin(a)),turn(-20,-20,16))})
    def sweep(t):
        # The staff rises behind the right shoulder, then crosses low from right to left.
        x,y,z,yaw,pitch,roll,twist,lean,low,lunge = track(t,[
            (0,-.33,.545,.17,-6,2,-3,5,2,-.004,0),(.3,-.35,.78,-.05,-60,-30,-34,-46,-7,-.02,-.02),(.44,-.35,.8,-.07,-66,-34,-38,-52,-9,-.024,-.03),
            (.53,-.12,.6,.33,-20,74,-10,6,10,-.04,.08),(.62,.12,.56,.3,62,82,0,46,11,-.044,.1),(.76,.13,.56,.28,66,80,0,44,9,-.036,.09),(1,-.33,.545,.17,-6,2,-3,5,2,-.004,0)])
        return shift(solve(0,low=low,stance=.05+lunge*.7,turn=twist,lean=lean,look=-twist*.35,nod=-lean*.4,
                     hands={'R':((x,y,z),turn(yaw,pitch,roll)),'L':((.33,.56,.0-.6*lunge),turn(0,-20,30))}),(0,0,lunge*.5))
    def cast(t):
        # A slip is drawn from the sleeve and flung with two fingers.
        x,y,z,yaw,pitch,twist,lean,k = track(t,[(0,.25,.625,.2,-16,-14,5,2,0),(.28,.05,.8,.16,-60,-60,34,-3,1),(.44,.02,.84,.14,-70,-70,42,-6,1),
            (.54,.16,.76,.4,10,40,-22,10,1),(.7,.17,.74,.4,10,44,-24,9,1),(1,.25,.625,.2,-16,-14,5,2,0)])
        return solve(0,low=-.02*k,stance=.03+.05*k,turn=twist,lean=lean,look=-twist*.5,nod=-lean*.3,
                     hands={'R':((-.34,.56+.05*k,.14),turn(-6,-4*k,-3-10*k)),'L':((x,y,z),turn(yaw,pitch,10))})
    def storm(t):
        # Staff to the sky while the seals burn, a sharp thrust for every bolt.
        k, = track(t,[(0,0),(.14,1),(.8,1),(1,0)])
        beat = k*abs(sin(tau*2.5*t))
        return solve(tau*t,low=-.012*k,stance=.03+.05*k,turn=5-9*k,lean=2-8*k,look=4*k,nod=-16*k,
                     hands={'R':((-.33+.03*k,.545+.32*k+.035*beat,.17+.0*k),turn(-6,2-8*k,-3+3*k)),'L':((.25+.08*k,.625+.205*k+.03*beat,.2+.01*k),turn(-16+16*k,-14-40*k,8+12*k))})
    def roar(t):
        k,c = track(t,[(0,0,0),(.25,0,1),(.44,1,0),(.8,1,0),(1,0,0)])
        shake = k*sin(tau*9*t)
        return solve(0,low=-.045*c-.01*k,stance=.03+.07*max(k,c),turn=5-5*k+1.5*shake,lean=2+18*c-14*k,nod=8*c-14*k,look=2*shake,
                     hands={'R':((-.33-.05*k,.545+.06*c+.27*k,.17-.08*k),turn(-6-30*k,2+20*c-14*k,-3-24*k)),'L':((.25+.12*k-.1*c,.625+.195*k,.2+.03*c-.09*k),turn(-16,-14-50*k,8+42*k))})
    moves = falls(hold)
    def dazed(t):
        a,k = tau*t, ease(0,.12,t)*ease(1,.88,t)
        return shift(solve(a,low=-.045*k,stance=.05,turn=5+8*k*sin(2*a),lean=2+16*k,nod=12*k,look=10*k*sin(2*a+.6),tilt=8*k*sin(2*a),blink=.75*k,
                     hands={'R':((-.33+.06*k,.545+.05*k,.17+.06*k),turn(-6,2-14*k,-3+6*k)),'L':((.25-.03*k,.625-.165*k,.2-.03*k),turn(-16,10*k-14,8))}),(0,0,-.04*k))
    clips = {'Idle':(90,idle),'Run':(32,run),'Sweep':(42,sweep),'Cast':(36,cast),'Storm':(66,storm),'Roar':(51,roar),'Hit':(45,dazed),'Fall':moves['Fall']}
    # Beads lag a little behind a fast hand. Whole cycles keep the loops seamless.
    swing = {'Idle':3,'Run':12,'Sweep':14,'Cast':16,'Storm':8,'Roar':14,'Hit':10,'Fall':0}
    for name,(length,pose) in list(clips.items()):
        clips[name] = (length,lambda t,name=name,pose=pose:beads(pose(t),1-ease(0,.35,t) if name == 'Fall' else 1.,swing[name]*sin(tau*t*(1 if name in ('Idle','Run') else 2))))
    return p,clips


# --- shared reactions ----------------------------------------------------------------

def shift(pose, offset):
    """Carry the whole body, feet included."""
    move = Matrix.Translation(vec(offset))
    return {k:move @ v for k,v in pose.items()}


def falls(rest):
    """Hit is a sharp recoil. Fall is a tumble onto the back with one bounce."""
    def hit(t):
        k, = track(t,[(0,0),(.22,1),(.45,.8),(1,0)])
        hands = {s:(vec(at)+vec((0,.1*k,-.06*k)),grip) for s,(at,grip) in rest(0).items()}
        return shift(solve(0,low=-.03*k,stance=.045+.04*k,turn=16*k,lean=-24*k,nod=-14*k,look=-10*k,tilt=9*k,blink=.85*k,hands=hands),(0,0,-.05*k))
    def fall(t):
        tip,y,z,limbs = track(t,[(0,0,0,0,0),(.12,-16,.07,-.06,.6),(.42,-82,.3,-.34,1),(.52,-88,.3,-.4,1),(.62,-78,.35,-.45,.8),(.76,-87,.27,-.48,.5),(1,-87,.27,-.48,.4)])
        hands = {s:(vec(at)+vec(((1 if s == 'L' else -1)*.05,.2,-.08))*limbs,grip) for s,(at,grip) in rest(0).items()}
        pose = solve(0,low=0,stance=.09*limbs,lean=-8*limbs,nod=-6*limbs,look=12*limbs,blink=min(1,t*6),hands=hands)
        body = Matrix.Translation((0,y,z)) @ Matrix.Rotation(tip*pi/180,4,'X')
        return {k:body @ v for k,v in pose.items()}
    return {'Hit':(14,hit),'Fall':(33,fall)}


CAST = [soldier, archer, shield, zhang]

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.fps = 30
    material = patterns({FRET:fret()})
    rig = armature(scene)
    clips = {}
    for make in CAST:
        person, moves = make()
        person.finish(rig,material,scene,16000 if person.name == 'Zhang' else 10000)
        clips |= {f'{person.name}_{name}':move for name,move in moves.items()}
    # The arrow in flight, modelled at the origin.
    arrow = Person('Arrow','ffffff',[])
    shaft(arrow,vec((0,0,0)),'root')
    arrow.finish(rig,material,scene)
    # The talisman flies face first along +Z.
    paper = Person('Talisman','ffffff',[])
    slip(paper,(0,.17,0),'root',.095,.34)
    paper.finish(rig,material,scene)
    bake(rig,clips)
    rig.animation_data.action = bpy.data.actions['Soldier_Idle']
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'bandits.blend'),compress=True)
    out = HERE.parent/'game/assets/bandits/bandits.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(out),export_format='GLB',export_yup=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_animations=True,export_skins=True,export_frame_range=False,
        export_optimize_animation_size=True,export_leaf_bone=False,export_vertex_color='ACTIVE')
    assert result == {'FINISHED'}
