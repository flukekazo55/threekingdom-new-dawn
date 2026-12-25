"""Build Zhang Liao on the townsfolk skeleton: first with his great bow, then with the saber from his hip.
blender -b --factory-startup --python-exit-code 1 -P art/liao.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

from mathutils import Matrix, Vector as vec

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bandits import L, R, shaft, shift, track
from fleet import bow, ember, quiver, saber
from hulao import GRIP, bracer, export, ruff, stage
from lu_bu import CAPE, cloak, legs
from townsfolk import blinks, turn
from townsfolk_kit import CHECK, HAIR, PARENTS, REST, SCALE, WEAVE, WOOD, Person, curve, ease, leaf, rgb, solve

GOLD, SILVER, STEEL = rgb('dba640'), rgb('c3ced8'), rgb('5d6c82')
BLUE, NIGHT, CLOAK = rgb('2f56a0'), rgb('18233f'), rgb('27448a')
FUR, HIDE, CREAM = rgb('e9e4da'), rgb('35241d'), rgb('f3ead8')
HAIRC, SHEEN = rgb('1a171c'), rgb('454a63')
# Weapons have bones of their own, so he can sling the bow and draw the saber without anything appearing from nowhere.
STAVE, HILT = L+vec((0,0,.05)), R+GRIP
for name,parent,at in (('bow','hand.L',STAVE),('string','bow',STAVE),('arrow','bow',STAVE),('blade','hand.R',HILT)):
    REST[name], PARENTS[name] = vec(at), parent
BIG = 1.22


def seat(at, grip, home):
    """The pose that carries whatever was built around home to at, turned by grip."""
    return Matrix.Translation(vec(at)) @ grip @ Matrix.Translation(-home)


# The saber in its scabbard at the left hip, edge up; the bow across his back.
SHEATH = seat((.2,.47,.13),Matrix.Rotation(12*pi/180,4,'Y') @ Matrix.Rotation(-116*pi/180,4,'X'),HILT)
BACK = seat((.03,.6,-.265),Matrix.Rotation(-38*pi/180,4,'Z') @ Matrix.Rotation(pi,4,'Y'),STAVE)


def wolf(p, at, size, bone, out=vec((0,0,1))):
    """A silver wolf's head: long muzzle, pricked ears, gold eyes."""
    turnto = vec((0,0,1)).rotation_difference(out.normalized()).to_matrix()
    c = lambda x,y,z:vec(at)+turnto @ vec((x,y,z))*size
    o = lambda x,y,z,r,color,metal=.6:p.oval(c(x,y,z),[v*size for v in r],color,bone,10,5,metal=metal)
    o(0,0,0,(.92,.8,.45),SILVER)
    p.tube([c(0,.05,.2),c(0,-.12,.62),c(0,-.2,.86)],[.46*size,.3*size,.17*size],SILVER*1.05,bone,9,metal=.6)
    o(0,-.12,.9,(.13,.1,.1),NIGHT,.2)
    for s in (-1,1):
        p.tube([c(s*.5,.45,.05),c(s*.68,.95,.02),c(s*.72,1.35,-.05)],[.26*size,.17*size,0],SILVER,bone,7,flat=.6,metal=.6)
        o(s*.36,.2,.4,(.13,.09,.1),GOLD*1.2,.3)
        p.tube([c(s*.12,.4,.42),c(s*.4,.42,.42),c(s*.7,.55,.2)],[.05*size,.1*size,.02*size],STEEL*1.2,bone,6,metal=.6)
        p.tube([c(s*.17,-.3,.66),c(s*.18,-.55,.68)],[.07*size,0],CREAM,bone,5)
        for k in range(3):
            p.tube([c(s*.8,.1-.28*k,-.05),c(s*(1.2-.08*k),-.08-.33*k,-.12)],[.2*size,0],SILVER*(.92-.08*k),bone,6,metal=.5)


