"""Models every piece of scenery for the city and the reed field.
Placement, colliders and terrain live in game/scripts/world.gd and street.gd.
Run: blender -b --factory-startup --python-exit-code 1 -P art/scenery.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from scenery_kit import *

# Every material colour is an sRGB value converted to linear.
TIMBER, DARK, RED = rgb('8a4a2c'), rgb('5a3024'), rgb('a8301f')
PALE, CREAM, GILT = rgb('c08a52'), rgb('f1e0bd'), rgb('e8ab3c')
ROCK, SAND = rgb('bda983'), rgb('e6cf9d')
JADE, TEAL, CLAY = rgb('1f7a63'), rgb('426f7c'), rgb('b8512f')
PAPER = rgb('ffd58a')
LEAVES, FRESH = rgb('3f7f2c'), rgb('a9d64a')


def ease(a, b, x):
    t = np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def column(m, x, z, y0, y1, r=.105, color=RED, stone=.2):
    n = 7 if m.lean else 12
    if stone:
        m.lathe([(0,y0+stone),(r*1.25,y0+stone),(r*1.7,y0+stone*.75),(r*1.85,y0+stone*.45),(r*1.6,y0+.02),(r*1.75,y0)][::-1],ROCK,STONE,(x,0,z),14)
    m.lathe([(r*1.04,y0+stone),(r*1.06,(y0+y1)/2),(r*.93,y1)],color,WOOD,(x,0,z),n)
    m.lathe([(r*1.1,y1-.17),(r*1.16,y1-.15),(r*1.16,y1-.05),(r*1.1,y1-.03)],GILT,GOLD,(x,0,z),n)


def bracket(m, x, y, z, yaw=0, size=1., paint=(TEAL*.9,JADE,RED)):
    """Stacked bearing blocks below an eave."""
    keep = m.frame
    m.frame = keep @ turn(yaw,at=(x,y,z),scale=size)
    m.block((0,.04,0),(.15,.09,.15),paint[0],taper=1.3,bevel=0)
    m.block((0,.12,.03),(.44,.075,.085),paint[1],bevel=0)
    m.block((0,.12,.08),(.085,.075,.34),paint[2],bevel=0)
    for s in () if m.lean else (-1,1):
        m.block((s*.17,.185,.03),(.1,.06,.11),paint[0],taper=1.25,bevel=0)
    if not m.lean:
        m.block((0,.185,.2),(.1,.06,.1),paint[0],taper=1.25,bevel=0)
    m.block((0,.245,.06),(.62,.06,.09),GILT*.85,bevel=0)
    m.frame = keep


def lattice(m, x, y, z, w, h, nx=4, ny=4, yaw=0, frame=TIMBER, glow=.35):
    """Paper window behind a timber lattice, facing +Z before yaw."""
    keep = m.frame
    m.frame = keep @ turn(yaw,at=(x,y,z))
    m.grid([[(-w/2,j,.012),(0,j,.012),(w/2,j,.012)] for j in (-h/2,0,h/2)],PAPER,PLASTER,out=(0,0,1),glow=glow,ao=1.)
    for s in (-1,1):
        m.block((s*w/2,0,.03),(.075,h+.1,.09),frame,bevel=0)
        m.block((0,s*h/2,.03),(w+.13,.075,.1),frame,bevel=0)
    for i in range(1,nx):
        m.tube([(w*(i/nx-.5),-h/2,.03),(w*(i/nx-.5),h/2,.03)],.017,frame*.8,n=4,square=True,caps=False)
    for i in range(1,ny):
        m.tube([(-w/2,h*(i/ny-.5),.034),(w/2,h*(i/ny-.5),.034)],.017,frame*.8,n=4,square=True,caps=False)
    a = min(w,h)*.2
    m.tube([(0,a,.045),(a,0,.045),(0,-a,.045),(-a,0,.045),(0,a,.045)],.016,GILT*.8,n=4,square=True,caps=False,up=(0,0,1))
    m.frame = keep


def wall(m, a, b, y0, y1, color, layer=PLASTER, n=8, k=8, **kw):
    """Subdivided panel between two floor points, facing the right-hand side."""
    a,b = np.array(a,float),np.array(b,float)
    d = b-a
    out = unit(v3(-d[1],0,d[0]))
    pts = [[(a[0]+d[0]*i/n,y0+(y1-y0)*j/k,a[1]+d[1]*i/n) for i in range(n+1)] for j in range(k+1)]
    m.grid(pts,color,layer,out=out,**kw)


def sprig(m, at, size, color=GILT, normal=(0,0,1)):
    """Willow sprig, the emblem of Qingliu."""
    x0,y0,z0 = at
    m.tube([(x0-.5*size,y0-.32*size,z0),(x0-.1*size,y0-.05*size,z0),(x0+.5*size,y0+.3*size,z0)],[.05*size,.045*size,.025*size],color,GOLD,n=5,caps=False)
    for t,s in ((-.3,1),(-.12,-1),(.05,1),(.2,-1),(.34,1)):
        x,y = x0+t*size,y0+(t*.68)*size
        m.ball((x+.04*size*s*-1,y+.13*size*s,z0),(.075*size,.18*size,.03*size),color,GOLD,7,5)


def house(name, tea=False):
    m = Model(name)
    # Dressed plinth, kept inside the original footprint.
    m.block((0,.12,.1),(5.44,.24,4.06),ROCK*.9,STONE,.03,cut=.45)
    m.block((0,.255,.1),(5.56,.075,4.16),SAND,STONE,.022,cut=.5)
    for k in range(2):
        m.block((0,.065+.1*k,2.22-.14*k),(1.7,.1,.3),SAND,STONE,.02,cut=.45)
    w,d,y0,top = 2.44,1.86,.29,2.52
    plaster = CREAM if not tea else rgb('f3dfb4')
    corners = [(-w,d),(w,d),(w,-d),(-w,-d)]
    for a,b in zip(corners,corners[1:]+corners[:1]):
        wall(m,a,b,y0,top,plaster,n=10,k=8)
        # Skirting of upright boards.
        a,b = np.array(a),np.array(b)
        n = round(np.linalg.norm(b-a)/.31)
        o = unit(v3(-(b-a)[1],0,(b-a)[0]))
        yaw = np.degrees(np.arctan2(o[0],o[2]))
        for i in range(n):
            p = a+(b-a)*(i+.5)/n
            if o[2] > .5 and abs(p[0]) < .62:
                continue
            m.block((p[0]+o[0]*.022,.62,p[1]+o[2]*.022),(.298,.66,.05),TIMBER*.92,bevel=.012,rot=(yaw,0,0),jitter=.1)
        if o[2] > .5:
            for s in (-1,1):
                m.block((s*1.53,.98,d+.045),(1.83,.08,.1),DARK)
        else:
            p = (a+b)/2
            m.block((p[0]+o[0]*.03,.98,p[1]+o[2]*.03),(np.linalg.norm(b-a),.08,.09),DARK,rot=(yaw,0,0))
        for y,h in ((top-.09,.2),(top+.1,.12)):
            p = (a+b)/2
            m.block((p[0]+o[0]*.03,y,p[1]+o[2]*.03),(np.linalg.norm(b-a)+.16,h,.14),(RED,TEAL)[y > top],rot=(yaw,0,0),cut=1.)
    for x in (-w,-.72,.72,w):
        for z in (d+.02,-d-.02):
            column(m,x,z,.29,top,.1)
    for z in (-.62,.62):
        for x in (-w,w):
            column(m,x,z,.29,top,.085,stone=0)
    for i in range(7):
        x = -2.4+.8*i
        for s in (1,-1):
            bracket(m,x,top+.13,s*(d+.06),0 if s > 0 else 180,.82)
    # Double door with studded lower panels.
    m.block((0,1.2,d+.0),(1.36,1.92,.05),DARK*.6,cut=.5)
    for s in (-1,1):
        m.block((s*.315,1.17,d+.05),(.585,1.76,.06),RED*.8,bevel=.016,cut=.5)
        lattice(m,s*.315,1.6,d+.08,.4,.66,3,4,frame=RED*.7)
        m.block((s*.315,.74,d+.09),(.42,.55,.03),RED*.95,bevel=.02)
        m.lathe([(0,.05),(.03,.045),(.05,.02),(.05,0)],GILT,GOLD,(s*.07,1.12,d+.085),10,(0,90,0))
    m.block((0,2.13,d+.04),(1.46,.13,.13),DARK)
    for s in (-1,1):
        lattice(m,s*1.58,1.62,d+.03,1.18,1.02,5,4)
        m.block((s*1.58,1.05,d+.13),(1.38,.06,.2),PALE)
        lattice(m,s*(w+.03),1.62,0,1.05,.95,4,4,yaw=s*90)
    # Name board on the front beam.
    m.block((0,2.36,d+.18),(1.32 if tea else .95,.4,.07),GILT,GOLD,.02,rot=(0,9,0))
    m.block((0,2.36,d+.2),(1.2 if tea else .84,.3,.07),rgb('17443f'),GOLD,.02,rot=(0,9,0))
    sprig(m,(0,2.36,d+.245),.42)
    slate = rgb('56808a') if tea else rgb('c2643c')
    if tea:
        m.roof((0,2.82,0),6.2,5.24,.92,1.62,1.02,1.,.34,slate)
        for a,b in zip([(-1.6,1.0),(1.6,1.0),(1.6,-1.0),(-1.6,-1.0)],[(1.6,1.0),(1.6,-1.0),(-1.6,-1.0),(-1.6,1.0)]):
            wall(m,a,b,3.6,4.5,RED*.85,WOOD,6,4)
        for s in (-1,1):
            for x in (-1.05,-.35,.35,1.05):
                lattice(m,x*s,4.1,s*1.01,.58,.56,3,3,yaw=0 if s > 0 else 180,glow=.5)
            for z in (-.45,.45):
                lattice(m,s*1.61,4.1,z,.68,.56,3,3,yaw=s*90,glow=.5)
            for z in (-1.02,1.02):
                column(m,s*1.62,z,3.6,4.5,.07,stone=0)
        # Balcony rail around the upper room.
        for y in (3.86,4.02):
            m.tube([(-1.84,y,1.24),(1.84,y,1.24)],.028,RED,n=6)
        for i in range(12):
            m.tube([(-1.84+3.68*i/11,3.6,1.24),(-1.84+3.68*i/11,4.06,1.24)],.022,TIMBER,n=5)
        for i in range(5):
            bracket(m,-1.4+.7*i,4.45,1.04,0,.62)
        m.roof((0,4.72,0),4.5,3.3,1.0,1.18,0,.55,.32,slate)
    else:
        m.roof((0,2.82,0),6.2,5.24,1.62,2.05,0,.55,.36,slate)
    return m


def pagoda(name, floors):
    m = Model(name,lean=True)
    m.block((0,.1,0),(2.5,.2,2.5),ROCK,STONE,.03,cut=.4)
    for level in range(floors):
        y = level*1.48+(.18 if level == 0 else .06)
        half = (3.65-.44*level-1.2)/2*.96
        top = level*1.48+1.02
        c = [(-half,half),(half,half),(half,-half),(-half,-half)]
        for k,(a,b) in enumerate(zip(c,c[1:]+c[:1])):
            wall(m,a,b,y,top,RED*.9,WOOD,6,5)
        for k in range(4):
            keep = m.frame
            m.frame = keep @ turn(90*k)
            door = level == 0
            column(m,half,half,y,top,.07,stone=0)
            for s in (-1,1):
                lattice(m,s*half*.56,y+.48,half+.02,half*.56,.5,3,3,glow=.55)
            m.block((0,y+.42,half+.03),(half*.5,.78 if door else .6,.07),DARK*.7)
            m.block((0,top-.02,half+.03),(half*2+.12,.13,.13),TEAL,cut=1.)
            m.block((0,y+.12,half+.04),(half*2+.05,.1,.1),PALE,cut=1.)
            for x in (-.62,0,.62):
                bracket(m,x*half*1.25,top+.02,half+.06,0,.58)
            if level:
                # Gallery rail standing on the roof below.
                r = half+.2
                m.tube([(-r,y+.3,r),(r,y+.3,r)],.024,RED,n=5)
                for i in range(6):
                    m.tube([(-r+2*r*i/5,y+.02,r),(-r+2*r*i/5,y+.33,r)],.02,RED*.8,n=4)
            m.frame = keep
        last = level == floors-1
        width = 3.65-.44*level
        inner = 0 if last else (3.65-.44*(level+1)-1.2)/2*1.02
        m.roof((0,top+.2,0),width,width,.95 if last else .42,inner,inner,1.,.24,rgb('4d7a88'),step=.19,spine=False)
    y = floors*1.48+.6
    m.lathe([(.2,y-.1),(.24,y),(.12,y+.06),(.1,y+.12),(.21,y+.2),(.23,y+.3),(.1,y+.4),(.07,y+.46),(.14,y+.54),(.13,y+.62),(.045,y+.7),(.03,y+.9),(0,y+1.25)],GILT,GOLD,n=12)
    return m


def gate():
    m = Model('Gate')
    for s in (-1,1):
        x = 1.85*s
        m.block((x,.12,0),(.62,.24,.86),ROCK,STONE,.03,cut=.3)
        # Drum stones brace the posts.
        for z in (-1,1):
            m.lathe([(0,-.09),(.2,-.09),(.235,-.05),(.235,.05),(.2,.09),(0,.09)],SAND,STONE,(x,.44,.3*z),18,(0,0,90))
            m.lathe([(.12,.09),(.1,.115),(0,.12)],SAND*.9,STONE,(x+.0,.44,.3*z),12,(0,0,-90*s))
        column(m,x,0,.24,3.2,.165,stone=.16)
        m.tube([(x-s*.12,2.42,0),(x-s*.42,2.62,0),(x-s*.78,2.68,0)],[.08,.075,.05],JADE,n=6,square=True)
    m.block((0,2.52,0),(4.1,.2,.3),RED,cut=.5)
    m.block((0,3.1,0),(4.7,.27,.34),RED,cut=.5)
    m.block((0,2.81,0),(3.5,.36,.16),TEAL*.9,cut=.5)
    for x in np.linspace(-1.5,1.5,5):
        if abs(x) > .7:
            for s in (-1,1):
                m.lathe([(0,.03),(.09,.02),(.12,0)],GILT,GOLD,(x,2.81,s*.08),10,(0,90*s,0))
    for s in (-1,1):
        for x in np.linspace(-2.1,2.1,9):
            m.block((x,3.1,s*.172),(.3,.13,.02),(JADE,TEAL)[int(round((x+2.1)/.525))%2],bevel=.006)
            bracket(m,x,3.24,s*.1,0 if s > 0 else 180,.72)
        m.block((0,2.8,s*.2),(1.62,.62,.09),GILT,GOLD,.02,rot=(0,7*s,0))
        m.block((0,2.8,s*.225),(1.48,.48,.09),rgb('16423f'),GOLD,.02,rot=(0,7*s,0))
    sprig(m,(0,2.8,.29),.66)
    keep = m.frame
    m.frame = keep @ turn(180)
    sprig(m,(0,2.8,.29),.66)
    m.frame = keep
    m.roof((0,3.5,0),5.3,1.95,.86,2.0,0,.5,.34,rgb('c2643c'))
    return m


def rampart():
    """One 3.4 m bay of the city wall."""
    m = Model('Rampart')
    m.block((0,1.02,0),(3.4,2.04,1.05),rgb('c3ab8c'),BRICK,.01,cut=.34,taper=.94)
    m.block((0,.16,0),(3.41,.32,1.2),ROCK*.85,STONE,.04,cut=.5)
    m.block((0,2.1,0),(3.4,.14,1.16),SAND,STONE,.03,cut=.6)
    for s in (-1,1):
        for i in range(4):
            x = -1.275+.85*i
            m.block((x,2.42,s*.45),(.56,.52,.2),rgb('c3ab8c'),BRICK,.02)
            m.block((x,2.71,s*.45),(.62,.07,.27),SAND,STONE,.02)
    return m


def awning_color(cloth, u, stripes=9):
    return cloth if int(min(u,.999)*stripes)%2 == 0 else cloth*.35+rgb('fff0cf')*.65


def stall(name, cloth, kind):
    """Counter, goods and a striped silk awning. The seller stands on a step behind it."""
    m = Model(name)
    for i in range(7):
        m.block((-.93+.31*i,.36,.42),(.3,.66,.05),TIMBER,jitter=.12,cut=.35)
    for s in (-1,1):
        m.block((s*1.05,.36,0),(.05,.68,.86),TIMBER*.9,cut=.35)
        m.tube([(s*1.0,.0,.36),(s*1.0,1.6,.36)],.045,rgb('b98f4a'),n=8)
        m.tube([(s*1.0,.0,-.42),(s*1.0,1.86,-.42)],.045,rgb('b98f4a'),n=8)
        for y in (.95,1.3):
            m.lathe([(.05,y-.02),(.056,y),(.05,y+.02)],rgb('8c6a34'),WOOD,(s*1.0,0,.36),8)
    m.block((0,.05,0),(2.12,.08,.9),DARK)
    for z,shade in ((-.27,1.),(.02,.93),(.31,1.04)):
        m.block((0,.75,z),(2.3,.075,.285),PALE*shade,bevel=.018,cut=.4)
    m.block((0,.75,.485),(2.34,.1,.05),RED)
    # Cloth hung over the counter front.
    m.cloth(lambda u,v:(-.62+1.24*u,.725-.5*v-.06*abs(2*u-1)*v,.525+.02*sin(u*17)*v),18,7,
            lambda u,v: GILT if v > .86 or u < .04 or u > .96 else cloth*.8,lambda u,v:.55*v**1.4,out=(0,0,1))
    sprig(m,(0,.5,.56),.3)
    # Awning: fixed along the poles, loose at the scalloped hem.
    def sheet(u, v):
        x,z = -1.2+2.4*u,-.86+1.72*v
        sag = .06*sin(pi*min(1,v/.72))*(1+.3*cos(u*tau*2)) if v < .72 else 0
        return (x,1.985-.4*(v*1.72)*.62-sag,z)
    paint = lambda u,v: awning_color(cloth,u)
    m.cloth(sheet,36,9,paint,lambda u,v:.5*sin(pi*v)**2*(.4+.6*sin(pi*u)),out=(0,1,0))
    front,back = sheet(0,1),sheet(0,0)
    def hem(y0, z0, drop):
        def at(u, v):
            scallop = abs(sin(u*9*pi))**.6
            return (-1.2+2.4*u,y0-v*(drop*.55+drop*.45*scallop),z0+.03*v*(z0 > 0)+.012*sin(u*40)*v)
        return at
    m.cloth(hem(front[1],front[2],.2),54,5,lambda u,v: GILT if v > .8 else awning_color(cloth,u),lambda u,v:min(1,.12+v),out=(0,0,1))
    m.cloth(hem(back[1],back[2],.15),36,3,paint,lambda u,v:.8*v,out=(0,0,-1))
    for s in (0,1):
        m.cloth(lambda u,v:((-1.2,1.2)[s],sheet(s,u)[1]-v*(.07+.06*abs(sin(u*6*pi))**.6),sheet(s,u)[2]),24,3,cloth,lambda u,v:.8*v,out=(2*s-1,0,0))
    for v in (.26,.72):
        p,q = sheet(0,v),sheet(1,v)
        m.tube([(p[0]-.05,p[1]-.035,p[2]),(q[0]+.05,q[1]-.035,q[2])],.032,rgb('b98f4a'),n=7)
    # Three baskets of goods.
    goods = [('bun','orange','peach'),('orange','peach','melon'),('gourd','melon','bun')][kind]
    for tray,what in zip((-1,0,1),goods):
        cx,cz = .66*tray,.12
        m.lathe([(.18,.79),(.26,.8),(.285,.865),(.27,.875),(.24,.87),(.2,.84),(0,.835)],rgb('c79a55'),STRAW,(cx,0,cz),18)
        m.lathe([(.285,.855),(.297,.868),(.285,.882),(.268,.878)],rgb('8f6230'),STRAW,(cx,0,cz),18)
        spots = [(.17*sin(tau*i/6),0,.17*cos(tau*i/6)) for i in range(6)]+[(0,.0,0)]+[(.085*sin(tau*i/3+.5),.115,.085*cos(tau*i/3+.5)) for i in range(3)]
        for i,(x,y,z) in enumerate(spots):
            p = v3(cx+x,.915+y,cz+z)
            if what == 'bun':
                m.lathe([(0,-.05),(.07,-.048),(.092,-.01),(.075,.035),(.03,.062),(.012,.058),(0,.05)],rgb('fff4de'),LEAF,p,16,
                        bulge=lambda t:1+.035*cos(t*8),glow=.55)
            elif what == 'orange':
                m.ball(p,.082,rgb('f7941e'),LEAF,10,7,jitter=.1)
                if i > 5:
                    m.blade(p+v3(0,.075,0),p+v3(.07,.12,.03),.022,LEAVES,FRESH,rows=2,weight=0)
            elif what == 'peach':
                m.ball(p,(.084,.08,.084),rgb('f0644e') if i%3 else rgb('f99a72'),LEAF,10,7,jitter=.1)
                if i > 5:
                    m.blade(p+v3(0,.07,0),p+v3(-.06,.12,.05),.022,LEAVES,FRESH,rows=2,weight=0)
            elif what == 'melon':
                m.lathe([(0,-.075),(.06,-.06),(.088,0),(.06,.06),(0,.075)],rgb('a5c93f'),LEAF,p,16,bulge=lambda t:1+.05*cos(t*8),jitter=.1)
                m.tube([p+v3(0,.07,0),p+v3(.01,.105,.01)],[.012,.008],DARK,n=5)
            else:
                m.lathe([(0,-.075),(.055,-.065),(.078,-.02),(.05,.03),(.032,.05),(.045,.08),(.03,.115),(.008,.13),(0,.16)],rgb('d99a3d'),LEAF,p,12,jitter=.1)
    m.block((0,.15,-.8),(.95,.3,.56),TIMBER*1.1,bevel=.02,cut=.3)
    m.block((0,.3,-.8),(1.0,.035,.6),PALE,cut=.3)
    return m


def well():
    m = Model('Well')
    r = .74
    for row in range(3):
        for i in range(11):
            a = (i+.5*(row%2))*tau/11
            m.block((sin(a)*r,.125+.235*row,cos(a)*r),(.415,.225,.25),ROCK*(1.05,.97,1.08)[row]*rng.uniform(.9,1.08),STONE,.035,rot=(np.degrees(a),0,0),cut=.2)
    m.lathe([(.59,.7),(.6,.76),(.64,.79),(.84,.79),(.9,.765),(.9,.72),(.86,.7)],SAND,STONE,n=26)
    m.lathe([(.61,.1),(.61,.74)][::-1],ROCK*.45,STONE,n=22,ao=.3)
    for s in (-1,1):
        m.block((s*.78,1.3,0),(.13,1.3,.15),RED,cut=.4)
        m.block((s*.78,1.86,0),(.1,.09,.9),TIMBER)
        m.tube([(s*.78,1.55,.05),(s*.78,1.8,.36)],.03,TIMBER,n=5)
        m.tube([(s*.78,1.55,-.05),(s*.78,1.8,-.36)],.03,TIMBER,n=5)
    m.tube([(-.92,1.5,0),(1.0,1.5,0)],.052,PALE,n=9)
    m.tube([(1.0,1.5,0),(1.0,1.32,.1),(1.12,1.32,.1)],.024,DARK,n=6)
    for i in range(7):
        m.lathe([(.056,-.02),(.076,0),(.056,.02)],rgb('cfa668'),STRAW,(-.12+.04*i,1.5,0),10,(0,0,90))
    m.roof((0,1.97,0),2.2,1.6,.62,.66,0,.55,.2,rgb('c2643c'),step=.17)
    return m


def bucket():
    """Hangs from the windlass. Origin at the rope top."""
    m = Model('Bucket',False)
    m.tube([(0,0,0),(0,-.42,0)],.013,rgb('cfa668'),STRAW,5,mode=SWING,weight=1.)
    m.lathe([(0,-.78),(.115,-.78),(.15,-.52),(.15,-.52),(.13,-.525),(.105,-.72),(0,-.72)],TIMBER,WOOD,n=14,mode=SWING,weight=1.)
    for y,r in ((-.73,.128),(-.57,.15)):
        m.lathe([(r-.003,y-.02),(r+.006,y-.015),(r+.006,y+.015),(r-.003,y+.02)],GILT*.6,GOLD,n=14,mode=SWING,weight=1.)
    m.tube([(-.14,-.55,0),(-.1,-.45,0),(0,-.41,0),(.1,-.45,0),(.14,-.55,0)],.012,DARK,GOLD,5,up=(0,0,1),mode=SWING,weight=1.)
    return m


def lantern():
    """Ribbed silk lantern. Origin at the hook."""
    m = Model('Lantern',False,False)
    k = dict(mode=SWING,weight=1.)
    m.tube([(0,0,0),(0,-.12,0)],.008,DARK,WOOD,4,caps=False,**k)
    m.lathe([(.035,-.11),(.1,-.125),(.115,-.15),(.105,-.17)],GILT,GOLD,n=14,**k)
    rows = 9
    shape = [(.1+.115*sin(pi*(i+.35)/(rows+.7))**.75,-.165-.33*i/rows) for i in range(rows+1)]
    m.lathe(shape,rgb('f0392a'),PLASTER,n=24,bulge=lambda t:1+.028*abs(cos(t*6)),glow=.62,**k)
    m.lathe([(.105,-.49),(.115,-.51),(.1,-.53),(.03,-.545)],GILT,GOLD,n=14,**k)
    m.ball((0,-.57,0),.024,GILT,GOLD,8,5,**k)
    m.lathe([(.012,-.585),(.026,-.62),(.03,-.76),(.018,-.77)],rgb('d92e22'),STRAW,n=9,**k)
    return m


def banner(name, color, hem=GILT, mark=CREAM):
    """Tall market banner on a pole. The cloth hangs from the yard and stays tied to the pole."""
    m = Model(name)
    m.lathe([(.14,0),(.15,.05),(.1,.16),(.05,.17)],ROCK,STONE,n=12)
    m.tube([(0,.05,0),(0,2.95,0)],[.045,.032],RED,n=8)
    m.lathe([(.035,2.93),(.07,2.98),(.05,3.05),(.012,3.12),(0,3.24)],GILT,GOLD,n=9)
    m.tube([(-.1,2.74,0),(.86,2.74,0)],.024,DARK,n=6)
    def at(u, v):
        return (.05+.74*u,2.72-1.72*v+.1*(v**6)*(abs(2*u-1)-1),.02*sin(u*9+v*7)*v)
    def paint(u, v):
        edge = u < .06 or u > .94 or v < .03 or v > .93
        return hem if edge else color
    loose = lambda u,v:min(1,(v*(.25+.75*u))*1.15)
    m.cloth(at,18,26,paint,loose,out=(0,0,1))
    m.crest(at,loose,(.5,.4),[(.0,.095),(.165,.205)],mark)
    m.crest(at,loose,(.5,.4),[(.112,.15)],hem,40,8)
    return m


def pennant():
    """War streamer for walls and towers. Origin at the pole foot."""
    m = Model('Pennant')
    m.tube([(0,0,0),(0,1.55,0)],.02,DARK,n=6)
    m.ball((0,1.58,0),.04,GILT,GOLD,8,5)
    m.cloth(lambda u,v:(.02+.95*v,1.5-.42*u*(1-v)-.21*v,0),4,14,lambda u,v: GILT if u < .1 or u > .9 else RED,lambda u,v:v**.8,out=(0,0,1))
    return m


def noren():
    """Split door curtain. Origin at the centre of the rail."""
    m = Model('Noren',False)
    m.tube([(-.72,0,0),(.72,0,0)],.02,DARK,n=6)
    for k in range(4):
        x = -.68+.345*k
        m.cloth(lambda u,v:(x+.325*u,-.01-.52*v,.012*sin(u*7+k)*v),8,7,lambda u,v: GILT if v > .9 else rgb('186a5d'),lambda u,v:.75*v,out=(0,0,1))
        m.lathe([(0,.012),(.05,.01),(.055,0)],CREAM,CLOTH,(x+.16,-.24,.004),12,(0,90,0),mode=RIPPLE,weight=.34)
    return m


def rope():
    """Festoon line across the street, with streamers. Origin at street level."""
    m = Model('Festoon')
    sag = lambda x: 3.198+.0725*x*x
    for s in (-1,1):
        column(m,s*2.59,0,0,3.7,.05,RED,.12)
        m.lathe([(.03,3.7),(.09,3.76),(.07,3.84),(.02,3.9),(0,3.98)],GILT,GOLD,(s*2.59,0,0),9)
    m.tube([(x,sag(x),0) for x in np.linspace(-2.59,2.59,25)],.014,DARK,STRAW,5,caps=False)
    paints = [RED,GILT,JADE,CREAM]
    for i in range(20):
        x = -2.35+4.7*(i+.5)/20
        m.cloth(lambda u,v:(x+(u-.5)*.17*(1-v*.96),sag(x)-.01-.25*v,0),2,4,paints[i%4],lambda u,v:.9*v,out=(0,0,1))
    return m


def fence():
    """One 1.55 m bay: a post at the left end and two rails."""
    m = Model('Fence')
    post(m,-.775)
    for y,r in ((.36,.05),(.77,.055)):
        m.tube([(-.775+1.55*t,y+.012*sin(t*5+y*9),0) for t in np.linspace(0,1,5)],r,TIMBER*1.12,n=8,caps=False)
    for i in range(1,5):
        m.tube([(-.775+.31*i,.36,0),(-.775+.31*i,.77,0)],.022,TIMBER*.9,n=5,caps=False)
    end = Model('Post')
    post(end,0)
    return m, end


def post(m, x):
    m.block((x,.5,0),(.15,1.,.15),TIMBER,bevel=.022,cut=.35)
    m.block((x,1.02,0),(.2,.07,.2),PALE,bevel=.022)
    m.lathe([(.07,1.05),(.085,1.09),(.05,1.14),(0,1.15)],PALE,WOOD,(x,0,0),10)


def trunk(m, path, radii, color=rgb('7b5238'), roots=5):
    path = curve(path,9)
    radii = curve([(r,) for r in radii],9)[:,0]
    m.tube(path,radii,color,BARK,9,up=(0,0,1),caps=False,mode=SWAY,weight=np.linspace(0,.12,9))
    for i in range(roots):
        a = tau*i/roots+.4
        d = v3(sin(a),0,cos(a))
        r = radii[0]
        m.tube([v3(0,.42,0)+d*r*.55,v3(0,.13,0)+d*r*1.05,v3(0,-.05,0)+d*r*2.1],[r*.35,r*.42,r*.2],color,BARK,6)


def tree():
    """Camphor with a broad layered crown."""
    m = Model('Camphor')
    trunk(m,[(0,-.05,0),(.05,.7,.02),(-.06,1.4,0),(.04,2.1,0)],[.27,.19,.17,.12])
    crown = [((-.78,2.35,.2),(.86,.62,.82)),((.82,2.5,-.1),(.9,.66,.86)),((.05,2.62,.72),(.84,.6,.72)),((0,2.6,-.72),(.86,.62,.74)),
             ((-.2,3.18,-.05),(1.06,.74,1.0)),((.35,3.5,.12),(.72,.56,.7))]
    for (x,y,z),_ in crown[:4]:
        m.tube(curve([(0,1.45,0),(x*.45,1.8,z*.45),(x*.9,y-.1,z*.9)],5),[.11,.09,.075,.06,.04],rgb('7b5238'),BARK,6,up=(0,0,1),caps=False,mode=SWAY,weight=[.05,.08,.12,.18,.25])
    m.foliage(crown,3300,.105,rgb('2f6d2a'),rgb('9ccf45'),lambda p:.2+.5*ease(1.8,3.8,p[1])+.2*np.hypot(p[0],p[2])/1.7,rgb('c6de58'),.07)
    return m


def peach():
    """Peach in full blossom, for the oath in the peach garden."""
    m = Model('Peach')
    trunk(m,[(0,-.05,0),(.16,.55,.04),(-.05,1.1,.05),(.12,1.6,0)],[.2,.14,.12,.08],rgb('5e3f38'))
    crown = [((-.72,1.95,.1),(.68,.46,.64)),((.75,2.05,.12),(.72,.5,.66)),((.1,2.1,-.62),(.66,.46,.6)),((.05,2.2,.6),(.64,.44,.56)),((.05,2.6,0),(.78,.52,.74))]
    for (x,y,z),_ in crown:
        m.tube(curve([(0,1.05,.04),(x*.5,1.45,z*.5),(x*.95,y,z*.95)],5),[.08,.065,.05,.04,.025],rgb('5e3f38'),BARK,6,up=(0,0,1),caps=False,mode=SWAY,weight=[.04,.08,.14,.2,.28])
    m.foliage(crown,2500,.088,rgb('d9628a'),rgb('ffd3dc'),lambda p:.25+.55*ease(1.4,3.,p[1]),rgb('8fbf4a'),.09)
    return m


def willow():
    """The green willow the city is named after: long strands that trail in the wind."""
    m = Model('Willow')
    trunk(m,[(0,-.05,0),(-.12,.8,.02),(.1,1.7,0),(.02,2.95,0)],[.29,.2,.17,.1],rgb('74604a'))
    crown = [((-.55,2.95,.1),(.86,.56,.82)),((.6,3.05,0),(.86,.56,.84)),((0,3.35,-.1),(.95,.6,.95))]
    for x,z in ((-.7,.2),(.75,.1),(.1,-.75),(0,.75)):
        m.tube(curve([(.05,1.75,0),(x*.5,2.2,z*.5),(x,2.75,z)],5),[.1,.08,.065,.05,.03],rgb('74604a'),BARK,6,up=(0,0,1),caps=False,mode=SWAY,weight=[.06,.1,.15,.2,.25])
    m.foliage(crown,1100,.11,rgb('4f8a33'),rgb('b9db5c'),lambda p:.25+.2*ease(2,3.6,p[1]))
    for i in range(92):
        a = i*2.39996
        r = 1.42*((i+8)/100)**.5
        x,z = r*sin(a)*1.06,r*cos(a)
        y = 3.05+.4*(1-(r/1.42)**2)
        long = rng.uniform(1.3,2.15)*(.62+.38*r/1.42)
        d = v3(sin(a),0,cos(a))
        path = curve([v3(x,y,z)*.98,v3(x,y-.12,z)+d*.16,v3(x,y-long*.5,z)+d*.25,v3(x,y-long,z)+d*.22],7)
        wei = .3+.7*np.linspace(0,1,7)
        m.tube(path,np.linspace(.011,.004,7),rgb('6f8f3a'),LEAF,3,caps=False,mode=SWAY,weight=wei,ao=.8)
        shade = unit(d+v3(0,.7,0))
        for k in range(17):
            t = (k+.5)/17
            q = t*6
            j = min(5,int(q))
            p = path[j]+(path[j+1]-path[j])*(q-j)
            b = a+k*2.4
            tip = p+v3(sin(b)*.075,-.13,cos(b)*.075)
            tone = rgb('5f9a36') + (rgb('c5e268')-rgb('5f9a36'))*rng.uniform(.1,.9)
            s = unit(np.cross(tip-p,shade))*.021
            mid = (p+tip)/2
            w = .3+.7*t
            m.add([p,mid+s,tip,mid-s],[shade]*4,[(0,0),(.3,.3),(.6,0),(.3,-.3)],[(0,1,2,3)],tone,LEAF,SWAY,[w,w,min(1,w+.06),w],ao=.62+.38*(1-t),jitter=0)
    return m


def far_tree():
    """Lighter crown for the slopes outside the walls."""
    m = Model('FarTree',bake=False)
    m.tube([(0,-.2,0),(0,1.1,0)],[.17,.12],rgb('6d4c38'),BARK,6)
    m.foliage([((-.65,1.35,.15),(.95,.8,.9)),((.7,1.55,-.1),(1.,.9,.95)),((.05,2.3,0),(1.05,.95,1.)),((-.1,1.3,-.7),(.8,.7,.7))],520,.25,rgb('4b843d'),rgb('86ba4c'),lambda p:.4,core=(6,4),spread=.1)
    return m


def shrub():
    m = Model('Shrub',bake=False)
    m.foliage([((-.17,.27,.03),(.33,.3,.36)),((.2,.3,-.04),(.32,.32,.35)),((0,.45,.05),(.27,.24,.27))],430,.066,rgb('2f6d2a'),rgb('8cc63f'),lambda p:.1+.5*max(0,p[1])/.7)
    for i in range(9):
        a = i*2.4
        p = v3(.4*sin(a)*(.5+.5*(i%3)/2),.42+.2*cos(i*1.7)**2,.38*cos(a))
        m.blossom(p+v3(0,.05,0),.06,(rgb('fff3dc'),rgb('ffb7c4'))[i%2],weight=.35)
    return m


def tuft():
    """Grass clump. The game tints it to match the ground."""
    m = Model('Grass',bake=False)
    for i in range(9):
        a = i*2.4
        r = .02+.075*(i/9)
        lean = rng.uniform(.05,.15)
        h = rng.uniform(.13,.27)
        m.blade((r*sin(a),-.01,r*cos(a)),((r+lean)*sin(a),h,(r+lean)*cos(a)),.0125,rgb('5f9c38'),rgb('b4dc58'),.25,2,normal=v3(0,1,0))
    return m


def flower():
    m = Model('Flower',bake=False)
    for i in range(5):
        a = i*2.4
        root,tip = v3(.05*sin(a),0,.05*cos(a)),v3(.13*sin(a),.2+.05*(i%3),.13*cos(a))
        m.blade(root,tip,.006,LEAVES,FRESH,.1,2,normal=v3(0,1,0))
        m.blossom(tip,.042,(rgb('fffbea'),rgb('ffd94f'),rgb('ff9db0'))[i%3])
    return m


def reed():
    """Stand of plume reeds."""
    m = Model('Reed',bake=False)
    for i in range(6):
        a = i*2.4+.3
        r = .05+.16*(i/6)**.5
        h = rng.uniform(1.05,1.6)
        lean = rng.uniform(.08,.2)
        d = v3(sin(a),0,cos(a))
        line = curve([d*r,d*(r+lean*.25)+v3(0,h*.55,0),d*(r+lean)+v3(0,h,0)],5)
        m.tube(line,[.011,.01,.009,.007,.005],rgb('a8a04e'),LEAF,4,caps=False,mode=SWAY,weight=[0,.12,.32,.62,.95],ao=[.5,.7,.9,1,1][2])
        for k in range(4):
            q = line[1]*(1-k/5)+line[3]*(k/5)
            b = a+k*2.1
            t = q+v3(sin(b)*.27,.2,cos(b)*.27)
            w = .1+.12*k
            m.blade(q,t,.019,rgb('6f8f36'),rgb('c3c963'),.55,3,weight=w+.35,start=w,normal=unit(v3(sin(b),1.4,cos(b))))
        # Feathery plume in three overlapping fans.
        top = line[-1]
        for k in range(16):
            t = k/15
            b = k*2.4
            p = top+(line[-1]-line[-2])*(t-.3)*.75
            size = .115*sin(pi*(t*.82+.16))
            tip = p+v3(sin(b)*size,.085,cos(b)*size)+d*.03
            m.blade(p,tip,.021,rgb('d9bf96'),rgb('fff6e2'),.2,2,weight=1.,start=.93,normal=unit(v3(sin(b),.9,cos(b))))
    return m


def slabs():
    """Paving stones with worn corners. Tops rest just below the walking plane."""
    out = []
    for k in range(4):
        m = Model(f'Slab{k}',False,False)
        w,d = .735,.5
        corner = [v3(sx*(w/2-rng.uniform(0,.03)),0,sz*(d/2-rng.uniform(0,.025))) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
        ring = []
        for i in range(4):
            a,b,c = corner[i-1],corner[i],corner[(i+1)%4]
            cut = rng.uniform(.03,.08)
            ring += [b+unit(a-b)*cut,b*.985,b+unit(c-b)*cut,(b+c)/2*(1-rng.uniform(0,.012))]
        ring = np.array(ring)
        rows = [ring*1.0+v3(0,-.05,0),ring+v3(0,-.022,0),ring*.985+v3(0,-.007,0),ring*.955+v3(0,-.002,0),ring*.5+v3(0,-.001,0),ring*0+v3(0,-.001,0)]
        nor = [unit(ring),unit(unit(ring)+v3(0,.25,0)),unit(unit(ring)+v3(0,1.3,0)),np.repeat([v3(0,1,0)],16,0),np.repeat([v3(0,1,0)],16,0),np.repeat([v3(0,1,0)],16,0)]
        rows,nor = np.array(rows),np.array(nor)
        faces = [(r*16+i,r*16+(i+1)%16,(r+1)*16+(i+1)%16,(r+1)*16+i) for r in range(5) for i in range(16)]
        wrap = rows+unit(ring)[None]*np.array([.05,.022,.006,0,0,0])[:,None,None]
        m.add(rows,nor,wrap.reshape(-1,3)[:,[0,2]]*.9+rng.uniform(0,1,2),faces,rgb('ecd2a0'),STONE,ao=np.repeat([.35,.5,.8,1,1,1],16),jitter=0)
        out.append(m)
    return out


def rocks():
    out = []
    for k,size in enumerate(((.13,.075,.1),(.42,.3,.34))):
        m = Model(('Pebble','Boulder')[k],bake=k > 0)
        n,q = (9,5) if k == 0 else (16,10)
        t,p = np.meshgrid(np.arange(n+1)*tau/n,np.linspace(0,pi,q+1))
        d = np.stack([np.sin(p)*np.sin(t),np.cos(p),np.sin(p)*np.cos(t)],2)
        lump = 1+.13*np.sin(d[...,0]*4+1)*np.cos(d[...,2]*3)+.1*np.sin(d[...,1]*5+d[...,0]*3)
        pts = d*lump[...,None]*np.array(size)
        m.grid(pts,rgb('c9bda6') if k == 0 else ROCK,STONE,uv=np.stack([t/tau*(1 if k == 0 else 2),p/pi],2),out=np.zeros_like(pts))
        out.append(m)
    return out


def cart():
    """The wrecked supply cart, tipped onto its shafts. Origin at the collider centre."""
    m = Model('Cart',False)
    floor = -.52
    tilt = 15
    r = .56
    axle = floor+r
    keep = m.frame
    m.frame = keep @ turn(0,tilt,0,(0,axle,.3))
    for i in range(6):
        m.block((-.625+.25*i,.13,-.1),(.24,.05,1.5),TIMBER,jitter=.14,cut=.4)
    for s in (-1,1):
        m.block((s*.72,.06,.1),(.09,.11,2.5),DARK,cut=.5)
        for y in (.3,.48):
            m.block((s*.74,y,-.1),(.045,.14,1.5),PALE,jitter=.12,cut=.4)
        for z in (-.8,-.1,.6):
            m.block((s*.75,.33,z),(.07,.5,.07),DARK)
    m.block((0,.3,-.84),(1.46,.14,.045),PALE,cut=.4)
    m.block((.2,.48,-.84),(1.05,.13,.045),PALE,rot=(0,0,-7),cut=.4)
    # Hoops with torn canvas still tied over the back half.
    hoop = lambda a,z:(.74*cos(a),.5+.72*sin(a),z)
    for z in (-.78,-.2,.4):
        m.tube([hoop(a,z) for a in np.linspace(0,pi,11)],.024,PALE,n=6,up=(0,0,1))
    m.cloth(lambda u,v:hoop(pi*(.03+.94*u),-.84+(1.02+.3*sin(u*7+.6)*sin(u*19)**2)*v+.0),30,9,
            lambda u,v:rgb('e9d9b4')*(.82 if v > .93 else 1),lambda u,v:max(0,v-.25)**1.3,out=(0,1,0))
    m.tube([(-.95,0,0),(.95,0,0)],.05,DARK,n=8)
    m.frame = keep
    for s in (-1,1):
        lean = 0 if s < 0 else 5
        m.frame = keep @ turn(0,0,lean,(s*.86,axle,.3))
        ring = lambda a,q:(0,cos(a)*q,sin(a)*q)
        for i in range(8):
            a0,a1 = tau*(i+.03)/8,tau*(i+.97)/8
            m.tube([ring(a,r-.06) for a in np.linspace(a0,a1,5)],.065,TIMBER,n=4,square=True,up=(1,0,0),jitter=.12)
        m.tube([ring(tau*i/28,r-.006) for i in range(29)],.03,rgb('6b6f76'),GOLD,4,square=True,up=(1,0,0),caps=False)
        for i in range(12):
            if s > 0 and i in (3,4):
                continue
            a = tau*i/12
            m.tube([ring(a,.08),ring(a,r-.08)],[.03,.024],PALE,n=5)
        m.lathe([(0,-.13),(.07,-.12),(.11,-.07),(.12,0),(.11,.07),(.07,.12),(0,.13)],DARK,WOOD,n=12,rot=(0,0,90))
        m.lathe([(.05,.12),(.06,.14),(0,.17)],GILT,GOLD,n=10,rot=(0,0,-90*s))
    m.frame = keep
    for x,z,yaw in ((-.95,-.78,20),(-.52,-1.02,-35),(.3,-1.1,70)):
        sack(m,(x,floor,z),yaw)
    return m


def sack(m, at, yaw, color=rgb('d8bd86')):
    keep = m.frame
    m.frame = keep @ turn(yaw,at=at)
    m.lathe([(0,0),(.17,.0),(.23,.07),(.24,.2),(.18,.33),(.08,.39),(.055,.42),(.09,.48),(.07,.5),(0,.49)],color,CLOTH,n=16,bulge=lambda t:1+.05*cos(t*5)+.03*sin(t*9))
    m.lathe([(.07,.4),(.078,.42),(.07,.44)],RED,STRAW,n=10)
    m.frame = keep


def props():
    jar = Model('Jar')
    jar.lathe([(0,0),(.13,0),(.2,.1),(.235,.25),(.21,.39),(.13,.48),(.115,.51),(.135,.55),(.135,.55),(.11,.55),(.1,.5),(0,.49)],rgb('8d4b2f'),GOLD,n=18)
    jar.lathe([(.237,.24),(.243,.26),(.236,.28)],GILT*.8,GOLD,n=18)
    jar.lathe([(0,.63),(.07,.625),(.14,.575),(.145,.54),(.12,.53)][::-1],rgb('cc3d2c'),CLOTH,n=16,bulge=lambda t:1+.05*cos(t*8))
    crate = Model('Crate')
    crate.block((0,.24,0),(.5,.44,.5),PALE*.9,cut=.25)
    for s in (-1,1):
        for y in (.06,.42):
            crate.block((0,y,s*.25),(.56,.08,.05),TIMBER)
            crate.block((s*.25,y,0),(.05,.08,.5),TIMBER)
        for x in (-.24,.24):
            crate.block((x,.24,s*.262),(.08,.46,.04),TIMBER)
    barrel = Model('Barrel')
    barrel.lathe([(0,.0),(.17,0),(.17,0),(.215,.16),(.225,.3),(.215,.44),(.175,.6),(.175,.6),(.15,.6),(.15,.56),(0,.56)],TIMBER,WOOD,n=16)
    for y,r in ((.1,.2),(.5,.2)):
        barrel.lathe([(r,y-.03),(r+.012,y-.025),(r+.012,y+.025),(r,y+.03)],rgb('6b6f76'),GOLD,n=16)
    sacks = Model('Sacks')
    sack(sacks,(-.2,0,0),10); sack(sacks,(.26,0,.06),80,rgb('cdb37c')); sack(sacks,(.02,.0,.4),40)
    pot = Model('Pot')
    pot.lathe([(0,0),(.15,0),(.2,.05),(.25,.24),(.27,.27),(.27,.3),(.235,.3),(.22,.26),(0,.25)],rgb('3f7f8c'),GOLD,n=18)
    pot.lathe([(.243,.2),(.251,.215),(.247,.23)],CREAM,GOLD,n=18)
    pot.foliage([((0,.52,0),(.27,.25,.27))],240,.052,rgb('2f6d2a'),rgb('8cc63f'),lambda p:.35*ease(.3,.8,p[1]),rgb('ff8fa8'),.22)
    lamp = Model('StoneLamp')
    lamp.block((0,.07,0),(.44,.14,.44),ROCK,STONE,.03,cut=.2)
    lamp.lathe([(.15,.14),(.1,.2),(.085,.5),(.12,.6),(.19,.65),(.2,.7),(.0,.7)],ROCK,STONE,n=8)
    lamp.block((0,.82,0),(.24,.24,.24),rgb('ffc766'),PLASTER,.02,glow=.9,ao=1.)
    for x in (-1,1):
        for z in (-1,1):
            lamp.block((x*.12,.82,z*.12),(.06,.26,.06),ROCK,STONE)
    lamp.roof((0,.99,0),.62,.62,.2,0,0,1.,.08,ROCK,ROCK*.8,.11,False,False)
    lamp.lathe([(.06,1.17),(.07,1.21),(.03,1.26),(0,1.31)],ROCK,STONE,n=8)
    hay = Model('Hay')
    hay.ball((0,.2,0),(.5,.55,.45),rgb('d9b45c'),STRAW,16,9)
    for i in range(70):
        a,y = i*2.4,rng.uniform(.05,.6)
        r = .48*(1-(y/.85)**2)**.5
        p = v3(sin(a)*r,y,cos(a)*r*.9)
        hay.blade(p,p+v3(sin(a)*.09,rng.uniform(-.1,.06),cos(a)*.09),.012,rgb('b98f3e'),rgb('f0d27e'),.1,2,weight=.3)
    return [jar,crate,barrel,sacks,pot,lamp,hay]


# --- the Yellow Turban camp -------------------------------------------------------

RAW, SOOT, IRON = rgb('9a6a40'), rgb('3a2c2a'), rgb('4b4e58')
SAFFRON, PLUM = rgb('eaa516'), rgb('43264a')


def stake(m, x, z, h, r, tilt=0., color=RAW):
    """A log sharpened to a pale point."""
    a = v3(x,-.05,z); top = v3(x+tilt,h,z+tilt*.4)
    m.tube([a,a+(top-a)*.5,top],[r*1.08,r,r*.94],color*rng.uniform(.8,1.08),BARK,7,caps=False)
    m.tube([top,top+(top-a)*.05,top+(top-a)*.13],[r*.94,r*.6,.004],PALE*1.05,WOOD,7,caps=False)


def lash(m, x, y, z, r, color=rgb('d9b978')):
    for k in (-1,0,1):
        m.lathe([(r,y+k*.028-.013),(r+.014,y+k*.028),(r,y+k*.028+.013)],color,STRAW,(x,0,z),8)


def palisade():
    """One 1.55 m bay of sharpened logs bound to two rails."""
    m = Model('Palisade')
    for i in range(7):
        x = -.775+1.55*(i+.5)/7
        stake(m,x,rng.uniform(-.02,.02),1.86+.17*sin(i*2.3)+rng.uniform(-.05,.05),.107,rng.uniform(-.02,.02))
    for y in (.62,1.42):
        m.tube([(-.8,y,.13),(0,y+.02,.14),(.8,y,.13)],.05,TIMBER,WOOD,6)
        for x in (-.443,.443):
            lash(m,x,y,.03,.118)
    return m


def camp_gate():
    """Log gateway with a watch roof, a yellow name board and two hanging cloths."""
    m = Model('CampGate')
    for s in (-1,1):
        for dx,h in ((0,3.55),(.3,2.7)):
            stake(m,s*(1.9+dx),0,h,.15 if dx == 0 else .12,0,RAW*.95)
        for y in (.7,2.2):
            lash(m,s*1.9,y,0,.165)
        m.tube([(s*1.9,1.9,0),(s*1.2,2.86,0)],.065,TIMBER,WOOD,7)
    for y,r in ((2.86,.11),(3.3,.085)):
        m.tube([(-2.45,y,0),(0,y+.03,0),(2.45,y,0)],r,RAW*.85,BARK,8)
    m.block((0,3.08,.1),(1.9,.4,.07),PLUM,WOOD,.02)
    m.block((0,3.08,.13),(1.76,.28,.05),SAFFRON,WOOD,.01)
    for x in (-.55,0,.55):
        m.lathe([(0,.03),(.1,.025),(.12,0)],RED,CLOTH,(x,3.08,.15),12,(0,90,0))
    # Horned skull charms at the post tops.
    for s in (-1,1):
        m.ball((s*1.9,3.12,.17),(.1,.12,.09),CREAM,PLASTER,10,7)
        m.ball((s*1.9,3.02,.2),(.06,.06,.06),CREAM*.9,PLASTER,8,5)
        for e in (-1,1):
            m.ball((s*1.9+e*.04,3.13,.25),(.024,.028,.02),SOOT,PLASTER,6,4)
            m.tube(curve([(s*1.9+e*.08,3.2,.15),(s*1.9+e*.2,3.24,.15),(s*1.9+e*.25,3.38,.15)],6),[.03,.029,.026,.02,.013,.003],PALE,WOOD,6)
    for s in (-1,1):
        m.cloth(lambda u,v:(s*(.62+.74*u),2.76-1.0*v-.12*(1-abs(2*u-1))*v,.02*sin(u*8)*v),8,12,
                lambda u,v: PLUM if u < .1 or u > .9 or v > .9 else SAFFRON,lambda u,v:.8*v,out=(0,0,1))
    return m


def barricade():
    """Crossed spikes on a log, blocking the way."""
    m = Model('Barricade')
    m.tube([(-1.62,.62,0),(1.62,.62,0)],.1,RAW*.85,BARK,8)
    for i in range(9):
        x = -1.5+.375*i
        for s in (-1,1):
            a,b = v3(x+s*.04,-.02,s*.52),v3(x+s*.04,1.36,-s*.5)
            m.tube([a,(a+b)/2,b],[.05,.05,.047],RAW*rng.uniform(.85,1.1),BARK,6,caps=False)
            m.tube([b,b+(b-a)*.12],[.047,.003],PALE,WOOD,6,caps=False)
        lash(m,x,.62,0,.1)
    m.cloth(lambda u,v:(-.34+.68*u,.98-.5*v,.36+.05*sin(u*7)*v+.05*v),8,8,lambda u,v: PLUM if v > .88 else SAFFRON,lambda u,v:.6*v,out=(0,0,1))
    return m


def tent():
    """Eight-sided campaign tent: patched canvas, a scalloped valance and an open flap facing +Z."""
    m = Model('Tent')
    canvas, stripe = rgb('d9b98a'), rgb('c4871f')
    n = 8
    ring = lambda r,y,sub=1: [(r*sin(tau*k/(n*sub)),y,r*cos(tau*k/(n*sub))) for k in range(n*sub)]
    for k in range(n):
        a0,a1 = tau*(k-.5)/n,tau*(k+.5)/n
        color = canvas if k%2 else canvas*.86
        if k:
            m.cloth(lambda u,v:(1.42*sin(a0+(a1-a0)*u)*(1+.05*v),1.32-1.32*v,1.42*cos(a0+(a1-a0)*u)*(1+.05*v)),6,5,color,lambda u,v:.12*sin(pi*v),out=(sin(tau*k/n),0,cos(tau*k/n)))
        roof = stripe if k%2 else canvas*1.05
        m.cloth(lambda u,v:tuple((lambda r,y,a:(r*sin(a),y,r*cos(a)))(.05+1.52*v,2.5-1.18*v-.16*sin(pi*v),a0+(a1-a0)*u)),6,9,roof,lambda u,v:.1*sin(pi*v),out=(sin(tau*k/n),1.2,cos(tau*k/n)))
        m.cloth(lambda u,v:((1.575+.02*v)*sin(a0+(a1-a0)*u),1.325-(.13+.12*sin(pi*u))*v,(1.575+.02*v)*cos(a0+(a1-a0)*u)),8,3,
                lambda u,v: PLUM if v > .6 else SAFFRON,lambda u,v:.5*v,out=(sin(tau*k/n),0,cos(tau*k/n)))
        m.tube([(1.46*sin(a0),0,1.46*cos(a0)),(1.46*sin(a0),1.34,1.46*cos(a0))],.035,TIMBER,WOOD,6)
        # Guy ropes and pegs.
        p = v3(sin(a0),0,cos(a0))
        m.tube([p*1.56+v3(0,1.3,0),p*2.05+v3(0,.04,0)],.011,rgb('d9c08c'),STRAW,4)
        m.block(p*2.05+v3(0,.06,0),(.05,.16,.05),TIMBER,bevel=0)
    # A dark doorway with one flap tied back.
    m.grid([[(x*.5,y,1.29) for x in (-1,0,1)] for y in (0,.6,1.28)],SOOT*.6,CLOTH,out=(0,0,1),ao=.5)
    m.cloth(lambda u,v:(-.56+(.52-.38*sin(pi*min(1,v*1.25))*u)*u,1.3-1.26*v,1.34+.05*sin(u*9)),8,9,canvas*1.08,lambda u,v:.45*u*v,out=(0,0,1))
    m.lathe([(.05,2.42),(.1,2.5),(.06,2.6),(.02,2.68),(0,2.86)],GILT,GOLD,n=9)
    m.cloth(lambda u,v:(.03+.5*v,2.84-.24*u*(1-v)-.12*v,0),4,9,SAFFRON,lambda u,v:v**.8,out=(0,0,1))
    m.block((.95,.45,1.18),(.34,.3,.02),rgb('8f5a2e'),CLOTH,0,(35,0,8))
    return m


def altar():
    """The rite of the yellow sky: stone steps, a draped table, incense and a sun disc."""
    m = Model('Altar')
    for w,h,d,y in ((4.5,.2,2.5,.1),(3.7,.2,1.9,.3)):
        m.block((0,y,0),(w,h,d),ROCK*.9,STONE,.03,cut=.5)
    m.block((0,.84,.1),(2.1,.09,.8),RED*.8,WOOD,.02)
    for x in (-.9,.9):
        m.block((x,.6,.1),(.13,.42,.6),DARK,WOOD)
    m.cloth(lambda u,v:(-.98+1.96*u,.9-.46*v-.05*abs(sin(u*pi*4))*v,.51+.03*sin(u*22)*v),28,8,lambda u,v: PLUM if v > .84 else SAFFRON,lambda u,v:.4*v,out=(0,0,1))
    drape = lambda u,v:(-.98+1.96*u,.9-.46*v-.05*abs(sin(u*pi*4))*v,.51+.03*sin(u*22)*v)
    m.crest(drape,lambda u,v:.4*v,(.5,.42),[(0,.07),(.1,.13)],PLUM,20)
    # Incense bowl, candles, scrolls.
    m.lathe([(0,.9),(.1,.9),(.08,.95),(.19,1.05),(.2,1.14),(.165,1.14),(.15,1.08),(0,1.08)],IRON*1.3,GOLD,(0,0,.1),14)
    for x in (-.05,0,.05):
        m.tube([(x,1.08,.1),(x*1.5,1.4,.1)],.008,RED,WOOD,4)
        m.ball((x*1.5,1.41,.1),.014,rgb('ff7a30'),PLASTER,6,4,glow=1.)
    for x in (-.72,-.5,.5,.72):
        h = .2 if abs(x) < .6 else .29
        m.lathe([(.04,.89),(.045,.89+h),(0,.9+h)],CREAM,PLASTER,(x,0,.12),8)
        m.lathe([(0,.9+h),(.02,.93+h),(0,1.0+h)],rgb('ffb040'),PLASTER,(x,0,.12),6,glow=1.,ao=1.)
    for x,z,yaw in ((-.28,.3,12),(.3,.28,-20)):
        m.tube([(x-.13,.915,z),(x+.13,.915,z+yaw*.003)],.03,rgb('f4e2b4'),CLOTH,7)
    # Sun disc between two carved posts.
    for s in (-1,1):
        column(m,s*1.25,-.55,.4,2.75,.09,PLUM,.14)
        m.lathe([(.05,2.75),(.12,2.82),(.09,2.92),(.02,3.0),(0,3.14)],GILT,GOLD,(s*1.25,0,-.55),9)
    m.tube([(-1.25,2.5,-.55),(1.25,2.5,-.55)],.06,PLUM,WOOD,8)
    c = v3(0,1.95,-.5)
    disc = lambda r,z:[tuple(c+v3(r*sin(tau*k/28),r*cos(tau*k/28),z)) for k in range(28)]
    m.grid([disc(.62,0),disc(.62,.05),disc(.5,.07),disc(.0,.08)],SAFFRON,GOLD,out=(0,0,1),closed=True,glow=.18)
    m.grid([disc(.62,0),disc(0,-.03)],DARK,WOOD,out=(0,0,-1),closed=True)
    m.tube([tuple(c+v3(.62*sin(tau*k/28),.62*cos(tau*k/28),.03)) for k in range(29)],.05,GILT,GOLD,7,caps=False)
    for k in range(12):
        a = tau*k/12; o = v3(sin(a),cos(a),0); q = v3(cos(a),-sin(a),0)
        m.tube([c+o*.66+v3(0,0,.03),c+o*(.8 if k%2 else .92)+v3(0,0,.03)],[.055,.004],GILT,GOLD,5)
    # Eight trigram strokes round a red heart.
    m.ball(c+v3(0,0,.08),(.15,.15,.05),RED,PLASTER,14,7)
    for k in range(8):
        a = tau*k/8
        for j,r in enumerate((.27,.345,.42)):
            at = c+v3(r*sin(a),r*cos(a),.085-.02*(r/.5))
            m.block(at,(.15,.036,.02),PLUM,PLASTER,0,(0,0,-np.degrees(a)))
    for s in (-1,1):
        m.cloth(lambda u,v:(s*1.0-.13+.26*u,2.44-1.25*v,-.5+.02*sin(u*6)),5,16,lambda u,v: PLUM if u < .15 or u > .85 else SAFFRON,lambda u,v:.6*v,out=(0,0,1))
    return m


def brazier():
    """Iron fire basket on three legs. The flame itself is drawn by the game."""
    m = Model('Brazier')
    for k in range(3):
        a = tau*k/3+.3
        m.tube([(.36*sin(a),0,.36*cos(a)),(.1*sin(a),.5,.1*cos(a)),(.28*sin(a),.86,.28*cos(a))],[.028,.024,.026],IRON,GOLD,6)
    m.lathe([(0,.56),(.14,.57),(.26,.68),(.31,.84),(.33,.85),(.33,.88),(.29,.88),(.25,.72),(0,.66)],IRON,GOLD,n=14)
    for i in range(6):
        a = i*1.1
        m.tube([(.2*sin(a),.74,.2*cos(a)),(-.12*sin(a),.93,-.12*cos(a))],[.045,.035],SOOT,BARK,6)
    m.ball((0,.83,0),(.2,.1,.2),rgb('ff6a20'),PLASTER,10,6,glow=1.,ao=1.)
    return m


def drum():
    """War drum on a cross stand, skin towards +Z."""
    m = Model('Drum')
    m.lathe([(.36,-.3),(.44,-.15),(.46,0),(.44,.15),(.36,.3)],RED,WOOD,(0,.78,0),20,(0,90,0))
    for s in (-1,1):
        m.lathe([(0,.315),(.34,.305),(.375,.28),(.385,.25)][::-1],CREAM,CLOTH,(0,.78,0),20,(0,90*s,0))
        for k in range(14):
            a = tau*k/14
            m.ball((.395*sin(a),.78+.395*cos(a),s*.262),.022,GILT,GOLD,6,4)
        m.tube([(-.42*s,0,.3),(.2*s,.62,.12)],.045,DARK,WOOD,6); m.tube([(-.42*s,0,-.3),(.2*s,.62,-.12)],.045,DARK,WOOD,6)
    m.lathe([(.12,.299),(.15,.309),(.12,.312)],PLUM,CLOTH,(0,.78,0),18,(0,90,0))
    return m


def pine():
    """Old mountain pine: a leaning trunk that carries flat pads of needles."""
    m = Model('Pine',bake=False)
    m.tube(curve([(0,-.3,0),(.16,1.2,.05),(-.1,2.5,0),(.12,3.9,.03)],6),[.2,.16,.13,.1,.07,.04],rgb('74483a'),BARK,6)
    pads = [((.62,1.75,.1),(.95,.3,.72)),((-.72,2.35,-.1),(1.0,.32,.78)),((.5,3.0,-.15),(.86,.3,.7)),((-.05,3.75,.05),(.82,.42,.72))]
    for (x,y,z),_ in pads[:3]:
        m.tube([(.03,y-.45,0),(x*.8,y-.08,z*.8)],[.06,.035],rgb('74483a'),BARK,5,caps=False)
    m.foliage(pads,290,.2,rgb('255a40'),rgb('6fa352'),lambda p:.12+.06*p[1],core=(6,4),spread=.12)
    return m


def bamboo():
    """Clump of tall bamboo that bows in the wind."""
    m = Model('Bamboo',bake=False)
    for i in range(8):
        a = i*2.39996
        r = .75*((i+.5)/8)**.5
        d,h = v3(sin(a),0,cos(a)),rng.uniform(3.6,5.2)
        path = curve([d*r-v3(0,.2,0),d*(r+.12)+v3(0,h*.55,0),d*(r+.75)+v3(0,h,0)],6)
        wei = np.linspace(0,1,6)**1.6*.8
        m.tube(path,[.04,.039,.036,.03,.02,.01],rgb('7f9c44'),LEAF,3,caps=False,mode=SWAY,weight=wei)
        for k in range(24):
            q = 1.5+3.5*k/24
            j = min(4,int(q))
            p,w = path[j]+(path[j+1]-path[j])*(q-j),wei[j]+(wei[j+1]-wei[j])*(q-j)
            b = k*2.39996+a
            out = v3(sin(b),0,cos(b))
            tip = p+out*rng.uniform(.5,.85)-v3(0,rng.uniform(.1,.4),0)
            side = unit(np.cross(tip-p,v3(0,1,0)))*.135
            mid = p*.45+tip*.55
            m.add([p,mid+side,tip,mid-side],[unit(out+v3(0,.9,0))]*4,[(0,0),(.3,.2),(.6,0),(.3,-.2)],[(0,1,2,3)],
                  rgb('5c9438')+(rgb('b5d65c')-rgb('5c9438'))*rng.uniform(0,1),LEAF,SWAY,[w,min(1,w+.05),min(1,w+.12),min(1,w+.05)],ao=.65+.35*k/24,jitter=0)
    return m


def bush():
    """Undergrowth that hides where the trees meet the ground."""
    m = Model('Bush',bake=False)
    m.foliage([((-.42,.22,.05),(.62,.42,.55)),((.4,.3,-.08),(.6,.52,.56))],80,.19,rgb('437f39'),rgb('86bb48'),lambda p:.08+.2*max(0,p[1]),core=(6,4),spread=.1)
    return m


def grove():
    """A whole stand of trees in one light piece, for the far slopes."""
    m = Model('Grove',bake=False)
    low,high = rgb('3d7538'),rgb('86b64c')
    crown = []
    for i in range(7):
        a,r = i*2.39996,2.7*(i/7)**.5
        s = rng.uniform(1.25,1.75)
        crown.append(((r*sin(a)*1.25,s*.9+rng.uniform(0,.9),r*cos(a)),(s,s*.95,s)))
    for c,r in crown:
        m.ball(c,np.array(r)*.88,low,LEAF,6,4,ao=.75,jitter=.05)
    m.foliage(crown,150,.5,low,high,lambda p:.05,core=None,spread=.08)
    return m


def crag():
    """Limestone pillars with trees on their ledges, like the painted peaks behind them."""
    m = Model('Crag',bake=False)
    green = []
    for k,(cx,cz,high,wide) in enumerate(((0,0,12.5,2.5),(3.1,.9,8.2,2.),(-2.9,1.1,5.8,1.9))):
        n,q = 11,8
        chip = rng.uniform(-1,1,(q,n))
        rows,tint = np.zeros((q,n,3)),np.zeros((q,n,3))
        for j in range(q):
            v = j/(q-1)
            for i in range(n):
                t = tau*i/n
                # Sharp ribs run up the faces and ledges break them.
                rib = abs(sin(t*2.5+k))
                r = wide*(1.12-.3*rib+.11*chip[j,i])*(1-.42*v)*(1+.09*(-1)**j)*(1+.5*(1-ease(0,.2,v)))
                r *= 1-.72*ease(.86,1.,v)
                rows[j,i] = (cx+r*sin(t)*1.15+.7*v*v*(1-k),high*v-.8+high*.035*chip[j,i-1]*(v > 0),cz+r*cos(t))
                moss = float(np.clip(.9*ease(.8,.95,v)+.8*(1-ease(0,.22,v))+(.4 if j%2 == 0 else 0)*(chip[j,i] > -.2),0,1))
                tint[j,i] = rgb('b3aa98')*(1.05-.5*rib+.12*chip[j,i])*(1-moss)+rgb('5d8c42')*moss
        m.grid(rows,tint,STONE,out=rows*v3(0,1,0)+v3(cx,0,cz),closed=True,jitter=.04)
        top = v3(cx+.7*(1-k),high-.6,cz)
        m.add(np.vstack([rows[-1],[top]]),[(0,1,0)]*(n+1),np.vstack([rows[-1],[top]])[:,[0,2]],[(i,(i+1)%n,n) for i in range(n)],rgb('5d8c42'),LEAF)
        green += [((top[0],high-.4,cz),(wide*.62,.75,wide*.58)),((cx+wide*.85,high*.52,cz+.5),(.75,.5,.7))]
    m.foliage(green,110,.42,rgb('3f7640'),rgb('86b552'),lambda p:.02,core=(6,4),spread=.1)
    return m


def cottage():
    """Farmhouse for the hillsides. Never seen up close."""
    m = Model('Cottage',lean=True)
    m.block((0,-.25,0),(4.0,.9,3.0),ROCK*.9,STONE,cut=2.)
    m.block((0,1.05,0),(3.5,1.8,2.5),CREAM,PLASTER,cut=1.2)
    for x in (-1.75,-.6,.6,1.75):
        for z in (-1.27,1.27):
            m.block((x,1.05,z),(.15,1.8,.12),DARK)
    for y in (.3,1.9):
        for z in (-1.27,1.27):
            m.block((0,y,z),(3.6,.14,.1),DARK)
    m.block((0,.88,1.28),(1.05,1.45,.06),RED*.8)
    for s in (-1,1):
        m.block((s*1.18,1.15,1.29),(.8,.7,.05),PAPER,PLASTER,glow=.3)
        m.block((s*1.18,1.15,1.32),(.06,.7,.04),DARK)
        m.block((s*1.18,1.15,1.32),(.8,.06,.04),DARK)
        # Gable end under the thatch.
        m.add([(s*1.74,1.9,-1.25),(s*1.74,1.9,1.25),(s*1.74,3.1,0)],[(s,0,0)]*3,[(0,0),(2.5,0),(1.25,1.2)],[(0,1,2)],CREAM*.9,PLASTER)
    u = np.linspace(-1,1,9)
    v = np.linspace(-1,1,13)
    def thatch(lift):
        return np.array([[(x*(2.3+.12*abs(z)),3.35-1.75*abs(z)**1.25-lift+.16*x**4,z*2.05) for x in u] for z in v])
    m.grid(thatch(0),rgb('cfa862'),STRAW,out=(0,1,0))
    m.grid(thatch(.24),rgb('8a6a3c'),STRAW,out=(0,-1,0))
    for z in (0,-1):
        edge = np.stack([thatch(0)[z],thatch(.24)[z]])
        m.grid(edge,rgb('b08c4e'),STRAW,out=(0,0,1 if z else -1))
    for x in (0,-1):
        edge = np.stack([thatch(0)[:,x],thatch(.24)[:,x]])
        m.grid(edge,rgb('b08c4e'),STRAW,out=(1 if x else -1,0,0))
    m.tube([(-2.2,3.42,0),(0,3.34,0),(2.2,3.42,0)],.13,rgb('9a7740'),STRAW,6)
    return m


# --- Hulao Pass -----------------------------------------------------------------------

RAMPART, COPING, INK = rgb('8f8577'), rgb('b3a68f'), rgb('2a2230')
PASS_TOP, PASS_FRONT = 4.8, 1.3


def merlons(m, x0, x1, y, z, step=.95):
    n = max(1,round((x1-x0)/step))
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n
        m.block((x,y+.33,z),(.62,.66,.3),RAMPART*1.05,BRICK,.03)
        m.block((x,y+.7,z),(.7,.1,.38),COPING,STONE,.03)


def pass_wall():
    """One 4 m bay of the fortress wall, its face leaning back a little."""
    m = Model('PassWall')
    m.block((0,PASS_TOP/2,0),(4.02,PASS_TOP,2.6),RAMPART,BRICK,.01,cut=.6,taper=.94)
    m.block((0,.3,.05),(4.03,.6,2.8),ROCK*.6,STONE,.06,cut=.7)
    # A pilaster every bay and a band under the parapet break up the bricks.
    m.block((-2,PASS_TOP/2,.1),(.7,PASS_TOP,2.75),RAMPART*.9,BRICK,.03,cut=.7,taper=.95)
    m.block((0,PASS_TOP-.1,.02),(4.04,.22,2.72),COPING,STONE,.04,cut=.8)
    merlons(m,-2,2,PASS_TOP,PASS_FRONT-.15)
    for x in (-.9,.9):
        m.block((x,PASS_TOP-.75,PASS_FRONT-.02),(.16,.5,.12),INK,PLASTER,0)
        m.block((x,PASS_TOP-1.05,PASS_FRONT+.02),(.34,.1,.2),COPING,STONE,.02)
    return m


def pass_gate():
    """The gate of the pass: a deep arch with studded doors under a two-storied tower. Origin on the ground, face towards +Z."""
    m = Model('PassGate')
    half, r, spring, z = 5.4, 1.75, 2.1, PASS_FRONT+.35
    for s in (-1,1):
        w = half-r
        m.block((s*(r+w/2),PASS_TOP/2,0),(w,PASS_TOP,2*z),RAMPART,BRICK,.02,cut=.6)
        m.block((s*(r+w/2+.2),.35,0),(w-.4,.7,2*z+.24),ROCK*.6,STONE,.06,cut=.7)
        m.block((s*half,PASS_TOP/2,0),(.8,PASS_TOP,2*z+.3),RAMPART*.88,BRICK,.03,cut=.7,taper=.95)
    # Brick above the arch, the vault behind it, and a ring of dressed stone.
    arc = [(r*cos(a),spring+r*sin(a)) for a in np.linspace(0,pi,17)]
    m.grid([[(x,y,z) for x,y in arc],[(x*1.0,(y+PASS_TOP)/2,z) for x,y in arc],[(x,PASS_TOP,z) for x,_ in arc]],RAMPART,BRICK,out=(0,0,1))
    m.grid([[(x,y,q) for x,y in arc] for q in (z,z-.5,z-1)],RAMPART*.6,BRICK,out=(0,-1,0))
    for i in range(13):
        a = pi*(i+.5)/13
        m.block(((r+.19)*cos(a),spring+(r+.19)*sin(a),z+.02),(.4,.44,.2),COPING*(1-.1*(i%2)),STONE,.03,rot=(0,0,np.degrees(a)))
    for s in (-1,1):
        for k in range(5):
            m.block((s*(r+.19),.21+.42*k,z+.02),(.4,.4,.2),COPING*(1-.1*(k%2)),STONE,.03)
    # Two red leaves with rows of gold studs and tiger rings.
    door = z-1
    for s in (-1,1):
        m.block((s*.9,2.0,door),(1.76,4.0,.2),RED*.85,WOOD,.02,cut=.8)
        for y in (.35,1.95,3.3):
            m.block((s*.9,y,door+.12),(1.72,.2,.06),INK*1.4,GOLD,.01)
        for i in range(4):
            for y in (.75,1.15,1.55,2.35,2.75,3.05):
                m.ball((s*(.32+.4*i),y,door+.12),(.075,.075,.06),GILT,GOLD,8,5)
        m.ball((s*.42,1.95,door+.18),(.17,.19,.1),GILT,GOLD,10,7)
        for e in (-1,1):
            m.ball((s*.42+e*.13,2.12,door+.17),(.06,.06,.05),GILT,GOLD,7,5)
            m.ball((s*.42+e*.06,2.0,door+.27),(.025,.03,.02),INK,PLASTER,6,4)
        m.tube([(s*.42+.16*sin(a),1.76+.16*cos(a),door+.24) for a in np.linspace(0,tau,15)],.026,COPING,GOLD,6,caps=False)
    m.block((0,PASS_TOP-.1,0),(2*half+.1,.24,2*z+.2),COPING,STONE,.04,cut=.8)
    for side in (1,-1):
        merlons(m,-half,half,PASS_TOP,side*(z-.15))
    # Name board: a red sun between two clouds.
    m.block((0,4.38,z+.16),(2.5,.62,.12),GILT,GOLD,.03)
    m.block((0,4.38,z+.2),(2.32,.46,.1),INK,WOOD,.02)
    m.lathe([(.12,0),(.2,.02),(.2,.05),(.12,.07)],GILT,GOLD,(0,4.38,z+.24),18,(0,90,0))
    for s in (-1,1):
        m.tube(curve([(s*.35,4.3,z+.27),(s*.6,4.48,z+.27),(s*.82,4.34,z+.27),(s*1.0,4.44,z+.27)],10),[.012,.03,.035,.035,.03,.03,.03,.028,.02,.006],GILT,GOLD,6)
    m.ball((0,4.38,z+.26),(.09,.09,.04),RED,PLASTER,10,6)
    # The tower.
    def story(y, w, d, h, bays):
        c = [(-w,d),(w,d),(w,-d),(-w,-d)]
        for a,b in zip(c,c[1:]+c[:1]):
            wall(m,a,b,y,y+h,rgb('7c3226'),WOOD,6,4)
        for s in (-1,1):
            for i in range(bays+1):
                column(m,-w+2*w*i/bays,s*(d+.12),y,y+h,.095,stone=.1)
            for i in range(bays):
                lattice(m,-w+2*w*(i+.5)/bays,y+h*.52,s*(d+.03),2*w/bays*.62,h*.56,4,4,0 if s > 0 else 180,glow=.75)
            m.block((0,y+h-.04,s*(d+.12)),(2*w+.3,.2,.2),TEAL*.8,cut=1.)
            for i in range(2*bays+1):
                bracket(m,-w+w*i/bays,y+h+.04,s*(d+.12),0 if s > 0 else 180,.72)
        for s in (-1,1):
            m.block((s*(w+.05),y+h-.04,0),(.2,.2,2*d+.3),TEAL*.8,cut=1.)
    slate, trim = rgb('3f4a57'), rgb('7a2a20')
    m.block((0,PASS_TOP+.1,0),(7.6,.24,2.9),ROCK*.8,STONE,.04,cut=.8)
    story(PASS_TOP+.2,3.4,1.0,1.75,5)
    m.roof((0,PASS_TOP+2.2,0),9.4,4.4,.75,2.6,.85,1.,.42,slate,trim)
    story(PASS_TOP+2.75,2.5,.72,1.25,3)
    m.roof((0,PASS_TOP+4.25,0),7.2,3.6,1.35,2.3,0,.55,.42,slate,trim)
    return m


def cliff():
    """A bare rock face, 7 m wide, that walls in the pass. Its foot stays in front of the origin by about a metre."""
    m = Model('Cliff',bake=False)
    n,q = 15,10
    chip = rng.uniform(-1,1,(q,n))
    rows,tint = np.zeros((q,n,3)),np.zeros((q,n,3))
    for j in range(q):
        v = j/(q-1)
        for i in range(n):
            u = i/(n-1)*2-1
            rib = abs(sin(u*5.3+.7))
            ledge = .32*(j%3 == 0)
            deep = 1.1*rib+.35*chip[j,i]+ledge-2.3*v**1.4-2.2*abs(u)**5
            high = 8.6*(1-.22*rib-.3*u*u)
            rows[j,i] = (u*4.3,high*v-.5*(j == 0),deep)
            moss = float(np.clip((.75 if j%3 == 0 and j else 0)*(chip[j,i] > -.3)+.9*ease(.86,1.,v),0,1))
            tint[j,i] = rgb('b0a592')*(.66+.42*rib+.13*chip[j,i])*(1-moss)+rgb('66793f')*moss
    # Every facet is flat, so the rock reads as chiselled.
    for j in range(q-1):
        for i in range(n-1):
            for f in (((j,i),(j,i+1),(j+1,i+1)),((j,i),(j+1,i+1),(j+1,i))):
                a,b,c = (rows[k] for k in f)
                m.add([a,b,c],[unit(np.cross(b-a,c-a))]*3,[(a[0],a[1]),(b[0],b[1]),(c[0],c[1])],[(0,1,2)],np.mean([tint[k] for k in f],0),STONE,jitter=.05)
    top = rows[-1]
    m.grid([top,top*v3(1,1.02,1)+v3(0,.1,-2.6)],rgb('66793f'),LEAF,out=(0,1,0))
    for x,y,zz,s in ((-2.6,.3,1.6,.9),(1.9,.25,1.7,.75),(3.2,.2,1.1,.6),(-.4,.15,1.8,.45)):
        m.ball((x,y,zz),(s,s*.72,s*.8),rgb('b0a592')*.85,STONE,8,5)
    return m


def torch():
    """Iron cresset on a tall pole. The game draws the flame at 1.9 m."""
    m = Model('Torch')
    for k in range(3):
        a = tau*k/3+.5
        m.tube([(.34*sin(a),0,.34*cos(a)),(.03*sin(a),.62,.03*cos(a))],.032,DARK,WOOD,6)
    m.tube([(0,.1,0),(0,1.7,0)],[.042,.036],DARK,WOOD,8)
    for y in (.62,1.2):
        m.lathe([(.045,y-.03),(.06,y-.02),(.06,y+.02),(.045,y+.03)],IRON,GOLD,n=8)
    m.lathe([(0,1.62),(.07,1.63),(.17,1.76),(.2,1.92),(.215,1.93),(.215,1.96),(.18,1.96),(.14,1.8),(0,1.78)],IRON,GOLD,n=12)
    m.ball((0,1.9,0),(.14,.08,.14),rgb('ff6a20'),PLASTER,8,5,glow=1.,ao=1.)
    return m


# These go to game/assets/hulao, which the game downloads only when somebody travels there.
PASS = {'PassWall','PassGate','Cliff','Torch','BannerDong'}


def build():
    return [house('House'),house('TeaHouse',True),pagoda('Watchtower',3),pagoda('Pagoda',5),gate(),rampart(),
            stall('StallBuns',RED,0),stall('StallFruit',JADE,1),stall('StallRemedies',rgb('d9702c'),2),
            well(),bucket(),lantern(),banner('BannerTeal',rgb('15695c')),banner('BannerBlue',rgb('2c4a9a')),pennant(),noren(),rope(),
            *fence(),tree(),peach(),willow(),far_tree(),shrub(),tuft(),flower(),reed(),*slabs(),*rocks(),cart(),*props(),
            # New pieces go last: the shared random stream keeps the ones above unchanged.
            palisade(),camp_gate(),barricade(),tent(),altar(),brazier(),drum(),banner('BannerYellow',SAFFRON,PLUM,PLUM),
            pine(),bamboo(),bush(),grove(),crag(),cottage(),
            pass_wall(),pass_gate(),cliff(),torch(),banner('BannerDong',INK,rgb('b3261d'),rgb('d8382a'))]


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    look = material(surfaces())
    for model in build():
        model.finish(look,scene.collection)
    for path,wanted in ((OUT/'scenery.glb',False),(OUT.parent/'hulao/pass.glb',True)):
        for obj in scene.collection.objects:
            obj.select_set((obj.name in PASS) == wanted)
        result = bpy.ops.export_scene.gltf(
            filepath=str(path),use_selection=True,export_format='GLB',export_yup=True,export_animations=False,export_skins=False,
            export_vertex_color='ACTIVE',export_materials='PLACEHOLDER',export_normals=True,export_texcoords=True)
        assert result == {'FINISHED'}
    # Lay the pieces out on a grid so the source file is readable.
    for i,obj in enumerate(scene.collection.objects):
        obj.location = (i%7*7,i//7*8,0)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'scenery.blend'),compress=True)
