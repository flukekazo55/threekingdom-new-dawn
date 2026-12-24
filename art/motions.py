"""Animation poses in metres/degrees. Each grip follows the same weapon bone."""
from math import cos, pi, radians, sin, sqrt, tau

import bpy
from mathutils import Matrix, Vector as vec

REST = {}
PARENTS = {}


def joint(name, parent, xyz):
    REST[name] = vec(xyz)
    if parent:
        PARENTS[name] = parent


joint('root', None, (0,0,0))
joint('pelvis','root',(0,.418,0))
joint('spine','pelvis',(0,.486,0))
joint('neck','spine',(0,.798,0))
joint('head','neck',(0,.887,0))
# The face. The mouth hangs from the upper lip and opens by its height; the lip bone makes it round or wide.
joint('jaw','head',(0,.855,.06))
joint('beard','jaw',(0,.855,.193))
joint('lip','head',(0,.849,.215))
joint('mouth','lip',(0,.849,.215))
joint('skirt','pelvis',(0,.449,0))
joint('sash','pelvis',(.145,.445,.176))
joint('scarf','head',(0,1.091,-.236))
joint('cape','spine',(0,.861,-.154))
joint('pole','spine',(0,.631,.346))
joint('edge','pole',(1.156,.847,.346))
joint('heel','pole',(.636,.5522,.346))
for side, s in [('L',1),('R',-1)]:
    joint('eye.'+side,'head',(.086*s,.976,.205))
    joint('pupil.'+side,'eye.'+side,(.098*s,.962,.2))
    joint('brow.'+side,'head',(.09*s,1.02,.21))
    joint('arm.'+side,'spine',(.285*s,.788,.006))
    joint('forearm.'+side,'arm.'+side,(.389*s,.596,.025))
    joint('hand.'+side,'pole',(.466*s,.426,.032))
    joint('thigh.'+side,'pelvis',(.139*s,.397,0))
    joint('shin.'+side,'thigh.'+side,(.173*s,.226,.025))
    joint('foot.'+side,'shin.'+side,(.197*s,.067,0))


def rotation(yaw=0, pitch=0, roll=0):
    return (Matrix.Rotation(radians(yaw),4,'Y') @ Matrix.Rotation(radians(pitch),4,'X')
            @ Matrix.Rotation(radians(roll),4,'Z'))


def frame(origin, yaw=0, pitch=0, roll=0, offset=(0,0,0)):
    return Matrix.Translation(origin + vec(offset)) @ rotation(yaw,pitch,roll) @ Matrix.Translation(-origin)


def squash(origin, tall):
    return Matrix.Translation(origin) @ Matrix.Diagonal((1,tall,1,1)) @ Matrix.Translation(-origin)


def reach(a,b,at,end,uniform=False):
    source, target = b-a, end-at
    align = source.rotation_difference(target).to_matrix().to_4x4()
    ratio = target.length / source.length
    # Uniform leg scale keeps child boots flat when the stride stretches the leg.
    stretch = Matrix.Scale(ratio, 4) if uniform else Matrix.Scale(ratio, 4, source.normalized())
    return Matrix.Translation(at) @ align @ stretch @ Matrix.Translation(-a)


def bend(a,b,length,hint):
    direction = (b-a).normalized()
    normal = hint - direction * direction.dot(hint)
    return (a+b)*.5 + normal.normalized() * sqrt(max(.0005, length**2 - (a-b).length_squared*.25))


# Key poses: frame, shaft elevation, pole height, torso yaw, lean, crouch, pole yaw, side shift,
# then optionally a step forward and a turn of the whole body. Another hero replaces entries before baking.
BLADE_LIMITS = ((-.677,0,0),(.27,-.092,0),(.27,.092,0),(.636,-.079,0),(.884,-.088,0),(.984,-.08,0),
                (1.032,-.06,0),(1.072,-.024,0),(1.102,.024,0),(1.156,.216,0),(.798,.18,0))
