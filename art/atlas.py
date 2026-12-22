"""Procedural UV atlas for the general. Coordinates in the embroidery panel run bottom up."""
from math import cos, sin, pi

import bpy
import numpy as np

JADE, SILK, DARK, GOLD, LIGHT, BRONZE, RED, BLACK = range(8)
SKIN, BLUSH, INK, HAIR, PEARL, STEEL, GEM, BROWN = range(8, 16)
DRAGON, SCALES, BROCADE, LEATHER = range(16, 20)
SWATCHES = [
    ('032419','20683a'), ('082b1e','277343'), ('092128','365553'),
    ('704012','efb94b'), ('b07423','ffe19b'), ('522c17','bb7436'),
    ('6c0f17','e0382a'), ('0b0a12','211d25'), ('b63525','f25942'),
    ('77201b','c53729'), ('080812','24232b'), ('0c0c14','332e38'),
    ('acaeac','fff3dc'), ('606b73','f1f3f7'), ('006035','43cb76'),
    ('1b1014','613929'),
]


def uv(color, u, v):
    if color == DRAGON:
        return (.008 + .484*u, .508 + .484*v)
    if color == SCALES:
        return (.505 + .49*u, .506 + .238*v)
    if color in (BROCADE, LEATHER):
        return (.506 + .488*u, (.755 if color == BROCADE else .88) + .114*v)
    return ((color % 4 + .06 + .88*u)/4, (color//4 + .08 + .84*v)/8)


def rgb(value):
    return np.array(list(bytes.fromhex(value)), dtype=float)


def stroke(tile, points, width, color):
    """Rasterise a variable-width stroke in the local UV island."""
    if isinstance(width, (int,float)):
        width = [width] * len(points)
    for (x,y),(xx,yy),a,b in zip(points, points[1:], width, width[1:]):
        pad = max(a,b)+2
        i, j = max(0,int(min(x,xx)-pad)), max(0,int(min(y,yy)-pad))
        patch = tile[j:int(max(y,yy)+pad), i:int(max(x,xx)+pad)]
        v,u = np.indices(patch.shape[:2])
        dx,dy = xx-x,yy-y
        t = np.clip(((u+i-x)*dx + (v+j-y)*dy)/max(.01,dx*dx+dy*dy),0,1)
        dist = np.hypot(u+i-x-t*dx, v+j-y-t*dy)
        alpha = np.clip(a + (b-a)*t + .5 - dist, 0, 1)[...,None]
        patch += (rgb(color)-patch)*alpha


def gold(tile, path, widths):
    if isinstance(widths, (int, float)):
        widths = [widths]*len(path)
    stroke(tile, path, [w+1.9 for w in widths], '643115')
    stroke(tile, path, widths, 'e7a438')
    stroke(tile, [(x,y+.34*w) for (x,y),w in zip(path,widths)],
           [w*.55 for w in widths], 'ffdb75')


def embroidery(panel):
    # Coiled dragon with a horned profile, a scaled back and four clawed legs.
    curve = [(225,399),(270,413),(336,399),(391,366),(410,324),(390,277),
             (326,251),(251,247),(186,258),(123,245),(90,210),(89,168),
             (131,131),(215,111),(306,115),(370,140),(410,180),(429,215)]
    widths = [18,21,26,31,36,37,37,36,33,31,29,26,23,18,13,9,5,1]
    for x,y,s in [(121,361,1),(367,220,-1),(64,80,1),(409,449,-1)]:
        gold(panel,[(x+s*a,y+b) for a,b in [(-43,-7),(-18,-8),(-12,7),(0,15),
                    (14,11),(19,0),(10,-4),(5,3)]],[1,4,5,6,6,6,4,1])
    gold(panel,curve,widths)
    stroke(panel, [(x,y-.53*r) for (x,y),r in zip(curve,widths)],
           [max(1,r*.16) for r in widths], '9c581c')
    # Arcs follow the tangent of the body rather than an axis-aligned stamp.
    for i, (a,b) in enumerate(zip(curve,curve[1:])):
        delta = np.subtract(b,a)
        length = np.linalg.norm(delta)
        tangent = delta / length
        normal = np.array([-tangent[1],tangent[0]])
        for d in np.arange(0,length,14):
            center = np.array(a) + tangent*d
            width = widths[i] + d/length*(widths[i+1]-widths[i])
            for j in [-.48,0,.48]:
                arc = [center + (j+.23*t)*width*normal + (1-t*t)*6*tangent for t in [-1,-.5,0,.5,1]]
                stroke(panel, arc, 1.55, '99551a')
    for x,y,s in [(357,330,-1),(383,310,1),(161,238,1),(132,149,-1)]:
        gold(panel,[(x,y),(x+s*24,y-19),(x+s*46,y+3),(x+s*72,y+6)],[10,10,7,4])
        for angle in [-1,0,1]:
            gold(panel,[(x+s*66,y+5),(x+s*80,y+angle*13+7),
                        (x+s*92,y+angle*18+3)],[4,3,1])
    for dy in [-28,-7,18,39]:
        gold(panel,[(219,407),(266,415+dy),(311,430+dy),(340,451+dy)],[12,10,7,1])
    gold(panel,[(248,414),(218,434),(203,467),(223,490)],[8,8,6,1])
    gold(panel,[(217,421),(208,443),(173,459),(153,484)],[9,7,4,1])
    gold(panel,[(245,408),(208,413),(187,404),(155,403),(139,412)],[20,24,13,11,6])
    gold(panel,[(237,402),(216,382),(178,371),(148,377)],[10,10,7,1])
    stroke(panel,[(223,420),(203,413),(195,415)],[1,6,1],'2c1a13')
    stroke(panel,[(206,414),(207,414)],2,'fff6cc')
    gold(panel,[(166,397),(132,388),(94,410),(57,408),(28,426)],[3,4,3,2,1])
    gold(panel,[(247,388),(257,364),(239,337),(220,332),(203,318)],[9,8,6,4,1])
    for i in range(3):
        gold(panel,[(398,167),(438+i*10,186),(438+i*12,218),(458+i*12,245)],
             [6,6,4,1])


def paint():
    atlas = np.ones((1024,1024,4), dtype=np.float32)
    cells = atlas[:,:,:3]
    v,u = np.indices((128,256), dtype=float)
    for i,(low,high) in enumerate(SWATCHES):
        t = (v/127)**.72
        if i in (GOLD,LIGHT,BRONZE,STEEL,GEM):
            t += .33*np.exp(-((v-89)/10)**2) - .28*np.exp(-((v-48)/12)**2)
        if i in (INK,HAIR):
            t += .12*np.sin(u*.65+v*.08) + .08*np.sin(u*.98-v*.09)
        if i in (JADE,SILK):
            t += .08*np.sin(u*.62+v*1.4)*np.cos(u*.69-v)
            t += .104*np.sin(6*pi*u/256+v*.022)
        if i==SKIN:
            t = .29 + .53*np.sin((v/127)*pi*.82)
        if i==BROWN:
            t *= .71
        x,y = i%4*256,i//4*128
        cells[y:y+128,x:x+256] = rgb(low) + (rgb(high)-rgb(low))*t[:,:,None]

    y,x = np.indices((512,512))
    cells[512:,:512] = rgb('104637') + (8*np.sin(x/512*pi)+4*np.cos(y/81))[:,:,None]
    embroidery(cells[512:,:512])
    # Overlapping, rounded lamellar plates. One UV panel contains ten columns.
    y,x = np.indices((256,512))
    col = (x%51.2)/51.2-.5
    row = (y+11-21*col*col)%64
    face = .11 + .49*(1-4*col*col) + .25*np.cos((row-17)/16)
    scales = rgb('0d1d23')+face[:,:,None]*rgb('33474a')
    scales[(row<3) | (abs(col)>.474)] = rgb('101b1b')
    scales[(row>=3) & (row<5)] = rgb('a37b3f')
    scales[(row>=5) & (row<7)] = rgb('687062')
    scales[(row>48)] *= .68
    cells[512:768,512:] = scales
    for i, base in enumerate(['10552e','442526']):
        tile = cells[768+i*128:896+i*128,512:]
        tile[:] = rgb(base)
        for at in [85,249,413]:
            path = [(at+x,62+y) for x,y in [(-94,-10),(-58,-12),(-42,20),(-20,33),
                    (9,35),(30,20),(31,-4),(15,-14),(0,-9),(0,4),(14,8)]]
            gold(tile,path,[1,4,7,8,9,10,9,8,6,5,1])
            gold(tile,[(at-35,67),(at+5,26),(at+44,26),(at+76,64),(at+98,76)],[1,6,7,4,1])
    # Subtle thread and hammered-metal grain. Keep colour stable across builds.
    cells += np.random.default_rng(524).normal(0,2.25,(1024,1024,1))
    cells[:] = np.clip(cells/255.,0,1)
    image = bpy.data.images.new('JadeAndGold', width=1024, height=1024, alpha=False)
    image.pixels.foreach_set(atlas.ravel())
    image.update()
    image.pack()
    materials = []
    for name, roughness, metallic in [('Silk',.8,0.), ('ChasedGold',.46,.41)]:
        mat = bpy.data.materials.new(name)
        if bpy.app.version < (5,0,0):
            mat.use_nodes = True
        mat.use_backface_culling = False
        tree = mat.node_tree
        bsdf = tree.nodes.get('Principled BSDF')
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        tex = tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        tex.location.x = -500
        tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        materials.append(mat)
    return materials
