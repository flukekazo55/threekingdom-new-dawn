"""Cao Cao's chained fleet at Red Cliffs: the deck that is fought on, its castle, and the ships around it.
Written beside scenery.py on purpose: the shared random stream there stays as it is, so nothing older has to be exported again.
blender -b --factory-startup --python-exit-code 1 -P art/ships.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from scenery_kit import *
from scenery import CREAM, DARK, GILT, IRON, PALE, RED, TIMBER, TEAL, banner, bracket, column, ease, lattice, wall

PLANK, WET, HULL = rgb('a87a4c'), rgb('6b4a33'), rgb('4a3029')
NAVY, STEEL, SAIL, ROPE = rgb('28365e'), rgb('66717f'), rgb('b04a34'), rgb('c9a873')
# The water lies this far below the deck, see world.gd.
WATER = -1.7


def deck():
    """4 m of planking, caulked and pegged. The planks run fore and aft."""
    m = Model('Deck',False)
    n = 9
    for i in range(n):
        x = -2+4*(i+.5)/n
        cut = -2+4*((i*.37+.2)%1)
        tone = PLANK*(.8+.3*((i*.61)%1))
        for a,b in ((-2,cut),(cut,2)) if abs(cut) < 1.6 else ((-2,2),):
            m.block((x,-.06,(a+b)/2),(4/n-.022,.12,b-a-.022),tone*(1 if a == -2 else .92),WOOD,.012,cut=2.2)
            for z in (a+.13,b-.13):
                m.lathe([(0,.004),(.022,.003),(.024,-.01)][::-1],DARK,WOOD,(x,0,z),6)
    m.block((0,-.2,0),(4,.16,4),HULL*.45,WOOD,0)
    return m


def shield(m, x, y, z, color, k=1.):
    m.lathe([(.0,.09),(.07,.085),(.1,.06),(.27,.045),(.33,.02),(.345,.0),(.33,-.02)],color,WOOD,(x,y,z),20,(0,90*k,0))
    m.lathe([(.3,.05),(.33,.05),(.355,.02),(.35,-.015)],GILT,GOLD,(x,y,z),20,(0,90*k,0))
    m.ball((x,y,z+.09*k),(.085,.085,.05),GILT,GOLD,10,5)
    for i in range(6):
        a = tau*i/6
        m.ball((x+.2*sin(a),y+.2*cos(a),z+.055*k),(.02,.02,.016),GILT,GOLD,6,4)


def bulwark():
    """4 m of the ship's side, shields hung inboard towards +Z."""
    m = Model('Bulwark')
    for y in (.16,.4):
        m.block((0,y,0),(4.02,.225,.09),HULL*1.5 if y < .3 else HULL*1.75,WOOD,.015,cut=.9)
    m.block((0,.83,0),(4.04,.1,.24),TIMBER,WOOD,.025,cut=.9)
    m.block((0,.04,.08),(4.02,.08,.2),DARK,WOOD,.02,cut=.9)
    for x in (-1.98,-.66,.66):
        m.block((x,.48,.01),(.15,.96,.17),TIMBER*.85,WOOD,.02)
        m.ball((x,1.0,.01),(.075,.065,.085),GILT,GOLD,8,5)
    for i,x in enumerate((-1.32,0,1.32)):
        shield(m,x,.5,.085,NAVY if i%2 else RED*.8)
    return m