HOME = (34,.647,-9,0,0,6,.036)
READY = (18,.514,-17,6,-.045,-4,.022)
# How far mouth and eyes stand open when the face rests. Guan Yu keeps both shut; game/scripts/face.gd moves them.
CALM = {'mouth':.04, 'eye':.03}
# Where the right hand goes when it lets go of the shaft: frame, how far it has let go, a point in front of the chest.
FREE = {}
CUTS = ('Attack','ReturnSlash','Cleave','Skill','Roar','Charge')
ACTIONS = {
    'Idle': [(0,*HOME),(90,*HOME)],
    'Stroll': [(0,*HOME),(32,*HOME)],
    'Walk': [(0,*HOME),(32,*HOME)],
    'Run': [(0,*HOME),(24,*HOME)],
    'Ready': [(0,*READY),(48,*READY)],
    # At ticks 14/15 the queued cuts can hand off before the recovery.
    'Attack': [(0,*READY),(5,31,.57,47,-5,-.055,12,.04),
               (9,13,.532,1,4,-.035,-8,.012),(12,-4,.488,-65,11,-.068,-14,-.014),
               (14,-10,.466,-76,12,-.077,-8,-.041),(22,*READY)],
    'ReturnSlash': [(0,-10,.466,-76,12,-.077,-8,-.041),(4,-18,.475,-62,11,-.085,-2,-.035),
                    (9,4,.522,-16,5,-.059,9,.015),(13,33,.601,44,-4,-.021,9,.054),
                    (15,48,.67,58,-9,-.018,3,.074),(24,*READY)],
    'Cleave': [(0,48,.67,58,-9,-.018,3,.074),(7,76,.751,12,-13,.001,1,.083),
               (11,73,.745,-22,-12,.006,4,.08),(15,17,.62,-56,10,-.053,-9,.041),
               (17,-17,.49,-76,17,-.098,-8,.01),(20,-14,.488,-73,15,-.096,-6,.01),
               (24,-3,.501,-53,8,-.073,-4,.02),(31,*READY)],
    'Skill': [(0,*READY),(7,-6,.525,46,4,-.076,8,.056),(14,57,.7,69,-12,-.02,6,.071),
              (19,58,.705,38,-7,.007,5,.098),(25,8,.61,-46,6,-.05,-12,.006),
              (29,-5,.534,-94,12,-.073,0,-.04),(34,14,.55,-108,4,-.052,0,-.067),
              (44,*READY)],
    'Guard': [(0,*READY),(5,44,.673,-4,2,-.087,0,.035),
              (11,42,.67,-7,0,-.086,0,.035),(21,44,.673,-4,2,-.087,0,.035),(27,*READY)],
    # A forward roll. The keys hold the tucked ball, roll() turns it over.
    'Dodge': [(0,*READY),(5,0,.5,0,58,-.1,0,0),(15,0,.5,0,58,-.1,0,0),(20,*READY)],
    'Hit': [(0,*READY),(4,25,.62,12,-19,-.051,7,-.03),
            (9,27,.587,17,-11,-.039,1,-.021),(17,*READY)],
    'Defeat': [(0,*READY),(5,16,.51,13,-7,-.026,0,-.02),
               (14,3,.467,6,16,-.117,-2,0),(22,0,.428,0,23,-.14,0,0),
               (53,0,.428,0,23,-.14,0,0),(65,10,.512,-8,10,-.068,0,0),(76,*HOME)],
    'Victory': [(0,*HOME),(7,5,.505,17,8,-.071,3,0),(15,68,.725,-14,-9,.012,4,.114),
                (26,65,.714,-8,-6,0,4,.111),(38,69,.719,8,-5,0,4,.095),(55,*HOME)],
    'Salute': [(0,*HOME),(9,46,.657,0,0,-.012,0,.026),
               (17,43,.666,0,11,-.029,0,.026),(26,43,.666,0,11,-.029,0,.026),(39,*HOME)],
}


def step(cycle, action):
    """Stance is linear in distance. Roll off the toe, recover, present the heel."""
    running = action == 'Run'
    length, contact = {'Stroll': (.8,.5), 'Walk': (1.84,7/32), 'Run': (2.4,4/24)}[action]
    half = length * contact * .5
    t = (cycle + contact * .5) % 1.
    if t < contact:
        return half - length*t, 0., 0.
    u = (t-contact)/(1-contact)
    rise = sin(pi*u)
    travel = -half*cos(pi*u) - .032*sin(2*pi*u)
    pitch = (24 if running else 13)*sin(tau*u)*rise
    clearance = (.125 if running else .071)*rise**2 + .196*abs(sin(radians(pitch)))
    return travel, clearance * (.76 if action == "Stroll" else 1.), pitch


def tuck(tick):
    """How tightly he is curled up, 0 to 1."""
    t = min(1, tick/5, (ACTIONS['Dodge'][-1][0]-tick)/5)
    return t*t*(3-2*t)


def roll(result, tick):
    """Turn the whole body over once, at the pace guan_yu.gd moves it over the ground."""
    angle = pi * (1-cos(pi*tick/ACTIONS['Dodge'][-1][0]))
    heart = vec((0,.46,.08))
    turn = Matrix.Translation(heart) @ Matrix.Rotation(angle,4,'X') @ Matrix.Translation(-heart)
    return {name: turn @ m if name != 'root' else m for name, m in result.items()}