def liao():
    p = Person('Liao','e8b088',[(.21,.25,.216,0),(.31,.23,.198,.002),(.41,.2,.174,.004),(.48,.196,.172,.008),(.58,.218,.184,.012),
               (.67,.216,.16,.006),(.735,.156,.114,0),(.77,.086,.077,0),(.782,.074,.07,0)])
    p.legs(NIGHT*1.4,HIDE,rgb('8a6a4a'),trim=SILVER,big=1.08)
    p.robe(BLUE,WEAVE,trim=SILVER,folds=.02,hem=.35,n=30,count=13)
    rows = []
    for y,o in [(.47,.004),(.476,.022),(.54,.027),(.62,.027),(.69,.022),(.735,.014),(.745,0)]:
        w,d,z = p.row(y)
        rows.append((y,w+o,d+o,z))
    p.lathe(rows,STEEL,p.torso,30,2.3,cell=SCALE,metal=.45)
    # A cross strap and a round mirror guard on the heart.
    p.band([(.15,.72),(.06,.65),(-.05,.57),(-.15,.5)],.024,HIDE,.034,11)
    c = p.chest(.0,.61,.036)
    p.oval(c,(.07,.07,.02),GOLD,p.torso,18,6,metal=.65); p.oval(c+vec((0,0,.012)),(.05,.05,.016),SILVER*1.1,p.torso,16,5,metal=.75)
    # Split skirt of plates rimmed in silver, a blue apron between them.
    for a0,a1,low in ((.34,1.35,.23),(1.45,2.6,.24),(2.7,3.58,.24),(3.68,4.83,.24),(4.93,5.94,.23)):
        panel = []
        for y,o in [(.46,.018),((.46+low)/2,.036),(low,.046)]:
            w,d,z = p.row(y)
            panel.append([vec(((w+o)*sin(a),y,z+(d+o)*cos(a))) for a in [a0+(a1-a0)*k/7 for k in range(8)]])
        p.grid(panel,STEEL,p.torso,SCALE,closed=False,flutter=lambda v,q:.12*v,metal=.45)
        p.tube([panel[0][0],panel[1][0],*panel[2],panel[1][-1],panel[0][-1]],[.0105]*12,GOLD,p.torso,6,metal=.55,flutter=.1)
    cloth = []
    for y,o in [(.44,.03),(.34,.05),(.2,.062)]:
        w,d,z = p.row(y)
        cloth.append([vec(((w+o)*sin(a),y-.02*(1-abs(a)/.3)*(y < .25),z+(d+o)*cos(a))) for a in (-.3,-.15,0,.15,.3)])
    p.grid(cloth,NIGHT*1.5,p.torso,WEAVE,closed=False,flutter=lambda v,q:.35*v)
    p.tube([cloth[0][0],cloth[1][0],*cloth[2],cloth[1][-1],cloth[0][-1]],[.01]*9,SILVER,p.torso,6,metal=.5,flutter=.3)
    p.wrap(.425,.49,.036,HIDE,cell=CHECK)
    p.wrap(.432,.442,.042,GOLD,metal=.6); p.wrap(.473,.483,.042,GOLD,metal=.6)
    wolf(p,p.chest(0,.455,.05),.058,p.torso)
    for side,s in [('L',1),('R',-1)]:
        p.sleeve(side,BLUE,SILVER,puff=.078)
        p.hand(side,True)
        bracer(p,side,STEEL,GOLD)
        a,e = REST['arm.'+side],REST['forearm.'+side]
        d = (e-a).normalized()
        for u,r in ((.13,.1),(.09,.108)):
            p.tube([a+d*(u-.05),a+d*(u-.04),a+d*u,a+d*(u+.012)],[r*.9,r,r*1.06,r*.98],STEEL,'arm.'+side,16,cell=SCALE,metal=.45)
            p.tube([a+d*(u-.004),a+d*(u+.012)],[r*1.09]*2,GOLD,'arm.'+side,16,metal=.55)
        out = vec((s*.86,.42,.28)).normalized()
        p.oval(a+vec((s*.012,.012,0)),(.1,.09,.1),STEEL*1.2,'arm.'+side,16,8,metal=.6)
        wolf(p,a+out*.078,.066,'arm.'+side,out)
    # The cloak hangs from under the fur.
    rows = []
    for v in (0,.15,.35,.6,.82,1):
        y = .765-.6*v
        wide = .16+.17*ease(0,.7,v)
        rows.append([vec((wide*x,y-.02*(1-x*x)*v,-.165-.075*ease(0,.35,v)-.06*v+.075*x*x*(1-.4*v)+.016*v*cos(x*9))) for x in [-1+k/7 for k in range(15)]])
    hang = lambda q:{'spine':1-ease(.72,.58,q.y),'spin':ease(.72,.58,q.y)}
    p.grid(rows,CLOAK,hang,WEAVE,closed=False,flutter=lambda v,q:.75*v**1.3)
    p.tube(rows[-1],[.012]*15,SILVER,hang,6,metal=.4,flutter=.75)
    for k in (0,-1):
        p.tube([r[k] for r in rows],[.01]*6,SILVER,hang,6,metal=.4,flutter=lambda v,q:.75*v**1.3)
    ruff(p,FUR,.742,.2,13,.9)
    quiver(p,HIDE*1.4,BLUE)
    # A stern man of forty: long narrow eyes, straight brows, a clipped moustache and a pointed beard.
    p.skull = [(.772,0,0,.05),(.779,.08,.08,.042),(.8,.134,.138,.034),(.845,.174,.174,.024),(.9,.196,.19,.016),(.96,.206,.196,.01),(1.03,.208,.194,.004),
               (1.09,.196,.18,-.002),(1.14,.158,.143,-.006),(1.172,.092,.085,-.008),(1.182,0,0,-.008)]
    p.blush = p.skin*.985+rgb('ff7f66')*.015
    p.head('3a6ea8','17141a',1.7,2.1,smile=-.5,eye=.94,narrow=.4,nose=1.1)
    for s in (-1,1):
        p.tube([p.face(s*.006,.876,.008),p.face(s*.03,.874,.014),p.face(s*.06,.86,.014),p.face(s*.075,.842,.01)],[.004,.0095,.0075,.0005],HAIRC,'head',7,8,cell=HAIR)
    p.tube([p.face(0,.83,.0),p.face(0,.808,.014),vec((0,.775,.2)),vec((0,.71,.215)),vec((0,.655,.2))],[.02,.045,.042,.026,0],lambda j,i,q:HAIRC+(SHEEN-HAIRC)*.3*(i%3 == 0),'jaw',9,9,cell=HAIR,flat=.7)
    p.patch(0,.835,.022,.008,HAIRC,'jaw',.003)
    # Hair under the helmet, a tail down the back.
    p.cap(HAIRC,lambda a:1.07-.15*ease(.86,1.12,abs(a))-.12*ease(1.5,2.4,abs(a)),.014)
    for s in (-1,1):
        leaf(p,p.scalp(s*1.1,1.0,.012),(s*.12,-1,.12),.2,.03,(s*sin(1.1),.1,cos(1.1)),HAIRC,SHEEN,1.,lift=.5,flat=.5)
    # Helmet: blue steel with a gold brow, wolf ears, side wings and a long white plume.
    low = lambda a:1.062-.02*cos(a)-.1*ease(1.3,2.2,abs(a))
    p.cap(STEEL*1.1,low,.032,metal=.55)
    p.tube([p.scalp(a,low(a)+.004,.04) for a in [-pi+tau*k/28 for k in range(29)]],[.0165]*29,GOLD,'head',8,metal=.65)
    for a in (0,.62,-.62):
        p.tube([p.scalp(a,y,.036) for y in (1.06,1.1,1.14,1.165)]+[vec((0,1.215,-.008))],[.013,.013,.012,.01,.009],GOLD,'head',6,metal=.65)
    wolf(p,p.scalp(0,1.095,.056),.05,'head',vec((0,.25,1)))
    for s in (-1,1):
        root = p.scalp(s*1.3,1.075,.04)
        for k in range(4):
            tip = root+vec((s*(.06+.03*k),.2-.055*k,-.09-.03*k))
            p.tube([root+vec((0,.024-.02*k,-.014*k)),root.lerp(tip,.5)+vec((s*.03,.0,0)),tip],[.018,.027,0],SILVER*(1.05-.07*k),'head',7,7,flat=.4,metal=.55)
        p.oval(root,(.022,.034,.034),GOLD,'head',10,5,metal=.6)
    p.lathe([(1.2,.04,.04,-.008),(1.222,.046,.046,-.008),(1.25,.024,.024,-.008),(1.3,.018,.018,-.008),(1.315,.026,.026,-.008),(1.325,.012,.012,-.008)],GOLD,'head',12,metal=.65)
    for k in range(7):
        a = tau*k/7
        out = vec((.05*sin(a),.03*cos(a),.03*cos(a)))
        p.tube([vec((0,1.31,-.01)),vec((0,1.38,-.07))+out*.7,vec((0,1.36,-.2))+out*1.2,vec((0,1.22,-.31))+out*1.3,vec((0,1.02-.02*k,-.35))+out],
               [.014,.034,.036,.028,0],(CREAM if k%2 else SILVER)*(1-.05*(k%3)),lambda q:{'head':ease(-.16,-.04,q.z),'hair':1-ease(-.16,-.04,q.z)},7,10,cell=HAIR,flutter=lambda v,q:.4*v)
    # Weapons.
    bow(p,STAVE,'bow','string',rgb('1d2a4a'),SILVER,BIG)
    shaft(p,REST['arrow'],'arrow'); ember(p,REST['arrow'],'arrow')
    saber(p,HILT,'blade',.6,.066)
    # Scabbard, built where the sheathed blade lies.
    lay = lambda x,y,z:SHEATH @ (HILT+vec((x,y,z)))
    path = [(.08,0),(.2,.0),(.34,.008),(.48,.02),(.62,.038),(.7,.052)]
    p.tube([lay(0,y,z) for y,z in path],[.036,.038,.04,.042,.042,.026],NIGHT*1.6,p.torso,10,flat=.5,axis=(1,0,0),cell=CHECK)
    for y,z in ((.095,0),(.34,.008),(.66,.045)):
        p.tube([lay(0,y-.022,z),lay(0,y+.022,z)],[.045,.046],GOLD,p.torso,10,flat=.55,axis=(1,0,0),metal=.6)
    return p


