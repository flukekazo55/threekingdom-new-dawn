"""Shared building tools for the scenery: bevelled timber, curved tiled roofs, cloth, foliage and surfaces.
Model space matches Godot: +Y up, +Z towards the street. Each part carries
  colour (linear) with baked occlusion in alpha,
  UV in metres over one layer of surfaces.png,
  UV2.x = layer + glow/2, UV2.y = wind mode + weight.
"""
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

PLASTER, WOOD, STONE, BRICK, TILE, CLOTH, LEAF, GOLD, GRASS, DIRT, BARK, STRAW = range(12)
STILL, RIPPLE, SWAY, SWING = range(4)
OUT = Path(__file__).resolve().parents[1]/'game/assets/scenery'
rng = np.random.default_rng(208)


def rgb(value):
    c = np.array(list(bytes.fromhex(value)))/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


def v3(*a):
    return np.array(a, dtype=float)


def unit(a):
    a = np.asarray(a, dtype=float)
    return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def turn(yaw=0, pitch=0, roll=0, at=(0,0,0), scale=1.):
    m = Matrix.Rotation(np.radians(yaw),4,'Y') @ Matrix.Rotation(np.radians(pitch),4,'X') @ Matrix.Rotation(np.radians(roll),4,'Z')
    out = np.array(m)
    out[:3,:3] *= scale
    out[:3,3] = at
    return out


def curve(points, count):
    """Catmull-Rom resampling. Rows may hold any number of values."""
    p = [np.array(v, dtype=float) for v in points]
    p = [2*p[0]-p[1], *p, 2*p[-1]-p[-2]]
    out = []
    for i in range(count):
        x = i/(count-1)*(len(p)-3)
        k = min(int(x), len(p)-4)
        t, (a,b,c,d) = x-k, p[k:k+4]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out)


