"""The mahal: one continuous 3D palace set, built procedurally in Blender (bpy).

Axes: +X along the corridor, +Y into the wall, +Z up. Metres.
  y=-6.0 entrance wall + carved doors | y=-2.6 colonnade | y=0 niche wall, one niche per saree
Objects nearer the camera than the models live in collection FG, the rest in BG, so the
original saree photographs can be composited between the two at full resolution.
"""
import bpy, math, os, random
from math import sin, cos, pi
from mathutils import Vector, Matrix

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TEX = os.path.join(ROOT, 'assets/textures')
BAY = 2.3
NAMES = ['01-bottle-green', '02-deep-purple', '03-wine-maroon', '04-peacock-blue',
         '05-lime-green', '06-mustard-yellow', '07-lavender', '08-deep-teal']
PX = 1.68 / 1373          # metres per source pixel (head 135px -> hem 1508px)
HEM, CX = 1508, 530       # hem baseline and body centre in the source photos
CARD_Y = -0.38
random.seed(4)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    for n in ('BG', 'FG'):
        s.collection.children.link(bpy.data.collections.new(n))
    return s


# ---------------------------------------------------------------- materials
class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')
        s.pos = s.n('ShaderNodeTexCoord').outputs['Object']

    def n(s, kind, _in=None, **kw):
        x = s.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(x, k, v)
        for k, v in (_in or {}).items():
            s.set(x.inputs[k], v)
        return x

    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, sock)
        else:
            sock.default_value = v

    def math(s, op, a, b=0.0):
        return s.n('ShaderNodeMath', {0: a, 1: b}, operation=op).outputs[0]

    def noise(s, scale, detail=4, rough=.55, vec=None, dist=0):
        return s.n('ShaderNodeTexNoise', {'Vector': vec or s.pos, 'Scale': scale, 'Detail': detail,
                                          'Roughness': rough, 'Distortion': dist}).outputs[0]

    def ramp(s, f, stops):
        r = s.n('ShaderNodeValToRGB', {0: f})
        e = r.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for x, (p, c) in zip(e, stops):
            x.position = p
            x.color = (*c, 1) if len(c) == 3 else c
        return r.outputs[0]

    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMixRGB', {0: f}, blend_type=mode)
        s.set(x.inputs[1], a if isinstance(a, bpy.types.NodeSocket) else (*a, 1))
        s.set(x.inputs[2], b if isinstance(b, bpy.types.NodeSocket) else (*b, 1))
        return x.outputs[0]

    def img(s, name, scale, vec=None, off=(0, 0, 0)):
        mp = s.n('ShaderNodeMapping', {'Vector': vec or s.pos, 'Scale': (scale,) * 3, 'Location': off})
        i = s.n('ShaderNodeTexImage', {'Vector': mp.outputs[0]}, projection='BOX', projection_blend=.1)
        i.image = bpy.data.images.load(f'{TEX}/{name}.png', check_existing=True)
        i.image.colorspace_settings.name = 'Non-Color'
        return i.outputs[0]

    def bump(s, h, dist, strength=1.0, prev=None):
        b = s.n('ShaderNodeBump', {'Height': h, 'Distance': dist, 'Strength': strength})
        if prev:
            s.t.links.new(prev, b.inputs['Normal'])
        return b.outputs[0]

    def done(s, **kw):
        for k, v in kw.items():
            s.set(s.b.inputs[k.replace('_', ' ')], v)
        return s.m


def stone(name, base, carve=None, scale=3., depth=.012, joints=False, rough=.72, off=(0, 0, 0)):
    m = Mat(name)
    dark = (base[0] * .70, base[1] * .64, base[2] * .58)
    lite = tuple(min(1, c * 1.13) for c in base)
    c = m.ramp(m.img('stone_tone', .55), [(.0, dark), (.5, base), (.9, lite)])
    hb = m.img('stone_bump', .9)
    n = m.bump(hb, .007, .8)
    if joints:
        sw = m.n('ShaderNodeSeparateXYZ', {0: m.pos}).outputs
        v = m.n('ShaderNodeCombineXYZ', {0: m.math('ADD', sw[0], sw[1]), 1: sw[2]}).outputs[0]
        k = m.n('ShaderNodeTexBrick', {'Vector': v, 'Scale': 1., 'Mortar Size': .0028, 'Mortar Smooth': .4,
                                       'Brick Width': .92, 'Row Height': .46})
        f = k.outputs['Fac']
        c = m.mix(m.math('MULTIPLY', f, .5), c, tuple(x * .42 for x in base))
        n = m.bump(f, -.005, 1, n)
    if carve:
        h = m.img(carve, scale, off=off)
        c = m.mix(1, c, m.ramp(h, [(.0, (.60, .51, .43)), (.3, (.93, .91, .88)), (1, (1.0,) * 3)]), 'MULTIPLY')
        n = m.bump(h, depth, 1, n)
    return m.done(Base_Color=c, Roughness=rough, Normal=n)


