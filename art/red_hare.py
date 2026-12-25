"""Build Red Hare, the horse of Lu Bu, on a skeleton of its own.
blender -b --factory-startup --python-exit-code 1 -P art/red_hare.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import townsfolk_kit as kit
# Loaded while the people's bones still stand; from here on the kit builds a horse.
from hulao import export, stage

REST = {'root':vec((0,0,0)), 'body':vec((0,.62,0)), 'saddle':vec((0,.88,-.02)), 'neck':vec((0,.76,.3)), 'head':vec((0,1.16,.5)),
        'tail':vec((0,.74,-.42)), 'brush':vec((0,.6,-.62))}
PARENTS = {'body':'root', 'saddle':'body', 'neck':'body', 'head':'neck', 'tail':'body', 'brush':'tail'}
for side,s in [('L',1),('R',-1)]:
    for end,x,z in (('fore',.135,.27),('hind',.14,-.29)):
        bend = -.05 if end == 'hind' else .012
        for part,y,off,parent in (('',.56,0,'body'),('shin',.31,bend,''),('hoof',.075,bend*.4,'shin')):
            name = f'{end}{part}.{side}'
            REST[name] = vec((x*s,y,z+off))
            PARENTS[name] = parent if parent == 'body' else f'{end}{parent}.{side}'
kit.REST.clear(); kit.REST.update(REST)
kit.PARENTS.clear(); kit.PARENTS.update(PARENTS)

from motions import bend as knee_at, frame, reach
from townsfolk_kit import HAIR, SCALE, WEAVE, Person, curve, ease, leaf, rgb

COAT, SHADE, POINT = rgb('b5301c'), rgb('8f2317'), rgb('431a1a')
MANE, FLAME = rgb('2c1518'), rgb('e2571c')
GOLD, LIGHT, BLACK = rgb('e0a030'), rgb('ffd267'), rgb('2b2933')
RED, CREAM, HOOF = rgb('c4231d'), rgb('f5e8d0'), rgb('3a2a28')


def trunk(q):
    """Barrel, neck and head share the skin between them."""
    up = ease(.2,.5,(q.z-.12)+(q.y-.62)*.55)
    top = ease(1.02,1.16,q.y+(q.z-.45)*.12)
    return {'body':1-up,'neck':up*(1-top),'head':up*top}


def horse():
    p = Person('RedHare','ffffff',[])
    up = (0,1,0)
    tint = lambda j,i,q:COAT*(.8+.2*ease(.42,.66,q.y))
    # Barrel: deep chest, tucked belly, round rump.
    p.tube([(0,.66,-.5),(0,.665,-.44),(0,.655,-.3),(0,.635,-.08),(0,.635,.12),(0,.66,.27),(0,.7,.36),(0,.72,.41)],[.05,.15,.215,.215,.222,.215,.16,.06],
           tint,trunk,20,16,flat=1.08,axis=up)
    # Neck and a big head with a blunt muzzle.
    p.tube([(0,.68,.2),(0,.84,.32),(0,1.0,.42),(0,1.14,.48),(0,1.2,.5)],[.2,.185,.15,.128,.09],tint,trunk,16,11,flat=1.25,axis=(0,0,1))
    p.tube([(0,1.215,.42),(0,1.2,.5),(0,1.13,.62),(0,1.05,.72),(0,1.0,.79),(0,.985,.825)],[.07,.135,.125,.102,.1,.05],lambda j,i,q:COAT if q.z < .72 else COAT*(1-ease(.72,.8,q.z))+POINT*1.3*ease(.72,.8,q.z),
           'head',18,13,flat=1.12,axis=up)
    p.oval((0,1.09,.53),(.105,.12,.12),COAT*.93,'head',14,8)
    blaze = [vec((0,1.318-.232*u+.03*sin(pi*u),.592+.225*u+.022*sin(pi*u))) for u in (0,.25,.5,.75,1)]
    p.tube(blaze,[.004,.03,.022,.026,.004],CREAM,'head',8,9,flat=.35,axis=(0,.6,.8))
    for s in (-1,1):
        # Fierce eyes under a heavy lid.
        e = vec((s*.139,1.165,.59))
        out = vec((s*.93,.18,.32)).normalized()
        turned = vec((0,0,1)).rotation_difference(out).to_matrix()
        disc = lambda x,y,rx,ry,off,color:p.add([e+turned @ vec((x,y,off+.006))]+[e+turned @ vec((x+rx*cos(tau*k/14),y+ry*sin(tau*k/14),off)) for k in range(14)],
                                                [(0,1+k,1+(k+1)%14) for k in range(14)],color,'head')
        disc(0,0,.043,.044,.002,rgb('fffdf6')); disc(.005*s,-.003,.033,.038,.006,rgb('6a1d10')); disc(.005*s,-.003,.018,.025,.01,rgb('180c10')); disc(.014,.016,.01,.011,.014,rgb('ffffff'))
        q = lambda x,y,o:e+turned @ vec((x,y,o))
        p.tube([q(.056*s,.012,.006),q(.026*s,.04,.014),q(-.022*s,.05,.014),q(-.058*s,.04,.006)],[.004,.015,.014,.003],POINT,'head',7,8)
        p.oval((s*.062,1.012,.818),(.017,.022,.014),rgb('1c0d10'),'head',9,5)
        p.tube([(s*.03,.955,.8),(s*.075,.965,.755),(s*.095,.99,.7)],[.002,.006,.002],POINT*.6,'head',6,7)
        # Ears pricked forward.
        p.tube([(s*.062,1.27,.46),(s*.082,1.35,.475),(s*.078,1.43,.5)],[.03,.036,0],COAT,'head',8,7,flat=.55,axis=(0,0,1))
        p.tube([(s*.066,1.29,.478),(s*.082,1.35,.494),(s*.078,1.4,.505)],[.012,.02,0],POINT*1.4,'head',7,6,flat=.4,axis=(0,0,1))
    # Legs: coat above, dark stockings below, tufted fetlocks.
    for side,s in [('L',1),('R',-1)]:
        for end in ('fore','hind'):
            a,b,c = (REST[f'{end}{part}.{side}'] for part in ('','shin','hoof'))
            def weight(q, end=end, side=side, b=b, c=c):
                k, f = ease(b.y+.06,b.y-.06,q.y), ease(c.y+.04,c.y-.01,q.y)
                top = ease(.66,.52,q.y)
                return {'body':1-top, f'{end}.{side}':top*(1-k), f'{end}shin.{side}':top*k*(1-f), f'{end}hoof.{side}':top*k*f}
            thick = 1. if end == 'fore' else 1.18
            p.tube([a+vec((-s*.02,.09,0)),a,a.lerp(b,.6),b,b.lerp(c,.5),c,vec((c.x,.05,c.z+.01))],[.1*thick,.108*thick,.078*thick,.064,.05,.054,.06],
                   lambda j,i,q:COAT*(1-ease(.36,.2,q.y))+POINT*ease(.36,.2,q.y),weight,12,13)
            for k in range(6):
                t = tau*k/6
                o = vec((sin(t),0,cos(t)))
                p.tube([c+o*.03+vec((0,.045,0)),c+o*.066+vec((0,.005,0)),c+o*.074+vec((0,-.035,0))],[.02,.024,0],MANE if k%2 else FLAME*.7,f'{end}hoof.{side}',6,cell=HAIR)
            p.lathe([(.002,.066,.076,c.z+.02,c.x),(.012,.074,.084,c.z+.02,c.x),(.06,.056,.06,c.z+.008,c.x),(.066,.03,.03,c.z+.006,c.x)],HOOF,f'{end}hoof.{side}',14,caps=(True,False))
    # Mane: a crest of flames from the poll to the withers, a forelock between the ears.
    crest = curve([(0,1.31,.44),(0,1.24,.33),(0,1.1,.24),(0,.95,.16),(0,.86,.1)],9)
    for k,at in enumerate(crest):
        for s in (-1,1):
            w = {'head':1.} if k < 2 else {'neck':1.} if k < 7 else {'body':1.}
            leaf(p,vec(at)+vec((s*.02,0,.03)),(s*.55,.35-.1*k,-1),.2-.006*k,.05,(s*.4,1,.1),MANE if (k+(s > 0))%2 else MANE*.6+FLAME*.4,FLAME,1.,lambda q,w=w:w,lift=.5,flat=.5)
    for x,long in ((-.03,.15),(.03,.17),(0,.2)):
        leaf(p,(x,1.31,.5),(x*5,-.35,1),long,.034,(0,1,.4),MANE,FLAME,1.,lift=.5,flat=.5)
    # Tail in two bones, streaming back.
    hang = lambda q:{'body':ease(-.47,-.42,q.z),'tail':(1-ease(-.47,-.42,q.z))*(1-ease(-.56,-.68,q.z)),'brush':ease(-.56,-.68,q.z)}
    for x,y,long,r,c in ((0,0,1.,.062,MANE),(-.04,-.03,.86,.05,MANE*.6+FLAME*.4),(.04,-.03,.9,.05,MANE*.6+FLAME*.4),(0,.03,.78,.045,FLAME*.75)):
        p.tube([(x*.3,.74+y*.5,-.42),(x,.76+y,-.53),(x*1.4,.62+y,-.67),(x*1.6,.42+y,-.74-.05*long),(x*1.2,.42+y-.24*long,-.76)],[.026,r*.8,r,r*.7,0],c,hang,8,11,cell=HAIR,flutter=lambda v,q:.35*v)
    tack(p)
    return p


def tack(p):
    """Bridle, breast collar with red tassels, scale crupper and a high saddle."""
    ring = lambda at,tilt,rx,ry,r,color,bone,n=20,metal=.5:p.tube([vec(at)+vec((rx*sin(tau*k/n),ry*cos(tau*k/n)*cos(tilt),ry*cos(tau*k/n)*sin(tilt))) for k in range(n+1)],[r]*(n+1),color,bone,6,metal=metal)
    ring((0,1.055,.715),-.9,.108,.118,.0125,GOLD,'head')
    ring((0,1.17,.53),-.35,.142,.158,.0125,GOLD,'head')
    for s in (-1,1):
        p.tube([(s*.143,1.18,.54),(s*.128,1.11,.64),(s*.11,1.06,.71)],[.011]*3,GOLD,'head',6,metal=.5)
        p.oval((s*.114,1.05,.72),(.012,.028,.028),LIGHT,'head',10,5,metal=.6)
        # Reins to the pommel.
        p.tube([(s*.114,1.04,.72),(s*.17,.99,.5),(s*.17,.95,.28),(s*.06,.97,.14)],[.0085]*4,BLACK*1.4,trunk,6,10)
    # Face plate with a horn-like plume.
    p.tube([(0,1.35,.53),(0,1.322,.605),(0,1.24,.69)],[.024,.05,.006],GOLD,'head',10,8,flat=.4,axis=(0,.6,.8),metal=.6)
    p.oval((0,1.326,.622),(.018,.022,.016),RED*1.2,'head',10,5,metal=.2)
    for k in range(5):
        a = (k-2)*.32
        p.tube([(0,1.33,.51),(sin(a)*.07,1.385,.47),(sin(a)*.13,1.405-.02*abs(k-2),.38)],[.014,.025,0],RED*(1-.12*(k%2)),'head',7,8,cell=HAIR,flutter=lambda v,q:.4*v)
    # Breast collar and crupper: straps, bells and tassels.
    chest = curve([(-.24,.76,.1),(-.236,.7,.26),(-.158,.63,.395),(0,.6,.452),(.158,.63,.395),(.236,.7,.26),(.24,.76,.1)],15)
    p.tube(chest,[.017]*15,GOLD,trunk,7,metal=.5)
    for k in range(1,14,2):
        c = vec(chest[k])
        out = vec((c.x,0,c.z-.1)).normalized()
        p.oval(c+out*.012+vec((0,-.03,0)),(.022,.022,.02),LIGHT,trunk,9,5,metal=.6)
        p.tube([c+out*.014+vec((0,-.045,0)),c+out*.024+vec((0,-.08,0)),c+out*.02+vec((0,-.15,0))],[.01,.02,.024],RED,trunk,8,cell=HAIR,flutter=lambda v,q:.4*v)
    # Scale blanket over the rump.
    def over(x, z, off):
        r = .222 if z > -.3 else .222-.55*(-.3-z)
        a = x*1.75
        return vec(((r+off)*sin(a),.645+(r*1.08+off)*cos(a),z))
    for z0,z1,color,cell,rim,wide in ((-.46,-.2,BLACK*1.2,SCALE,GOLD,.8),(-.22,.17,RED,WEAVE,GOLD,1.)):
        rows = [[over(x*wide,z0+(z1-z0)*v,.016 if cell == WEAVE else .03) for x in [-1+k/8 for k in range(17)]] for v in (0,.25,.5,.75,1)]
        p.grid(rows,color,'body',cell,closed=False,metal=.4 if cell == SCALE else 0)
        edge = rows[0]+[r[-1] for r in rows[1:-1]]+rows[-1][::-1]+[r[0] for r in rows[-2:0:-1]]
        p.tube(edge+[edge[0]],[.0115]*(len(edge)+1),rim,'body',6,metal=.5)
    # Saddle: a curved seat between two gold bows, stirrups on red straps.
    seat = []
    for z,h,w in ((-.16,.045,.1),(-.1,.022,.115),(-.02,.012,.12),(.06,.022,.108),(.11,.045,.09)):
        seat.append([vec((w*x,.887+h-.05*x*x,z)) for x in (-1,-.6,0,.6,1)])
    p.grid(seat,rgb('5a2a1c'),'body',WEAVE,closed=False)
    for z,h,lean in ((-.17,.1,-.05),(.12,.09,.04)):
        p.tube([(x*.13,.86+h*(1-x*x)+.0,z+lean*(1-x*x)) for x in [-1+k/5 for k in range(11)]],[.018+.008*(1-abs(k-5)/5) for k in range(11)],GOLD,'body',8,metal=.6)
    for s in (-1,1):
        p.tube([over(s*.62,-.0,.02),over(s*.98,.03,.028),vec((s*.29,.71,.09))],[.012]*3,RED*.7,'body',6)
        p.tube([vec((s*.29,.66+.05*cos(a),.09+.05*sin(a))) for a in [tau*k/12 for k in range(13)]],[.0095]*13,GOLD,'body',6,axis=(1,0,0),metal=.6)


# --- moves ----------------------------------------------------------------------------

def stand(phase=0., pitch=0., rise=0., nod=0., bow=0., tail=0., sway=0., feet=None, fold=0.):
    """pitch rocks the barrel, bow and nod bend neck and head, tail lifts the tail. feet maps a leg to (z, y) from its rest."""
    root = Matrix.Identity(4)
    body = frame(REST['body'],0,pitch,0,(0,rise,0))
    neck = body @ frame(REST['neck'],sway*.4,bow)
    pose = {'root':root,'body':body,'saddle':body,'neck':neck,'head':neck @ frame(REST['head'],sway*.6,nod),
            'tail':body @ frame(REST['tail'],8*sin(phase),tail+3*sin(phase*1.0+.6))}
    pose['brush'] = pose['tail'] @ frame(REST['brush'],10*sin(phase-.8),tail*.6)
    for side,s in [('L',1),('R',-1)]:
        for end in ('fore','hind'):
            leg,shin,hoof = (f'{end}{part}.{side}' for part in ('','shin','hoof'))
            dz,dy = (feet or {}).get(f'{end}.{side}',(0,0))
            hip = body @ REST[leg]
            foot = REST[hoof]+vec((0,dy,dz))
            reachable = .5
            if (foot-hip).length > reachable:
                foot = hip+(foot-hip).normalized()*reachable
            middle = knee_at(hip,foot,.2505,vec((0,.05,1 if end == 'fore' else -1)))
            pose[leg] = reach(REST[leg],REST[shin],hip,middle,uniform=True)
            pose[shin] = reach(REST[shin],REST[hoof],middle,foot,uniform=True)
            pose[hoof] = frame(REST[hoof],0,min(75,dy*260)+fold,0,foot-REST[hoof])
    return pose


def idle(t):
    a = tau*t
    # He paws the ground once a loop, his neck arched low so that his rider's face stays clear.
    paw = ease(.55,.62,t)*ease(.84,.78,t)
    scrape = sin(pi*ease(.6,.8,t))
    return stand(a,.6*sin(a),.004*sin(a),4*sin(a+1)-10,32+3*sin(a)-5*paw,-4,5*sin(a),{'fore.R':(.09*paw*cos(pi*ease(.6,.8,t)),.12*paw*scrape)})


def run(t):
    # A gallop: hind pair, fore pair, then all four in the air.
    a = tau*t
    feet = {}
    for leg,lag in (('hind.L',0),('hind.R',.1),('fore.L',.47),('fore.R',.57)):
        u = tau*(t-lag)
        feet[leg] = (.29*cos(u),.2*max(0,-sin(u))**1.0)
    return stand(a,6*sin(a+.5),.045*sin(a-1.1)+.02,-7*sin(a+.2),8+7*sin(a+.1),26,2*sin(a),feet)


def rear(t):
    # Up on the hind legs, forefeet flailing, then down hard at .8 of the clip.
    k = ease(0,.3,t)*(1-ease(.66,.82,t))
    a = tau*3*t
    tip = -44*k
    pose = stand(a*.4,0,0,8*k,-18*k+8*sin(pi*ease(.76,1,t)),66*k,0,None)
    body = Matrix.Translation(vec((0,.0,-.29))) @ Matrix.Rotation(tip*pi/180,4,'X') @ Matrix.Translation(vec((0,0,.29)))
    tilted = {b:body @ m for b,m in pose.items() if b != 'root'} | {'root':pose['root']}
    for side,s in [('L',1),('R',-1)]:
        for end in ('fore','hind'):
            leg,shin,hoof = (f'{end}{part}.{side}' for part in ('','shin','hoof'))
            hip = tilted['body'] @ REST[leg]
            rest = REST[hoof]
            if end == 'hind':
                foot = rest+vec((0,0,.06*k))
            else:
                foot = rest.lerp(hip+vec((0,-.2+.1*sin(a+s),.3+.06*cos(a+s))),k)
            if (foot-hip).length > .5:
                foot = hip+(foot-hip).normalized()*.5
            middle = knee_at(hip,foot,.2505,vec((0,.3*k,1)) if end == 'fore' else vec((0,0,-1)))
            tilted[leg] = reach(REST[leg],REST[shin],hip,middle,uniform=True)
            tilted[shin] = reach(REST[shin],REST[hoof],middle,foot,uniform=True)
            tilted[hoof] = frame(rest,0,70*k if end == 'fore' else 0,0,foot-rest)
    return tilted


CLIPS = {'Idle':(90,idle),'Run':(20,run),'Rear':(42,rear)}

if __name__ == '__main__':
    scene, material, rig = stage()
    horse().finish(rig,material,scene,11000)
    export(rig,{f'RedHare_{name}':move for name,move in CLIPS.items()},'redhare')