def castle():
    """The tower on the stern: a red front with a great door, a gallery, and a fighting top. Its face lies at z = 0."""
    m = Model('Castle')
    slate, trim = rgb('3d4859'), rgb('7a2a20')
    def story(y, w, front, deep, h, bays, door=False):
        c = [(-w,front),(w,front),(w,front-deep),(-w,front-deep)]
        for a,b in zip(c,c[1:]+c[:1]):
            wall(m,a,b,y,y+h,rgb('6e2c22'),WOOD,6,4)
        for i in range(bays+1):
            column(m,-w+2*w*i/bays,front+.12,y,y+h,.12,stone=.1)
        for i in range(bays):
            if door and i == bays//2:
                continue
            lattice(m,-w+2*w*(i+.5)/bays,y+h*.55,front+.03,2*w/bays*.6,h*.5,4,4,0,glow=.85)
        for s in (-1,1):
            lattice(m,s*(w+.03),y+h*.55,front-deep*.5,deep*.4,h*.5,4,4,90*s,glow=.85)
            m.block((s*(w+.05),y+h-.04,front-deep/2),(.2,.2,deep+.3),TEAL*.8,cut=1.)
        m.block((0,y+h-.04,front+.12),(2*w+.3,.22,.22),TEAL*.8,cut=1.)
        for i in range(2*bays+1):
            bracket(m,-w+w*i/bays,y+h+.05,front+.12,0,.78)
    story(0,5.6,0,4.2,2.6,5,True)
    for s in (-1,1):
        m.block((s*.5,1.08,.1),(.98,2.16,.12),RED*.85,WOOD,.02,cut=.8)
        for y in (.3,1.08,1.9):
            m.block((s*.5,y,.17),(.94,.1,.04),IRON,GOLD,.01)
        for x in (.22,.5,.78):
            for y in (.55,.82,1.34,1.62):
                m.ball((s*x,y,.17),(.045,.045,.04),GILT,GOLD,7,4)
        m.tube([(s*.14+.07*sin(a),1.08+.09*cos(a),.21) for a in np.linspace(0,tau,11)],.014,GILT,GOLD,6,caps=False)
    m.block((0,2.24,.14),(2.2,.14,.2),GILT,GOLD,.03)
    m.roof((0,2.72,-2.1),13.6,6.4,.62,4.4,1.7,1.,.4,slate,trim)
    m.block((0,3.32,-2.1),(9.2,.16,3.7),PLANK*.8,WOOD,.03,cut=1.)
    for x in np.linspace(-4.5,4.5,10):
        m.block((x,3.66,-.32),(.09,.6,.09),RED*.9,WOOD,.015)
    for y in (3.62,3.94):
        m.block((0,y,-.32),(9.2,.08,.1),RED*.9,WOOD,.02,cut=1.)
    story(3.36,3.6,-.95,2.3,2.05,3)
    m.roof((0,5.52,-2.1),9.0,4.6,1.5,3.0,0,.55,.45,slate,trim)
    # The commander's sign: a gold sun over waves.
    m.block((0,5.0,-.7),(1.7,.7,.12),GILT,GOLD,.03); m.block((0,5.0,-.66),(1.55,.56,.1),NAVY,WOOD,.02)
    m.ball((0,5.06,-.6),(.14,.14,.05),GILT,GOLD,12,6)
    for s in (-1,1):
        m.tube(curve([(s*.2,4.84,-.6),(s*.38,4.93,-.6),(s*.55,4.84,-.6),(s*.7,4.92,-.6)],9),[.02,.03,.03,.03,.03,.028,.024,.016,.006],GILT,GOLD,6)
    return m


def sail_at(wide, tall, foot, belly):
    """A junk sail: narrower at the foot, its battens fanning upwards."""
    def at(u, v):
        w = wide*(1-.16*v)
        y = foot+tall*(1-v)+.16*tall*(u-.35)*(1-v)
        return (w*(u-.36),y,belly*sin(pi*u)*(.35+.65*sin(pi*min(1,v*.9+.05)))+.03*sin(v*tau*3.5))
    return at


def rigged(m, wide, tall, foot, high, color, base=0., n=7, z=0., fine=True):
    """Mast, battened sail and yard. The canvas breathes a little."""
    at0 = sail_at(wide,tall,foot,.45)
    at = lambda u,v:(at0(u,v)[0],at0(u,v)[1],at0(u,v)[2]+z+.17)
    m.tube([(0,base,z),(0,(base+high)/2,z),(0,high,z)],[.2,.17,.09],TIMBER*.9,WOOD,10 if fine else 6)
    m.lathe([(.1,high-.02),(.16,high+.05),(.12,high+.16),(0,high+.36)],GILT,GOLD,(0,0,z),8)
    def paint(u, v):
        k = int(v*n)
        return color*(.62+.1*(k%2)+.22*(1-v)) if .03 < u < .97 else rgb('5d2219')
    loose = lambda u,v:.35*sin(pi*u)*abs(sin(pi*v*n))
    m.cloth(at,14 if fine else 6,n*(4 if fine else 2),paint,loose,out=(0,0,1))
    for k in range(n+1):
        v = k/n
        m.tube([v3(*at(u,v))+(0,0,.035) for u in ((0,.25,.5,.75,1) if fine else (0,.5,1))],.045 if 0 < k < n else .07,PALE*.8,WOOD,6 if fine else 4)
    if fine:
        for u in (.12,.88):
            m.tube([v3(*at(u,v))+(0,0,.07) for v in np.linspace(0,1,2*n+1)],.013,ROPE,STRAW,4,caps=False)
        m.crest(at,loose,(.5,.5),[(.0,.34),(.5,.62)],GILT)