def wood(name, carve=None, scale=2., depth=.014, off=(0, 0, 0), horiz=False):
    m = Mat(name)
    v = m.n('ShaderNodeMapping', {'Vector': m.pos, 'Rotation': (0, pi / 2 if horiz else 0, 0)}).outputs[0]
    g = m.img('wood_grain', 1.1, v)
    c = m.ramp(g, [(.2, (.040, .015, .007)), (.5, (.120, .046, .019)), (.8, (.235, .100, .042))])
    n = m.bump(g, .004, .7)
    if carve:
        h = m.img(carve, scale, off=off)
        c = m.mix(1, c, m.ramp(h, [(0, (.34, .28, .24)), (.35, (.95,) * 3), (1, (1.4, 1.28, 1.1))]), 'MULTIPLY')
        n = m.bump(h, depth, 1, n)
    return m.done(Base_Color=c, Roughness=m.ramp(g, [(.3, (.50,) * 3), (.7, (.34,) * 3)]), Normal=n,
                  Coat_Weight=.15, Coat_Roughness=.3)


def brass():
    m = Mat('brass')
    f = m.noise(9, 5, .6)
    c = m.ramp(f, [(.3, (.34, .19, .06)), (.55, (.68, .44, .16)), (.8, (.82, .58, .25))])
    return m.done(Base_Color=c, Metallic=1., Roughness=m.ramp(f, [(.3, (.42,) * 3), (.7, (.2,) * 3)]),
                  Normal=m.bump(m.noise(60, 3), .001, .4))


def marble():
    m = Mat('marble')
    s = m.n('ShaderNodeSeparateXYZ', {0: m.pos}).outputs
    sp = m.n('ShaderNodeSeparateColor', {0: m.n('ShaderNodeRGB').outputs[0]})
    i = m.n('ShaderNodeTexImage', {'Vector': m.n('ShaderNodeMapping', {'Vector': m.pos, 'Scale': (.42, .42, .42)}).outputs[0]})
    i.image = bpy.data.images.load(f'{TEX}/marble.png'); i.image.colorspace_settings.name = 'Non-Color'
    m.t.links.new(i.outputs[0], sp.inputs[0]); w, vein, hz = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    c = m.ramp(w, [(.25, (.43, .33, .235)), (.5, (.56, .45, .34)), (.75, (.66, .555, .44))])
    c = m.mix(m.math('MULTIPLY', vein, .55), c, (.90, .83, .74))
    # slab joints every .9 m, plus a dark inlay line running the length of the corridor
    def grid(x, p, wd):
        return m.math('LESS_THAN', m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('DIVIDE', x, p)), .5)), wd)
    j = m.math('MAXIMUM', grid(s[0], BAY / 2, .0016), grid(m.math('ADD', s[1], .2), 1.15, .0016))
    c = m.mix(m.math('MULTIPLY', j, .6), c, (.2, .13, .08))
    for y0, hw in ((-1.55, .035), (-1.45, .008), (-1.65, .008)):
        b = m.math('LESS_THAN', m.math('ABSOLUTE', m.math('SUBTRACT', s[1], y0)), hw)
        c = m.mix(b, c, (.16, .065, .035))
    return m.done(Base_Color=c, Roughness=m.ramp(w, [(.3, (.055,) * 3), (.7, (.10,) * 3)]), Specular_IOR_Level=.5,
                  Normal=m.bump(hz, .002, .25))


def fabric():
    m = Mat('ivory')
    c = (.78, .715, .61, 1)
    return m.done(Base_Color=c, Roughness=.85, Sheen_Weight=.25, Transmission_Weight=0., Subsurface_Weight=.0)


def glow(name, col, e):
    m = Mat(name)
    return m.done(Base_Color=(0, 0, 0, 1), Emission_Color=(*col, 1), Emission_Strength=e)


# ---------------------------------------------------------------- geometry
def link(o, coll, mat=None):
    bpy.data.collections[coll].objects.link(o)
    if mat:
        o.data.materials.clear()
        o.data.materials.append(mat)
    return o


def mesh(name, vs, fs, coll, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me), coll, mat)


def copy(o, coll, loc=None, rot=None, scale=None):
    c = o.copy()
    bpy.data.collections[coll].objects.link(c)
    if loc is not None: c.location = loc
    if rot is not None: c.rotation_euler = rot
    if scale is not None: c.scale = scale if hasattr(scale, '__len__') else (scale,) * 3
    return c


def box(x0, x1, y0, y1, z0, z1, coll, mat, bev=.006):
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    o = mesh('box', vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], coll, mat, False)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2
    return o


