"""Build the eight townsfolk of Qingliu as skinned characters sharing one skeleton.
blender -b --factory-startup --python-exit-code 1 -P art/townsfolk.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from townsfolk_kit import (CHECK, CLOUD, HAIR, PLAIN, REST, SCALE, STRAW, TO_BLENDER, WEAVE, WOOD,
                           Person, armature, bake, curve, ease, patterns, rgb, solve)

GOLD, CREAM, WOODEN = rgb('f0b440'), rgb('fff0cf'), rgb('8a5530')
INK, RED, LEAF = rgb('2a1d22'), rgb('c93a2c'), rgb('4f9a3c')
R = REST['hand.R']
L = REST['hand.L']


def turn(yaw=0,pitch=0,roll=0):
    r = pi/180
    return (Matrix.Rotation(yaw*r,4,'Y') @ Matrix.Rotation(pitch*r,4,'X') @ Matrix.Rotation(roll*r,4,'Z'))


def knot(p, at, color, bone, size=.02, tails=(), width=.018, flutter=.5):
    """A cloth knot with loose ends."""
    p.oval(at,(size*1.25,size,size),color,bone,10,6)
    for path in tails:
        p.ribbon([vec(at)+vec(q) for q in ((0,0,0),*path)],[width*.5]+[width]*(len(path)-1)+[width*.9],
                 color,bone,flutter=flutter)


def pendant(p, x, stone, cord):
    """Belt ornament: a round stone over a full tassel."""
    at = p.chest(x,.43,.018)
    p.tube([at,at+vec((0,-.05,.01))],[.007,.007],cord,p.torso,6)
    p.oval(at+vec((0,-.066,.012)),(.024,.024,.01),stone,p.torso,14,5)
    p.tube([at+vec((0,-.09,.012)),at+vec((0,-.105,.013)),at+vec((0,-.165,.012))],[.009,.013,.019],cord,p.torso,9,
           flutter=lambda v,q:.35*v)


def keeper():
    """Granary official: broad, tidy and kind, with a winged gauze hat, a ledger and a brush."""
    robe, dark, trim = rgb('a8322f'), rgb('45242a'), GOLD
    p = Person('Keeper','f6bd93',[(.105,.262,.215,0),(.2,.25,.205,0),(.32,.236,.196,.008),(.42,.233,.2,.02),
               (.5,.243,.212,.03),(.58,.24,.205,.028),(.66,.212,.165,.014),(.72,.165,.118,.002),(.765,.095,.082,0),
               (.782,.074,.07,0)],puff=.012)
    p.legs(rgb('3b2a35'),rgb('2d2027'),CREAM)
    p.robe(robe,CLOUD,trim=trim,folds=.01)
    p.collar(CREAM,dark,.54)
    # Rank badge: a gold-edged square with a jade medallion.
    for w,off,color in [(.094,.022,GOLD),(.08,.027,rgb('1f6f6a'))]:
        p.band([(0,.655),(0,.6),(0,.55),(0,.5)],w,color,off,7)
    p.oval(p.chest(0,.57,.032),(.044,.044,.01),GOLD,p.torso,16,5,metal=.6)
    p.oval(p.chest(0,.57,.039),(.028,.028,.009),rgb('35b58c'),p.torso,14,5)
    p.wrap(.425,.478,.013,dark)
    p.oval(p.chest(0,.451,.012),(.036,.03,.014),GOLD,p.torso,14,6,metal=.6)
    p.oval(p.chest(0,.451,.024),(.02,.017,.009),rgb('35b58c'),p.torso,12,5)
    pendant(p,-.125,rgb('35b58c'),RED)
    for side in 'LR':
        p.sleeve(side,robe,dark,CLOUD,wide=.092,droop=.075,inner=CREAM)
        p.hand(side,True)
    p.head('5b3a24','33211f',.1,1.15,smile=1.2)
    p.cap(rgb('33211f'),lambda a: 1.07-.115*ease(.75,1.25,abs(a))-.09*ease(1.5,2.4,abs(a)),.014)
    # Two-step gauze hat with broad upright wings.
    hat = rgb('2b2230')
    p.lathe([(1.045,.226,.199,.0),(1.05,.246,.219,0),(1.09,.25,.222,-.002),(1.16,.236,.21,-.006),(1.2,.208,.185,-.01),
             (1.216,.15,.13,-.014),(1.22,0,0,-.014)],hat,'head',26,2.3,cell=WEAVE)
    p.lathe([(1.12,.17,.1,-.09),(1.2,.176,.104,-.092),(1.29,.166,.096,-.096),(1.322,.13,.07,-.098),(1.33,0,0,-.098)],
            hat*1.25,'head',22,2.6,cell=WEAVE)
    p.lathe([(1.05,.246,.22,0),(1.054,.255,.228,0),(1.082,.257,.229,0),(1.086,.246,.22,0)],GOLD,'head',26,2.3,metal=.6)
    p.oval((0,1.112,.222),(.034,.038,.016),GOLD,'head',12,6,metal=.6)
    p.oval((0,1.112,.234),(.021,.025,.011),rgb('35b58c'),'head',12,6)
    for s in (-1,1):
        rings = []
        for x,y,w in curve([(.1,1.2,.018),(.18,1.205,.026),(.26,1.21,.046),(.34,1.21,.05),(.39,1.207,.03),(.402,1.206,.004)],11):
            rings.append([(s*x,y+w*cos(tau*k/10),-.13+.011*sin(tau*k/10)) for k in range(10)])
        p.grid(rings,hat*1.25,'hair',WEAVE,caps=(True,True))
    # Neat beard: one shaped volume under two brushed moustache strokes.
    hair = rgb('3a2523')
    p.lathe([(.655,0,0,.185),(.67,.028,.02,.185),(.71,.066,.04,.188),(.76,.104,.056,.186),(.805,.126,.066,.158),
             (.836,.125,.052,.14),(.855,.1,.01,.1)],hair,'jaw',18,2.,12,cell=HAIR)
    for s in (-1,1):
        p.tube([p.face(s*.004,.883,.006),p.face(s*.03,.884,.013),p.face(s*.068,.867,.012),p.face(s*.098,.846,.004)],
               [.006,.0135,.012,.001],hair,'head',8,9,cell=HAIR)
    # Open ledger on the left palm, writing brush in the right hand.
    c = L+vec((-.012,.052,.06))
    for s in (-1,1):
        rings = []
        for k in range(7):
            u = k/6
            x,y = s*(.004+.098*u), .02*sin(pi*min(1,u*1.15))-.004+.012*u
            rings.append([c+vec((x,y+h,z)) for h,z in ((0,-.075),(.014,-.075),(.014,.075),(0,.075))])
        p.grid(rings,CREAM,'hand.L',caps=(True,True))
        p.grid([[q+vec((s*.006,-.016+.0*h,0)) for h,q in enumerate(r)] for r in rings],rgb('2c5f86'),'hand.L',caps=(True,True))
        for i in range(3):
            z = -.045+.045*i
            p.tube([c+vec((s*x,y,z)) for x,y in [(.022,.0215),(.05,.032),(.084,.027)]],[.0035]*3,rgb('5a4038'),'hand.L',4)
    b = R+vec((0,0,.05))
    p.tube([b+vec((0,.15,0)),b+vec((0,-.05,0))],[.009,.01],rgb('b0713a'),'hand.R',9)
    p.oval(b+vec((0,.15,0)),(.012,.012,.012),RED,'hand.R',8,5)
    p.tube([b+vec((0,-.045,0)),b+vec((0,-.07,0)),b+vec((0,-.095,0)),b+vec((0,-.125,0))],[.011,.015,.012,0],rgb('33262a'),'hand.R',10,7)

    def idle(t,talk=False):
        a = tau*t
        blink = max(0,1-abs(t-.62)/.018) + max(0,1-abs(t-.68)/.018)
        if talk:
            lift = .5-.5*cos(2*a)
            return solve(a,turn=4*sin(a),nod=2+4*sin(2*a),look=3*sin(a),tilt=2*sin(a+.6),blink=min(1,blink),hands={
                'L':((.2,.55,.27),turn(-12,18,0)),
                'R':((-.33-.03*lift,.6+.09*lift,.2+.03*lift),turn(20,-28,18+20*lift))})
        write = sin(5*a)*ease(.05,.12,t)*ease(.55,.45,t)
        up = ease(.5,.62,t)*ease(1.,.86,t)
        return solve(a,nod=9-10*up,look=9-14*up,blink=min(1,blink),hands={
            'L':((.13,.555,.285),turn(-10,26,0)),
            'R':((-.035+.022*write-.16*up,.685-.02*up,.3-.03*up),turn(12,-20+8*up,-22+.2*write))})
    return p, {'Idle':(150,idle),'Talk':(120,lambda t: idle(t,True))}


def blinks(t, *times):
    return min(1,sum(max(0,1-abs(t-k)/.02) for k in times))


def gait(**extra):
    """One planted walk cycle, plus any hand targets given as functions of the phase."""
    def pose(t):
        a = tau*t
        hands = {k:v(a) for k,v in extra.get('hands',{}).items()}
        return solve(a,walk=True,hands=hands,blink=0,spin=360*extra.get('spin',0)*t,
                     **{k:v for k,v in extra.items() if k in ('lean','nod')})
    return pose


def buns():
    """Steamed-bun master: round, rosy and laughing, sleeves rolled over strong forearms."""
    shirt, red = rgb('f3e6cf'), rgb('d8432f')
    p = Person('Buns','f7b891',[(.2,.255,.215,.0),(.3,.268,.23,.012),(.42,.27,.245,.03),(.52,.268,.25,.036),
               (.61,.25,.222,.026),(.69,.202,.16,.008),(.745,.13,.103,0),(.782,.08,.075,0)],head=(1.05,1.03),puff=.03)
    p.legs(rgb('5a4a63'),rgb('3a2a2c'),CREAM)
    p.robe(shirt,WEAVE,trim=red,folds=.006)
    p.collar(CREAM,red,.6)
    # Apron follows the belly as one cloth with a red hem and a wide pocket.
    white = rgb('fffaf0')
    for y0,y1,w,color,off in [(.225,.6,.92,white,.016),(.218,.246,.94,red,.021),(.36,.445,.42,rgb('ffe3a8'),.024)]:
        rings = []
        for y in curve([(y0,),((y0+y1)/2,),(y1,)],7 if y1-y0 > .1 else 3):
            bw,bd,bz = p.row(y[0])
            spread = w*(1 if y[0] < .5 else 1-.5*ease(.5,.6,y[0]))
            rings.append([((bw+off)*sin(spread*(k/6-1)*1.05),y[0],bz+(bd+off)*cos(spread*(k/6-1)*1.05)) for k in range(13)])
        p.grid(rings,color,p.torso,WEAVE if color is white else PLAIN,closed=False,
               flutter=lambda v,q:.3*ease(.4,.22,q.y))
    p.wrap(.452,.486,.02,red)
    back = p.row(.47)
    knot(p,(0,.47,back[2]-back[1]-.025),red,'pelvis',.024,[[(.05,-.06,-.03),(.075,-.17,-.02)],[(-.045,-.07,-.03),(-.06,-.2,-.02)]],.022)
    for side in 'LR':
        p.sleeve(side,shirt,red,bare=True,puff=.088)
        p.hand(side,side == 'L')
    p.head('4d2f1f','2b1a18',-.15,1.5,smile=1.6,open_mouth=True,eye=.96,nose=1.45)
    p.cap(rgb('2b1a18'),lambda a: 1.08-.13*ease(.8,1.2,abs(a))-.1*ease(1.5,2.4,abs(a)),.012)
    # Tied headcloth: rolled brim, soft crown and two loose ends.
    p.lathe([(1.07,.225,.2,0),(1.075,.25,.224,0),(1.13,.236,.21,-.004),(1.18,.19,.175,-.012),(1.212,.11,.1,-.018),
             (1.22,0,0,-.018)],red,'head',26,2.2,10,cell=CHECK)
    p.lathe([(1.052,.232,.206,0),(1.056,.252,.226,0),(1.08,.262,.236,0),(1.104,.252,.226,0),(1.108,.232,.206,0)],
            CREAM,'head',26,2.2)
    knot(p,(.02,1.085,-.243),red,'head',.03,[[(.06,-.03,-.05),(.13,-.12,-.05)],[(-.05,-.05,-.05),(-.07,-.16,-.04)]],.026)
    # Towel over the shoulder.
    path = [p.chest(-.13,.6,.03),p.chest(-.14,.7,.035),vec((-.145,.788,.0)),vec((-.14,.72,-.14)),vec((-.135,.6,-.2))]
    p.ribbon(path,[.045]*5,rgb('8fd0c8'),lambda q:{'spine':1.},flutter=0,count=12,cell=CHECK)
    # Bamboo steamer balanced on the left hand.
    c = L+vec((.0,.06,.03))
    p.lathe([(c.y,.09,.09,c.z,c.x),(c.y+.006,.118,.118,c.z,c.x),(c.y+.05,.118,.118,c.z,c.x),(c.y+.056,.108,.108,c.z,c.x),
             (c.y+.04,.1,.1,c.z,c.x)],rgb('d9a35c'),'hand.L',22,cell=STRAW,caps=(True,True))
    for x,z in [(-.045,.03),(.047,.03),(0,-.045)]:
        p.lathe([(c.y+.035,.045,.045,c.z+z,c.x+x),(c.y+.06,.05,.05,c.z+z,c.x+x),(c.y+.085,.032,.032,c.z+z,c.x+x),
                 (c.y+.1,.008,.008,c.z+z,c.x+x),(c.y+.102,0,0,c.z+z,c.x+x)],rgb('fff6e6'),'hand.L',14,count=8)
    def idle(t):
        a = tau*t
        call = ease(.08,.18,t)*ease(.56,.46,t)
        wave = sin(9*a)*call
        return solve(2*a,lean=-3*call,turn=5*sin(a),look=6*sin(a),nod=-4*call,tilt=3*sin(a+1),blink=blinks(t,.3,.72,.78),hands={
            'L':((.3,.66+.012*sin(2*a),.23),turn(0,0,0)),
            'R':((-.34-.05*call+.035*wave,.47+.42*call,.13+.05*call),None)})
    return p, {'Idle':(180,idle)}


def fruit():
    """Fruit seller: bright headscarf, flower and a ripe orange held out to every passer-by."""
    dress, sash = rgb('1f8f7c'), rgb('ffc04a')
    p = Person('Fruit','ffcaa6',[(.09,.262,.225,0),(.18,.24,.205,0),(.32,.2,.175,0),(.43,.158,.14,0),(.5,.148,.13,.004),
               (.58,.172,.15,.012),(.66,.172,.142,.012),(.725,.135,.103,0),(.765,.085,.075,0),(.782,.066,.062,0)],puff=.008)
    p.legs(rgb('eadcc8'),rgb('b4452f'),CREAM,top=-.1)
    p.robe(dress,CLOUD,trim=sash,folds=.024,hem=.55)
    p.collar(CREAM,rgb('f59b7a'),.53)
    p.wrap(.44,.505,.012,sash)
    knot(p,p.chest(.07,.47,.026),sash,p.torso,.022,[[(.03,-.09,.03),(.045,-.24,.06)],[(-.012,-.1,.03),(-.02,-.28,.06)]],.02,.8)
    for side in 'LR':
        p.sleeve(side,dress,rgb('f59b7a'),CLOUD,wide=.08,droop=.05,inner=CREAM,puff=.066)
        p.hand(side,False)
    hair = rgb('4a2a22')
    p.head('7a4526','4a2a22',-.1,.75,lash=True,smile=1.7,eye=1.06,nose=.8)
    p.cap(hair,lambda a: 1.105-.05*ease(.0,.5,abs(a))-.15*ease(.75,1.25,abs(a))-.11*ease(1.5,2.4,abs(a)),.022)
    # A side lock on each cheek and a coiled bun behind the scarf.
    for s in (-1,1):
        p.tube([p.scalp(s*.95,1.08,.018),p.scalp(s*1.12,1.,.024),p.scalp(s*1.16,.92,.018),p.scalp(s*1.08,.855,.012)],
               [.02,.026,.02,.001],hair,'head',8,9,cell=HAIR)
        p.oval(p.scalp(s*1.57,.878,.016),(.012,.017,.012),GOLD,'head',8,5,metal=.7)
    scarf = rgb('ff8a3c')
    p.lathe([(1.072,.226,.2,-.012),(1.08,.25,.224,-.012),(1.12,.244,.218,-.014),(1.17,.205,.186,-.022),(1.21,.13,.122,-.03),
             (1.222,0,0,-.03)],scarf,'head',26,2.2,10,cell=CHECK)
    p.oval((0,1.2,-.13),(.098,.09,.09),hair,'hair',16,9,cell=HAIR)
    p.lathe([(1.13,.06,.055,-.13),(1.135,.086,.082,-.13),(1.155,.098,.092,-.13),(1.162,.07,.07,-.13)],CREAM,'hair',18)
    knot(p,(-.03,1.075,-.24),scarf,'head',.026,[[(.05,-.05,-.04),(.09,-.15,-.03)],[(-.05,-.05,-.04),(-.08,-.17,-.03)]],.024)
    at = p.scalp(.85,1.135,.034)
    for k in range(5):
        a = tau*k/5
        p.oval(at+vec((.024*cos(a),.024*sin(a),.004)),(.018,.018,.01),rgb('ffd9dd'),'head',8,4)
    p.oval(at+vec((0,0,.012)),(.013,.013,.009),sash,'head',8,4)
    # Orange with a leaf, and a shallow basket on the other arm.
    c = R+vec((.0,-.09,.05))
    p.oval(c,(.062,.058,.062),rgb('ff9420'),'hand.R',14,9)
    p.oval(c+vec((.022,.058,0)),(.028,.007,.014),LEAF,'hand.R',8,4)
    c = L+vec((-.01,-.07,.05))
    p.lathe([(c.y-.045,.05,.05,c.z,c.x),(c.y-.04,.075,.07,c.z,c.x),(c.y+.01,.1,.09,c.z,c.x),(c.y+.02,.105,.095,c.z,c.x),
             (c.y+.015,.085,.078,c.z,c.x)],rgb('d09a55'),'hand.L',18,cell=STRAW,caps=(True,True))
    for x,z,color in [(-.035,.03,'e8402f'),(.035,.025,'ff9420'),(0,-.035,'b6d84a')]:
        p.oval(c+vec((x,.035,z)),(.04,.038,.04),rgb(color),'hand.L',10,6)
    p.tube([c+vec((-.095,.015,0)),c+vec((-.07,.085,0)),c+vec((0,.11,0)),c+vec((.07,.085,0)),c+vec((.095,.015,0))],
           [.009]*5,rgb('b67c3c'),'hand.L',7,11,cell=STRAW)
    def idle(t):
        a = tau*t
        offer = ease(.1,.24,t)*ease(.66,.52,t)
        return solve(2*a,lean=5*offer,turn=6*sin(a)-6*offer,look=5*sin(a),nod=3*offer,tilt=5*offer+2*sin(a),
                     blink=blinks(t,.2,.55,.85),hands={
            'R':((-.27+.07*offer,.6+.08*offer,.17+.13*offer),turn(0,-150,0)),
            'L':((.27,.5+.008*sin(2*a),.17),turn(0,0,0))})
    return p, {'Idle':(180,idle)}


def elder():
    """Herbalist: long white beard and brows, ochre robe, a polished gourd at hand."""
    robe, dark = rgb('c98a35'), rgb('5d3a2a')
    p = Person('Elder','f0b48c',[(.1,.24,.205,0),(.2,.228,.194,0),(.34,.205,.175,0),(.45,.186,.16,0),(.56,.194,.165,.004),
               (.65,.184,.148,0),(.72,.142,.108,-.004),(.765,.085,.076,0),(.782,.068,.064,0)],head=(.98,1.),puff=-.004)
    p.legs(rgb('6b5346'),rgb('4a3428'),CREAM)
    p.robe(robe,CLOUD,trim=dark,folds=.016)
    p.collar(CREAM,dark,.53)
    p.wrap(.43,.475,.012,dark)
    pendant(p,.12,rgb('e2553c'),GOLD)
    for side in 'LR':
        p.sleeve(side,robe,dark,CLOUD,wide=.09,droop=.085,inner=CREAM,puff=.07)
        p.hand(side,side == 'R')
    white = rgb('f4f1ea')
    p.head('4f5a4a','f4f1ea',-.35,1.55,smile=1.2,eye=.9,narrow=.3,nose=1.3)
    for s in (-1,1):
        # Long brows sweep down past the temples.
        p.tube([p.face(s*.115,1.026,.008),p.face(s*.158,1.012,.013),p.face(s*.19,.97,.02),p.face(s*.196,.915,.024)],
               [.009,.0135,.011,0],white,'head',8,9,cell=HAIR)
        p.tube([p.face(s*.004,.886,.007),p.face(s*.035,.884,.015),p.face(s*.075,.858,.018),p.face(s*.104,.8,.03),p.face(s*.105,.785,.05)-vec((0,.05,0))],
               [.007,.0155,.0145,.011,0],white,'head',9,12,cell=HAIR)
    p.lathe([(.46,0,0,.235),(.49,.022,.016,.232),(.56,.052,.03,.222),(.64,.078,.042,.208),(.72,.1,.052,.19),(.79,.124,.064,.165),
             (.832,.128,.054,.142),(.856,.1,.01,.1)],white,
            lambda q:{'jaw':ease(.5,.78,q.y),'spine':1-ease(.5,.78,q.y)},20,2.,14,cell=HAIR,flutter=lambda v,q:.22*(1-v)**1.5)
    p.cap(white,lambda a: 1.165-.1*ease(.6,1.1,abs(a))-.15*ease(1.0,1.5,abs(a))-.09*ease(1.6,2.4,abs(a)),.018)
    p.lathe([(1.165,.035,.035,-.03),(1.185,.066,.064,-.03),(1.225,.074,.07,-.032),(1.262,.045,.043,-.034),(1.27,0,0,-.034)],
            white,'hair',16,count=8,cell=HAIR)
    p.lathe([(1.18,.05,.05,-.03),(1.184,.077,.075,-.03),(1.204,.08,.078,-.031),(1.208,.05,.05,-.031)],dark,'hair',16)
    p.tube([(-.135,1.205,-.03),(.1,1.225,-.03),(.13,1.228,-.03)],[.009,.0085,.017],rgb('9b5a2c'),'hair',8)
    # Gourd with a red cord, carried by its neck.
    g = R+vec((0,0,.05))
    p.lathe([(g.y-.185,.02,.02,g.z,g.x),(g.y-.175,.05,.05,g.z,g.x),(g.y-.13,.072,.072,g.z,g.x),(g.y-.08,.05,.05,g.z,g.x),
             (g.y-.045,.028,.028,g.z,g.x),(g.y-.005,.045,.045,g.z,g.x),(g.y+.035,.04,.04,g.z,g.x),(g.y+.062,.016,.016,g.z,g.x),
             (g.y+.09,.012,.012,g.z,g.x)],rgb('e39a3b'),'hand.R',16,count=15,caps=(True,True))
    p.oval(g+vec((0,.095,0)),(.015,.012,.015),RED,'hand.R',8,5)
    p.lathe([(g.y-.052,.026,.026,g.z,g.x),(g.y-.05,.037,.037,g.z,g.x),(g.y-.036,.037,.037,g.z,g.x),(g.y-.034,.026,.026,g.z,g.x)],RED,'hand.R',12)
    def idle(t):
        a = tau*t
        stroke = ease(.45,.55,t)*ease(.96,.86,t)
        pull = sin(4*a)*stroke
        return solve(a,lean=4,nod=2+2*sin(2*a),turn=4*sin(a),look=5*sin(a+.4),blink=blinks(t,.15,.5,.9),hands={
            'R':((-.27,.6+.03*sin(a),.2),turn(8,-8,6*sin(a))),
            'L':((.3-.22*stroke,.47+.13*stroke-.05*pull,.1+.235*stroke),None)})
    return p, {'Idle':(200,idle)}


def guard():
    """Gate guard: square stance, scaled cuirass, crested helmet and a broad spear."""
    steel, blue, red = rgb('6e8296'), rgb('235e86'), rgb('d23a2b')
    p = Person('Guard','eeb083',[(.2,.265,.225,0),(.3,.245,.205,0),(.42,.2,.17,.004),(.5,.205,.175,.008),(.6,.222,.186,.014),
               (.68,.21,.162,.008),(.735,.15,.115,0),(.77,.085,.078,0),(.782,.074,.07,0)],puff=.004)
    p.legs(rgb('2c3a4a'),rgb('38272a'),rgb('d8a95a'),trim=GOLD,big=1.08)
    p.robe(blue,WEAVE,trim=red,folds=.016,hem=.4)
    # Cuirass is one shaped shell, belted over scale skirts.
    shell = []
    for y,o in [(.475,.006),(.48,.022),(.54,.024),(.61,.026),(.68,.022),(.72,.018),(.745,.012),(.75,.0)]:
        w,d,z = p.row(y)
        shell.append((y,w+o,d+o,z))
    p.lathe(shell,steel,p.torso,28,2.3,cell=SCALE,metal=.55)
    p.oval(p.chest(0,.635,.024),(.066,.066,.018),GOLD,p.torso,18,6,metal=.7)
    p.oval(p.chest(0,.635,.038),(.042,.042,.014),rgb('fff1b8'),p.torso,16,5,metal=.7)
    for s in (-1,1):
        p.band([(s*.02,.625),(s*.085,.665),(s*.12,.71)],.013,GOLD,.032,7,metal=.6)
    for center in (.0,1.05,-1.05,2.1,-2.1,pi):
        half = .47
        for color,off,lo,hi,h,cell in [(GOLD,.017,.258,.45,half,PLAIN),(steel,.025,.272,.45,half-.05,SCALE)]:
            rings = []
            for y in (lo,(lo+hi)/2,hi):
                w,d,z = p.row(y)
                rings.append([((w+off)*sin(center+h*k/3),y,z+(d+off)*cos(center+h*k/3)) for k in range(-3,4)])
            p.grid(rings,color,p.torso,cell,closed=False,metal=.55)
    p.wrap(.435,.485,.034,rgb('5a2f25'))
    p.oval(p.chest(0,.46,.036),(.04,.033,.014),GOLD,p.torso,14,6,metal=.7)
    for side,s in [('L',1),('R',-1)]:
        p.sleeve(side,blue,GOLD,wide=.06,puff=.074)
        a,h,e = REST['arm.'+side],REST['hand.'+side],REST['forearm.'+side]
        # Rounded pauldron and a plain bracer.
        rows = []
        for u,r in [(0,.03),(.12,.078),(.4,.1),(.75,.108),(.95,.108),(1,.098)]:
            rows.append((u,r))
        d = (e-a).normalized()
        p.tube([a-d*.045+d*.135*u for u,_ in rows],[r for _,r in rows],steel,'arm.'+side,18,cell=SCALE,metal=.55)
        p.tube([a+d*.078,a+d*.082,a+d*.1,a+d*.104],[.098,.113,.113,.098],GOLD,'arm.'+side,18,metal=.65)
        p.tube([e.lerp(h,.35),e.lerp(h,.4),e.lerp(h,.82),e.lerp(h,.87)],[.064,.074,.066,.056],rgb('6b3a2a'),
               lambda q,side=side:p.arm_weight(side,q),14)
        p.hand(side,side == 'R')
    p.head('3b2a20','241815',.75,1.45,smile=.25,eye=.93,narrow=.16)
    p.cap(rgb('241815'),lambda a: 1.07-.1*ease(.8,1.2,abs(a))-.12*ease(1.5,2.4,abs(a)),.012)
    # Helmet: rounded bowl, brim, cheek guards and a full red crest.
    p.lathe([(1.058,.23,.203,0),(1.064,.254,.228,0),(1.11,.25,.224,-.002),(1.17,.21,.19,-.01),(1.215,.14,.13,-.014),
             (1.24,.05,.05,-.016),(1.262,.034,.034,-.016)],steel,'head',26,2.2,12,cell=PLAIN,caps=(False,True),metal=.6)
    p.lathe([(1.045,.24,.214,.0),(1.05,.268,.242,.002),(1.074,.27,.245,.002),(1.08,.25,.225,0)],GOLD,'head',26,2.2,metal=.65)
    for a in (0,pi/2,-pi/2,pi):
        path = [p.scalp(a,y,o) for y,o in [(1.075,.03),(1.12,.034),(1.165,.04)]]+[vec((0,1.25,-.016))]
        p.tube(path,[.012,.012,.011,.01],GOLD,'head',7,8,metal=.65)
    p.oval((0,1.115,.232),(.034,.034,.014),GOLD,'head',14,5,metal=.7)
    p.oval((0,1.115,.243),(.019,.019,.009),red,'head',10,4)
    for s in (-1,1):
        rings = []
        for y,w,o in [(1.07,.42,.026),(1.0,.4,.03),(.92,.33,.03),(.865,.2,.02),(.85,.08,.012)]:
            rings.append([p.scalp(s*(1.62+w*k/3),y,o-.004*abs(k)) for k in range(-3,4)])
        p.grid(rings,steel,'head',SCALE,closed=False,metal=.55)
    p.tube([(0,1.255,-.016),(0,1.3,-.018),(0,1.35,-.04),(0,1.36,-.1),(0,1.31,-.155),(0,1.24,-.175)],
           [.018,.036,.05,.05,.036,.0],red,'hair',12,12,cell=HAIR,flutter=lambda v,q:.35*v)
    # Neck scarf with two tails over the back plate.
    p.lathe([(.735,.12,.1,0),(.742,.142,.12,.004),(.772,.138,.12,.006),(.79,.105,.095,.006)],red,'spine',22,2.1,7)
    knot(p,(.05,.75,-.13),red,'spine',.026,[[(.05,-.06,-.07),(.09,-.24,-.1)],[(-.02,-.08,-.07),(-.02,-.3,-.1)]],.034,.95)
    # Broad leaf spear, held upright.
    g = R+vec((0,0,.052))
    p.tube([g+vec((0,-.41,0)),g+vec((0,.72,0))],[.0135,.0135],rgb('8a3a28'),'hand.R',9)
    p.oval(g+vec((0,-.41,0)),(.02,.02,.02),GOLD,'hand.R',9,5,metal=.7)
    p.tube([g+vec((0,.67,0)),g+vec((0,.69,0)),g+vec((0,.74,0)),g+vec((0,.755,0))],[.018,.03,.026,.018],GOLD,'hand.R',10,metal=.7)
    p.grid([[g+vec((w*sin(tau*k/8),y,.013*cos(tau*k/8)*min(1,w*30))) for k in range(8)]
            for y,w in [(.75,.02),(.775,.036),(.81,.052),(.86,.05),(.92,.03),(.965,.012),(.985,0)]],rgb('dfe7ee'),'hand.R',metal=.75)
    p.tube([g+vec((0,.7,0)),g+vec((0,.66,0)),g+vec((0,.6,0)),g+vec((0,.545,0))],[.02,.038,.042,.016],red,'hand.R',10,6,cell=HAIR,
           flutter=lambda v,q:.25*v)
    hold = lambda a:((-.355,.545+.008*cos(2*a),.13+.012*sin(a)),turn(0,3+2*sin(a),0))
    def idle(t):
        a = tau*t
        return solve(a,look=12*sin(a),turn=3*sin(a),blink=blinks(t,.24,.7),hands={
            'R':((-.355,.55,.12),turn()),'L':((.3,.47,.07),None)})
    return p, {'Idle':(150,idle),'Walk':(32,gait(hands={'R':hold}))}


def lady():
    """Young lady out for a stroll: looped hair, high-waisted silk, a floating shawl and a round fan."""
    rose, blush, shawl = rgb('e0628a'), rgb('ffe1e3'), rgb('ffd27a')
    p = Person('Lady','ffd3b5',[(.108,.278,.239,-.008),(.18,.26,.225,-.004),(.3,.213,.186,0),(.44,.165,.146,0),(.54,.137,.122,.002),
               (.6,.143,.128,.008),(.66,.15,.127,.008),(.72,.122,.098,0),(.765,.078,.07,0),(.782,.062,.058,0)],puff=.004)
    p.legs(blush,rose*.7,CREAM,top=-.1)
    def dye(j,i,q):
        k = ease(.34,.08,q.y)
        return blush*(1-ease(.56,.6,q.y))*(1-k)+(rose*k)*(1-ease(.56,.6,q.y))+rose*ease(.56,.6,q.y)
    p.robe(dye,CLOUD,trim=shawl,folds=.03,hem=.6)
    p.collar(CREAM,rgb('b83c63'),.575)
    p.wrap(.535,.6,.012,rgb('b83c63'))
    knot(p,p.chest(0,.566,.022),shawl,p.torso,.02,[[(.025,-.1,.025),(.04,-.33,.07)],[(-.025,-.1,.025),(-.035,-.29,.07)]],.017,.9)
    for side in 'LR':
        p.sleeve(side,rose,shawl,CLOUD,wide=.088,droop=.085,inner=blush,puff=.058)
        p.hand(side,side == 'R')
    hair = rgb('33202b')
    p.head('8a4a5c','4b2c33',-.15,.7,lash=True,smile=1.3,eye=1.12,nose=.7)
    p.cap(hair,lambda a: 1.115-.03*ease(0,.4,abs(a))-.17*ease(.7,1.2,abs(a))-.14*ease(1.5,2.4,abs(a)),.024)
    for s in (-1,1):
        # Two full loops, bound at the crown.
        path = [(s*.07,1.17,-.03),(s*.1,1.27,-.04),(s*.17,1.31,-.05),(s*.235,1.26,-.05),(s*.235,1.17,-.045),(s*.17,1.12,-.04)]
        p.tube(path,[.034,.04,.041,.04,.038,.03],hair,'hair',12,15,cell=HAIR)
        p.oval((s*.075,1.185,-.028),(.044,.024,.044),rose,'hair',12,5)
        p.tube([p.scalp(s*1.,1.08,.02),p.scalp(s*1.14,1.,.026),p.scalp(s*1.2,.9,.02),p.scalp(s*1.18,.81,.03)],
               [.018,.023,.018,.001],hair,'head',8,10,cell=HAIR)
        p.tube([(s*.17,1.12,-.04),(s*.19,1.07,-.06),(s*.195,1.0,-.07)],[.006,.006,.012],rose,'hair',7,7,flutter=lambda v,q:.4*v)
        p.oval(p.scalp(s*1.57,.878,.016),(.011,.018,.011),rgb('5fd0b0'),'head',8,5)
    at = vec((0,1.17,.13))
    for k in range(6):
        a = tau*k/6
        p.oval(at+vec((.031*cos(a),.031*sin(a),.0)),(.021,.021,.011),rgb('fff0f2'),'head',9,4)
    p.oval(at+vec((0,0,.01)),(.017,.017,.011),GOLD,'head',9,4,metal=.5)
    # The shawl loops behind the back and trails from both elbows.
    for s in (-1,1):
        e = REST['forearm.L' if s == 1 else 'forearm.R']
        side = 'L' if s == 1 else 'R'
        path = [vec((0,.6,-.2)),vec((s*.14,.585,-.19)),e+vec((s*.03,.02,-.09)),e+vec((s*.095,-.03,.005)),
                e+vec((s*.12,-.17,-.05)),e+vec((s*.13,-.33,-.13)),e+vec((s*.16,-.42,-.2))]
        fore = lambda q,side=side,s=s:{'spine':1-.75*ease(.06,.25,s*q.x),'arm.'+side:.75*ease(.06,.25,s*q.x)}
        p.ribbon(path,[.034,.036,.036,.038,.043,.046,.04],shawl,fore,(0,.75,.65),1.,18,CLOUD,twist=(s*.95,.1,.3))
    # Painted silk fan with a tassel.
    g = R+vec((0,0,.05))
    p.tube([g+vec((0,-.07,0)),g+vec((0,.09,0))],[.0085,.0085],rgb('8a4b2c'),'hand.R',8)
    c = g+vec((0,.185,0))
    ring = lambda rr,z:[c+vec((rr*sin(tau*k/22),rr*1.08*cos(tau*k/22),z)) for k in range(22)]
    p.grid([ring(.0,-.005),ring(.098,-.005),ring(.098,.005),ring(.0,.005)],rgb('fff3ec'),'hand.R')
    p.grid([ring(.094,-.008),ring(.108,-.006),ring(.108,.006),ring(.094,.008)],rgb('b83c63'),'hand.R')
    for z in (-.009,.009):
        for x,y in [(-.03,.02),(.012,.045),(.035,-.005)]:
            for k in range(5):
                a = tau*k/5
                p.oval(c+vec((x+.012*cos(a),y+.012*sin(a),z)),(.0095,.0095,.003),rose,'hand.R',6,3)
        p.tube([c+vec((-.05,-.055,z)),c+vec((0,-.01,z)),c+vec((.04,.06,z))],[.004,.0045,.003],rgb('6b4a3a'),'hand.R',5,5)
    fan = lambda a:((-.19,.62+.01*sin(2*a),.235),turn(18,-12,-14+9*sin(2*a)))
    rest = lambda a:((.25,.53+.008*cos(2*a),.14),None)
    def idle(t):
        a = tau*t
        return solve(a,look=9*sin(a),turn=5*sin(a),tilt=4*sin(a+.5),blink=blinks(t,.3,.36,.8),
                     hands={'R':fan(2*a),'L':rest(a)})
    return p, {'Idle':(150,idle),'Walk':(32,gait(hands={'R':fan,'L':rest}))}


def farmer():
    """Farmer: sun-browned, straw hat, rolled trousers and a back basket full of vegetables."""
    vest, shirt = rgb('8a5a34'), rgb('e9d9b4')
    p = Person('Farmer','dd9a6a',[(.29,.232,.198,0),(.35,.218,.186,0),(.43,.198,.168,0),(.5,.2,.172,.004),(.6,.21,.176,.01),
               (.68,.198,.15,.004),(.735,.142,.11,0),(.77,.085,.076,0),(.782,.074,.07,0)],puff=.008)
    p.legs(rgb('49647c'),rgb('6b4630'),rgb('c99a58'),bare=True)
    p.robe(shirt,WEAVE,folds=0.,hem=.25)
    p.collar(shirt,rgb('c9b083'),.58)
    # Open vest as one shell with a clear gap down the front.
    rings = []
    for y,o in [(.296,.022),(.36,.022),(.45,.02),(.55,.02),(.65,.02),(.71,.018),(.75,.012)]:
        w,d,z = p.row(y)
        gap = .33+.12*ease(.55,.75,y)
        rings.append([((w+o)*sin(gap+(tau-2*gap)*k/24),y,z+(d+o)*cos(gap+(tau-2*gap)*k/24)) for k in range(25)])
    p.grid(rings,vest,p.torso,WEAVE,closed=False,flutter=lambda v,q:.2*ease(.42,.3,q.y))
    for s in (0,-1):
        p.tube([r[s] for r in rings],[.011]*len(rings),rgb('5b3822'),p.torso,7)
    p.wrap(.43,.468,.026,rgb('c9502f'))
    knot(p,p.chest(-.08,.45,.034),rgb('c9502f'),p.torso,.02,[[(-.02,-.06,.02),(-.03,-.15,.03)],[(.025,-.05,.02),(.03,-.13,.03)]],.018)
    for side in 'LR':
        p.sleeve(side,shirt,rgb('c9b083'),bare=True,puff=.078)
        p.hand(side,side == 'L')
    hair = rgb('2f2220')
    p.head('5a3a22','2f2220',.05,1.35,smile=1.5,nose=1.25,out=.009)
    p.cap(hair,lambda a: 1.07-.12*ease(.75,1.2,abs(a))-.11*ease(1.5,2.4,abs(a)),.014)
    # Short full beard hugging the jaw.
    p.lathe([(.745,0,0,.11),(.752,.05,.04,.115),(.775,.105,.076,.112),(.81,.158,.088,.105),(.842,.18,.07,.098),(.862,.165,.03,.09)],
            hair,'jaw',20,2.,9,cell=HAIR)
    p.line([(-.05,.853),(-.02,.846),(0,.844),(.02,.846),(.05,.853)],[.001,.004,.005,.004,.001],p.lips*.8,'lip',off=.012)
    for s in (-1,1):
        p.tube([p.face(s*.004,.88,.006),p.face(s*.03,.88,.012),p.face(s*.07,.862,.01)],[.006,.012,.001],hair,'head',8,7,cell=HAIR)
    # Wide woven hat in one smooth cone, with a tied cord.
    p.lathe([(1.075,.2,.19,-.005),(1.062,.36,.35,-.005),(1.07,.375,.365,-.005),(1.085,.36,.35,-.005),(1.15,.24,.232,-.008),
             (1.225,.12,.115,-.01),(1.275,.035,.033,-.01),(1.283,0,0,-.01)],rgb('e8b65a'),'head',30,2.,14,cell=STRAW)
    p.lathe([(1.128,.262,.253,-.008),(1.132,.285,.276,-.008),(1.15,.252,.243,-.008),(1.152,.235,.226,-.008)],rgb('c9502f'),'head',28)
    # Basket on the back with two broad straps.
    z = -.292
    p.lathe([(.36,.1,.075,z),(.366,.135,.1,z),(.48,.155,.112,z),(.62,.178,.126,z),(.632,.188,.136,z),(.645,.178,.126,z),
             (.62,.15,.1,z)],rgb('c8904a'),'spine',22,2.4,cell=STRAW,caps=(True,True))
    for s in (-1,1):
        p.band([(s*.105,.5),(s*.125,.6),(s*.118,.7),(s*.1,.75)],.019,rgb('6b4128'),.034,8)
        p.tube([(s*.1,.745,.05),(s*.105,.785,-.03),(s*.1,.74,-.13),(s*.1,.66,-.2)],[.018,.018,.018,.016],rgb('6b4128'),'spine',7,8,flat=.45)
    for x,y,zz,color,size in [(-.075,.68,-.31,'8fce4c',.082),(.08,.675,-.34,'a7dc62',.078)]:
        p.oval((x,y,zz),(size,size*.86,size),rgb(color),'spine',14,8)
        for k in range(5):
            a = tau*k/5+.3
            p.oval((x+size*.62*cos(a),y+size*.28,zz+size*.62*sin(a)),(size*.5,size*.42,size*.5),rgb(color)*.82,'spine',9,5)
    for x,lean in [(.0,.0),(.045,.05),(-.03,-.04)]:
        p.tube([(x,.62,-.255),(x+lean*.5,.72,-.26),(x+lean,.775,-.265)],[.022,.027,.012],rgb('ff8a2e'),'spine',9,6)
        for k in (-1,0,1):
            p.tube([(x+lean,.77,-.265),(x+lean+.022*k,.83,-.27)],[.008,.012],LEAF,'spine',6)
    grip = lambda a:((.155,.67+.006*cos(2*a),.17),turn(0,-20,-25))
    def idle(t):
        a = tau*t
        wipe = ease(.3,.4,t)*ease(.76,.64,t)
        return solve(a,look=8*sin(a),nod=-3*wipe,turn=3*sin(a),lean=3,blink=blinks(t,.2,.5,.55),hands={
            'L':grip(a),'R':((-.31+.12*wipe,.45+.41*wipe,.08+.17*wipe),None)})
    return p, {'Idle':(150,idle),'Walk':(32,gait(lean=5,nod=-3,hands={'L':grip}))}


def child():
    """Child with twin buns, apple cheeks and a pinwheel that never stops."""
    tunic, sash = rgb('8b5bc4'), rgb('ffcf4d')
    p = Person('Child','ffcda8',[(.22,.235,.2,0),(.3,.222,.19,.002),(.4,.2,.176,.01),(.5,.196,.178,.016),(.6,.19,.164,.012),
               (.69,.158,.125,.002),(.745,.105,.09,0),(.782,.07,.066,0)],head=(1.12,1.1),puff=.024)
    p.legs(rgb('f2dfc0'),rgb('d8432f'),CREAM,trim=sash,big=1.04)
    p.robe(tunic,CLOUD,trim=sash,folds=.014,hem=.4)
    p.collar(CREAM,rgb('5d3696'),.56)
    p.wrap(.42,.475,.013,sash)
    knot(p,p.chest(.075,.448,.024),sash,p.torso,.022,[[(.02,-.07,.03),(.035,-.17,.045)],[(-.02,-.07,.03),(-.03,-.2,.045)]],.02,.8)
    for side in 'LR':
        p.sleeve(side,tunic,sash,CLOUD,wide=.07,droop=.02,inner=CREAM,puff=.07)
        p.hand(side,side == 'R')
    hair = rgb('3a2430')
    p.head('6a4128','3a2430',-.2,1.,smile=1.6,open_mouth=True,eye=1.2,nose=.75)
    p.cap(hair,lambda a: 1.075+.02*cos(a*6)*ease(.9,.6,abs(a))-.13*ease(.75,1.2,abs(a))-.1*ease(1.5,2.4,abs(a)),.022)
    red = rgb('e8402f')
    for s in (-1,1):
        p.oval((s*.155,1.2,-.03),(.082,.078,.08),hair,'hair',16,9,cell=HAIR)
        p.tube([vec((s*.118,1.158,-.026)),vec((s*.132,1.172,-.027))],[.062,.06],red,'hair',14)
        knot(p,(s*.17,1.135,.035),red,'hair',.017,[[(s*.03,-.04,.02),(s*.045,-.13,.01)],[(-s*.004,-.05,.02),(s*.002,-.15,.01)]],.016,.8)
    # Pinwheel: four broad curled vanes around a gold pin.
    g = R+vec((0,0,.045))
    p.tube([g+vec((0,-.09,0)),g+vec((0,.365,0))],[.009,.009],rgb('c98a4a'),'hand.R',8)
    c = REST['spin']+vec((0,0,.02))
    for k,color in enumerate(['e8402f','ffcf4d','35b58c','4aa6e8']):
        spin = Matrix.Rotation(k*pi/2,4,'Z')
        rings = []
        for u in (0,.25,.5,.75,1):
            x = .118*u
            rings.append([c+spin @ vec((x,y*(.012+.075*sin(pi*min(1,u*.62+.08))),.004+.03*u*y+z)) for y,z in [(0,0),(.5,.003),(1,.006),(1,.0),(.5,-.003),(0,-.006)]])
        p.grid(rings,rgb(color),'spin',caps=(True,True))
    p.oval(c+vec((0,0,.012)),(.018,.018,.013),GOLD,'spin',10,5,metal=.6)
    hold = lambda a:((-.29,.6+.02*sin(2*a),.2),turn(10,8,4*sin(a)))
    def idle(t):
        a = tau*t
        return solve(2*a,bob=.01,look=10*sin(a),turn=7*sin(a),tilt=6*sin(a),nod=-4,blink=blinks(t,.25,.6),spin=720*t,hands={
            'R':((-.27,.66+.02*sin(2*a),.2),turn(8,4,6*sin(a))),'L':((.32,.5+.02*sin(2*a),.08),None)})
    return p, {'Idle':(120,idle),'Walk':(32,gait(nod=-4,spin=1,hands={'R':hold}))}


CAST = [keeper, buns, fruit, elder, guard, lady, farmer, child]

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.fps = 30
    material = patterns()
    rig = armature(scene)
    clips = {}
    for make in CAST:
        person, moves = make()
        person.finish(rig,material,scene)
        clips |= {f'{person.name}_{name}':move for name,move in moves.items()}
    bake(rig,clips)
    rig.animation_data.action = bpy.data.actions['Keeper_Idle']
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'townsfolk.blend'),compress=True)
    out = HERE.parent/'game/assets/townsfolk/townsfolk.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(out),export_format='GLB',export_yup=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_animations=True,export_skins=True,export_frame_range=False,
        export_optimize_animation_size=True,export_leaf_bone=False,export_vertex_color='ACTIVE')
    assert result == {'FINISHED'}