def spin(result, angle):
    """Whirl on the spot, feet and all, off the ground at the halfway point."""
    turn = Matrix.Translation((0,.13*sin(pi*(abs(angle)%360)/360),0)) @ Matrix.Rotation(radians(angle),4,'Y')
    return {name: turn @ m if name != 'root' else m for name, m in result.items()}


def between(keys, tick):
    """The values of a list of keys at one tick, eased from each to the next."""
    for first, last in zip(keys, keys[1:]):
        if tick <= last[0]:
            break
    w = min(1, (tick-first[0]) / (last[0]-first[0]))
    w *= w * (3-2*w)
    return [a+(b-a)*w for a, b in zip(first[1:],last[1:])]


def pose(action, tick):
    keys = ACTIONS[action]
    phase = tick / keys[-1][0] * tau
    for first, last in zip(keys, keys[1:]):
        if tick <= last[0]:
            weight = (tick-first[0]) / (last[0]-first[0])
            weight *= weight * (3-2*weight)
            break
    first, last = [[*key[1:],0,0][:9] for key in (first,last)]
    angle, high, yaw, lean, low, twist, shift, lunge, whirl = [a+(b-a)*weight for a,b in zip(first,last)]
    gait = {'Stroll':.74, 'Walk':1., 'Run':1.42}.get(action,0.)
    breath = sin(phase)
    bow = 0.
    sway = 0.
    pelvis_twist = yaw*.36
    if gait:
        twist, shift = 0., 0.
        # The loaded hip leads while the opposite shoulder carries the pole.
        lean = (8 if action=='Run' else 3) + 1.25*cos(2*phase-.5)
        sway = (.018 if action=='Run' else .029)*cos(phase)
        pelvis_twist = 9*gait*breath
        yaw = -5*gait*sin(phase-.32)
        angle = 29-5*gait+2*sin(phase-.65)
        low = -.029*gait - .016*gait*cos(2*phase+.55)
        if action == 'Stroll':
            low = -.014 + .012*cos(2*phase-.4)
        high = .569 + .013*gait*sin(2*phase-.4)
        bow = -1.2*sin(phase*2-.15)
    elif action in CUTS:
        sway = .042*sin(radians(yaw+17))
        pelvis_twist += 5*sin(phase)
    elif action in ('Idle','Ready'):
        low += .009*breath
        high += .009*sin(phase-.6)
        angle += 2*breath
    elif action == 'Defeat':
        bow = max(0, lean*.69)
    elif action == 'Salute':
        bow = lean
    elif action == 'Hit':
        bow = min(0,lean*.6)
    curl = tuck(tick) if action == 'Dodge' else 0.
    pelvis = frame(REST['pelvis'],pelvis_twist,-42*curl,offset=(sway,low,lunge))
    spine = pelvis @ frame(REST['spine'],yaw-pelvis_twist,lean)
    neck = spine @ frame(REST['neck'],-yaw*.31,-lean*.37)
    tilt = 5 if action == 'Idle' else 0
    head = neck @ frame(REST['head'],-yaw*.41,bow-lean*.27+.85*breath,tilt)
    pole = spine @ frame(REST['pole'],twist,-lean,angle,(shift,high-.545,.019 if action=='Guard' else 0))
    if curl:
        # The pole lies across the shins, along the axis he rolls on, and turns with him.
        held = Matrix.Translation(vec((0,.4,.38)) - REST['pole']) @ frame(REST['pole'])
        pole = pole.lerp(held, curl)
        head = head @ frame(REST['head'],0,40*curl,offset=(0,-.05*curl,0))
    # Keep both ends above the ground even between the authored crouch poses.
    lowest = min((pole @ (REST['pole'] + vec(p))).y for p in BLADE_LIMITS)
    pole.translation.y += max(.035-lowest, 0)
    result = {
        'root':Matrix.Identity(4), 'pelvis':pelvis,'spine':spine,'neck':neck,'head':head,
        'pole':pole, 'edge':pole,'heel':pole,
        'jaw':head,'lip':head,'mouth':head @ squash(REST['mouth'],CALM['mouth']),
        'beard':head @ frame(REST['beard'],0,3*sin(phase-.8)+.23*lean,3*breath),
        'sash':pelvis @ frame(REST['sash'],5*breath,-5-gait*9+6*sin(phase-1.05),-.17*yaw),
        'skirt':pelvis @ frame(REST['skirt'],-.1*yaw,2*gait*breath,2*gait*cos(phase)),
        'scarf':head @ frame(REST['scarf'],4*breath,3+gait*12+6*sin(phase-1.15)),
        'cape':spine @ frame(REST['cape'],3*breath-yaw*.12,5+gait*10+4*sin(phase-.8)-min(0,lean)),
    }
    if curl:
        # Cloth and beard wrap around the ball.
        def wrap(name, pitch, size):
            result[name] = result[name] @ frame(REST[name],0,pitch*curl) @ Matrix.Translation(REST[name]) @ Matrix.Diagonal((1-.2*curl,1+(size-1)*curl,1,1)) @ Matrix.Translation(-REST[name])
        wrap('cape',-50,.55)
        wrap('beard',-20,.6)
        wrap('scarf',-10,.6)
        wrap('sash',-40,.6)
    for s, side in [(1,'L'),(-1,'R')]:
        eye = 'eye.'+side
        result[eye] = result['pupil.'+side] = head @ Matrix.Translation((0,0,-.012 if CALM['eye'] < .5 else 0)) @ squash(REST[eye],CALM['eye'])
        result['brow.'+side] = head
        a, e, hand = ['%s.%s' % (part,side) for part in ('arm','forearm','hand')]
        socket = REST['pole'] + vec((s*.202,0,0))
        result[hand] = pole @ Matrix.Translation(socket-REST[hand])
        shoulder, wrist = spine @ REST[a], pole @ socket
        loose = 0.
        if s == -1 and action in FREE:
            loose, *away = between(FREE[action], tick)
            wrist = wrist.lerp(spine @ vec(away), loose)
        shoulder.y += min(.06, max(0, wrist.y - shoulder.y - .14) * .48)
        elbow = bend(shoulder,wrist,.218,spine.to_3x3() @ vec((s*.75,-1,0)))
        result[a] = reach(REST[a],REST[e],shoulder,elbow)
        result[e] = reach(REST[e],REST[hand],elbow,wrist)
        if loose:
            grip = result[hand].to_quaternion().slerp(result[e].to_quaternion(),loose).to_matrix().to_4x4()
            result[hand] = Matrix.Translation(wrist) @ grip @ Matrix.Translation(-REST[hand])
        thigh, shin, boot = ['%s.%s' % (part,side) for part in ('thigh','shin','foot')]
        foot = REST[boot].copy()
        pitch = 0.
        if gait:
            travel, lift, pitch = step(phase/tau + (0 if s==1 else .5), action)
            foot.z += travel
            foot.y += lift
            foot.x -= s*.035
        elif action in CUTS:
            foot.z += s*.062 + lunge*(1.6 if s==1 else .3)
            foot.x += s*.018
        elif action=='Defeat':
            foot.z += min(0,low+.045)*1.26
        else:
            foot.z += s*.039*min(1,abs(yaw/17))
        if curl:
            foot = foot.lerp(vec((s*.15,.3,.36)), curl)
            pitch = -35*curl
        hip = pelvis @ REST[thigh]
        knee = bend(hip,foot,.171,vec((.2*s,0,1)))
        result[thigh] = reach(REST[thigh],REST[shin],hip,knee,uniform=True)
        result[shin] = reach(REST[shin],REST[boot],knee,foot,uniform=True)
        result[boot] = frame(REST[boot],0 if gait else yaw*.13,pitch,0,foot-REST[boot])
    if whirl:
        result = spin(result, whirl)
    return roll(result, tick) if action == 'Dodge' else result