def shape(splines, y, depth, coll, mat, bev=.006):
    """Filled 2D outline (x,z) with holes, extruded along Y; y = front face."""
    cu = bpy.data.curves.new('shape', 'CURVE')
    cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.offset = -bev
    for pts in splines:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for p, (a, b) in zip(sp.points, pts): p.co = (a, b, 0, 1)
    o = link(bpy.data.objects.new('shape', cu), coll, mat)
    o.matrix_world = Matrix.Translation((0, y + depth / 2, 0)) @ Matrix.Rotation(pi / 2, 4, 'X')
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
    bpy.data.objects.remove(o)
    return link(bpy.data.objects.new('shape', me), coll, mat)


def wall(x0, x1, z0, z1, a):
    """Rect with an arch that is open at the bottom: one clean outline."""
    k = [p for p in a if p[1] > z0 + 1e-4]
    r = k[0][0], k[-1][0]
    return [(x1, z0), (x1, z1), (x0, z1), (x0, z0), (r[1], z0)] + k[::-1] + [(r[0], z0)]


def band(a, b, z0=0.):
    """Strip between two nested arches, feet closed."""
    f = lambda q: [(q[0][0] if q[0][1] <= z0 else [p for p in q if p[1] > z0][0][0], z0)] + [p for p in q if p[1] > z0 + 1e-4] + [([p for p in q if p[1] > z0][-1][0], z0)]
    return f(a) + f(b)[::-1]


def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def arch(cx, w, hs, r, cusps=9, amp=.045, off=0., z0=0., sub=14):
    """Cusped Mughal arch outline, offset outward by off."""
    n = cusps * sub
    half = []
    for i in range(n + 1):
        t = i / n; th = t * pi / 2
        x, z = (w / 2) * cos(th) ** .82, r * sin(th) ** 1.05
        x = (w / 2) * max(cos(th), 0) ** .82
        z += .16 * r * math.exp(-(x / (.13 * w)) ** 2)
        s = abs(sin(t * pi * (cusps / 2))) * amp
        half.append((x + (s + off) * cos(th), hs + z + (s + off) * sin(th)))
    pts = [(cx + w / 2 + off, z0)] + [(cx + a, b) for a, b in half]
    return pts + [(2 * cx - a, b) for a, b in reversed(pts[:-1])]