# --- moves --------------------------------------------------------------------------------

NOCK = STAVE+vec((0,0,-.112*BIG))


def mix(a, b, k):
    if k <= 0 or k >= 1:
        return (b if k >= 1 else a).copy()
    p,q,_ = a.decompose()
    r,s,_ = b.decompose()
    return Matrix.Translation(p.lerp(r,k)) @ q.slerp(s,k).to_matrix().to_4x4()


def arm(pose, slung=0., drawn=0., pull=0., shown=0.):
    """Where the weapons are: slung moves the bow from the hand to the back, drawn the saber from the hip to the hand."""
    pose['bow'] = mix(pose['hand.L'],pose['spine'] @ BACK,slung)
    pose['blade'] = mix(pose['pelvis'] @ SHEATH,pose['hand.R'],drawn)
    still = pose['bow'] @ NOCK
    at = still.lerp(pose['hand.R'] @ (R+vec((0,0,.055))),pull)
    pose['string'] = pose['bow'] @ Matrix.Translation((pose['bow'].inverted() @ at)-NOCK)
    way = (pose['bow'] @ (STAVE+vec((0,.022,0)))-at).normalized()
    face = vec((0,0,1)).rotation_difference(way).to_matrix().to_4x4()
    pose['arrow'] = Matrix.Translation(at) @ face @ Matrix.Scale(max(.001,shown),4) @ Matrix.Translation(-REST['arrow'])
    return pose


