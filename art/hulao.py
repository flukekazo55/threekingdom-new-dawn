"""Build Dong Zhuo's three soldiers at Hulao Pass on the townsfolk skeleton, with their fighting moves.
blender -b --factory-startup --python-exit-code 1 -P art/hulao.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bandits import FRET, L, R, falls, fret, scar, shift, stubble, track
from townsfolk import blinks, knot, turn
from townsfolk_kit import CHECK, HAIR, REST, SCALE, WEAVE, WOOD, Person, armature, bake, ease, patterns, rgb, solve

GOLD, CREAM = rgb('d9a03a'), rgb('f3e2c4')
STEEL, EDGE, BLACK = rgb('59616e'), rgb('e3eaf0'), rgb('343947')
CRIMSON, WINE, CLOTH = rgb('b8271f'), rgb('6f1a1c'), rgb('3a3040')
HIDE, LEATHER, FUR = rgb('43291f'), rgb('6a3f2a'), rgb('8d7560')
GRIP = vec((0,0,.052))


def carry(at, grip, gap):
    """Hands for a shaft in the right fist. The left fist closes gap metres further up."""
    at = vec(at)
    turned = grip.to_3x3()
    return {'R':(at,grip),'L':(at+turned @ (GRIP+vec((0,gap,0)))-turned @ GRIP,grip)}


def helmet(p, color, trim, brow=1.055, off=.03, spike=True):
    """Riveted iron bowl with a rolled brim and a neck guard of scales."""
    p.cap(color,lambda a:brow-.03*ease(1.2,2.4,abs(a)),off,metal=.5)
    at = lambda a,y,o:p.scalp(a,y,o)
    ring = lambda y,o,k=24:[at(tau*i/k,y-.03*ease(1.2,2.4,min(i,k-i)*tau/k),o) for i in range(k+1)]
    p.tube(ring(brow+.004,off+.004),[.0135]*25,trim,'head',7,metal=.6)
    for a in (0,pi/2,pi,-pi/2):
        p.tube([at(a,y,off+.002) for y in (brow+.01,1.1,1.14,1.165)]+[vec((0,1.212,-.008))],[.011,.011,.01,.009,.008],trim,'head',6,metal=.6)
    # Scales over the ears and the nape.
    rows = []
    for y,o in [(brow-.01,.03),(.98,.05),(.9,.066),(.83,.078)]:
        rows.append([at(1.05+(tau-2.1)*i/20,max(.8,y),o) for i in range(21)])
    p.grid(rows,BLACK*1.25,'head',SCALE,closed=False,metal=.35)
    p.tube(rows[-1],[.009]*21,trim,'head',6,metal=.5)
    if spike:
        p.lathe([(1.2,.034,.034,-.008),(1.222,.04,.04,-.008),(1.24,.02,.02,-.008),(1.262,.012,.012,-.008)],trim,'head',10,metal=.6)


def plume(p, color, long=.2):
    """Horsehair falling from the spike."""
    for k in range(6):
        a = tau*k/6+.3
        out = vec((sin(a),0,cos(a)-.45))
        p.tube([vec((0,1.25,-.008)),vec((0,1.31,-.01))+out*.05,vec((0,1.29,-.02))+out*long*.62,vec((0,1.29-long*.75,-.03))+out*long*.95],
               [.012,.026,.022,0],color*(1-.12*(k%2)),'hair',7,8,cell=HAIR,flutter=lambda v,q:.4*v)


def lamellar(p, color, trim, y0=.46, skirt=.24, off=.026):
    """Scale armour: breast, belt line and a split skirt of plates over the robe."""
    rows = []
    for y,o in [(y0,.004),(y0+.006,off-.004),(.53,off),(.62,off),(.69,off-.004),(.735,off-.012),(.742,0)]:
        w,d,z = p.row(y)
        rows.append((y,w+o,d+o,z))
    p.lathe(rows,color,p.torso,28,2.3,cell=SCALE,metal=.4)
    sway = lambda v,q:.12*v
    for a0,a1 in ((.12,1.2),(1.32,2.45),(2.57,3.71),(3.83,4.96),(5.08,6.16)):
        panel = []
        for y,o in [(y0-.01,.016),((y0+skirt)/2,.03),(skirt,.036)]:
            w,d,z = p.row(y)
            panel.append([vec(((w+o)*sin(a),y,z+(d+o)*cos(a))) for a in [a0+(a1-a0)*k/6 for k in range(7)]])
        p.grid(panel,color*.92,p.torso,SCALE,closed=False,flutter=sway,metal=.4)
        p.tube([panel[0][0],panel[1][0],*panel[2],panel[1][-1],panel[0][-1]],[.008]*11,trim,p.torso,6,flutter=.08)


def pauldron(p, side, color, trim, big=1.):
    """Two overlapping plates strapped to the upper arm."""
    a,e = REST['arm.'+side],REST['forearm.'+side]
    d = (e-a).normalized()
    for k,(u,size) in enumerate(((.05,1.),(-.035,1.06))):
        s = a+d*u
        rings = [s-d*.045+d*.13*big*t for t in (0,.2,.55,1)]
        radii = [r*size*big for r in (.045,.088,.108,.112)]
        p.tube(rings,radii,color*(1+.12*k),'arm.'+side,16,cell=SCALE,metal=.45)
        p.tube([rings[-1]-d*.006,rings[-1]+d*.008],[radii[-1]*1.05]*2,trim,'arm.'+side,16,metal=.5)


def bracer(p, side, color, trim):
    e,h = REST['forearm.'+side],REST['hand.'+side]
    weight = lambda q:p.arm_weight(side,q)
    p.tube([e.lerp(h,u) for u in (.3,.36,.84,.9)],[.056,.068,.06,.05],color,weight,14,metal=.45)
    for u in (.4,.8):
        p.tube([e.lerp(h,u-.025),e.lerp(h,u+.025)],[.071,.069],trim,weight,14,metal=.5)


def ruff(p, color, y=.735, r=.19, n=12, k=1.):
    """Fur collar in two rows of tufts."""
    for row,(yy,rr,m) in enumerate([(y,r,n),(y+.035,r*.8,n-2)]):
        for i in range(m):
            a = tau*(i+.5*row)/m
            c = vec((rr*1.12*sin(a),yy,rr*.86*cos(a)))
            out = vec((sin(a),-.62,cos(a)*.85)).normalized()
            p.tube([c-out*.045,c+out*.02,c+out*.07*k,c+out*.105*k],[.03,.046,.032,0],color*(1-.16*((i+row)%2)),'spine',7,cell=HAIR)


# --- the cast -------------------------------------------------------------------

def pike():
    """Spearman: lean, wrapped to the nose in a crimson scarf, a long leaf-bladed spear in both hands."""
    p = Person('Pike','d49a72',[(.24,.232,.198,0),(.33,.212,.182,0),(.43,.186,.16,0),(.5,.188,.165,.004),(.6,.202,.172,.008),
               (.68,.194,.15,.004),(.735,.142,.11,0),(.77,.085,.076,0),(.782,.074,.07,0)])
    p.legs(CLOTH,HIDE,rgb('8a6a4a'),trim=CRIMSON,big=1.04)
    p.robe(CRIMSON,WEAVE,trim=WINE,folds=.02,hem=.3)
    p.collar(CREAM*.8,WINE,.57)
    lamellar(p,BLACK*1.15,CRIMSON*.8,skirt=.29)
    p.wrap(.44,.48,.034,LEATHER,cell=WEAVE)
    p.oval(p.chest(0,.46,.036),(.036,.03,.014),GOLD,p.torso,12,5,metal=.6)
    for side in 'LR':
        p.sleeve(side,CRIMSON,WINE,puff=.07)
        p.hand(side,True)
        pauldron(p,side,STEEL,GOLD*.9,.86)
        bracer(p,side,LEATHER,STEEL)
    p.head('6a4a2a','2a1a18',.75,1.5,smile=-.6,eye=.94,narrow=.2)
    # Scarf over the chin, tied behind with a tail in the wind.
    rings = [[p.scalp(tau*i/26+pi,y+(.014*max(0,cos(tau*i/26+pi))**3 if y > .85 else 0),o) for i in range(26)]
             for y,o in [(.778,.01),(.8,.026),(.835,.024),(.866,.022),(.872,.006)]]
    p.grid(rings,CRIMSON,'head',WEAVE)
    p.lathe([(.735,.12,.108,.004),(.75,.15,.132,.004),(.785,.145,.13,.006),(.802,.11,.1,.008)],CRIMSON*.88,'spine',22,cell=WEAVE)
    knot(p,vec((.05,.77,-.14)),CRIMSON,'spine',.03,[[(.04,-.08,-.05),(.07,-.25,-.1)],[(-.02,-.07,-.05),(-.01,-.3,-.12)]],.034,.9)
    helmet(p,STEEL,GOLD)
    plume(p,CRIMSON,.16)
    # Spear: ash shaft, red tassel, long leaf blade.
    g = R+GRIP
    low, high = -.62, .92
    p.tube([g+vec((0,low+(high-low)*k/6,0)) for k in range(7)],[.0155]*7,rgb('8a5530'),'hand.R',8,cell=WOOD)
    p.tube([g+vec((0,low-.06,0)),g+vec((0,low,0)),g+vec((0,low+.05,0))],[0,.02,.019],STEEL,'hand.R',8,metal=.6)
    p.tube([g+vec((0,high-.05,0)),g+vec((0,high,0)),g+vec((0,high+.05,0))],[.02,.028,.018],GOLD,'hand.R',9,metal=.6)
    for k in range(5):
        a = tau*k/5
        out = vec((sin(a),0,cos(a)))
        p.tube([g+vec((0,high-.02,0))+out*.018,g+vec((0,high-.07,0))+out*.045,g+vec((0,high-.17,0))+out*.05],[.012,.02,0],CRIMSON*(1-.1*(k%2)),'hand.R',6,cell=HAIR,
               flutter=lambda v,q:.5*v)
    rings = []
    for y,w in [(.04,.014),(.09,.04),(.15,.05),(.22,.04),(.29,.02),(.34,.002)]:
        rings.append([g+vec((x,high+y,z)) for x,z in ((-w,0),(0,.011*min(1,w/.03)),(w,0),(0,-.011*min(1,w/.03)))])
    p.grid(rings,lambda j,i,q:EDGE if i%2 == 0 else STEEL*1.7,'hand.R',metal=.75,caps=(True,False))

    def rest(a):
        # Point forward at the height of the chest, both fists on the shaft.
        return carry((-.21,.47+.006*sin(a),.1),turn(12,70,0),.33)
    def idle(t):
        a = tau*t
        return solve(a,low=-.02,stance=.05,turn=-24+2*sin(a),lean=4,look=20+4*sin(a),nod=-3,blink=blinks(t,.25,.7),hands=rest(a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=10,nod=-6,hands=carry((-.24,.5+.012*cos(2*a),.08),turn(16,50,0),.3))
    def attack(t):
        # A slow draw back past the hip, a straight thrust, then the point stays out for a moment.
        x,y,z,yaw,pitch,twist,lean,low,lunge = track(t,[
            (0,-.21,.47,.1,12,70,-24,4,-.02,0),(.3,-.27,.52,-.1,20,80,-44,-5,-.035,-.05),(.46,-.28,.53,-.13,20,83,-48,-7,-.04,-.06),
            (.53,-.13,.56,.27,3,72,4,15,-.055,.15),(.6,-.12,.56,.29,3,71,8,17,-.058,.17),(.74,-.13,.55,.26,4,73,4,14,-.052,.15),(1,-.21,.47,.1,12,70,-24,4,-.02,0)])
        return shift(solve(0,low=low,stance=.05+lunge*.6,turn=twist,lean=lean,look=-twist*.8,nod=-lean*.4,
                     hands=carry((x,y,z),turn(yaw,pitch,0),.33-.6*max(0,lunge))),(0,0,lunge*.7))
    # He drops flat with the spear beside him.
    flat = falls(lambda a:{'R':((-.3,.69,.14),turn(0,4,14)),'L':((.3,.5,.1),None)})
    return p,{'Idle':(90,idle),'Run':(32,run),'Attack':(48,attack),'Hit':falls(rest)['Hit'],'Fall':flat['Fall']}


def crossbow():
    """Crossbowman: leather coat, wide iron hat and a repeating crossbow with its box of bolts."""
    coat = rgb('5a4238')
    p = Person('Crossbow','e2ab80',[(.27,.226,.192,0),(.35,.202,.174,0),(.43,.17,.148,0),(.5,.168,.148,.003),(.6,.186,.158,.008),
               (.68,.182,.14,.003),(.735,.134,.104,0),(.77,.082,.074,0),(.782,.072,.068,0)],head=(.98,.99))
    p.legs(rgb('4a3c44'),HIDE,rgb('8a6a4a'),trim=GOLD*.8)
    p.robe(coat,WEAVE,trim=CRIMSON,folds=.016,hem=.4)
    p.collar(CREAM*.85,CRIMSON,.57)
    # Studded leather over the chest, a bandolier of bolts across it.
    rows = []
    for y,o in [(.49,.004),(.496,.018),(.56,.02),(.64,.02),(.7,.016),(.735,0)]:
        w,d,z = p.row(y)
        rows.append((y,w+o,d+o,z))
    p.lathe(rows,LEATHER,p.torso,26,2.3,cell=CHECK)
    p.wrap(.44,.482,.03,CRIMSON,cell=WEAVE)
    p.band([(.14,.72),(.05,.65),(-.05,.57),(-.14,.49)],.024,HIDE,.032,9)
    for k in range(5):
        u = (k+.5)/5
        c = p.chest(.12-.24*u,.705-.2*u,.046)
        p.tube([c+vec((-.012,-.035,0)),c+vec((.014,.04,.004))],[.0075,.0075],rgb('c99a58'),p.torso,6)
        p.tube([c+vec((.012,.032,.004)),c+vec((.024,.07,.006))],[.012,.008],CREAM,p.torso,5)
    for side in 'LR':
        p.sleeve(side,coat,CRIMSON,wide=.052,puff=.066)
        p.hand(side,True)
        bracer(p,side,LEATHER,GOLD)
    p.head('4d5a3a','3a2418',.95,1.5,smile=-.9,eye=.94,narrow=.3)
    p.cap(rgb('33211a'),lambda a:1.05-.13*ease(.7,1.1,abs(a))-.12*ease(1.5,2.4,abs(a)),.014)
    stubble(p,p.skin*.66,.852)
    # Kettle hat: a bowl and a broad sloping brim.
    p.cap(STEEL,lambda a:1.085,.034,metal=.5)
    p.lathe([(1.045,.325,.3,-.004),(1.052,.33,.305,-.004),(1.085,.262,.236,-.004),(1.112,.225,.2,-.004),(1.1,.215,.19,-.004),(1.05,.3,.275,-.004),(1.045,.325,.3,-.004)],
            STEEL*.92,'head',26,2.1,metal=.45)
    p.tube([vec((.329*sin(tau*i/28),1.048,-.004+.304*cos(tau*i/28))) for i in range(29)],[.009]*29,GOLD,'head',6,metal=.6)
    p.lathe([(1.2,.03,.03,-.008),(1.225,.036,.036,-.008),(1.245,.0,.0,-.008)],GOLD,'head',10,metal=.6)
    # Crossbow: tiller along +Z, bow across, magazine on top.
    g = R+GRIP
    at = lambda x,y,z:g+vec((x,y,z))
    p.tube([at(0,.0,-.0),at(0,-.075,-.012)],[.018,.015],HIDE,'hand.R',8)
    p.tube([at(0,.05,-.2),at(0,.05,.0),at(0,.05,.36)],[.026,.028,.024],rgb('7a4426'),'hand.R',4,cell=WOOD,axis=(.7,.7,0))
    p.tube([at(0,.11,-.03),at(0,.11,.2)],[.044,.044],rgb('8f5430'),'hand.R',4,cell=WOOD,axis=(.7,.7,0))
    p.tube([at(0,.115,-.036),at(0,.115,-.024)],[.049,.049],GOLD,'hand.R',4,axis=(.7,.7,0),metal=.5)
    p.tube([at(0,.115,.19),at(0,.115,.205)],[.049,.049],GOLD,'hand.R',4,axis=(.7,.7,0),metal=.5)
    for s in (-1,1):
        p.tube([at(s*x,.05,z) for x,z in [(.0,.335),(.12,.33),(.23,.285),(.3,.21),(.325,.2)]],[.022,.02,.016,.011,.007],STEEL*1.2,'hand.R',8,9,metal=.55)
        p.tube([at(s*.31,.05,.208),at(0,.062,.05)],[.0038,.0038],CREAM,'hand.R',4)
    p.tube([at(0,.062,.2),at(0,.062,.41)],[.0075,.0075],rgb('c99a58'),'hand.R',6)
    p.tube([at(0,.062,.4),at(0,.062,.415),at(0,.062,.46)],[.008,.017,0],EDGE,'hand.R',6,metal=.7)

    def hold(at, grip):
        at = vec(at)
        turned = grip.to_3x3()
        return {'R':(at,grip),'L':(at+turned @ (GRIP+vec((.02,.0,.2)))-turned @ GRIP,grip)}
    rest = lambda a:hold((-.17,.5+.006*sin(a),.13),turn(24,22,0))
    def idle(t):
        a = tau*t
        return solve(a,low=-.014,stance=.035,turn=-10+6*sin(a),lean=2,look=10+12*sin(a),nod=-2,blink=blinks(t,.2,.66),hands=rest(a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=9,nod=-6,hands=hold((-.17,.5,.13),turn(28,18+3*cos(2*a),0)))
    def attack(t):
        # Three bolts, one kick of the stock for each.
        up,twist = track(t,[(0,0,-10),(.18,1,-20),(.8,1,-20),(1,0,-10)])
        kick = sum(max(0,1-(t-s)/.07) if t >= s else 0 for s in SHOTS)
        return solve(0,low=-.014-.03*up,stance=.035+.05*up,turn=twist,lean=2+4*up-5*kick,look=-twist,nod=-2-2*kick,
                     hands=hold((-.17+.07*up,.5+.165*up+.012*kick,.13+.06*up-.05*kick),turn(24*(1-up)+18*up,22*(1-up)-4*kick,0)))
    return p,{'Idle':(90,idle),'Run':(32,run),'Attack':(66,attack),**falls(rest)}


# The moments of the three shots as shares of the clip; bandit.gd repeats them in seconds.
SHOTS = (.364,.5,.636)


def captain():
    """Captain of the pass: a broad veteran in black scale and fur, with a two-handed axe."""
    p = Person('Captain','c08560',[(.2,.268,.232,0),(.3,.258,.226,.006),(.42,.246,.216,.014),(.52,.248,.216,.018),(.61,.25,.205,.014),
               (.69,.22,.165,.006),(.745,.15,.115,0),(.782,.09,.08,0)],head=(1.04,1.02),puff=.02)
    p.legs(rgb('2e2a33'),HIDE,rgb('a8793f'),trim=GOLD,big=1.14)
    p.robe(WINE,WEAVE,trim=GOLD,folds=.016,hem=.3,n=26,count=11)
    lamellar(p,BLACK,GOLD*.9,.45,.23,.03)
    # Round heart-guards on the breast.
    for s in (-1,1):
        c = p.chest(s*.105,.62,.034)
        p.oval(c,(.075,.075,.02),STEEL*1.3,p.torso,18,6,metal=.6)
        p.oval(c+vec((0,0,.014)),(.03,.03,.016),GOLD,p.torso,12,5,metal=.6)
    p.wrap(.41,.482,.042,LEATHER,cell=WEAVE)
    c = p.chest(0,.446,.05)
    p.oval(c,(.066,.056,.024),GOLD,p.torso,16,7,metal=.6)
    for s in (-1,1):
        p.oval(c+vec((s*.024,.012,.02)),(.011,.009,.008),WINE,p.torso,8,4)
        p.tube([c+vec((s*.018,-.02,.02)),c+vec((s*.02,-.05,.024))],[.008,0],CREAM,p.torso,6)
    ruff(p,FUR,.74,.21,13)
    for side in 'LR':
        p.sleeve(side,WINE,HIDE,puff=.084)
        p.hand(side,True)
        pauldron(p,side,BLACK*1.2,GOLD,1.08)
        bracer(p,side,STEEL,GOLD)
    beard = rgb('3a3338')
    p.head('5a2e1c','2c2428',.95,1.9,smile=-1.,eye=.84,narrow=.28,nose=1.4)
    p.lathe([(.745,0,0,.12),(.755,.06,.045,.12),(.785,.13,.085,.112),(.818,.185,.1,.1),(.848,.208,.075,.092),(.868,.2,.03,.088)],beard,'head',22,2.,9,cell=HAIR)
    for k in range(-3,4):
        a = k*.3
        c = vec((.15*sin(a),.795+.012*abs(k),.08+.125*cos(a)))
        p.tube([c+vec((0,.03,0)),c+vec((.02*sin(a),-.03,.02)),c+vec((.05*sin(a),-.085+.008*abs(k),.02*cos(a)))],[.03,.027,0],beard*1.3,'head',7,cell=HAIR)
    for s in (-1,1):
        p.tube([p.face(s*.004,.882,.012),p.face(s*.045,.88,.026),p.face(s*.095,.856,.026),p.face(s*.14,.84,.02)],[.008,.02,.016,.001],beard*1.3,'head',8,9,cell=HAIR)
    scar(p,[(.05,1.0),(.075,.95),(.085,.9),(.11,.87)])
    helmet(p,BLACK*1.2,GOLD,1.05,.034,False)
    # Ox horns and a crest plate.
    for s in (-1,1):
        root = p.scalp(s*1.35,1.12,.02)
        p.tube([root,root+vec((s*.08,.02,0)),root+vec((s*.15,.09,.01)),root+vec((s*.155,.2,.03))],[.036,.034,.024,0],lambda j,i,q:CREAM*(.55+.45*ease(0,5,j)),'head',9,8)
        p.tube([root-vec((s*.006,0,0)),root+vec((s*.02,.004,0))],[.044,.042],GOLD,'head',10,metal=.6)
    p.tube([p.scalp(0,1.075,.045),p.scalp(0,1.12,.05),vec((0,1.2,.06)),vec((0,1.27,.0))],[.02,.034,.03,0],GOLD,'head',8,8,flat=.5,axis=(0,0,1),metal=.6)
    # Short fur-edged cape.
    rows = []
    for y,o in [(.75,.02),(.62,.045),(.45,.06),(.28,.08)]:
        w,d,z = p.row(min(.72,y))
        rows.append([vec(((w+o)*sin(a),y,z+(d+o)*cos(a))) for a in [pi-1.15+2.3*k/12 for k in range(13)]])
    p.grid(rows,CRIMSON,p.torso,WEAVE,closed=False,flutter=lambda v,q:.55*v)
    # Great axe.
    g = R+GRIP
    low, high = -.46, .62
    p.tube([g+vec((0,low+(high-low)*k/6,0)) for k in range(7)],[.0195]*7,rgb('5e3520'),'hand.R',9,cell=WOOD)
    for y in (low,.12,high):
        p.tube([g+vec((0,y-.02,0)),g+vec((0,y+.02,0))],[.027,.027],GOLD,'hand.R',9,metal=.6)
    p.tube([g+vec((0,high+.02,0)),g+vec((0,high+.1,0))],[.022,0],STEEL*1.3,'hand.R',8,metal=.6)
    top = high-.09
    # The bit faces +Z, the direction of the chop, with a hook behind.
    rings = []
    for z,up,down,t in [(.0,.045,-.045,.024),(.07,.055,-.06,.02),(.15,.11,-.13,.014),(.215,.165,-.19,.006),(.235,.17,-.2,.0005)]:
        curl = .03*(z > .2)
        rings.append([g+vec(q) for q in ((t,top+up,z-curl),(t,top+(up+down)/2,z),(t,top+down,z-curl),(-t,top+down,z-curl),(-t,top+(up+down)/2,z),(-t,top+up,z-curl))])
    p.grid(rings,lambda j,i,q:EDGE if j > 2 else STEEL*1.25,'hand.R',metal=.65,caps=(True,True))
    p.tube([g+vec((0,top,-.01)),g+vec((0,top+.01,-.09)),g+vec((0,top-.05,-.17))],[.034,.026,0],STEEL*1.25,'hand.R',8,metal=.6)

    def rest(a):
        # The axe leans over the right shoulder.
        return carry((-.3,.5+.006*sin(a),.15),turn(10,-12,24),0) | {'L':((.33,.47+.006*sin(a),.1),None)}
    def idle(t):
        a = tau*t
        return solve(a,low=-.014,stance=.045,turn=4*sin(a),lean=1,look=6*sin(a),nod=-4,blink=blinks(t,.4,.8),hands=rest(a))
    def run(t):
        a = tau*t
        return solve(a,walk=True,gait='Walk',lean=8,nod=-5,hands=carry((-.32,.56+.012*cos(2*a),.1),turn(10,-26,26),0) | {'L':((.32,.5,.06-.09*sin(a)),None)})
    def attack(t):
        # Heaved high over the head, then dropped to the ground in front.
        x,y,z,yaw,pitch,roll,twist,lean,low,lunge,gap = track(t,[
            (0,-.3,.5,.15,10,-12,24,0,1,-.014,0,.2),(.2,-.2,.66,.2,6,-14,16,-6,-3,-.02,-.02,.2),(.4,-.07,1.02,.05,2,-52,0,-6,-15,-.02,-.05,.2),
            (.53,-.06,1.03,.02,2,-60,0,-6,-18,-.02,-.06,.2),(.61,-.05,.56,.36,0,63,0,2,26,-.075,.1,.2),(.66,-.05,.54,.35,0,62,0,2,30,-.085,.11,.2),
            (.84,-.05,.55,.35,0,62,0,2,28,-.08,.1,.2),(1,-.3,.5,.15,10,-12,24,0,1,-.014,0,.2)])
        return shift(solve(0,low=low,stance=.06+max(0,lunge)*.6,turn=twist,lean=lean,look=0,nod=-lean*.5,
                     hands=carry((x,y,z),turn(yaw,pitch,roll),gap)),(0,0,lunge*.6))
    return p,{'Idle':(90,idle),'Run':(32,run),'Attack':(54,attack),**falls(rest)}


CAST = [(pike,12000),(crossbow,11000),(captain,14000)]


def export(rig, clips, name, chapter='hulao'):
    """Bake, save the source beside this script and write game/assets/<chapter>/<name>.glb: that folder is downloaded as one pack."""
    bake(rig,clips)
    rig.animation_data.action = bpy.data.actions[next(iter(clips))]
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/f'{name}.blend'),compress=True)
    out = HERE.parent/f'game/assets/{chapter}/{name}.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(out),export_format='GLB',export_yup=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_animations=True,export_skins=True,export_frame_range=False,
        export_optimize_animation_size=True,export_leaf_bone=False,export_vertex_color='ACTIVE')
    assert result == {'FINISHED'}


def stage():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.fps = 30
    return scene, patterns({FRET:fret()}), armature(scene)


if __name__ == '__main__':
    scene, material, rig = stage()
    clips = {}
    for make,limit in CAST:
        person, moves = make()
        person.finish(rig,material,scene,limit)
        clips |= {f'{person.name}_{name}':move for name,move in moves.items()}
    export(rig,clips,'hulao')