class Model:
    def __init__(self, name, grounded=True, bake=True, lean=False):
        # lean trims bevels and tile sections on buildings seen from afar.
        self.name, self.grounded, self.bake, self.lean = name, grounded, bake, lean
        self.parts, self.faces, self.count = [], [], 0
        self.frame = np.eye(4)

    def add(self, points, normals, uv, faces, color, layer, mode=STILL, weight=0., glow=0., ao=None, jitter=.05):
        points, normals = np.asarray(points,float).reshape(-1,3), unit(np.asarray(normals,float).reshape(-1,3))
        n = len(points)
        faces = [list(f) for f in faces]
        for f in faces:
            p = points[f]
            if np.cross(p[1]-p[0],p[2]-p[0]).dot(normals[f].sum(0)) + (np.cross(p[2]-p[0],p[3]-p[0]).dot(normals[f].sum(0)) if len(f)>3 else 0) < 0:
                f.reverse()
        m = self.frame
        points = points @ m[:3,:3].T + m[:3,3]
        normals = unit(normals @ m[:3,:3].T)
        color = np.broadcast_to(np.asarray(color,float),(n,3))*(1+rng.uniform(-jitter,jitter))
        weight = np.broadcast_to(np.asarray(weight,float),(n,))
        ao = np.full(n,-1.) if ao is None else np.broadcast_to(np.asarray(ao,float),(n,))
        uv2 = np.stack([np.full(n,layer+glow*.5), mode+np.clip(weight,0,1)*.98],1)
        self.parts.append((points,normals,np.asarray(uv,float).reshape(-1,2),uv2,np.clip(color,0,1),ao))
        self.faces += [[i+self.count for i in f] for f in faces]
        self.count += n

    # --- solids ---------------------------------------------------------------
    def block(self, at, size, color, layer=WOOD, bevel=.014, rot=None, cut=9., taper=1., **kw):
        """Bevelled box whose broad faces stay flat-shaded and whose edges catch light."""
        h = np.asarray(size,float)/2
        plain = self.lean or not bevel
        bevel = 0 if plain else min(bevel, h.min()*.45)
        pts, nor, uvs, faces, corner = [], [], [], [], {}
        shift, longest = rng.uniform(0,1,2), int(np.argmax(h))
        for k in range(3):
            u,v = (k+1)%3, (k+2)%3
            if u == longest:
                u,v = v,u
            for s in (-1,1):
                nu,nv = (max(1,int(np.ceil(2*h[i]/cut))) for i in (u,v))
                base = len(pts)
                for j in range(nv+1):
                    for i in range(nu+1):
                        p,n = np.zeros(3), np.zeros(3)
                        p[k],n[k] = s*h[k], s
                        p[u],p[v] = (i/nu*2-1)*(h[u]-bevel), (j/nv*2-1)*(h[v]-bevel)
                        if i in (0,nu) and j in (0,nv):
                            key = [0,0,0]
                            key[u],key[v] = (1 if i else -1),(1 if j else -1)
                            key[k] = s
                            corner[k,tuple(key)] = len(pts)
                        pts.append(p); nor.append(n); uvs.append((p[u]+shift[0]+k*.37,p[v]+shift[1]))
                w = nu+1
                faces += [(base+j*w+i,base+j*w+i+1,base+j*w+w+i+1,base+j*w+w+i) for j in range(nv) for i in range(nu)]
        for k in () if plain else range(3):
            a,b = (k+1)%3,(k+2)%3
            for sa in (-1,1):
                for sb in (-1,1):
                    key = lambda s: tuple(np.array([s if i == k else sa if i == a else sb for i in range(3)]).tolist())
                    faces.append((corner[a,key(-1)],corner[a,key(1)],corner[b,key(1)],corner[b,key(-1)]))
        for sx in () if plain else (-1,1):
            for sy in (-1,1):
                for sz in (-1,1):
                    faces.append(tuple(corner[k,(sx,sy,sz)] for k in range(3)))
        pts = np.array(pts)
        if taper != 1:
            pts[:,[0,2]] *= (1+(taper-1)*(pts[:,1:2]/(2*h[1])+.5))
        r = np.eye(3) if rot is None else turn(*rot)[:3,:3]
        self.add(pts@r.T+np.asarray(at,float),np.array(nor)@r.T,uvs,faces,color,layer,**kw)

    def grid(self, pts, color, layer, uv=None, out=None, closed=False, flat=False, hard=None, **kw):
        """Smooth surface over rows × columns of points. out is a centre to face away from, or a direction."""
        pts = np.asarray(pts,float)
        rows,cols = pts.shape[:2]
        across = np.roll(pts,-1,1)-np.roll(pts,1,1) if closed else np.gradient(pts,axis=1)
        along = np.gradient(pts,axis=0)
        flatrow = np.linalg.norm(across,axis=2) < 1e-6
        nor = np.cross(across,along)
        if flatrow.any():
            for r in range(rows):
                if flatrow[r].all():
                    step = pts[r]-pts[r-1 if r else 1]
                    nor[r] = step.mean(0)
        nor = unit(nor)
        if out is not None:
            ref = np.asarray(out,float) if np.ndim(out) != 0 else None
            sign = np.sign((nor*ref).sum(2)) if ref.ndim == 1 else np.sign((nor*(pts-ref)).sum(2))
            good = 1. if np.sum(sign) >= 0 else -1.
            keep = flatrow[...,None]
            nor = np.where(keep & (np.sign((nor*(pts-(ref if ref.ndim > 1 else 0))).sum(2,keepdims=True)) < 0), -nor, np.where(keep,nor,nor*good))
        if uv is None:
            du = np.cumsum(np.concatenate([np.zeros((rows,1)),np.linalg.norm(np.diff(pts,axis=1),axis=2)],1),1)
            dv = np.cumsum(np.concatenate([np.zeros((1,cols)),np.linalg.norm(np.diff(pts,axis=0),axis=2)],0),0)
            uv = np.stack([du.max(0,keepdims=True)*np.ones((rows,1)),dv.max(1,keepdims=True)*np.ones((1,cols))],2)+rng.uniform(0,1,2)
        c = cols if closed else cols-1
        faces = [(r*cols+i,r*cols+(i+1)%cols,(r+1)*cols+(i+1)%cols,(r+1)*cols+i) for r in range(rows-1) for i in range(c)]
        if closed:
            # Repeat the first column so the pattern wraps without a smear.
            pts = np.concatenate([pts,pts[:,:1]],1); nor = np.concatenate([nor,nor[:,:1]],1)
            seam = uv[:,-1:]+[np.linalg.norm(pts[:,-1]-pts[:,-2],axis=1).max(),0]
            uv = np.concatenate([uv,seam],1)
            faces = [(r*(cols+1)+i,r*(cols+1)+i+1,(r+1)*(cols+1)+i+1,(r+1)*(cols+1)+i) for r in range(rows-1) for i in range(cols)]
            for key in ('weight','ao'):
                if np.ndim(kw.get(key)) == 2:
                    kw[key] = np.concatenate([kw[key],kw[key][:,:1]],1)
            if np.ndim(color) == 3:
                color = np.concatenate([color,color[:,:1]],1)
        for key in ('weight','ao'):
            if np.ndim(kw.get(key)) == 2:
                kw[key] = np.ravel(kw[key])
        if np.ndim(color) == 3:
            color = np.asarray(color).reshape(-1,3)
        self.add(pts,nor,uv,faces,color,layer,**kw)

    def lathe(self, profile, color, layer=STONE, at=(0,0,0), n=16, rot=None, bulge=None, **kw):
        """Turned form. Profile rows are (radius, height); repeat a row to make a hard edge."""
        r = np.eye(3) if rot is None else turn(*rot)[:3,:3]
        runs, run = [], [profile[0]]
        for p in profile[1:]:
            if tuple(p) == tuple(run[-1]):
                runs.append(run); run = [p]
            else:
                run.append(p)
        runs.append(run)
        a = np.arange(n)*tau/n
        for run in runs:
            if len(run) < 2:
                continue
            rows = np.array([[(rad*(1 if bulge is None else bulge(t))*sin(t),y,rad*(1 if bulge is None else bulge(t))*cos(t)) for t in a] for rad,y in run])
            slope = np.gradient(np.array(run,float),axis=0)
            nor = np.array([[unit((sl[1]*sin(t),-sl[0],sl[1]*cos(t))) for t in a] for sl in slope])
            if run[-1][1] < run[0][1]:
                nor = -nor
            self._ring(rows@r.T+np.asarray(at,float),nor@r.T,color,layer,n,run,**kw)

    def _ring(self, rows, nor, color, layer, n, run, **kw):
        k = len(rows)
        rad = max(p[0] for p in run)
        rows, nor = np.concatenate([rows,rows[:,:1]],1), np.concatenate([nor,nor[:,:1]],1)
        length = np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.array(run,float),axis=0),axis=1))])
        reps = max(1,round(tau*rad))
        uv = np.stack(np.broadcast_arrays(np.arange(n+1)[None]/n*reps,length[:,None]),2)+rng.uniform(0,1,2)
        faces = [(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k-1) for i in range(n)]
        self.add(rows,nor,uv,faces,color,layer,**kw)

    def ball(self, at, radii, color, layer=PLASTER, n=12, m=7, **kw):
        radii = np.broadcast_to(np.asarray(radii,float),(3,))
        t,p = np.meshgrid(np.arange(n+1)*tau/n,np.linspace(0,pi,m+1))
        d = np.stack([np.sin(p)*np.sin(t),np.cos(p),np.sin(p)*np.cos(t)],2)
        faces = [(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]
        self.add(d*radii+np.asarray(at,float),d/radii,np.stack([t/tau*2,p/pi],2)*radii.max()*3,faces,color,layer,**kw)

    def tube(self, path, radius, color, layer=WOOD, n=8, caps=True, flat=1., up=(0,1,0), square=False, **kw):
        """Round or square section swept along a path."""
        path = np.asarray(path,float)
        k = len(path)
        radius = np.broadcast_to(np.asarray(radius,float),(k,))
        tangent = unit(np.gradient(path,axis=0))
        side = np.cross(tangent,np.asarray(up,float))
        bad = np.linalg.norm(side,axis=1) < .05
        side[bad] = np.cross(tangent[bad],(0,0,1.))
        side = unit(side)
        lift = np.cross(side,tangent)
        a = (np.arange(n)+(.5 if square else 0))*tau/n
        dirs = np.cos(a)[None,:,None]*side[:,None]+np.sin(a)[None,:,None]*lift[:,None]*flat
        rows = path[:,None]+dirs*radius[:,None,None]
        length = np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))])
        wrap = lambda x: np.concatenate([x,x[:,:1]],1)
        weight = kw.pop('weight',0.)
        if np.ndim(weight) == 1:
            weight = np.repeat(np.asarray(weight)[:,None],n+1,1).ravel()
            tip = [weight[0],weight[-1]]
        else:
            tip = [weight,weight]
        uv = np.stack(np.broadcast_arrays(np.arange(n+1)[None]/n*max(.25,round(tau*radius.max()*4)/4),length[:,None]),2)+rng.uniform(0,1,2)
        faces = [(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k-1) for i in range(n)]
        self.add(wrap(rows),wrap(dirs/np.array(flat)),uv,faces,color,layer,weight=weight,**kw)
        if caps:
            for e,s in ((0,-1),(-1,1)):
                if radius[e] > .004:
                    self.add(rows[e],np.repeat(tangent[e][None]*s,n,0),(rows[e]-path[e])[:,[0,1]]+.5,[tuple(range(n))],color,layer,weight=tip[e],**kw)

    def cloth(self, fn, nu, nv, color, weight, layer=CLOTH, thick=.0, **kw):
        """Two-sided fabric. fn(u,v) gives points, weight(u,v) its freedom, v runs down from the fixing."""
        u,v = np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1))
        pts = np.array([[fn(a,b) for a,b in zip(*r)] for r in zip(u,v)])
        w = np.array([[weight(a,b) for a,b in zip(*r)] for r in zip(u,v)])
        if not callable(color):
            return self.grid(pts,color,layer,mode=RIPPLE,weight=w,**kw)
        first = len(self.parts)
        self.grid(pts,(1,1,1),layer,mode=RIPPLE,weight=w,jitter=0,**kw)
        # Dyed panels keep crisp borders: every cell gets its own corners and one colour.
        p,n,uv,uv2,_,ao = self.parts.pop(first)
        faces = self.faces[-nu*nv:]
        del self.faces[-nu*nv:]
        self.count -= len(p)
        pick = np.array(faces).ravel()-self.count
        shade = np.repeat([color((i+.5)/nu,(j+.5)/nv) for j in range(nv) for i in range(nu)],4,0)*(1+rng.uniform(-.04,.04))
        self.parts.append((p[pick],n[pick],uv[pick],uv2[pick],np.clip(shade,0,1),ao[pick]))
        self.faces += [[self.count+4*i+k for k in range(4)] for i in range(nu*nv)]
        self.count += len(pick)

    def crest(self, fn, weight, center, rings, color, n=28, lobes=0):
        """Emblem sewn on both faces of a cloth. rings are (inner, outer) radii in metres."""
        (cu,cv),e = center,1e-3
        du,dv = (np.array(fn(cu+e,cv))-fn(cu-e,cv))/(2*e),(np.array(fn(cu,cv+e))-fn(cu,cv-e))/(2*e)
        su,sv = 1/np.linalg.norm(du),1/np.linalg.norm(dv)
        out = unit(np.cross(dv,du))
        for inner,outer in rings:
            rows,wei = [],[]
            for r in (inner,outer):
                spot = [(cu+r*(1+.16*cos(lobes*t)*(r == outer))*sin(t)*su,cv+r*(1+.16*cos(lobes*t)*(r == outer))*cos(t)*sv) for t in np.arange(n+1)*tau/n]
                rows.append([fn(*p) for p in spot]); wei.append([weight(*p) for p in spot])
            for side in (-1,1):
                faces = [(i,i+1,n+2+i,n+1+i) for i in range(n)]
                self.add(np.array(rows)+out*side*.014,[out]*(2*n+2),np.array(rows).reshape(-1,3)[:,:2],faces,color,CLOTH,RIPPLE,np.ravel(wei),jitter=0)

    # --- roofs ------------------------------------------------------------------
    def roof(self, at, width, depth, height, ridge=0., inner=0., hip=1., lift=.3, color=rgb('4f7480'), trim=rgb('8a2f22'),
             step=.21, rafters=True, spine=True, wood=rgb('7a3d28')):
        """Swept tile roof. Eaves span width × depth, rising to a ridge (or to an inner rectangle for skirts).
        hip is the share of the slope that has side faces; 0 gives plain gables."""
        a,b,base = width/2, depth/2, np.asarray(at,float)
        fine = min(1,width/2.4)
        def place(s, t, side):
            k = min(1,t/hip) if hip else 1.
            hw = a+(ridge-a)*k if hip else a
            hd = b+(inner-b)*t
            y = height*(.5*t+.5*t*t)
            free = (1-k) if hip else 1-t
            bend = abs(s)**3.4*max(0,free)**1.6 if hip else abs(s)**6*.35*(1-.4*t)
            y += lift*bend
            grow = 1+.055*bend*(hip > 0)
            across, front = (hw,hd) if side in (0,2) else (hd,hw)
            along, reach = s*across*grow, front*grow
            return [v3(along,y,reach),v3(reach,y,-along),v3(-along,y,-reach),v3(-reach,y,along)][side]
        tops = {0:1.,2:1.,1:hip,3:hip}
        for side in range(4):
            top = tops[side]
            if top <= 0:
                continue
            half = a if side in (0,2) else b
            m = (9 if top > .6 else 6) if not self.lean else 5
            out = [v3(0,0,1),v3(1,0,0),v3(0,0,-1),v3(-1,0,0)][side]
            ts,ss = np.linspace(0,top,m), np.linspace(-1,1,11 if self.lean else 17)
            pan = np.array([[place(s,t,side) for s in ss] for t in ts])+base
            run = np.linspace(0,1,m)*np.linalg.norm(pan[0,len(ss)//2]-pan[-1,len(ss)//2])
            span = ss[None]*half
            uv = np.stack(np.broadcast_arrays(span/.42,run[:,None]),2)
            self.grid(pan,color*.62,TILE,uv=uv,out=out*.5+v3(0,1,0))
            # Timber soffit below the tiles.
            self.grid(pan[:4]-v3(0,.075,0),wood*.75,WOOD,out=-v3(0,1,0))
            count = int(round(2*half/step))
            for i in range(count):
                x = (i+.5)*step-count*step/2
                def limit(t):
                    if side in (0,2):
                        return a+(ridge-a)*min(1,t/hip) if hip else a
                    return b+(inner-b)*t
                end = top
                for t in np.linspace(0,top,41):
                    if limit(t) < abs(x)+.01:
                        end = t-top/40; break
                if end < .05:
                    continue
                q = max(3,int(np.ceil((4 if self.lean else 7)*end/top)))
                line = np.array([place(np.clip(x/max(.02,limit(t)),-1,1),t,side) for t in np.linspace(0,end,q)])+base
                self.rib(line,step*.25,color,out)
            # Eave board follows the sweep.
            edge = pan[0]-v3(0,.058,0)
            self.tube(edge,.062*fine,trim,WOOD,n=4,square=True,flat=1.,jitter=.02)
            if rafters:
                inward = -out
                for s in np.linspace(-.93,.93,max(3,int(2*half/(.44 if self.lean else .31)))):
                    p = place(s,0,side)+base-v3(0,.13,0)
                    q = p+inward*min(.62,half*.4)+v3(0,.13,0)
                    self.tube([p+out*-.02,q],.031,wood,WOOD,n=4,square=True)
        if hip:
            for side,s in ((0,1),(0,-1),(2,1),(2,-1)):
                path = np.array([place(s,t,side) for t in np.linspace(hip,0,9)])+base+v3(0,.055*fine,0)
                tip = unit(path[-1]-path[-2])*fine
                path = np.vstack([path,path[-1]+tip*.12+v3(0,.05,0)*fine,path[-1]+tip*.2+v3(0,.14,0)*fine])
                self.tube(path,np.array([.075]*9+[.06,.02])*fine,color*.8,TILE,n=6)
                for k,size in ((6,.052),(7,.045)) if width > 1.5 else ():
                    self.ball(path[k]+v3(0,.105,0),(size*.8,size*1.35,size*.8),rgb('e0a63a'),GOLD,8,5)
        if spine:
            r = ridge if hip else a
            xs = np.linspace(-1,1,13)
            sweep = np.array([(x*(r+.03),height+.085+.11*abs(x)**4*min(1,r),0) for x in xs])+base
            if r > .2:
                self.tube(sweep,.115,color*.75,TILE,n=8,flat=1.25)
                self.tube(sweep+v3(0,.135,0),.042,trim,WOOD,n=6)
                for s in (-1,1):
                    e = base+v3(s*r,height+.2,0)
                    curl = curve([e+v3(s*.02,-.1,0),e+v3(s*.17,.06,0),e+v3(s*.16,.27,0),e+v3(s*.02,.36,0),e+v3(-s*.06,.27,0)],10)
                    self.tube(curl,[.1,.105,.1,.09,.08,.068,.055,.043,.03,.012],rgb('e0a63a'),GOLD,n=7)
            if not hip or hip < 1:
                # Gable boards and the panel behind them.
                t0 = hip or 0.
                for s in (-1,1):
                    line = np.array([place(1,t,0) for t in np.linspace(t0,1,7)])
                    x = s*(r-.12)
                    for z in (1,-1):
                        board = line*v3(0,1,z)+v3(s*(r+.02),-.02,0)+base
                        self.tube(board,.075,trim,WOOD,n=4,square=True)
                    fan = np.array([[(x,p[1],-p[2]*.94),(x,p[1],0),(x,p[1],p[2]*.94)] for p in line])+base
                    self.grid(fan,rgb('b9563a'),WOOD,out=(s,0,0))
                    self.lathe([(0,.03),(.1,.02),(.12,0)],rgb('e0a63a'),GOLD,base+v3(s*(r+.05),height*.72,0),10,(0,0,-90*s))

    def rib(self, line, r, color, out):
        """A half-round run of cover tiles with its end disc at the eave."""
        run = unit(np.gradient(line,axis=0))
        side = unit(np.cross(run,v3(0,1,0)))
        up = np.cross(side,run)
        a = np.array([0,.5,1] if self.lean else [0,.27,.5,.73,1])*pi
        dirs = np.cos(a)[None,:,None]*side[:,None]+np.sin(a)[None,:,None]*up[:,None]
        rows = line[:,None]+dirs*r
        length = np.linspace(0,np.linalg.norm(line[-1]-line[0]),len(line))
        uv = np.stack(np.broadcast_arrays(np.linspace(0,.2,len(a))[None]+rng.uniform(),length[:,None]),2)
        self.grid(rows,color,TILE,uv=uv,out=(0,1,0),jitter=.09)
        k = 5 if self.lean else 8
        disc = np.array([line[0]-run[0]*.012+(cos(t)*side[0]+sin(t)*up[0])*r*1.12 for t in np.arange(k)*tau/k])
        self.add(disc,np.repeat(-run[:1],k,0),np.zeros((k,2)),[tuple(range(k))],color*1.25,TILE)

    # --- plants -----------------------------------------------------------------
    def foliage(self, blobs, count, size, low, high, weight, accent=None, share=0., core=(9,6), spread=.16):
        """Rounded canopy built from opaque leaves that share the shading of the crown."""
        blobs = [(np.asarray(c,float),np.asarray(r,float)) for c,r in blobs]
        area = np.array([r.prod()**(2/3) for _,r in blobs])
        middle = sum(c*w for (c,_),w in zip(blobs,area))/area.sum()
        bottom, top = min(c[1]-r[1] for c,r in blobs), max(c[1]+r[1] for c,r in blobs)
        if core:
            for c,r in blobs:
                self.ball(c,r*.84,low*.8,LEAF,*core,mode=SWAY,weight=weight(c),ao=.6,jitter=.03)
        pts,nor,col,ao,wei = [],[],[],[],[]
        for (c,r),w in zip(blobs,area):
            n = int(count*w/area.sum())
            for i in range(n):
                y = 1-2*(i+.5)/n
                t = i*2.39996+rng.uniform(-.2,.2)
                d = v3(sin(t)*(1-y*y)**.5,y,cos(t)*(1-y*y)**.5)
                p = c+d*r*(1+rng.uniform(-spread,spread*.7))
                if any(np.sum(((p-o)/q)**2) < .72 for o,q in blobs if o is not c):
                    continue
                shade = unit(d/r*r.mean()*.75+unit(p-middle)*.6+v3(0,.12,0))
                face = unit(d+rng.normal(0,.5,3))
                x = unit(np.cross(face,rng.normal(0,1,3)))
                z = np.cross(face,x)
                s = size*rng.uniform(.7,1.25)
                up = np.clip((p[1]-bottom)/(top-bottom),0,1)
                light = np.clip(.15+.85*up*(.65+.35*max(0,d[1]))+rng.uniform(-.16,.16),0,1)
                tint = low+(high-low)*light
                if accent is not None and rng.uniform() < share:
                    tint = accent*rng.uniform(.85,1.1)
                pts += [p-x*s,p+z*s*.52+face*s*.12,p+x*s,p-z*s*.52+face*s*.12]
                nor += [shade]*4
                col += [tint*.86,tint,tint*1.1,tint]
                ao += [.5+.5*up]*4
                wei += [weight(p)]*4
        n = len(pts)//4
        uv = np.tile([(0,0),(.5,.5),(1,0),(.5,-.5)],(n,1))*.45
        faces = [(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)]
        self.add(pts,nor,uv,faces,col,LEAF,SWAY,wei,ao=ao,jitter=0)

    def blossom(self, at, radius, color, petals=5, weight=1., heart=rgb('e8ab3c')):
        """Flat flower facing up."""
        at = np.asarray(at,float)
        for size,paint,n,lift in ((radius,color,petals,0),(radius*.32,heart,1,.006)):
            for k in range(n):
                b = tau*k/n+.3
                d,s = v3(sin(b),.25,cos(b))*size,v3(cos(b),0,-sin(b))*size*(.5 if n > 1 else 1)
                o = at+v3(0,lift,0)
                pts = [o,o+d*.6+s,o+d*1.15,o+d*.6-s] if n > 1 else [o-d,o+s,o+d,o-s]
                self.add(pts,[(0,1,0)]*4,np.zeros((4,2)),[(0,1,2,3)],paint,LEAF,SWAY,weight,ao=1.)

    def blade(self, root, tip, width, low, high, sag=.3, rows=3, weight=1., layer=LEAF, start=0., normal=None):
        """One curved leaf or grass blade."""
        root,tip = np.asarray(root,float),np.asarray(tip,float)
        d = tip-root
        side = unit(np.cross(d,v3(0,1,0))+rng.normal(0,.001,3)+v3(1e-4,0,0))*width
        pts,col,wei = [],[],[]
        for i in range(rows+1):
            t = i/rows
            p = root+d*t+v3(0,sag*np.linalg.norm(d)*4*t*(1-t)*.5,0)
            w = side*(1-t**1.8)
            c = low+(high-low)*t
            if i < rows:
                pts += [p-w,p+w]; col += [c,c]; wei += [start+(weight-start)*t]*2
            else:
                pts.append(p); col.append(c); wei.append(weight)
        faces = [(2*i,2*i+1,2*i+3,2*i+2) for i in range(rows-1)]+[(2*rows-2,2*rows-1,2*rows)]
        nor = np.repeat([normal if normal is not None else unit(v3(0,1,0)+.4*unit(d*v3(1,0,1)+1e-6))],len(pts),0)
        ao = [.45+.55*(i//2)/rows for i in range(len(pts))]
        self.add(pts,nor,np.linspace(0,1,2*len(pts)).reshape(-1,2),faces,col,layer,SWAY,wei,ao=ao)

    # --- output -----------------------------------------------------------------
    def occlude(self, rays=36, reach=1.1):
        """Bake soft contact shade into the colour alpha."""
        points = np.concatenate([p[0] for p in self.parts])
        normals = np.concatenate([p[1] for p in self.parts])
        ao = np.concatenate([p[5] for p in self.parts])
        todo = np.flatnonzero(ao < 0)
        if not self.bake or not len(todo):
            return np.where(ao < 0,1,ao)
        verts, faces = points.tolist(), list(self.faces)
        if self.grounded:
            k = len(verts)
            verts += [(-20,0,-20),(20,0,-20),(20,0,20),(-20,0,20)]
            faces.append([k,k+1,k+2,k+3])
        tree = BVHTree.FromPolygons(verts,faces,all_triangles=False)
        i = np.arange(rays)+.5
        z = 1-i/rays*.96
        t = i*2.39996
        sphere = np.stack([np.sqrt(1-z*z)*np.cos(t),np.sqrt(1-z*z)*np.sin(t),z],1)
        seen = {}
        for k in todo:
            key = (*np.round(points[k],3),*np.round(normals[k],1))
            if key not in seen:
                n = normals[k]
                x = unit(np.cross(n,(0,1,0) if abs(n[1]) < .9 else (1,0,0)))
                dirs = sphere[:,:1]*x+sphere[:,1:2]*np.cross(n,x)+sphere[:,2:]*n
                o = Vector(points[k]+n*.012)
                blocked = 0.
                for d,w in zip(dirs.tolist(),z):
                    hit = tree.ray_cast(o,d,reach)[3]
                    if hit is not None:
                        blocked += w*(1-(hit/reach)**1.5)
                seen[key] = 1-blocked/z.sum()
            ao[k] = .22+.78*seen[key]**.85
        return ao

    def finish(self, material, collection):
        ao = self.occlude()
        points = np.concatenate([p[0] for p in self.parts])
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([(x,-z,y) for x,y,z in points.tolist()],[],self.faces)
        loops = np.empty(len(mesh.loops),dtype=np.int32)
        mesh.loops.foreach_get('vertex_index',loops)
        for title,index in (('UVMap',2),('Wind',3)):
            data = np.concatenate([p[index] for p in self.parts])
            if index == 3:
                data = np.stack([data[:,0],1-data[:,1]],1)  # glTF flips V
            mesh.uv_layers.new(name=title).data.foreach_set('uv',data[loops].astype(np.float32).ravel())
        paint = np.concatenate([np.concatenate([p[4] for p in self.parts]),ao[:,None]],1)
        attribute = mesh.color_attributes.new('Color','FLOAT_COLOR','POINT')
        attribute.data.foreach_set('color',paint.astype(np.float32).ravel())
        mesh.color_attributes.active_color = attribute
        normals = np.concatenate([p[1] for p in self.parts])
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
        mesh.normals_split_custom_set_from_vertices([(x,-z,y) for x,y,z in normals.tolist()])
        mesh.materials.append(material)
        obj = bpy.data.objects.new(self.name,mesh)
        collection.objects.link(obj)
        print(f'{self.name:14s} {sum(len(f)-2 for f in self.faces):6d} triangles {self.count:6d} points')
        return obj


# --- painted surfaces ---------------------------------------------------------------
def noise(size, scale, power=1.6, seed=0):
    """Seamless cloud noise in 0..1."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(size)*size
    k = np.hypot(*np.meshgrid(f,f))
    spectrum = np.where(k > 0,1/np.maximum(k,scale)**power,0)*np.exp(-(k/(size*.35))**4)
    x = np.fft.ifft2(np.fft.fft2(r.normal(size=(size,size)))*spectrum).real
    x = (x-x.mean())/x.std()
    return np.clip(.5+x*.2,0,1)


def cells(size, count, seed=0):
    """Seamless Worley pattern: nearest, second-nearest distance and cell id."""
    r = np.random.default_rng(seed)
    g = np.linspace(0,1,size,endpoint=False)
    x,y = np.meshgrid(g,g)
    best, second, index = np.full(x.shape,9.), np.full(x.shape,9.), np.zeros(x.shape,int)
    for i,(cx,cy) in enumerate(r.uniform(0,1,(count,2))):
        dx,dy = np.abs(x-cx),np.abs(y-cy)
        d = np.hypot(np.minimum(dx,1-dx),np.minimum(dy,1-dy))
        nearer = d < best
        second = np.where(nearer,best,np.minimum(second,d))
        index = np.where(nearer,i,index)
        best = np.where(nearer,d,best)
    s = count**.5
    return best*s, second*s, index


def surfaces(size=512):
    """Paint twelve tiling layers with matching relief. V grows along the grain."""
    g = np.linspace(0,1,size,endpoint=False)
    u,v = np.meshgrid(g,g)
    big,mid,fine = noise(size,3,seed=1),noise(size,9,1.3,2),noise(size,40,1.,3)
    paint = np.ones((12,size,size,3))
    relief = np.zeros((12,size,size))
    tone = lambda value: np.repeat(value[...,None],3,2)
    # Plaster: trowel sweeps, faint stains.
    relief[PLASTER] = .5*mid+.25*fine
    paint[PLASTER] = tone(.84+.2*big+.05*mid)*np.array([1,.99,.97])
    # Timber: long grain with a few knots.
    grain = .5+.5*np.sin(tau*(14*u+np.interp(noise(size,2,2.2,4),[0,1],[-1.4,1.4])))
    thread = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(5).normal(size=(size,size)))*np.exp(-(np.fft.fftfreq(size)[:,None]*size/3)**2-(np.fft.fftfreq(size)[None]*size/90)**2)))
    thread = np.clip(.5+thread/thread.std()*.2,0,1)
    relief[WOOD] = .35*grain+.8*thread
    paint[WOOD] = tone(.7+.12*grain+.3*thread)*(1+.05*(big[...,None]-.5)*np.array([1,.3,-1]))
    # Stone: chipped, mottled.
    d1,d2,cell = cells(size,46,6)
    shade = np.random.default_rng(7).uniform(0,1,46)[cell]
    relief[STONE] = .9*mid+.5*fine+.2*shade
    paint[STONE] = tone(.78+.22*mid+.08*(fine-.5)+.05*shade)*(1+.07*(big[...,None]-.5)*np.array([1,.2,-1]))
    # Coursed blocks: 4 rows, 2 per row.
    row = np.floor(v*4)
    x = (u*2+.5*(row%2))%1
    y = (v*4)%1
    rim = np.minimum(np.minimum(x,1-x)*2,np.minimum(y,1-y))+.03*(mid-.5)
    joint = np.clip((rim-.02)/.06,0,1)
    block = np.random.default_rng(8).uniform(0,1,(4,2))[row.astype(int),(np.floor(u*2+.5*(row%2))%2).astype(int)]
    relief[BRICK] = 1.5*joint+.7*mid+.25*fine
    paint[BRICK] = tone((.52+.48*joint)*(.84+.16*block+.12*(mid-.5)))*(1+.08*(block[...,None]-.5)*np.array([1,.1,-1]))
    # Roof tile: overlapping courses along the slope, four per metre.
    course = (v*4)%1
    lip = np.exp(-((course-.06)/.05)**2)
    relief[TILE] = 1.1*(1-course)+.3*mid
    paint[TILE] = tone((1-.42*lip)*(.8+.22*big+.14*(mid-.5)))*(1+.12*(mid[...,None]-.5)*np.array([.3,.6,1]))
    # Woven silk.
    weave = np.sin(u*tau*64)*np.sin(v*tau*64)
    relief[CLOTH] = .12*weave
    paint[CLOTH] = tone(.94+.025*weave+.08*(big-.5))
    paint[LEAF] = tone(.9+.14*(mid-.5))
    relief[LEAF] = .1*mid
    relief[GOLD] = .22*mid
    paint[GOLD] = tone(.9+.16*(mid-.5))
    # Meadow: soft tufts painted in strokes.
    stroke = np.zeros((size,size))
    r = np.random.default_rng(9)
    for _ in range(5200):
        cx,cy,h = r.integers(0,size),r.integers(0,size),r.integers(8,24)
        lean,b = r.uniform(-.5,.5),r.uniform(.3,1)
        for k in range(h):
            for w in range(1+(k < h*.6)):
                stroke[(cy-k)%size,(cx+w+int(lean*k))%size] = b*(.4+.6*k/h)
    relief[GRASS] = stroke
    paint[GRASS] = tone(.72+.2*stroke+.14*big)*(1+.16*(mid[...,None]-.5)*np.array([.9,.1,-.6]))
    # Packed earth with grit.
    d1,d2,cell = cells(size,190,10)
    grit = np.clip(1-d1*2.4,0,1)*(np.random.default_rng(11).uniform(0,1,190)[cell] > .55)
    relief[DIRT] = .8*mid+1.1*grit+.3*fine
    paint[DIRT] = tone(.76+.22*mid+.16*grit+.06*(fine-.5))
    # Bark: plates split along the trunk.
    stretch = np.interp(noise(size,3,1.7,12),[0,1],[-.8,.8])
    split = np.abs(((u*7+stretch+.2*np.sin(v*tau*2))%1)-.5)*2
    relief[BARK] = 1.4*np.clip(split*1.8,0,1)+.6*thread
    paint[BARK] = tone(.5+.35*np.clip(split*1.8,0,1)+.25*thread)
    # Plaited straw.
    s1,s2 = np.sin(u*tau*16),np.sin(v*tau*16)
    plait = np.where(np.sign(s1*s2) > 0,np.abs(s1),np.abs(s2))
    relief[STRAW] = 1.1*plait
    paint[STRAW] = tone(.58+.42*plait)
    strength = np.array([1.1,1.6,1.7,1.6,1.7,.5,.4,.6,.9,1.5,1.9,1.3])
    normal = np.zeros((12,size,size,3))
    for i,h in enumerate(relief):
        dx,dy = (np.roll(h,-1,1)-np.roll(h,1,1)),(np.roll(h,-1,0)-np.roll(h,1,0))
        n = unit(np.stack([-dx*strength[i]*2.2,dy*strength[i]*2.2,np.ones_like(h)],2))
        normal[i] = n*.5+.5
    OUT.mkdir(parents=True,exist_ok=True)
    def save(stack, name, columns):
        rows = -(-len(stack)//columns)
        side = stack.shape[1]
        sheet = np.ones((rows*side,columns*side,4),dtype=np.float32)
        for i,tile in enumerate(np.clip(stack,0,1)):
            r,c = divmod(i,columns)
            sheet[r*side:(r+1)*side,c*side:(c+1)*side,:3] = tile
        image = bpy.data.images.new(name,columns*side,rows*side,alpha=False)
        image.colorspace_settings.name = 'Non-Color'
        image.pixels.foreach_set(sheet[::-1].ravel())
        image.filepath_raw,image.file_format = str(OUT/f'{name}.png'),'PNG'
        image.save()
        return image
    grey = np.stack([noise(256,3,1.7,20),noise(256,5,1.5,21),noise(256,12,1.2,22)],2)
    save(grey[None],'noise',1)
    save(normal,'surfaces_normal',4)
    return save(paint,'surfaces',4)


def material(image):
    """Preview material for the .blend file. The game uses scenery.gdshader."""
    mat = bpy.data.materials.new('Scenery')
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = .85
    tint = tree.nodes.new('ShaderNodeVertexColor')
    tint.layer_name = 'Color'
    tree.links.new(tint.outputs['Color'],bsdf.inputs['Base Color'])
    return mat