def bearer(a):
    """The bow at his side, the free hand on the hilt."""
    return {'L':((.35,.53+.006*sin(a),.13),turn(10,12,-12)),'R':((.03,.47,.24),turn(60,40,-50))}


def ready(a):
    """The saber low and forward, the left hand open behind."""
    return {'R':((-.29,.5+.006*sin(a),.17),turn(18,52,14)),'L':((.33,.55,-.02),turn(40,-10,20))}


def idle(t):
    a = tau*t
    return arm(cloak(solve(a,low=-.004,stance=.04,turn=-8+2*sin(a),lean=-1+sin(a),look=10+5*sin(a),nod=0,blink=blinks(t,.35,.8),hands=bearer(a)),4+3*sin(a),3*sin(a+1)))


def run(t):
    a = tau*t
    hands = {'L':((.36,.55+.01*cos(2*a),.1),turn(10,24,-10)),'R':((-.34,.5,.05+.1*sin(a)),None)}
    return arm(cloak(solve(a,walk=True,gait='Walk',lean=11,nod=-7,hands=hands),30+5*cos(2*a),4*sin(a)))


def draw(t, rows, high):
    """The common part of both shots: reach for an arrow, raise the bow, draw, hold, let go."""
    lx,ly,lz,yaw,pitch,rx,ry,rz,twist,lean,pull,shown = track(t,rows)
    body = turn(-twist)
    pose = solve(0,low=-.02,stance=.04+.05*ease(0,.2,t)*ease(1,.82,t),turn=twist,lean=lean,look=-twist,nod=high*ease(.15,.35,t)*ease(.95,.75,t),
                 hands={'L':(body @ vec((lx,ly,lz)),body @ turn(yaw,pitch,-12*(1-ease(0,.2,t)*ease(1,.8,t)))),'R':(body @ vec((rx,ry,rz)),body @ turn(60*(1-ease(0,.12,t)*ease(1,.85,t)),20,0))})
    return arm(cloak(pose,8+8*pull,-twist*.2),pull=pull,shown=shown)