def lathe(name, prof, coll, mat, seg=72, flute=None):
    """prof: [(r,z)], flute(z)->(count,depth)."""
    vs, fs = [], []
    for r, z in prof:
        n, d = flute(z) if flute else (0, 0)
        for i in range(seg):
            a = 2 * pi * i / seg
            k = 1 - d * (1 - abs(cos(n * a / 2)) ** .7) if d else 1
            vs.append((r * k * cos(a), r * k * sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    fs.append(tuple(range(seg))[::-1]); fs.append(tuple(range(len(vs) - seg, len(vs))))
    return mesh(name, vs, fs, coll, mat)


def smooth_prof(keys, n=10):
    out = []
    for (r0, z0), (r1, z1) in zip(keys, keys[1:]):
        m = n if abs(r1 - r0) > .002 else 2
        for i in range(m):
            t = i / m; s = t * t * (3 - 2 * t); out.append((r0 + (r1 - r0) * s, z0 + (z1 - z0) * t))
    return out + [keys[-1]]


def petal(mat, w=.05, h=.09, bulge=.022):
    vs, fs, n, m = [], [], 10, 12
    for j in range(m + 1):
        t = j / m; hw = w / 2 * (sin(pi * min(1, t * .62 + .38)) ** .7) if t < 1 else 0
        for i in range(n + 1):
            s = i / n * 2 - 1
            vs.append((s * hw, -bulge * (1 - s * s * .8) * (.35 + .65 * sin(pi * min(t * .9 + .1, 1))) - .3 * bulge * t * t, t * h))
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    o = mesh('petal', vs, fs, 'BG', mat); o.hide_render = True
    return o


def joined(objs, coll):
    """Bake a list of petals etc. into a single mesh for cheap instancing."""
    import bmesh
    bm = bmesh.new()
    for src, M in objs:
        t = src.data.copy(); t.transform(M); bm.from_mesh(t); bpy.data.meshes.remove(t)
    me = bpy.data.meshes.new('join'); bm.to_mesh(me); bm.free()
    me.materials.append(objs[0][0].data.materials[0])
    return link(bpy.data.objects.new('join', me), coll)


def build(s, bays=8, kind='corridor', cards=None):
    from mathutils import Matrix as Mx
    SAND = (.63, .405, .235)
    IV = (.74, .59, .435)
    M = dict(
        wall=stone('wall', IV, joints=True), plain=stone('plain', SAND),
        carved=stone('carved', SAND, 'jaal', 2.6, .016), fine=stone('fine', IV, 'jaal', 5.2, .009),
        band=stone('band', SAND, 'border', 5., .012), pill=stone('pill', IV, 'jaal', 7.5, .006),
        wood=wood('wood'), woodc=wood('woodc', 'jaal', 4.4, .012), woodb=wood('woodb', 'border', 9, .01),
        brass=brass(), marble=marble(), ivory=fabric(), flame=glow('flame', (1, .55, .18), 26),
        jali=stone('jali', (.24, .12, .058)), back=stone('back', (.72, .53, .36)), rose=None)
    r = Mat('rose'); M['rose'] = r.done(Base_Color=r.ramp(r.noise(60), [(.3, (.10, .002, .008)), (.7, (.36, .01, .03))]), Roughness=.6)
    pw = petal(M['plain']); pi_ = petal(M['pill'] if 0 else stone('petal', IV))
    pb = petal(M['brass'], .03, .05, .012); pd = petal(M['wood'], .05, .085, .02)

    def ring(p, n, rad, z, tilt=.25, sc=1., flip=False):
        return [(p, Mx.Rotation(2 * pi * i / n, 4, 'Z') @ Mx.Translation((0, -rad, z)) @ Mx.Rotation((pi if flip else 0) + (tilt if not flip else -tilt), 4, 'X') @ Mx.Scale(sc, 4)) for i in range(n)]

    def rosette(p, n, r0, sc=1., layers=2):  # flat flower facing -Y, centred on origin
        L = []
        for k in range(layers):
            for i in range(n):
                L.append((p, Mx.Translation((0, -.006 * k, 0)) @ Mx.Rotation(2 * pi * (i + .5 * k) / n, 4, 'Y') @ Mx.Translation((0, 0, r0 * (1 - .45 * k))) @ Mx.Scale(sc * (1 - .3 * k), 4)))
        return L

    X0, X1 = -BAY * 1.5, BAY * (bays - .5) + BAY
    # ---- floors, ceiling, shell
    if kind == 'corridor':
        box(X0 - 3, X1, -6.3, 1.6, -.12, 0, 'BG', M['marble'], 0)
        box(X0 - 3, X1, -16, -6.3, -.2, -.02, 'BG', stone('court', SAND, joints=False), 0)
        box(X0, X1, -6.2, 1.4, 4.7, 4.9, 'BG', M['plain'], 0)
        for i in range(-1, bays + 1):
            box((i + .5) * BAY - .12, (i + .5) * BAY + .12, -6, 0, 4.42, 4.7, 'BG', M['band'])
        box(X0 - .2, X0, -6, 1.5, 0, 4.9, 'BG', M['wall'], 0); box(X1, X1 + .2, -6, 1.5, 0, 4.9, 'BG', M['wall'], 0)
        box(X0, X1, 1.15, 1.4, 0, 4.9, 'BG', M['back'], 0)

    # ---- shared ornament
    ros = joined(rosette(pw, 12, .015, .85), 'BG'); ros.hide_render = True
    friezeP = joined([(pw, Mx.Translation((-BAY / 2 + BAY * (i + .5) / 30, 0, 0)) @ Mx.Rotation(.3, 4, 'X') @ Mx.Scale(1.35, 4)) for i in range(30)], 'BG'); friezeP.hide_render = True

    def prof_pillar(R, H):
        return smooth_prof([(R * 1.42, .30), (R * 1.5, .34), (R * 1.5, .37), (R * 1.18, .41), (R * 1.12, .44), (R * 1.34, .52), (R * 1.3, .60), (R * .98, .72), (R * 1.08, .745), (R * 1.08, .775), (R * .96, .80),
                            (R * .84, H - .62), (R * .96, H - .60), (R * .96, H - .565), (R * .82, H - .54), (R * .9, H - .44), (R * 1.24, H - .33), (R * 1.3, H - .28), (R * 1.1, H - .25), (R * 1.45, H - .16), (R * 1.5, H - .12), (R * 1.5, H - .1)], 9)

    def pillar(R, H, coll):
        fl = lambda z: (12, .13) if .8 < z < H - .62 else (0, 0)
        keys = prof_pillar(R, H)
        # subdivide shaft so the flutes start cleanly
        p = lathe('pillar', keys, coll, M['pill'], 120, fl)
        orn = joined(ring(pi_, 14, R * 1.13, .43, -.25, 1.5) + ring(pi_, 14, R * 1.0, H - .42, .5, 1.5) + ring(pi_, 16, R * .97, .80, -.05, .9)
                     + ring(pi_, 16, R * .84, H - .62, -.05, .9, True), coll)
        ba = box(-R * 1.62, R * 1.62, -R * 1.62, R * 1.62, 0, .3, coll, M['fine'], .012)
        bt = box(-R * 1.6, R * 1.6, -R * 1.6, R * 1.6, H - .1, H + .05, coll, M['fine'], .01)
        return [p, orn, ba, bt]

    # ---- niche wall with one niche per saree
    def niche(cx, W=1.30, HS=1.72, RISE=.62, BAY=BAY, top=4.7, FZ=2.86, rich=True):
        # the wall itself
        shape([wall(cx - BAY / 2, cx + BAY / 2, 0, top, arch(cx, W, HS, RISE))], 0, .30, 'BG', M['wall'])
        # stepped carved surround
        shape([band(arch(cx, W, HS, RISE, off=.155), arch(cx, W, HS, RISE, off=.105))], -.035, .05, 'BG', M['plain'], .01)
        shape([band(arch(cx, W, HS, RISE, off=.11), arch(cx, W, HS, RISE, off=.012))], -.018, .04, 'BG', M['fine'], .004)
        if rich: shape([[(cx - .93, 0), (cx - .93, 2.78), (cx + .93, 2.78), (cx + .93, 0), (cx + .865, 0), (cx + .865, 2.715), (cx - .865, 2.715), (cx - .865, 0)]], -.045, .06, 'BG', M['plain'], .012)
        if rich: shape([wall(cx - .865, cx + .865, 0, 2.715, arch(cx, W, HS, RISE, off=.15))], -.012, .03, 'BG', M['carved'], .003)
        for sx in ((-1, 1) if rich else ()): copy(ros, 'BG', (cx + sx * .66, -.02, 2.50), scale=1.25).hide_render = False
        # frieze
        box(cx - BAY / 2, cx + BAY / 2, -.05, .02, FZ, FZ + .20, 'BG', M['band'], .006)
        box(cx - BAY / 2, cx + BAY / 2, -.10, .02, FZ + .32, FZ + .38, 'BG', M['plain'], .012)
        copy(friezeP, 'BG', (cx, -.03, FZ + .20), scale=(BAY / 2.3, 1, 1)).hide_render = False
        box(cx - BAY / 2, cx + BAY / 2, -.04, .02, 0, .16, 'BG', M['fine'], .01)
        # niche interior: jali screen, glowing plaster behind
        holes, px, pz = [], .098, .098
        for a in range(-7, 8):
            for b in range(0, 28):
                for q in (0, .5):
                    x, z = (a + q) * px, .12 + (b + q) * pz
                    if abs(x) > W / 2 + .01 or z > HS + RISE + .28: continue
                    R = .0365
                    holes.append([(cx + x + R * (.74 + .26 * abs(cos(2 * th))) * cos(th), z + R * (.74 + .26 * abs(cos(2 * th))) * sin(th)) for th in [2 * pi * k / 20 for k in range(20)]])
        shape([rect(cx - W / 2 - .07, cx + W / 2 + .07, 0, HS + RISE + .36)] + holes, .62, .035, 'BG', M['jali'], .004)
        box(cx - W / 2 - .12, cx - W / 2 - .05, .28, 1.2, 0, HS + RISE + .5, 'BG', M['wall'], 0); box(cx + W / 2 + .05, cx + W / 2 + .12, .28, 1.2, 0, HS + RISE + .5, 'BG', M['wall'], 0)
        box(cx - W / 2 - .12, cx + W / 2 + .12, .28, 1.2, HS + RISE + .34, HS + RISE + .5, 'BG', M['wall'], 0)
        if kind != 'corridor': box(cx - W / 2 - .12, cx + W / 2 + .12, 1.15, 1.2, 0, HS + RISE + .5, 'BG', M['back'], 0)
        L = bpy.data.lights.new('niche', 'AREA'); L.energy = 6.5 * W / 1.3; L.size = .92 * W; L.size_y = HS + RISE + .16; L.shape = 'RECTANGLE'; L.color = (1, .78, .54)
        o = bpy.data.objects.new('niche', L); bpy.data.collections['BG'].objects.link(o); o.location = (cx, .67, (HS + RISE) / 2 + .18)
        o.rotation_euler = (pi / 2, 0, 0); o.visible_camera = False; o.visible_glossy = False
        L = bpy.data.lights.new('nichef', 'AREA'); L.energy = 9 * W / 1.3; L.size = .7 * W; L.size_y = .2; L.shape = 'RECTANGLE'; L.color = (1, .84, .66)
        o = bpy.data.objects.new('nichef', L); bpy.data.collections['BG'].objects.link(o); o.location = (cx, .44, HS + RISE + .28)
    def moved(d, fn, *a, **k):   # build a module, then place it
        C = bpy.data.collections['BG'].objects; old = set(C); fn(*a, **k)
        for o in set(C) - old: o.location = o.location + Vector(d)
    P = pillar(.105, 2.86, 'BG')
    if kind == 'corridor':
        for i in range(-1, bays + 1): niche(i * BAY)
    else:
        import sets; return sets.make(kind, s, dict(globals(), **locals()), cards)
    for i in range(-1, bays + 1):
        for o in P: copy(o, 'BG', ((i + .5) * BAY, -.02, 0))
    for o in P: o.location = (-BAY * 1.5, -.02, 0)

    # ---- brass: samai floor lamps flanking, hanging lamps in the colonnade
    sam = lathe('samai', smooth_prof([(.125, 0), (.13, .02), (.12, .05), (.07, .075), (.035, .10), (.028, .14), (.045, .17), (.03, .20), (.022, .30), (.036, .33), (.022, .36), (.02, .5), (.036, .53), (.02, .56), (.018, .72), (.04, .76), (.018, .80),
                                      (.02, .86), (.11, .885), (.115, .90), (.05, .905), (.022, .92), (.02, 1.0), (.035, 1.03), (.018, 1.06), (.065, 1.085), (.068, 1.095), (.02, 1.10), (.014, 1.14), (.026, 1.17), (.006, 1.22), (.001, 1.25)], 7), 'BG', M['brass'], 48)
    fl = lathe('flame', smooth_prof([(.001, 0), (.0075, .012), (.005, .028), (.0005, .045)], 5), 'BG', M['flame'], 12)
    fl.hide_render = True; sam.hide_render = True
    for i in range(0, bays):
        for sx in (-1, 1):
            x = i * BAY + sx * .80
            copy(sam, 'BG', (x, -.42, 0)).hide_render = False
            for k in range(5):
                a = 2 * pi * k / 5 + .3
                copy(fl, 'BG', (x + .098 * cos(a), -.42 + .098 * sin(a), .903)).hide_render = False
            L = bpy.data.lights.new('diya', 'POINT'); L.energy = 1.1; L.color = (1, .52, .2); L.shadow_soft_size = .05
            o = bpy.data.objects.new('diya', L); bpy.data.collections['BG'].objects.link(o); o.location = (x, -.42, 1.0)

    # ---- colonnade (foreground): pillars, cusped arches, tied ivory curtains, hanging lamps
    F = pillar(.135, 2.72, 'FG')
    cur = curtain(M['ivory'])
    tie = lathe('tie', smooth_prof([(.060, 0), (.068, .02), (.068, .05), (.060, .07)], 4), 'FG', M['brass'], 32); tie.hide_render = True; cur.hide_render = True
    lam = lathe('lamp', smooth_prof([(.002, 0), (.02, .02), (.035, .05), (.10, .10), (.13, .15), (.12, .17), (.06, .19), (.05, .22), (.07, .30), (.05, .36), (.02, .40), (.03, .43), (.008, .46), (.006, .48)], 7), 'FG', M['brass'], 48); lam.hide_render = True
    for i in range(-2, bays + 1):
        x = (i + .5) * BAY
        for o in F: copy(o, 'FG', (x, -2.6, 0))
        if i >= bays: continue
        cx = (i + 1) * BAY
        shape([wall(cx - BAY / 2, cx + BAY / 2, 2.72, 4.7, arch(cx, BAY - .42, 2.72, .95, 11, .06))], -2.72, .24, 'FG', M['wall'], .01)
        shape([band(arch(cx, BAY - .42, 2.72, .95, 11, .06, .13), arch(cx, BAY - .42, 2.72, .95, 11, .06, .01), 2.72)], -2.745, .05, 'FG', M['fine'], .006)
        for sx in (-1, 1): copy(ros, 'FG', (cx + sx * .95, -2.725, 3.62), scale=1.6).hide_render = False
    for o in F: o.hide_render = True
    for i in range(0, bays):   # hanging lamps on the arch centre line
        cx = i * BAY
        copy(lam, 'FG', (cx, -2.6, 3.0)).hide_render = False
        box(cx - .004, cx + .004, -2.604, -2.596, 3.45, 3.95, 'FG', M['brass'], 0)
    for i in (-1, 0):
        x = (i + .5) * BAY; s_ = -1 if i == -1 else 1
        c = copy(cur, 'FG', (x - s_ * .20, -2.42, 0), scale=(-s_, 1, 1)); c.hide_render = False
        k = copy(tie, 'FG', (x - s_ * (.20 + .078), -2.42, 1.215), scale=(1.45, .82, 1)); k.hide_render = False

    # ---- entrance wall and doors
    DW, DH, DR = 2.0, 2.35, .85
    wins = []
    for i in range(1, bays):
        wins.append(arch(i * BAY, 1.0, 3.35, .5, 7, .035, z0=2.55))
    shape([wall(X0, X1, 0, 4.9, arch(0, DW, DH, DR, 11, .055))] + wins, -6.25, .5, 'FG', M['wall'], .01)
    for off0, off1, y, mt in ((.30, .22, -6.31, M['plain']), (.23, .10, -6.285, M['band']), (.11, .01, -6.30, M['plain'])):
        shape([band(arch(0, DW, DH, DR, 11, .055, off0), arch(0, DW, DH, DR, 11, .055, off1))], y, .08, 'FG', mt, .008)
    shape([[(-1.62, 0), (-1.62, 4.05), (1.62, 4.05), (1.62, 0), (1.52, 0), (1.52, 3.95), (-1.52, 3.95), (-1.52, 0)]], -6.33, .1, 'FG', M['plain'], .015)
    shape([wall(-1.52, 1.52, 0, 3.95, arch(0, DW, DH, DR, 11, .055, .29))], -6.275, .04, 'FG', M['carved'], .003)
    shape([[(-1.95, 0), (-1.95, 4.4), (1.95, 4.4), (1.95, 0), (1.62, 0), (1.62, 4.05), (-1.62, 4.05), (-1.62, 0)]], -6.285, .05, 'FG', M['fine'], .006)
    for sx in (-1, 1): copy(ros, 'FG', (sx * 1.12, -6.29, 3.52), scale=2.2).hide_render = False
    for sx in (-1, 1):
        for o in P: copy(o, 'FG', (sx * 1.34, -6.42, 0), scale=(1, 1, 1))
        # lattice in the clerestory windows
    for i in range(1, bays):
        holes = []
        for a in range(-6, 7):
            for b in range(0, 15):
                for q in (0, .5):
                    x, z = (a + q) * .105, 2.55 + (b + q) * .105
                    if abs(x) < .56: holes.append([(i * BAY + x + .046 * cos(t) * (.8 + .2 * abs(cos(2 * t))), z + .046 * sin(t) * (.8 + .2 * abs(cos(2 * t)))) for t in [2 * pi * k / 12 for k in range(12)]])
        shape([rect(i * BAY - .6, i * BAY + .6, 2.45, 4.2)] + holes, -6.02, .03, 'FG', M['plain'], .003)
    doors = [door(sx, M, pd, pb, rosette, joined) for sx in (-1, 1)]

    # ---- light
    def sun():
        L = bpy.data.lights.new('sun', 'SUN'); L.energy = 6.; L.angle = .012; L.color = (1, .82, .60)
        o = bpy.data.objects.new('sun', L); bpy.data.collections['BG'].objects.link(o)
        o.rotation_euler = Vector((.30, .80, -.50)).to_track_quat('-Z', 'Y').to_euler()
    sun()
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.86, .90, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    for i in range(0, bays):   # soft key for the niche wall, hidden from camera
        L = bpy.data.lights.new('soft', 'AREA'); L.energy = 84; L.size = 1.7; L.size_y = 1.0; L.shape = 'RECTANGLE'; L.color = (1, .90, .78)
        o = bpy.data.objects.new('soft', L); bpy.data.collections['BG'].objects.link(o)
        o.location = (i * BAY - .45, -2.15, 4.25); o.rotation_euler = (Vector((i * BAY, 0, 1.2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False; o.visible_glossy = False

    L = bpy.data.lights.new('vest', 'AREA'); L.energy = 75; L.size = 9; L.size_y = 1.6; L.shape = 'RECTANGLE'; L.color = (1, .89, .76)
    o = bpy.data.objects.new('vest', L); bpy.data.collections['BG'].objects.link(o); o.location = (3, -4.4, 4.38); o.visible_camera = False; o.visible_glossy = False

    # ---- shadow / reflection stand-ins for the models (never seen by camera)
    for i in range(bays): standin(i, i * BAY, CARD_Y, 0)
    return doors


def curtain(mat, tied=True):
    vs, fs, nx, nz = [], [], 110, 90
    H, T = 4.35, 1.25
    for j in range(nz + 1):
        z = H * j / nz
        g = math.exp(-((z - T) / (.85 if z > T else .42)) ** 2)
        g *= tied
        wd = .52 * (1 - .70 * g) * (1 - .42 * tied * (z < T) * (1 - g))
        for i in range(nx + 1):
            u = i / nx
            ph = u * 2 * pi * 7.5 + .5 * sin(z * 2.1)
            amp = (.034 if tied else .045) * (1 - .35 * g) * (1 + .25 * sin(u * 9 + 1))
            x = u * wd
            z_ = z - .10 * g * (1 - u) * (z > T)   # folds sag towards the tie
            vs.append((x + .010 * sin(ph * 1.7 + 1), amp * sin(ph) + .012 * sin(ph * 2.3 + z * 3), max(.004, z_ + .004)))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh('curtain', vs, fs, 'FG', mat)


def door(sx, M, pd, pb, rosette, joined):
    """One carved leaf hinged at x = sx*1.08, returned as an empty to rotate."""
    e = bpy.data.objects.new('hinge', None); bpy.data.collections['FG'].objects.link(e)
    e.location = (sx * 1.08, -5.72, 0)
    w, H = 1.075, 3.42
    X = lambda a: -sx * a          # local x grows from hinge to meeting stile
    def add(o): o.parent = e; return o
    def bx(a, b, y0, y1, z0, z1, mt, bev=.008): return add(box(min(X(a), X(b)), max(X(a), X(b)), y0, y1, z0, z1, 'FG', mt, bev))
    bx(0, w, .0, .05, 0, H, M['woodc'])
    for a, b in ((0, .10), (w - .10, w)): bx(a, b, -.045, .0, 0, H, M['woodb'])
    zs = [0, .13, .80, .92, 1.52, 1.64, 2.24, 2.36, 2.96, 3.08, H]
    for k in range(0, len(zs) - 1, 2): bx(.10, w - .10, -.04, 0, zs[k], zs[k + 1], M['woodb'])
    bx(w / 2 - .045, w / 2 + .045, -.038, 0, .1, H - .3, M['woodb'])
    ro = joined(rosette(pd, 14, .03, 1.05, 3), 'FG'); ro.parent = e; ro.hide_render = True
    studs = lathe('stud', smooth_prof([(.026, 0), (.026, .004), (.016, .012), (.012, .022), (.001, .03)], 5), 'FG', M['brass'], 20); studs.parent = e; studs.hide_render = True
    for k in range(1, len(zs) - 1, 2):
        z0, z1 = zs[k], zs[k + 1]
        for c0, c1 in ((.10, w / 2 - .045), (w / 2 + .045, w - .10)):
            m = .035
            bx(c0 + m, c1 - m, -.028, 0, z0 + m, z1 - m, M['woodc'], .02)
            cxx, cz = (c0 + c1) / 2, (z0 + z1) / 2
            r = copy(ro, 'FG', (X(cxx), -.032, cz)); r.hide_render = False; r.parent = e
            b = copy(studs, 'FG', (X(cxx), -.05, cz), (pi / 2, 0, 0), 1.0); b.hide_render = False; b.parent = e
        for zz in (z0 - .06, ):
            for a in (.05, .19, .36, w / 2, w - .36, w - .19, w - .05):
                b = copy(studs, 'FG', (X(a), -.045, zz), (pi / 2, 0, 0), .8); b.hide_render = False; b.parent = e
    # ring pull on a lotus plate
    pl = joined(rosette(pb, 16, .022, 1.1, 2), 'FG'); pl.parent = e; pl.location = (X(w - .05), -.05, 1.34)
    bpy.ops.mesh.primitive_torus_add(major_radius=.062, minor_radius=.0075, major_segments=48, minor_segments=12)
    t = bpy.context.object
    for c in list(t.users_collection): c.objects.unlink(t)
    link(t, 'FG', M['brass']); t.parent = e; t.rotation_euler = (pi / 2 - .1, 0, 0); t.location = (X(w - .05), -.085, 1.285)
    return e


def standin(i, x, y, z):
    x0, z1 = -CX * PX, HEM * PX
    vs = [(x0, 0, z1 - 1536 * PX), (x0 + 1024 * PX, 0, z1 - 1536 * PX), (x0 + 1024 * PX, 0, z1), (x0, 0, z1)]
    o = mesh('standin', vs, [(0, 1, 2, 3)], 'BG', None, False)
    uv = o.data.uv_layers.new()
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    o.location = (x, y, z)
    m = Mat('standin'); t = m.t
    im = m.n('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'{ROOT}/assets/original-sarees/{NAMES[i]}.png')
    al = m.n('ShaderNodeTexImage'); al.image = bpy.data.images.load(f'{ROOT}/assets/model-masks/{NAMES[i]}.png'); al.image.colorspace_settings.name = 'Non-Color'
    em = m.n('ShaderNodeEmission', {0: im.outputs[0], 1: 1.0}); tr = m.n('ShaderNodeBsdfTransparent')
    mx = m.n('ShaderNodeMixShader', {0: al.outputs[0], 1: tr.outputs[0], 2: em.outputs[0]})
    t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    o.data.materials.append(m.m); o.visible_camera = False
    # volume under the skirt: gives a believable contact shadow
    b = lathe('skirt', [(.285, .004), (.25, .3), (.17, .95), (.17, 1.3), (.07, 1.55)], 'BG', None, 32)
    b.scale = (1, .55, 1); b.location = (x + .01, y + .15, z)
    k = Mat('skirt'); b.data.materials.append(k.done(Base_Color=(.12, .07, .06, 1), Roughness=1))
    b.visible_camera = False; b.visible_glossy = False


def setup_render(s, w, h, spp):
    r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100
    c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = 8
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'
    c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 1; c.transparent_max_bounces = 4
    c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1
    r.use_persistent_data = True; r.film_transparent = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.image_settings.compression = 15
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .35
    r.threads_mode = 'AUTO'; s.render.fps = 30


def layer(s, which):
    vl = s.view_layers[0]; other = 'BG' if which == 'FG' else 'FG'
    vl.layer_collection.children[which].indirect_only = False
    vl.layer_collection.children[other].indirect_only = True
    s.render.film_transparent = which == 'FG'


def camera(s):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o.rotation_euler = (pi / 2, 0, 0); c.clip_start = .05
    c.dof.use_dof = True
    return o
