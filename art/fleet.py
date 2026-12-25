"""Build Cao Cao's three sailors at Red Cliffs on the townsfolk skeleton, with their fighting moves.
blender -b --factory-startup --python-exit-code 1 -P art/fleet.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bandits import L, R, falls, scar, shaft, shift, stubble, track
from hulao import GRIP, bracer, carry, export, lamellar, pauldron, stage
from townsfolk import blinks, knot, turn
from townsfolk_kit import CHECK, CLOUD, HAIR, REST, SCALE, WEAVE, WOOD, Person, curve, ease, rgb, solve

GOLD, CREAM = rgb('dba640'), rgb('f3e6cc')
NAVY, DEEP, SKY = rgb('2c4478'), rgb('1a2747'), rgb('6fa3c8')
STEEL, EDGE, IRON = rgb('6b7685'), rgb('e6eef4'), rgb('3c434f')
RUST, HIDE, LEATHER, ROPE = rgb('c2532c'), rgb('3f2a20'), rgb('704630'), rgb('cfae78')
FLAME = rgb('ff8a2a')


def saber(p, g, bone, long=.5, wide=.05, ring=True, guard=GOLD):
    """A broad curved saber. The edge looks along +Z, so a wrist that tips forward leads with it."""
    at = lambda x,y,z:g+vec((x,y,z))
    p.tube([at(0,-.09,0),at(0,.06,0)],[.0165,.018],HIDE,bone,8,cell=CHECK)
    p.tube([at(0,.055,0),at(0,.08,0)],[.034,.03],guard,bone,10,metal=.65)
    if ring:
        p.tube([at(0,-.122+.03*cos(tau*k/12),.03*sin(tau*k/12)) for k in range(13)],[.0075]*13,guard,bone,6,metal=.65)
    rings = []
    for k in range(9):
        t = k/8
        y, w = .075+long*t, wide*(.62+.55*t)*(1 if k < 8 else .05)
        c = .07*t*t-.02*t
        front = c-w*.5+w+(.02 if k == 8 else 0)*-1
        rings.append([at(0,y+(.05 if k == 8 else 0),front),at(.0075,y,c-w*.12),at(.006,y,c-w*.5),at(-.006,y,c-w*.5),at(-.0075,y,c-w*.12)])
    p.grid(rings,lambda j,i,q:EDGE if i == 0 else STEEL*1.5,bone,metal=.75,caps=(True,True))


def bow(p, g, stave, string, wood, tips, k=1.):
    """Recurved bow gripped at g in the bone stave; the middle of its string rides on the bone string. Returns the nocking point."""
    p.tube([g+vec((0,-.055,0)),g+vec((0,.055,0))],[.022*k,.022*k],HIDE,stave,9,cell=CHECK)
    path = [(.045,.0),(.14,.016),(.26,-.03),(.35,-.095),(.41,-.115),(.455,-.085)]
    for s in (-1,1):
        p.tube([g+vec((0,s*y*k,z*k)) for y,z in path],[v*k for v in (.02,.0225,.02,.016,.013,.007)],lambda j,i,q:wood if j < 11 else tips,stave,9,14,flat=.7)
        for y,z in ((.18,.007),(.3,-.055)):
            p.tube([g+vec((0,s*(y-.017)*k,(z+.006)*k)),g+vec((0,s*(y+.017)*k,(z-.009)*k))],[.0255*k,.0245*k],GOLD,stave,9,metal=.6)
    nock = g+vec((0,0,-.112*k))
    for s in (-1,1):
        p.tube([g+vec((0,s*.41*k,-.112*k)),nock],[.0035,.0035],CREAM,lambda q:{string:1.} if abs(q.y-nock.y) < .02 else {stave:1.},4)
    return nock


def ember(p, n, bone):
    """The oiled rag behind the head of a fire arrow."""
    p.oval(n+vec((0,0,.4)),(.026,.026,.045),FLAME,bone,9,6,cell=HAIR)
    p.oval(n+vec((0,0,.41)),(.018,.018,.05),rgb('ffd873'),bone,8,5)


def quiver(p, wood, cloth):
    q0,q1 = vec((.06,.42,-.2)),vec((-.12,.8,-.215))
    p.tube([q0,q0.lerp(q1,.05),q0.lerp(q1,.95),q1],[.045,.056,.066,.06],wood,'spine',12,cell=CHECK)
    for u in (.1,.9):
        p.tube([q0.lerp(q1,u-.03),q0.lerp(q1,u+.03)],[.066,.07],GOLD,'spine',12,metal=.5)
    d = (q1-q0).normalized()
    for k in range(5):
        c = q1+vec((.034*cos(tau*k/5),0,.034*sin(tau*k/5)))
        p.tube([c,c+d*.13],[.006,.006],rgb('b98a50'),'spine',5)
        for s in (0,pi/2):
            side = vec((cos(s+k),0,sin(s+k)))*.024
            p.grid([[c+d*y-side*w,c+d*y+side*w] for y,w in [(.045,.3),(.06,1),(.12,1),(.138,.4)]],[CREAM,cloth][k%2],'spine',closed=False)


# --- the crew ---------------------------------------------------------------------------

def marine():
    """Boarding fighter: bare arms, a shark-tooth necklace, a rust-red headscarf and a saber in either hand."""
    p = Person('Marine','c98a5e',[(.27,.226,.192,0),(.35,.202,.174,0),(.43,.17,.148,0),(.5,.172,.15,.003),(.6,.194,.164,.008),
               (.68,.188,.144,.003),(.735,.138,.106,0),(.77,.082,.074,0),(.782,.072,.068,0)])
    p.legs(DEEP*1.4,HIDE,rgb('8a6a4a'),trim=RUST)
    p.robe(NAVY,WEAVE,trim=SKY,folds=.018,hem=.45)
    # A short vest of fish-scale leather.
    rows = []
    for y,o in [(.49,.004),(.496,.018),(.56,.021),(.64,.021),(.7,.016),(.735,0)]:
        w,d,z = p.row(y)
        rows.append((y,w+o,d+o,z))
    p.lathe(rows,DEEP*1.5,p.torso,26,2.3,cell=SCALE,metal=.15)
    p.tube([vec((.115*sin(tau*k/20),.752-.03*max(0,cos(tau*k/20)),.004+.098*cos(tau*k/20))) for k in range(21)],[.02]*21,SKY,'spine',8)
    p.wrap(.425,.485,.03,RUST,cell=WEAVE)
    knot(p,p.chest(.09,.455,.042),RUST,p.torso,.026,[[(.03,-.08,.02),(.04,-.24,.03)],[(-.02,-.06,.02),(-.02,-.18,.03)]],.028,.9)
    p.oval(p.chest(-.02,.456,.036),(.034,.028,.014),GOLD,p.torso,12,5,metal=.6)
    # Teeth on a cord.
    neck = lambda a:vec((.125*sin(a),.735-.075*max(0,cos(a))**2,.01+.135*cos(a)))
    p.tube([neck(a) for a in [-1.7+3.4*k/14 for k in range(15)]],[.006]*15,HIDE,'spine',5)
    for k in range(-2,3):
        q = neck(k*.27)+vec((0,-.006,.012))
        p.tube([q,q+vec((0,-.045+.006*abs(k),.006))],[.012,0],CREAM,'spine',6)
    for side,s in (('L',1),('R',-1)):
        p.sleeve(side,NAVY,SKY,bare=True,puff=.066)
        p.hand(side,True)
        e,h = REST['forearm.'+side],REST['hand.'+side]
        weight = lambda q,side=side:p.arm_weight(side,q)
        p.tube([e.lerp(h,u) for u in (.38,.44,.84,.9)],[.045,.055,.05,.042],LEATHER,weight,12,cell=CHECK)
        for u in (.5,.74):
            p.tube([e.lerp(h,u-.03),e.lerp(h,u+.03)],[.058,.056],RUST,weight,12)
        saber(p,(L if s > 0 else R)+GRIP,'hand.'+side,.46,.054)
    p.head('3c5a78','2a1a16',1.5,1.5,smile=.8,eye=.98,narrow=.22,open_mouth=True)
    stubble(p,p.skin*.66,.848,.96)
    scar(p,[(-.12,1.0),(-.105,.96),(-.1,.92),(-.085,.885)])
    p.cap(rgb('2a1a16'),lambda a:1.06-.2*ease(1.15,1.75,abs(a)),.013)
    # Headscarf tied over one ear, a gold ring in the other.
    p.cap(RUST,lambda a:1.05-.02*cos(a)-.05*ease(1.2,2.4,abs(a)),.024,cell=WEAVE)
    p.tube([p.scalp(tau*i/24,1.056-.02*cos(tau*i/24)-.05*ease(1.2,2.4,min(i,24-i)*tau/24),.028) for i in range(25)],[.02]*25,RUST*.8,'head',8,flat=.6,cell=WEAVE)
    knot(p,p.scalp(2.0,1.02,.05),RUST*.9,'head',.032,[[(.05,-.05,-.04),(.1,-.22,-.1)],[(.01,-.07,-.06),(.03,-.28,-.13)]],.034,.95)
    ear = p.scalp(-pi/2,.9,.03)
    p.tube([ear+vec((0,.02*cos(tau*k/10)-.012,.02*sin(tau*k/10))) for k in range(11)],[.0055]*11,GOLD,'head',5,metal=.7)

    def rest(a):
        return {'R':((-.31,.5+.006*sin(a),.13),turn(14,38,16)),'L':((.3,.47-.006*sin(a),.15),turn(-20,52,-14))}
    def idle(t):
        # He cannot stand still.
        a = tau*t
        return solve(2*a,low=-.02+.006*sin(2*a),stance=.05,turn=-8+5*sin(a),lean=5,look=8+8*sin(a),nod=-3,blink=blinks(t,.25,.7),hands=rest(2*a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=13,nod=-9,hands={'R':((-.36,.52,-.02-.06*sin(a)),turn(-30,70,20)),'L':((.36,.52,-.02+.06*sin(a)),turn(30,70,-20))})
    def attack(t):
        # Right hand from high outside to low inside, then the left, each with a step.
        rx,ry,rz,ra,rb,lx,ly,lz,la,lb,twist,lean,lunge = track(t,[
            (0,-.31,.5,.13,14,38,.3,.47,.15,-20,52,-8,5,0),(.2,-.36,.86,-.02,-20,-24,.28,.52,.12,-20,60,-34,-4,-.03),(.29,-.36,.88,-.03,-22,-30,.28,.54,.1,-20,60,-38,-5,-.04),
            (.36,.06,.52,.33,34,96,.34,.7,.02,0,20,24,14,.12),(.45,.12,.46,.28,46,108,.37,.87,-.02,18,-22,34,8,.13),(.51,.1,.46,.26,46,106,.37,.9,-.03,22,-30,37,4,.12),
            (.58,-.05,.5,.18,30,90,-.05,.52,.34,-34,96,-22,16,.24),(.68,-.16,.5,.14,20,70,-.11,.46,.29,-46,108,-30,12,.25),(.8,-.2,.5,.13,18,60,-.06,.46,.27,-40,100,-26,9,.2),(1,-.31,.5,.13,14,38,.3,.47,.15,-20,52,-8,5,0)])
        return shift(solve(0,low=-.02-.15*max(0,lunge),stance=.05+max(0,lunge)*.45,turn=twist,lean=lean,look=-twist*.8,nod=-lean*.4,
                     hands={'R':((rx,ry,rz),turn(ra,rb,10)),'L':((lx,ly,lz),turn(la,lb,-10))}),(0,0,lunge*.5))
    return p,{'Idle':(60,idle),'Run':(28,run),'Attack':(50,attack),**falls(rest)}


# The two cuts as shares of the clip; bandit.gd repeats them in seconds.
CUTS = (.36,.58)


def firebow():
    """Fire archer: a soot-dark hood, a scarf against the smoke, and a pot of coals at the belt."""
    coat = rgb('3a4152')
    p = Person('Firebow','dca27a',[(.24,.234,.2,0),(.33,.212,.182,0),(.43,.178,.154,0),(.5,.174,.152,.003),(.6,.188,.16,.008),
               (.68,.182,.14,.003),(.735,.136,.106,0),(.77,.082,.074,0),(.782,.072,.068,0)],head=(.98,.99))
    p.legs(DEEP*1.4,HIDE,rgb('8a6a4a'),trim=GOLD*.8)
    p.robe(coat,WEAVE,trim=RUST,folds=.018,hem=.4)
    p.collar(CREAM*.8,RUST,.57)
    p.wrap(.425,.482,.026,LEATHER,cell=CHECK)
    p.wrap(.446,.46,.032,GOLD,metal=.5)
    p.band([(.14,.73),(.05,.65),(-.05,.57),(-.14,.49)],.022,HIDE,.02,9)
    # The pot of coals.
    c = p.chest(-.13,.4,.06)
    p.lathe([(c.y-.055,.03,.03,c.z,c.x),(c.y-.045,.052,.05,c.z,c.x),(c.y,.06,.058,c.z,c.x),(c.y+.035,.045,.043,c.z,c.x),(c.y+.045,.05,.048,c.z,c.x)],RUST*.75,p.torso,14,metal=.2)
    p.oval(c+vec((0,.045,0)),(.04,.018,.038),FLAME,p.torso,10,5)
    for side in 'LR':
        p.sleeve(side,coat,RUST,wide=.052,puff=.068)
        p.hand(side,True)
        bracer(p,side,LEATHER,GOLD)
    pauldron(p,'L',STEEL,GOLD,.86)
    p.head('7a4a24','2a1c18',.8,1.3,smile=-.4,eye=1.0,narrow=.24)
    # Scarf over the nose.
    rings = [[p.scalp(tau*i/26+pi,y+(.018*max(0,cos(tau*i/26+pi))**3 if y > .87 else 0),o) for i in range(26)] for y,o in [(.778,.01),(.8,.022),(.835,.022),(.875,.021),(.9,.019),(.906,.004)]]
    p.grid(rings,RUST,'head',WEAVE)
    knot(p,vec((-.04,.8,-.2)),RUST,'head',.03,[[(-.03,-.08,-.05),(-.06,-.24,-.1)],[(.03,-.07,-.05),(.03,-.29,-.12)]],.034,.95)
    # Hood with a rolled edge, its point falling back.
    low = lambda a:1.05-.02*cos(a)-.2*ease(.75,1.3,abs(a))
    p.cap(coat*1.1,low,.03,cell=WEAVE)
    p.tube([p.scalp(a,low(a)+.004,.034) for a in [-2.5+5*k/24 for k in range(25)]],[.018]*25,RUST,'head',8,cell=WEAVE)
    p.tube([vec((0,1.16,-.05)),vec((0,1.2,-.14)),vec((0,1.14,-.26)),vec((0,1.02,-.33))],[.12,.1,.055,0],coat*1.1,'head',12,9,cell=WEAVE)
    p.oval(p.scalp(0,1.1,.045),(.03,.03,.014),GOLD,'head',12,5,metal=.6)
    quiver(p,LEATHER,RUST)
    g = L+vec((0,0,.05))
    nock = bow(p,g,'hand.L','hair',rgb('7a2c1e'),CREAM)
    n = REST['spin']
    shaft(p,n,'spin'); ember(p,n,'spin')

    def aim(pose, draw, shown):
        still, pull = pose['hand.L'] @ nock, pose['hand.R'] @ (R+vec((0,0,.055)))
        at = still.lerp(pull,draw)
        pose['hair'] = Matrix.Translation(at-nock)
        way = (pose['hand.L'] @ (g+vec((0,.022,0)))-at).normalized()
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
        # The arrow is dipped into the coals at the belt, then drawn and held.
        lx,ly,lz,yaw,pitch,rx,ry,rz,twist,lean,draw,shown = track(t,[
            (0,.32,.5,.17,24,18,-.29,.47,.12,0,2,0,0),(.12,.26,.6,.22,14,10,-.16,.42,.2,-4,9,0,1),(.24,.22,.64,.26,8,4,-.05,.6,.24,-8,4,0,1),
            (.32,.02,.76,.36,0,-10,0,.74,.27,-12,-2,1,1),(.48,-.06,.785,.35,0,-12,-.1,.765,.09,-24,-4,1,1),(.6,-.06,.785,.35,0,-12,-.1,.765,.08,-25,-4,1,1),
            (.615,-.06,.785,.36,0,-12,-.2,.77,.02,-28,-3,0,0),(.76,-.04,.74,.35,0,-6,-.25,.72,.02,-24,0,0,0),(1,.32,.5,.17,24,18,-.29,.47,.12,0,2,0,0)])
        body = turn(-twist)
        return aim(solve(0,low=-.03,stance=.06*ease(0,.2,t)*ease(1,.8,t),turn=twist,lean=lean,look=-twist,nod=0,
                   hands={'L':(body @ vec((lx,ly,lz)),body @ turn(yaw,pitch,0)),'R':(body @ vec((rx,ry,rz)),body @ turn(0,20,0))}),draw,shown)
    moves = falls(rest)
    for name,(length,pose) in list(moves.items()):
        moves[name] = (length,lambda t,pose=pose:aim(pose(t),0,0))
    return p,{'Idle':(90,idle),'Run':(32,run),'Attack':(52,attack),**moves}


def mate():
    """Mate of the flagship: a walrus of a man who fights with a ship's anchor and drags you in with it."""
    p = Person('Mate','c98560',[(.2,.272,.24,0),(.3,.268,.24,.008),(.42,.262,.236,.02),(.52,.258,.23,.024),(.61,.252,.21,.016),
               (.69,.222,.168,.006),(.745,.152,.116,0),(.782,.092,.082,0)],head=(1.05,1.02),puff=.024)
    p.legs(DEEP*1.3,HIDE,rgb('a8793f'),trim=GOLD,big=1.15)
    p.robe(NAVY*.9,WEAVE,trim=GOLD,folds=.014,hem=.3,n=26,count=11)
    # A wave of silver scale round the middle, rope over one shoulder.
    lamellar(p,STEEL*.75,GOLD*.9,.45,.25,.028)
    p.wrap(.405,.485,.044,LEATHER,cell=CHECK)
    c = p.chest(0,.446,.052)
    p.oval(c,(.07,.062,.024),GOLD,p.torso,18,7,metal=.65)
    p.oval(c+vec((0,0,.018)),(.045,.04,.016),NAVY,p.torso,14,5,metal=.3)
    for k in range(3):
        off = .05+.026*(k%2)
        line = [(-.19+.03*k,.735),(-.1+.03*k,.66),(0+.03*k,.58),(.1+.03*k,.52),(.17+.02*k,.5)]
        p.tube([p.chest(x,y,.05) for x,y in curve(line,9)],[.021]*9,ROPE*(1-.12*(k%2)),p.torso,7,cell=HAIR)
    for side in 'LR':
        p.sleeve(side,NAVY*.9,GOLD,puff=.088)
        p.hand(side,True)
        pauldron(p,side,STEEL*.8,GOLD,1.12)
        bracer(p,side,LEATHER,STEEL)
    beard = rgb('8d6f56')
    p.head('3f5f7a','6d5442',.7,2.2,smile=-.8,eye=.86,narrow=.24,nose=1.7)
    # The moustache of a walrus, and a short beard under it.
    p.lathe([(.76,0,0,.1),(.772,.07,.05,.1),(.8,.14,.08,.096),(.83,.186,.09,.086),(.856,.2,.06,.076),(.872,.19,.03,.07)],beard*.8,'head',22,2.,9,cell=HAIR)
    for s in (-1,1):
        for d,k in ((0,1.),(.012,.8)):
            p.tube([p.face(s*.006,.886-d,.014+d),p.face(s*.055,.882-d,.04+d),p.face(s*.11,.845-d,.045+d),p.face(s*.13,.79-d,.04+d),p.face(s*.125,.735,.05)+vec((s*.01,-.01,0))],
                   [.012,.034*k,.034*k,.022*k,.001],beard*(1.25 if d else 1.05),'head',9,11,cell=HAIR)
    p.cap(beard*.7,lambda a:1.06-.23*ease(1.15,1.8,abs(a)),.016)
    # Iron cap with a gold wave and two fins.
    p.cap(IRON*1.3,lambda a:1.055-.03*ease(1.2,2.4,abs(a)),.034,metal=.5)
    p.tube([p.scalp(tau*i/26,1.06-.03*ease(1.2,2.4,min(i,26-i)*tau/26),.04) for i in range(27)],[.0165]*27,GOLD,'head',8,metal=.6)
    for s in (-1,1):
        a = s*1.4
        root = p.scalp(a,1.07,.035)
        for k in range(3):
            tip = root+vec((s*(.1+.035*k),.13-.06*k,-.05-.03*k))
            p.tube([root+vec((0,.02-.02*k,-.012*k)),root.lerp(tip,.55)+vec((s*.012,.012,0)),tip],[.018,.026,0],GOLD*(1-.12*k),'head',7,6,flat=.4,metal=.6)
    p.lathe([(1.2,.05,.05,-.008),(1.225,.052,.052,-.008),(1.25,.022,.022,-.008),(1.3,0,0,-.008)],GOLD,'head',12,metal=.6)
    # The anchor: an iron shank, two curling flukes at the far end, a wooden stock and a ring with chain at the near one.
    g = R+GRIP
    at = lambda x,y,z:g+vec((x,y,z))
    low, high = -.4, .6
    p.tube([at(0,low,0),at(0,.1,0),at(0,high,0)],[.024,.026,.034],IRON*1.2,'hand.R',8,metal=.5)
    for y in (-.2,.06,.3):
        p.tube([at(0,y-.028,0),at(0,y+.028,0)],[.033,.033],ROPE,'hand.R',9,cell=HAIR)
    for s in (-1,1):
        arm = curve([(0,high+.02,0),(0,high+.03,s*.12),(0,high-.04,s*.235),(0,high-.17,s*.29)],9)
        p.tube([at(*q) for q in arm],[.04,.04,.038,.036,.034,.031,.028,.024,.018],IRON*1.3,'hand.R',8,metal=.5)
        # Fluke: a broad barb.
        tip = vec((0,high-.24,s*.3))
        p.grid([[at(*q) for q in ring] for ring in (
            [(-.004,tip.y,tip.z),(0,tip.y-.004,tip.z),(.004,tip.y,tip.z),(0,tip.y+.004,tip.z)],
            [(-.075,high-.1,s*.245),(0,high-.1,s*.225),(.075,high-.1,s*.245),(0,high-.1,s*.3)],
            [(-.012,high-.045,s*.21),(0,high-.045,s*.2),(.012,high-.045,s*.21),(0,high-.045,s*.24)])],STEEL*1.3,'hand.R',metal=.6,caps=(True,True))
    p.oval(at(0,high+.03,0),(.05,.055,.05),IRON*1.3,'hand.R',10,6,metal=.5)
    p.tube([at(-.2,low+.06,0),at(0,low+.06,0),at(.2,low+.06,0)],[.024,.034,.024],rgb('7a4a2a'),'hand.R',8,cell=WOOD)
    ring = lambda c,r,flip:[c+vec((0 if flip else r*sin(tau*k/9),r*1.25*cos(tau*k/9),r*sin(tau*k/9) if flip else 0)) for k in range(10)]
    for k in range(3):
        p.tube(ring(at(0,low-.05-.062*k,0),.03 if k else .042,k%2),[.0105]*10,STEEL,'hand.R',5,metal=.55,flutter=.12*k)

    def rest(a):
        # On the right shoulder, the flukes behind his ear.
        return carry((-.3,.5+.006*sin(a),.15),turn(8,-16,26),0) | {'L':((.34,.46+.006*sin(a),.1),None)}
    def idle(t):
        a = tau*t
        return solve(a,low=-.014,stance=.05,turn=5*sin(a),lean=-2,look=8*sin(a),nod=0,blink=blinks(t,.4,.8),hands=rest(a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=8,nod=-5,tilt=2*sin(a),hands=carry((-.32,.56+.012*cos(2*a),.1),turn(10,-28,28),0) | {'L':((.34,.5,.06-.09*sin(a)),None)})
    def attack(t):
        # Wound up far behind him, then all the way round at the height of the knees and belts.
        x,y,z,yaw,pitch,roll,twist,lean,low,lunge,gap = track(t,[
            (0,-.3,.5,.15,8,-16,26,0,-2,-.014,0,.18),(.22,-.32,.62,.02,-70,50,10,-36,0,-.03,-.03,.18),(.42,-.3,.6,-.06,-112,74,0,-62,4,-.05,-.05,.18),(.5,-.3,.6,-.07,-116,76,0,-66,5,-.055,-.05,.18),
            (.565,-.1,.53,.31,-14,86,0,-4,12,-.075,.09,.18),(.64,.1,.52,.31,66,88,0,46,10,-.075,.12,.18),(.74,.16,.54,.22,108,84,0,64,6,-.065,.1,.18),
            (.84,.12,.56,.24,100,74,0,54,3,-.045,.07,.18),(1,-.3,.5,.15,8,-16,26,0,-2,-.014,0,.18)])
        return shift(solve(0,low=low,stance=.06+max(0,lunge)*.6,turn=twist,lean=lean,look=-twist*.6,nod=-lean*.4,
                     hands=carry((x,y,z),turn(yaw,pitch,roll),gap)),(0,0,lunge*.6))
    return p,{'Idle':(90,idle),'Run':(34,run),'Attack':(58,attack),**falls(rest)}


CREW = [(marine,12000),(firebow,12000),(mate,15000)]

if __name__ == '__main__':
    scene, material, rig = stage()
    clips = {}
    for make,limit in CREW:
        person, moves = make()
        person.finish(rig,material,scene,limit)
        clips |= {f'{person.name}_{name}':move for name,move in moves.items()}
    export(rig,clips,'chibi','chibi')