def shoot(t):
    # Let go at 0.9 s of 1.6.
    return draw(t,[(0,.35,.53,.13,10,12,.03,.47,.24,-8,-1,0,0),(.13,.26,.62,.24,6,6,-.2,.82,-.02,-10,2,0,0),(.2,.2,.68,.3,4,2,-.1,.76,.16,-12,2,0,1),
        (.3,.02,.76,.37,0,0,0,.755,.27,-16,1,1,1),(.44,-.06,.775,.37,0,0,-.11,.775,.09,-28,0,1,1),(.555,-.06,.775,.37,0,0,-.115,.775,.08,-29,0,1,1),
        (.57,-.06,.775,.38,0,0,-.24,.79,.0,-32,1,0,0),(.74,-.03,.76,.37,0,2,-.28,.74,.0,-26,2,0,0),(1,.35,.53,.13,10,12,.03,.47,.24,-8,-1,0,0)],-2)


def rain(t):
    # The same with the bow to the sky: 1.0 s of 1.8.
    return draw(t,[(0,.35,.53,.13,10,12,.03,.47,.24,-8,-1,0,0),(.12,.26,.62,.24,6,6,-.2,.82,-.02,-10,4,0,0),(.19,.2,.7,.3,4,-12,-.1,.76,.16,-12,2,0,1),
        (.32,.03,.95,.27,0,-46,0,.8,.2,-16,-9,1,1),(.46,-.03,1.0,.23,0,-52,-.1,.76,.05,-24,-14,1,1),(.548,-.03,1.0,.23,0,-52,-.105,.755,.04,-25,-14,1,1),
        (.562,-.03,1.01,.23,0,-52,-.22,.72,-.02,-28,-12,0,0),(.76,.0,.95,.25,0,-40,-.28,.66,.0,-22,-8,0,0),(1,.35,.53,.13,10,12,.03,.47,.24,-8,-1,0,0)],-22)