def bake_actions(rig, convert, meshes=()):
    # Solve in model space, then save local transforms. No runtime IK or Blender constraints.
    rig.animation_data_create()
    inverse = convert.inverted()
    rest = {bone.name:bone.matrix_local.copy() for bone in rig.data.bones}
    points = [([(obj.vertex_groups[g.group].name,g.weight) for g in v.groups],inverse @ v.co)
              for obj in meshes for v in obj.data.vertices]
    for name, keys in ACTIONS.items():
        clip = bpy.data.actions.new(name)
        clip.use_fake_user = True
        rig.animation_data.action = clip
        previous = {}
        for t in range(keys[-1][0]+1):
            transforms = pose(name,t)
            if name == 'Dodge' and points:
                lowest = min(sum((transforms[bone] @ p).y*w for bone, w in groups) for groups, p in points)
                rest_on = Matrix.Translation((0,.004-lowest,0))
                transforms = {bone: rest_on @ m if bone != 'root' else m for bone, m in transforms.items()}
            for bone in rig.pose.bones:
                key = bone.name
                delta = transforms[key]
                if bone.parent:
                    delta = transforms[bone.parent.name].inverted() @ delta
                bone.matrix_basis = rest[key].inverted() @ convert @ delta @ inverse @ rest[key]
                quat = bone.rotation_quaternion
                if key in previous and quat.dot(previous[key]) < 0:
                    quat.negate()
                previous[key] = quat.copy()
                for path in ('location','rotation_quaternion','scale'):
                    bone.keyframe_insert(data_path=path, frame=t+1, group=key)
    rig.animation_data.action = bpy.data.actions['Idle']
    bpy.context.scene.frame_end = 91
