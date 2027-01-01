"""The other rooms of the mahal, assembled from the same kit as the corridor (see mahal.build)."""
import bpy, math
from math import sin, cos, pi
from mathutils import Vector


def make(kind, s, K, cards):
    g = type('K', (), K); M = g.M
    box, shape, arch, wall, band, copy, lathe = K['box'], K['shape'], K['arch'], K['wall'], K['band'], K['copy'], K['lathe']
    niche, moved, pillar, sp, link, mesh, curtain = K['niche'], K['moved'], K['pillar'], K['smooth_prof'], K['link'], K['mesh'], K['curtain']
    P, ros, friezeP, rect = K['P'], K['ros'], K['friezeP'], K['rect']
    for o in P: o.hide_render = True

    def area(loc, to, e, sx, sy, col=(1, .90, .78)):
        L = bpy.data.lights.new('soft', 'AREA'); L.energy = e; L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.color = col
        o = bpy.data.objects.new('soft', L); bpy.data.collections['BG'].objects.link(o); o.location = loc
        o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False

    def sun(d, e=6., a=.01, col=(1, .82, .60)):
        L = bpy.data.lights.new('sun', 'SUN'); L.energy = e; L.angle = a; L.color = col
        o = bpy.data.objects.new('sun', L); bpy.data.collections['BG'].objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()

    def world(c, e):
        w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
        b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e

    def show(o, *a, **k): c = copy(o, *a, **k); c.hide_render = False; return c
    def column(x, y, coll='BG', z=0, sc=1.):
        for o in P: show(o, coll, (x, y, z), scale=sc)

    def surround(cx, W, HS, R, y, n=11, amp=.055, coll='BG'):
        for a, b, d, m in ((.26, .19, -.05, 'plain'), (.20, .09, -.025, 'band'), (.10, .01, -.04, 'plain')):
            shape([band(arch(cx, W, HS, R, n, amp, a), arch(cx, W, HS, R, n, amp, b))], y + d, .07, coll, M[m], .008)

    sam = lathe('samai', sp([(.125, 0), (.13, .02), (.12, .05), (.07, .075), (.035, .10), (.028, .14), (.045, .17), (.03, .20), (.022, .30), (.036, .33), (.022, .36), (.02, .5), (.036, .53), (.02, .56), (.018, .72), (.04, .76), (.018, .80),
                             (.02, .86), (.11, .885), (.115, .90), (.05, .905), (.022, .92), (.02, 1.0), (.035, 1.03), (.018, 1.06), (.065, 1.085), (.068, 1.095), (.02, 1.10), (.014, 1.14), (.026, 1.17), (.006, 1.22), (.001, 1.25)], 7), 'BG', M['brass'], 48)
    fl = lathe('flame', sp([(.001, 0), (.0075, .012), (.005, .028), (.0005, .045)], 5), 'BG', M['flame'], 12)
    lam = lathe('lamp', sp([(.002, 0), (.02, .02), (.035, .05), (.10, .10), (.13, .15), (.12, .17), (.06, .19), (.05, .22), (.07, .30), (.05, .36), (.02, .40), (.03, .43), (.008, .46), (.006, .48)], 7), 'BG', M['brass'], 48)
    kal = lathe('kalash', sp([(.05, 0), (.055, .02), (.03, .04), (.06, .09), (.065, .12), (.03, .16), (.02, .18), (.03, .21), (.012, .24), (.018, .27), (.004, .33), (.001, .36)], 6), 'BG', M['brass'], 32)
    for o in (sam, fl, lam, kal): o.hide_render = True

    def lamp(x, y, z=0):
        show(sam, 'BG', (x, y, z))
        for k in range(5):
            a = 2 * pi * k / 5 + .3; show(fl, 'BG', (x + .098 * cos(a), y + .098 * sin(a), z + .903))

    def hanging(x, y, z, top):
        show(lam, 'BG', (x, y, z)); box(x - .004, x + .004, y - .004, y + .004, z + .45, top, 'BG', M['brass'], 0)

    def urli(x, y, R=.24):
        show_ = lathe('urli', sp([(R * .5, 0), (R * .55, .015), (R * .8, .05), (R, .11), (R * 1.08, .125), (R * 1.06, .135), (R * .9, .12), (R * .6, .10)], 7), 'BG', M['brass'], 64); show_.location = (x, y, 0)
        ro = lathe('bud', sp([(.008, 0), (.022, .008), (.026, .02), (.02, .032), (.006, .038)], 5), 'BG', M['rose'], 9, lambda z: (5, .22)); ro.hide_render = True
        import random; r = random.Random(3)
        for k in range(110):
            q = R * .93 * r.random() ** .5; a = r.random() * 6.3
            show(ro, 'BG', (x + q * cos(a), y + q * sin(a), .105 + .05 * (1 - (q / R) ** 2)), (r.uniform(-.6, .6), r.uniform(-.6, .6), a), r.uniform(.8, 1.25))

    if kind == 'court':
        world((1., .95, .88), .62)
        box(-7, 9, -12, 12, -.12, 0, 'BG', M['marble'], 0)
        # carved wall with the jharokha, then the grand sandstone arch opening on the far court
        box(-6, 1.25, 0, .5, 0, 5.4, 'BG', M['wall'], 0)
        box(-6, 1.25, -.05, .02, 3.05, 3.27, 'BG', M['band']); box(-6, 1.25, -.10, .02, 3.38, 3.45, 'BG', M['plain'], .012)
        for i in range(-2, 1): show(friezeP, 'BG', (i * 2.3 + .1, -.03, 3.25))
        box(-6, 1.25, -.04, .02, 0, .2, 'BG', M['fine'], .01)
        AX, AW, AH, AR = 2.7, 1.72, 1.95, .80
        shape([wall(1.25, 4.15, 0, 5.4, arch(AX, AW, AH, AR, 11, .055))], -.02, .55, 'BG', M['plain'])
        surround(AX, AW, AH, AR, -.02)
        shape([wall(AX - 1.28, AX + 1.28, 0, 3.25, arch(AX, AW, AH, AR, 11, .055, .25))], -.035, .04, 'BG', M['carved'], .003)
        shape([[(AX - 1.36, 0), (AX - 1.36, 3.34), (AX + 1.36, 3.34), (AX + 1.36, 0), (AX + 1.28, 0), (AX + 1.28, 3.25), (AX - 1.28, 3.25), (AX - 1.28, 0)]], -.07, .09, 'BG', M['fine'], .012)
        for sx in (-1, 1): show(ros, 'BG', (AX + sx * .92, -.05, 2.92), scale=1.7)
        box(4.15, 8, 0, .5, 0, 5.4, 'BG', M['wall'], 0); column(1.25, -.06); column(4.15, -.06)
        # far side of the court
        for i in range(-1, 4):
            cx = AX + (i - 1) * 2.0
            shape([wall(cx - 1, cx + 1, 0, 6.5, arch(cx, 1.3, 1.7, .6))], 6.2, .4, 'BG', M['wall']); surround(cx, 1.3, 1.7, .6, 6.2, 9, .045)
        box(-5, 9, 7.3, 7.5, 0, 6.5, 'BG', M['back'], 0); box(-5, 9, 6.1, 6.25, 2.75, 2.97, 'BG', M['band'])
        jharokha(-.66, M, K, show, kal, arch, wall, shape, box, lathe, sp, surround)
        lamp(AX - .76, -.45); lamp(AX + .76, -.45); urli(1.02, -.55)
        area((-.6, -4.6, 4.6), (0, 0, 1.1), 50, 3., 1.5); area((3., -4.6, 4.6), (2.7, 0, 1.1), 50, 3., 1.5)
        # sun filtered by a flowering stone screen out of frame: dappled light on wall and floor
        holes = []
        for a in range(-20, 21):
            for b in range(0, 17):
                x, z = -1.5 + (a + .5 * (b % 2)) * .40, 2.9 + b * .36
                R = .17; holes.append([(x + R * (.55 + .45 * abs(cos(2.5 * th))) * cos(th), z + R * (.55 + .45 * abs(cos(2.5 * th))) * sin(th)) for th in [2 * pi * k / 30 for k in range(30)]])
        o = shape([rect(-10.4, 7.2, 2.5, 9.2)] + holes, -5.9, .03, 'BG', M['plain'], .002); o.visible_camera = False; o.visible_glossy = False
        sun((.34, .74, -.58), 6.5, .006)
        # the ivory curtain the camera passes behind
        cu = curtain(M['ivory'], False); cu.location = (1.36 - .54, -2.45, 0)
        c2 = copy(cu, 'FG', (1.36 + .50, -2.49, 0)); c2.scale = (-1.04, 1, 1)
        for o in (cu, c2): o.location.z = .0

    if kind == 'arches':
        world((1, .95, .9), .35)
        box(-3.2, 4.4, -9, 7, -.12, 0, 'BG', M['marble'], 0); box(-3.2, 4.4, -3.3, 7, 4.5, 4.7, 'BG', M['plain'], 0)
        for i in (-1, 0, 1): moved((.75 + i * 2.3, 4.6, 0), niche, 0., top=4.6)
        for sx in (-.5, .5, -1.5): column(.75 + sx * 2.3, 4.58)
        for sx in (-1, 1): lamp(.75 + sx * .82, 4.15)
        # second archway, always clear of the model behind it
        BX, BW, BH, BR = .56, 1.98, 1.95, .86
        shape([wall(-3.2, 4.4, 0, 4.6, arch(BX, BW, BH, BR, 11, .055))], 1.6, .32, 'BG', M['wall']); surround(BX, BW, BH, BR, 1.6)
        shape([wall(BX - 1.45, BX + 1.45, 0, 3.3, arch(BX, BW, BH, BR, 11, .055, .25))], 1.585, .04, 'BG', M['carved'], .003)
        shape([[(BX - 1.53, 0), (BX - 1.53, 3.38), (BX + 1.53, 3.38), (BX + 1.53, 0), (BX + 1.45, 0), (BX + 1.45, 3.3), (BX - 1.45, 3.3), (BX - 1.45, 0)]], 1.55, .07, 'BG', M['plain'], .012)
        for sx in (-1, 1): show(ros, 'BG', (BX + sx * 1.1, 1.57, 2.98), scale=1.8)
        box(-3.2, 4.4, 1.55, 1.62, 3.5, 3.7, 'BG', M['band']); column(-1.15, 1.55); column(2.27, 1.55)
        lamp(-1.5, .7); hanging(.6, .5, 2.75, 4.5)
        cu = curtain(M['ivory']); cu.hide_render = True
        show(cu, 'BG', (BX + 1.02, 1.42, 0), scale=(1, 1, 1))
        # side walls: left one is an open arcade that lets the sun in
        for w_, x in (('L', -3.2), ('R', 4.4)):
            pts = [wall(-3.1, -.3, 0, 4.6, arch(-1.7, 1.5, 2.0, .7)), wall(-.3, 2.0, 0, 4.6, arch(.7, 1.3, 2.0, .7)), wall(2.0, 5.2, 0, 4.6, arch(3.4, 1.5, 2.0, .7))] if w_ == 'L' else [rect(-3.1, 5.2, 0, 4.6)]
            for q in pts:
                o = shape([q], -.1, .25, 'BG', M['wall']); o.rotation_euler = (0, 0, pi / 2); o.location = (x, 0, 0)
        sun((.80, .22, -.50), 6.5, .012)
        area((-.4, -2.5, 4.3), (-.5, .3, 1.), 95, 2.4, 1.0); area((.7, 2.5, 4.3), (.75, 4.6, 1.), 95, 2.4, 1.0); area((.5, -5.5, 4.2), (0, -2.8, 1.5), 90, 4, 1)
        # first archway, in front of everyone
        shape([wall(-4, 4.4, 0, 5.2, arch(-.12, 1.95, 2.0, .86, 11, .055))], -3.25, .34, 'FG', M['wall']); surround(-.12, 1.95, 2.0, .86, -3.25, coll='FG')
        shape([wall(-.12 - 1.45, -.12 + 1.45, 0, 3.35, arch(-.12, 1.95, 2.0, .86, 11, .055, .25))], -3.265, .04, 'FG', M['carved'], .003)
        for sx in (-1, 1): show(ros, 'FG', (-.12 + sx * 1.1, -3.28, 3.02), scale=1.8); column(-.12 + sx * 1.36, -3.36, 'FG')
        for sx in (-1, 1): show(cu, 'FG', (-.12 + sx * 1.02, -2.78, 0), scale=(-sx * .62, 1, 1))

    if kind == 'hall':
        world((1, .95, .9), .40)
        Wd = 1.0; X = [(i - 1.5) * Wd for i in range(4)]; T = 2.80
        box(-3.6, 3.6, -14, 1.5, -.12, 0, 'BG', M['marble'], 0)
        for tier in (0, 1):
            for x in X: moved((x, 0, tier * T), niche, 0., W=.74, HS=1.56, RISE=.40, BAY=Wd, top=2.66, FZ=2.24, rich=False)
            for i in range(5): column((i - 2) * Wd, -.03, 'BG', tier * T, (.62, .62, 2.24 / 2.86))
        # terrace for the upper row, with lotus brackets
        box(-2.25, 2.25, -.86, .1, T - .16, T, 'BG', M['plain'], .012); box(-2.25, 2.25, -.885, -.84, T - .13, T - .03, 'BG', M['band'], .004)
        for i in range(5):
            for k in range(4): box((i - 2) * Wd - .05, (i - 2) * Wd + .05, -.78 + k * .17, 0, T - .22 - k * .07, T - .155 - k * .06, 'BG', M['fine'], .01)
        # outer bays and crown
        hc = curtain(M['ivory']); hc.hide_render = True
        for sx in (-1, 1):
            box(min(sx * 2., sx * 3.6), max(sx * 2., sx * 3.6), -.0, .3, 0, 9, 'BG', M['wall'], 0)
            for z in (0, T): column(sx * 2.28, -.30, 'BG', z, (1.15, 1.15, 2.6 / 2.86))
            box(min(sx * 2.05, sx * 3.6), max(sx * 2.05, sx * 3.6), -.55, .02, T - .16, T, 'BG', M['plain'], .012)
            show(hc, 'BG', (sx * 2.98, -.5, 0), scale=(-sx * 1.0, 1, 1.9))
            lamp(sx * 2.18, -1.25)
        Z = 2 * T - .14
        box(-2.5, 2.5, -.5, .1, Z, Z + .10, 'BG', M['plain'], .014); box(-2.45, 2.45, -.42, .1, Z + .10, Z + .30, 'BG', M['band']); box(-2.55, 2.55, -.56, .1, Z + .30, Z + .38, 'BG', M['plain'], .014)
        for i in range(-2, 3): show(kal, 'BG', (i * 1.06, -.36, Z + .38), scale=1.25)
        box(-3.6, 3.6, .1, .3, Z, 9.2, 'BG', M['wall'], 0)
        shape([[(a, b) for a, b in wall(-2.5, 2.5, Z + .3, 9.2, [(a, b + Z) for a, b in arch(0, 3.7, .45, 1.55, 13, .08)])]], -.02, .14, 'BG', M['carved'], .004)
        shape([band([(a, b + Z) for a, b in arch(0, 3.7, .45, 1.55, 13, .08, .15)], [(a, b + Z) for a, b in arch(0, 3.7, .45, 1.55, 13, .08, .01)], Z + .3)], -.07, .10, 'BG', M['plain'], .01)
        show(ros, 'BG', (0, .06, Z + 1.25), scale=4.2)
        for sx in (-1, 1): show(ros, 'BG', (sx * .95, .06, Z + .95), scale=2.3); hanging(sx * 2.62, -1.5, 4.55, 9)
        for sx in (-1, 1): box(min(sx * 3.5, sx * 3.7), max(sx * 3.5, sx * 3.7), -14, 1, 0, 9, 'BG', M['wall'], 0)
        for z, e in ((3.6, 120), (6.9, 120)):
            area((-.6, -3.9, z), (0, 0, z - 2.5), e, 4.2, 1.)
        area((0, -6.5, 8.2), (0, 0, 3.2), 220, 5, 2)
        sun((.30, .78, -.55), 2.2, .02)
        # tall window lattice keeps the sun to a few soft pools on the floor
        box(-9, 9, -14.2, -14, 0, 5.0, 'BG', M['wall'], 0); box(-9, 9, -14.2, -14, 8.2, 20, 'BG', M['wall'], 0)

    for i, x, y, z in cards: K['standin'](i, x, y, z)
    return []