def roar(t):
    """The bow goes over the shoulder, the saber comes out of the scabbard, and he shouts. 2.2 s."""
    lx,ly,lz,lp,rx,ry,rz,rya,rp,rr,twist,lean,k = track(t,[
        (0,.35,.53,.13,12,.03,.47,.24,60,40,-50,-8,-1,0),(.2,.3,.88,-.1,-40,.03,.47,.24,60,40,-50,-4,4,0),(.3,.26,.8,-.12,-60,.14,.48,.2,80,60,-40,10,8,0),
        (.36,.32,.6,.0,-20,.15,.48,.2,80,60,-40,14,8,0),(.5,.33,.55,-.02,-10,-.3,.78,.26,-20,30,20,-22,-2,.2),(.6,.36,.7,-.02,-24,-.37,.98,.05,-20,-16,24,-8,-10,1),
        (.84,.36,.7,-.02,-24,-.37,.98,.05,-20,-16,24,-8,-10,1),(1,.33,.55,-.02,-10,-.29,.5,.17,18,52,14,-14,6,0)])
    shake = k*sin(tau*11*t)
    pose = solve(0,low=-.02-.02*k,stance=.045+.04*k,turn=twist+1.2*shake,lean=lean,look=-twist*.8,nod=-10*k,
                 hands={'L':((lx,ly,lz),turn(10+30*ease(.2,.4,t),lp,-12+26*ease(.05,.2,t))),'R':((rx,ry,rz),turn(rya,rp,rr))})
    # He grasps the hilt at .36 and has it clear of the scabbard at .5.
    return arm(cloak(pose,6+24*k,3*shake),slung=ease(.2,.3,t),drawn=ease(.34,.44,t))


def stance(t):
    a = tau*t
    return arm(cloak(solve(a,low=-.026+.004*sin(a),stance=.06,turn=-14+3*sin(a),lean=6,look=14+3*sin(a),nod=-4,blink=blinks(t,.3,.7),hands=ready(a)),10+3*sin(a),3*sin(a+1)),1,1)


def prowl(t):
    a = tau*t
    hands = {'R':((-.34,.54+.01*cos(2*a),-.04),turn(-24,74,16)),'L':((.33,.52,.05-.12*sin(a)),None)}
    return arm(cloak(solve(a,walk=True,gait='Walk',lean=15,nod=-10,hands=hands),40+6*cos(2*a),5*sin(a)),1,1)


# The three cuts of one Slash in seconds of 2.0; liao.gd strikes at the same moments.
CUTS = (.56,1.0,1.5)


def slash(t):
    # Down across, back up, then a leap of a step with everything behind it.
    x,y,z,yaw,pitch,roll,twist,lean,low,lunge = track(t,[
        (0,-.29,.5,.17,18,52,14,-14,6,-.026,0),(.17,-.33,.92,-.02,-24,-36,10,-40,-6,-.02,-.04),(.23,-.33,.93,-.03,-24,-40,10,-42,-7,-.02,-.05),
        (.28,.02,.55,.34,30,92,0,16,14,-.055,.12),(.34,.14,.46,.24,66,112,0,34,10,-.055,.13),(.44,.17,.48,.18,84,104,0,40,8,-.05,.12),
        (.5,-.08,.66,.35,-10,76,170,-6,8,-.05,.2),(.56,-.32,.9,.12,-58,20,160,-38,0,-.03,.21),(.68,-.18,1.0,-.04,-10,-60,20,-20,-14,-.02,.16),
        (.72,-.12,1.02,-.04,-4,-66,10,-14,-16,-.02,.16),(.755,-.07,.52,.36,0,96,0,4,28,-.095,.34),(.84,-.07,.5,.35,0,98,0,4,26,-.09,.34),(1,-.29,.5,.17,18,52,14,-14,6,-.026,0)])
    left = vec((.33,.55,-.02)).lerp(vec((.3,.72,.1)),ease(0,.2,t)*ease(1,.85,t))
    return arm(cloak(shift(solve(0,low=low,stance=.06+max(0,lunge)*.35,turn=twist,lean=lean,look=-twist*.7,nod=-lean*.4,
                     hands={'R':((x,y,z),turn(yaw,pitch,roll)),'L':(left,turn(40,-10,20))}),(0,0,lunge*.6)),16+60*max(0,lunge),-twist*.3),1,1)