def mast():
    """The flagship's own mast. The foot of its sail hangs clear of everyone's head."""
    m = Model('Mast')
    m.lathe([(.42,0),(.42,.1),(.3,.2),(.28,.34),(.22,.36)],IRON,GOLD,n=14)
    rigged(m,6.2,6.4,3.7,11.2,SAIL)
    for k in range(4):
        m.lathe([(.215,.8+k*.09),(.235,.83+k*.09),(.215,.87+k*.09)],ROPE,STRAW,n=12)
    for a in (.7,2.4,3.9,5.5):
        m.tube([(0,8.6,0),(1.9*sin(a),0,1.0*cos(a))],.018,ROPE,STRAW,4,caps=False)
    return m


def section(t, long, beam, deck_y, sheer):
    """Half breadth and height of the deck at t from -1 (stern) to 1 (bow)."""
    a = abs(t)
    return beam/2*(1-.42*a**3.2 if t < 0 else 1-.6*a**2.6), deck_y+sheer*(a**2.6 if t > 0 else 1.25*a**2.6)


def warship():
    """A war junk seen from the next deck: 18 m, bow towards +Z. Its origin lies on the water line."""
    m = Model('Warship',False,lean=True)
    long, beam, high, sheer = 18.,5.2,1.7,1.3
    ts = np.linspace(-1,1,17)
    rows = []
    for t in ts:
        w,y = section(t,long,beam,high,sheer)
        lift = 1.1*max(0,abs(t)-.55)
        side = [(w,y),(w*1.03,y*.62+.1),(w*.9,.25+lift*.5),(w*.62,-.5+lift)]
        z = t*long/2
        rows.append([(-x,q,z) for x,q in side]+[(x,q,z) for x,q in side[::-1]])
    tone = np.array([[HULL*(1.5 if i in (0,7) else 1.15 if i in (1,6) else .75) for i in range(8)] for _ in ts])
    m.grid(rows,tone,WOOD,out=np.array([[(0,.8,r[0][2]*.8)]*8 for r in rows]))
    for k,r in ((0,rows[0]),(-1,rows[-1])):
        p = np.array(r)
        m.add(p,[(0,0,-1 if k == 0 else 1)]*8,p[:,:2],[(0,1,6,7),(1,2,5,6),(2,3,4,5)],HULL*1.3,WOOD)
    # Deck, rubbing strakes and rails.
    m.grid([[(-section(t,long,beam,high,sheer)[0]+.05,section(t,long,beam,high,sheer)[1]-.12,t*long/2),
             (section(t,long,beam,high,sheer)[0]-.05,section(t,long,beam,high,sheer)[1]-.12,t*long/2)] for t in ts],PLANK*.8,WOOD,out=(0,1,0))
    for s in (-1,1):
        line = lambda f,dy:[(s*section(t,long,beam,high,sheer)[0]*f,section(t,long,beam,high,sheer)[1]+dy,t*long/2) for t in ts]
        m.tube(line(1.02,.0),.1,TIMBER,WOOD,5); m.tube(line(1.05,-.62),.07,GILT*.7,WOOD,4)
        m.tube(line(.99,.62),.06,TIMBER,WOOD,4)
        for i,t in enumerate(np.linspace(-.8,.8,15)):
            w,y = section(t,long,beam,high,sheer)
            m.block((s*w,y+.3,t*long/2),(.1,.62,.1),TIMBER,WOOD)
            if i%2:
                m.lathe([(0,.07),(.28,.05),(.36,0)],[NAVY,RED*.8][i//2%2],WOOD,(s*(w+.06),y+.34,t*long/2),10,(90*s,90,0))
    # Cabin aft with lit windows, and a lower one before the mast.
    for z,w,d,h,y in ((-5.4,1.5,1.7,1.9,1.85),(3.6,1.1,1.2,1.2,1.6)):
        m.block((0,y+h/2,z),(2*w,h,2*d),rgb('6e2c22'),WOOD)
        for s in (-1,1):
            for q in (-.5,.5):
                m.block((s*(w+.02),y+h*.55,z+q*d),(.05,h*.42,d*.6),rgb('ffd58a'),PLASTER,glow=.9)
        for q in (-.45,.45):
            m.block((q*w,y+h*.55,z+d+.02),(w*.6,h*.42,.05),rgb('ffd58a'),PLASTER,glow=.9)
        m.roof((0,y+h,z),2*w+1.2,2*d+1.2,.8,1.6*w,0,.55,.3,rgb('3d4859'),rgb('7a2a20'))
    rigged(m,5.6,6.2,3.6,10.4,SAIL*.92,1.5,6,.6,False)
    rigged(m,3.4,3.8,3.9,7.9,SAIL*.8,2.2,5,6.4,False)
    return m


def chain():
    """Iron chain slung between two hulls, 6 m along X, with a ring bolt at either end."""
    m = Model('Chain',False,lean=True)
    n = 26
    y = lambda x:-.75*(1-(x/3)**2)
    for i in range(n):
        x = -3+6*(i+.5)/n
        slope = np.degrees(np.arctan2(1.5*x/9,1))
        r = turn(0,90*(i%2),slope)[:3,:3]
        m.tube([v3(x,y(x),0)+r@v3(.17*cos(a),.085*sin(a),0) for a in np.linspace(0,tau,9)],.032,STEEL*.8,GOLD,5,caps=False)
    return m


def gangway():
    """Planks lashed over a gap, 2 m wide and 5 m along Z, with rope rails."""
    m = Model('Gangway')
    for k in range(15):
        z = -2.4+4.8*k/14
        m.block((0,.03,z),(2.0,.07,.31),PLANK*(.8+.25*((k*.61)%1)),WOOD,.012)
    for s in (-1,1):
        m.block((s*.86,-.06,0),(.14,.12,5.0),DARK,WOOD,.02,cut=1.)
        for z in (-2.3,0,2.3):
            m.tube([(s*1.0,0,z),(s*1.0,.92,z)],.045,TIMBER,WOOD,7)
            m.ball((s*1.0,.95,z),(.06,.05,.06),GILT,GOLD,7,4)
        for a,b in ((-2.3,0),(0,2.3)):
            m.tube([(s*1.0,.84-.16*sin(pi*u),a+(b-a)*u) for u in np.linspace(0,1,7)],.022,ROPE,STRAW,5,caps=False)
    return m


def skiff():
    """The fast boat that brought the hero, moored at the gangway. Bow towards +Z, origin on the water line."""
    m = Model('Skiff',False)
    ts = np.linspace(-1,1,13)
    wide = lambda t:1.0*(1-.75*abs(t)**2.8)
    top = lambda t:.62+.5*abs(t)**2.4
    rows = [[(-wide(t),top(t),t*3),(-wide(t)*.92,.25,t*2.9),(-wide(t)*.4,-.2,t*2.6),(wide(t)*.4,-.2,t*2.6),(wide(t)*.92,.25,t*2.9),(wide(t),top(t),t*3)] for t in ts]
    m.grid(rows,TEAL*.75,WOOD,out=np.array([[(0,.6,r[0][2]*.7)]*6 for r in rows]))
    m.grid([[(-wide(t)*.9,.34,t*2.8),(wide(t)*.9,.34,t*2.8)] for t in ts],PLANK,WOOD,out=(0,1,0))
    for s in (-1,1):
        m.tube([(s*wide(t),top(t),t*3) for t in ts],.055,GILT*.8,WOOD,6)
    for z in (-1.4,.0,1.4):
        m.block((0,.56,z),(1.7,.07,.3),TIMBER,WOOD,.015)
    m.tube([(.9,1.0,-.6),(2.2,-.1,-1.2)],[.03,.03],PALE,WOOD,6)
    return m


def build():
    return [deck(),bulwark(),castle(),mast(),warship(),chain(),gangway(),skiff(),banner('BannerCao',NAVY,GILT,rgb('e9dcc0'))]


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    look = material(surfaces())
    for model in build():
        model.finish(look,scene.collection)
    # The folder is downloaded as one pack.
    out = HERE.parent/'game/assets/chibi/ships.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(out),export_format='GLB',export_yup=True,export_animations=False,export_skins=False,
        export_vertex_color='ACTIVE',export_materials='PLACEHOLDER',export_normals=True,export_texcoords=True)
    assert result == {'FINISHED'}
    for i,obj in enumerate(scene.collection.objects):
        obj.location = (i%3*16,i//3*22,0)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ships.blend'),compress=True)