def jharokha(cx, M, K, show, kal, arch, wall, shape, box, lathe, sp, surround):
    """Projecting carved balcony window."""
    w, d, z0, z1, zt = .50, .46, .74, 1.14, 2.36
    for k in range(5):   # stepped lotus corbel
        q = .55 + .11 * k; box(cx - w * q, cx + w * q, -d * (.35 + .165 * k), 0, z0 - .40 + k * .08, z0 - .315 + k * .08, 'BG', M['plain' if k % 2 else 'fine'], .012)
    box(cx - w - .05, cx + w + .05, -d - .05, 0, z0, z0 + .06, 'BG', M['plain'], .01)
    box(cx - w - .03, cx + w + .03, -d - .006, -d + .05, z0 + .06, z1, 'BG', M['carved'], .004)
    for sx in (-1, 1): box(cx + sx * w - .025, cx + sx * w + .025, -d, 0, z0 + .06, z1, 'BG', M['carved'], .004)
    box(cx - w - .03, cx + w + .03, -d - .03, 0, z1, z1 + .05, 'BG', M['plain'], .01)
    col = lathe('jcol', sp([(.05, 0), (.052, .03), (.034, .06), (.045, .10), (.03, .15), (.028, .70), (.036, .74), (.03, .77), (.052, .84), (.055, .88)], 7), 'BG', M['pill'], 40, lambda z: (8, .1) if .16 < z < .69 else (0, 0)); col.hide_render = True
    for sx in (-1, 1):
        for y in (-d + .04, -.04): show(col, 'BG', (cx + sx * (w - .03), y, z1 + .05))
    shape([wall(cx - w, cx + w, z1 + .05, zt, [(a, b + z1 + .05) for a, b in arch(cx, .80, .66, .34, 9, .03)])], -d, .06, 'BG', M['fine'], .005)
    for sx in (-1, 1):
        o = shape([wall(-d, 0, z1 + .05, zt, [(a, b + z1 + .05) for a, b in arch(-d / 2, .30, .74, .22, 5, .02)])], -.03, .05, 'BG', M['fine'], .004); o.rotation_euler = (0, 0, pi / 2); o.location = (cx + sx * (w - .012), .008, 0)
    holes = []
    for a in range(-6, 7):
        for b in range(0, 17):
            for q in (0, .5):
                x, z = (a + q) * .072, z1 + .12 + (b + q) * .072
                if abs(x) < .43 and z < zt - .06: holes.append([(cx + x + .027 * (.74 + .26 * abs(cos(2 * t))) * cos(t), z + .027 * (.74 + .26 * abs(cos(2 * t))) * sin(t)) for t in [2 * pi * k / 16 for k in range(16)]])
    shape([rect_(cx - .47, cx + .47, z1, zt)] + holes, -.045, .025, 'BG', M['jali'], .003)
    box(cx - .47, cx + .47, -.012, .0, z1, zt, 'BG', K['glow']('win', (1, .62, .30), .9), 0)
    # sloping eave
    e = .17; vs = [(cx - w - e, -d - e, zt - .03), (cx + w + e, -d - e, zt - .03), (cx + w + e, 0, zt - .03), (cx - w - e, 0, zt - .03), (cx - w, -d, zt + .13), (cx + w, -d, zt + .13), (cx + w, 0, zt + .13), (cx - w, 0, zt + .13)]
    vs += [(x, y, z - .035) for x, y, z in vs[:4]]
    K['mesh']('eave', vs, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (8, 9, 1, 0), (9, 10, 2, 1), (11, 8, 0, 3), (11, 10, 9, 8)], 'BG', M['fine'], False)
    dome = lathe('dome', sp([(.47, 0), (.48, .03), (.44, .05), (.47, .12), (.455, .22), (.37, .34), (.22, .44), (.08, .50), (.05, .52)], 9), 'BG', M['pill'], 96, lambda z: (16, .05) if z > .06 else (0, 0)); dome.location = (cx, -.02, zt + .13); dome.scale = (1, .92, 1)
    show(kal, 'BG', (cx, -.02, zt + .63))


def rect_(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