def dash(t):
    # Coiled low with the blade behind him for 0.7 s, then through at a run; the cut comes on the way.
    x,y,z,yaw,pitch,roll,twist,lean,low,lunge = track(t,[
        (0,-.29,.5,.17,18,52,14,-14,6,-.026,0),(.3,-.33,.52,-.12,-128,78,10,-48,20,-.11,-.06),(.42,-.33,.52,-.13,-130,78,10,-50,22,-.12,-.07),
        (.5,-.1,.6,.33,-8,88,0,0,24,-.085,.12),(.58,.16,.6,.24,86,86,0,46,16,-.07,.14),(.8,.16,.62,.22,92,82,0,48,12,-.06,.12),(1,-.29,.5,.17,18,52,14,-14,6,-.026,0)])
    return arm(cloak(shift(solve(0,low=low,stance=.08+.08*ease(0,.3,t)*ease(1,.8,t),turn=twist,lean=lean,look=-twist*.8,nod=-lean*.5,
                     hands={'R':((x,y,z),turn(yaw,pitch,roll)),'L':((.33,.6,.02),turn(40,-10,20))}),(0,0,lunge*.6)),14+46*ease(.42,.52,t)*ease(1,.7,t),-twist*.25),1,1)


def brand(t):
    # The burning blade into the deck: 0.95 s of 1.7. The planks around him catch fire.
    x,y,z,pitch,lean,low,k = track(t,[(0,-.29,.5,.17,52,6,-.026,0),(.24,-.1,.98,.08,-30,-10,-.01,1),(.46,-.04,1.03,.04,-50,-15,0,1),(.555,-.04,.68,.33,128,26,-.13,1),
        (.74,-.04,.67,.33,128,24,-.125,1),(1,-.29,.5,.17,52,6,-.026,0)])
    hands = {'R':((x,y,z),turn(18*(1-k),pitch,14*(1-k)))}
    hands['L'] = (vec((.33,.55,-.02)).lerp(vec((x+.09,y-.05*0,z)),k),turn(40*(1-k),pitch*k-10*(1-k),20*(1-k)))
    return arm(cloak(solve(0,low=low,stance=.06+.05*k,turn=-14*(1-k),lean=lean,look=14*(1-k),nod=-lean*.4,hands=hands),12+10*k,0),1,1)


def dazed(armed):
    def pose(t):
        a,k = tau*t, ease(0,.12,t)*ease(1,.88,t)
        hands = {s:(vec(at)+vec((0,-.03,.03))*k,grip) for s,(at,grip) in (ready if armed else bearer)(0).items()}
        return arm(cloak(solve(a,low=-.02-.03*k,stance=.055,turn=-10+8*k*sin(2*a),lean=2+15*k,nod=12*k,look=10*k*sin(2*a+.6),tilt=8*k*sin(2*a),blink=.7*k,hands=hands),6,6*k*sin(2*a)),armed,armed)
    return pose


def yield_(t):
    # Down on one knee, the point of the saber in the deck, the other fist to the planks.
    k = ease(0,.45,t)
    breath = sin(tau*2*t)*k
    start = ready(0)
    hands = {'R':(vec(start['R'][0]).lerp(vec((-.2,.66,.24)),k),turn(18*(1-k),52+126*k,14*(1-k))),'L':(vec(start['L'][0]).lerp(vec((.2,.46,.2)),k),turn(40*(1-k),-10+40*k,20))}
    pose = solve(0,low=-.026-.105*k,stance=.06+.03*k,turn=-14*(1-k),lean=6+12*k+breath,nod=16*k,look=14*(1-k),blink=.6*k,hands=hands)
    legs(pose,'R',-1,vec((-.13,.067+.105*k,-.06-.18*k)),60*k,vec((-.1,-.5,1)))
    return arm(cloak(pose,10*(1-k)+4*k,0),1,1)


CLIPS = {'Idle':(90,idle),'Run':(32,run),'Shoot':(48,shoot),'Rain':(54,rain),'Roar':(66,roar),'Stance':(80,stance),'Prowl':(28,prowl),'Slash':(60,slash),
         'Dash':(48,dash),'Brand':(51,brand),'Hit':(45,dazed(0)),'Reel':(45,dazed(1)),'Fall':(60,yield_)}

if __name__ == '__main__':
    scene, material, rig = stage()
    liao().finish(rig,material,scene,20000)
    export(rig,{f'Liao_{name}':move for name,move in CLIPS.items()},'liao','chibi')
