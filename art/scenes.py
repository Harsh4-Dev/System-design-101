"""The opening: the dark passage of the first reference painting, and the sunlit street it frames. Two layers with one
camera, cut out where they are open, so the game can walk through them and out into the live world."""
import math
from mathutils import Vector
from ink import model
from stuff import *
CAM = ((.16, -3.35, .4), (.02, 2.0, .72), 23, 1920, 1200)


def paving(k, mat, spots, size, h=.03, seg=6):
    """Setts as separate domed stones, in one mesh. spots: (x, y, turn)."""
    V, F, T = [], [], []; R = k.rng
    for x, y, a in spots:
        w, d = size[0] * R.uniform(.86, 1.04), size[1] * R.uniform(.84, 1.04); a += R.uniform(-.06, .06); c, s = math.cos(a), math.sin(a); t = R.uniform(-.13, .13); z0 = R.uniform(-.006, .006); b = len(V); rings = ((1.0, -.02), (.99, h * .55), (.86, h * .92), (.45, h * 1.1)); n = 12
        for r, z in rings:
            for i in range(n):
                q = TAU * i / n; e = (abs(math.cos(q)) ** 5 + abs(math.sin(q)) ** 5) ** -.2; X, Y = math.cos(q) * e * w / 2 * r, math.sin(q) * e * d / 2 * r; V.append((x + X * c - Y * s, y + X * s + Y * c, z + z0)); T.append(t)
        for j in range(len(rings) - 1):
            for i in range(n): F.append((b + j * n + i, b + j * n + (i + 1) % n, b + j * n + n + (i + 1) % n, b + j * n + n + i))
        F.append(tuple(b + (len(rings) - 1) * n + i for i in range(n)))
    k.mesh(V, F, mat, tones=T, smooth=True)


def stones(k, mat, blocks):
    """Many rough blocks in one mesh. blocks: (centre, u half, v half, n half vectors)."""
    V, F, T = [], [], []; R = k.rng
    for c, u, v, n in blocks:
        b = len(V); t = R.uniform(-.13, .13); j = lambda: Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * .0045; push = n * R.uniform(-.25, .3)
        for sn, k_ in ((-1, 1.0), (.55, 1.0), (1, .84)):
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(c + push + n * sn + u * su * k_ + v * sv * k_ + j()); T.append(t)
        for r in (0, 4):
            for i in range(4): F.append((b + r + i, b + r + (i + 1) % 4, b + r + 4 + (i + 1) % 4, b + r + 4 + i))
        F.append((b + 8, b + 9, b + 10, b + 11))
    k.mesh(V, F, mat, tones=T)


@model('arch_near', persp=CAM, shadow=False, sheet='arch', gain=2.7)
def arch_near(k):
    m = S(k); R = k.rng; r, sp, y0, y1 = .98, .74, -4.4, 0.0; st = k.mat('vault', .5, photo='sandstone_cracks', scale=1.5, amount=1.3, bump=1.0); wall = k.mat('passage', .5, photo='rock_face_03', scale=1.1, amount=1.2, bump=1.0, over=('mossy_cobblestone', .3, 'low')); mortar = k.mat('mortar', .3, photo='concrete_wall_003', scale=2.0, amount=.8); B = []
    for i in range(int((y1 - y0) / .15)):                                # the barrel vault, course by course
        y = y0 + (i + .5) * .15; n = 19
        for j in range(n): a = math.pi * (j + .5 + .5 * (i % 2) * 0) / n; d = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a))); B.append((Vector((0, y, sp)) + d * (r + .05), Vector((0, .0705, 0)), t * (r * math.pi / n / 2 * .94), -d * .05))
    stones(k, st, B); B = []
    for s in (-1, 1):                                                    # side walls in big worn blocks
        for c in range(6):
            z = .06 + c * .118; y = y0 - R.uniform(0, .2)
            while y < y1: w = R.uniform(.2, .42); w = min(w, y1 - y); B.append((Vector((s * (r + .05), y + w / 2, z)), Vector((0, w / 2 - .006, 0)), Vector((0, 0, .053)), Vector((-s * .05, 0, 0)))) if w > .05 else None; y += w
    stones(k, wall, B); [k.box((s * (r + .33), (y0 + y1) / 2, 1.0), (.5, y1 - y0 - .04, 2.2), mortar) for s in (-1, 1)]; k.box((0, (y0 + y1) / 2 - .02, 2.0), (3.0, y1 - y0 - .06, .3), m.black); k.sheet(lambda u, v: (math.cos(math.pi * u) * (r + .085), y0 + (y1 - y0 - .05) * v, sp + math.sin(math.pi * u) * (r + .085)), mortar, 30, 4); k.box((0, y0, .9), (3, .1, 2.4), m.black)
    ring(k, mortar, (0, -.05, sp), r + .01, r + .5, .16, 'y', n=24); N = 15                                                               # the mouth: a heavier ring, its keystone standing proud
    for i in range(N):
        a = math.pi * (i + .5) / N; d = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a))); q = .075 if i != N // 2 else .1; stones(k, m.castle, [(Vector((0, -.05, sp)) + d * (r - .03 + .02), Vector((0, .12, 0)), t * ((r - .03) * math.pi / N / 2 * .97), -d * q)])
    for s in (-1, 1): stones(k, m.castle, [(Vector((s * (r - .01), -.05, .07 + j * .135)), Vector((0, .13 - .02 * (j % 2), 0)), Vector((0, 0, .064)), Vector((-s * .075, 0, 0))) for j in range(5)]); k.box((s * (r - .06), -.05, sp + .0), (.26, .32, .06), m.carve, bevel=.012)
    # the floor: setts laid in arcs, a worn kerb curving to the right as in the painting, a gutter with standing water
    kerb = lambda y: -.62 + .16 * (y + 3.4) + .055 * (y + 3.4) ** 2 * .55; P_ = []; y = -3.6
    while y < .25:
        x = -.98 + (int(y * 20) % 2) * .045
        while x < .98:
            if x > kerb(y) + .09 or x < kerb(y) - .2: P_.append((x, y, .15 * math.sin(x * 2.1)))
            x += .092
        y += .066
    paving(k, k.mat('setts', .34, photo='rock_face_03', scale=2.2, amount=1.0, bump=.8, spec=.12), P_, (.086, .06)); k.box((0, -1.7, -.03), (2.2, 4.2, .05), m.soil); Y = [-3.6 + i * .2 for i in range(20)]; stones(k, m.slab, [(Vector((kerb(q), q, .03)), Vector(((kerb(q + .1) - kerb(q - .1)) / 2, .097, 0)), Vector((.045, 0, 0)), Vector((0, 0, .035))) for q in Y])
    k.sheet(lambda u, v: (kerb(-3.5 + 3.7 * v) - .04 - u * .14, -3.5 + 3.7 * v, .012 + .003 * math.sin(v * 40)), k.mat('gutter', .02, spec=1.0), 4, 60); k.box((kerb(-1.1) - .13, -1.1, .02), (.13, .2, .012), m.iron); [k.box((kerb(-1.1) - .13, -1.17 + i * .034, .03), (.1, .012, .01), m.pale) for i in range(5)]
    # what stands in the shade: a lamp hanging from the vault, a lamp post, a bollard, a bicycle leaning, a notice, ivy at the mouth
    k.tube([(0, -1.0, sp + r - .02), (0, -1.0, 1.33)], .006, m.iron, sides=6, steps=1); J = k.empty((0, -1.0, 1.26)); old, k.root = k.root, J; lantern(k, m, (0, 0, 0), 2.6); k.root = old
    k.lathe([(.05, 0), (.045, .05), (.028, .12), (.02, .2), (.016, .26), (.014, 1.0), (.024, 1.03), (.012, 1.06)], m.iron, at=(.3, -.62, .02), sides=14); lantern(k, m, (.3, -.62, 1.14), 1.7); k.box((.3, -.62, .3), (.05, .05, .012), m.iron); k.lathe([(.034, 0), (.03, .22), (.038, .235), (.03, .27), (0, .3)], m.iron, at=(.72, -.3, .02), sides=14); k.lathe([(.034, 0), (.03, .22), (.038, .235), (.03, .27), (0, .3)], m.iron, at=(-.76, -.3, .02), sides=14)
    J = k.empty((.36, -.78, .02), rot=(0, .13, -.35)); old, k.root = k.root, J; I = m.iron; wr = .078
    for y in (-.15, .15): k.tube([(0, y + math.cos(TAU * i / 28) * wr, wr + math.sin(TAU * i / 28) * wr) for i in range(29)], .0065, m.black, sides=7, steps=1); k.tube([(0, y + math.cos(TAU * i / 28) * wr * .93, wr + math.sin(TAU * i / 28) * wr * .93) for i in range(29)], .003, m.pale, sides=5, steps=1); [k.tube([(.008 * (-1) ** i, y, wr), (0, y + math.cos(TAU * i / 18) * wr * .93, wr + math.sin(TAU * i / 18) * wr * .93)], .0008, m.pale, sides=3, steps=1) for i in range(18)]; k.cyl((-.012, y, wr), .01, .024, m.pale, sides=10, rot=(0, math.pi / 2, 0))
    bb, st_, hd, sd = (0, .02, .07), (0, .06, .2), (0, -.115, .215), (0, .064, .235); [k.tube([a, b], .0055, I, sides=7, steps=1) for a, b in ((bb, st_), (st_, hd), ((0, -.112, .19), bb), (bb, (0, .15, wr)), (st_, (0, .15, wr)), (hd, (0, -.15, wr)))]; k.tube([hd, (0, -.12, .25), (0, -.125, .26)], .005, I, sides=6); k.tube([(-.07, -.085, .262), (-.05, -.13, .262), (0, -.125, .26), (.05, -.13, .262), (.07, -.085, .262)], .005, I, sides=6); [k.tube([(q * .07, -.085, .262), (q * .07, -.055, .26)], .008, m.oak, sides=7, steps=1) for q in (-1, 1)]; k.tube([st_, sd], .005, m.pale, sides=6, steps=1); k.lathe([(0, 0), (.022, .004), (.02, .014), (0, .018)], m.oak, at=(0, .075, .235), sides=12, squash=1.5); k.cyl((.008, .02, .07), .026, .004, m.pale, sides=20, rot=(0, math.pi / 2, 0)); k.tube([(.012, .02, .096), (.012, .15, .09)], .002, m.dark, sides=4, steps=1); k.tube([(.012, .02, .044), (.012, .15, .066)], .002, m.dark, sides=4, steps=1); k.tube([(.018, .02, .07), (.018, -.02, .045)], .004, m.pale, sides=5, steps=1); k.box((.03, -.02, .044), (.026, .018, .006), m.dark)
    k.lathe([(.034, 0), (.045, .06), (.047, .065)], m.wood, at=(0, -.185, .2), sides=14, squash=.75); k.leaves((0, -.185, .275), (.04, .035, .025), 60, .02, m.leaf3, vary=.4); k.tube([(0, .15, .235), (0, .24, .16)], .004, I, sides=5); k.root = old
    for y, z, w, h, t in ((-1.5, .62, .24, .32, m.chalk), (-1.24, .58, .15, .2, m.sail), (-1.78, .56, .16, .24, m.sail)): k.sheet(lambda u, v: (r - .012 - .01 * math.sin(u * 6 + v * 3), y + (u - .5) * w, z + (v - .5) * h), t, 8, 8); [k.box((r - .022, y, z + h * (.3 - i * .11)), (.004, w * (.7 if i else .5), h * (.05 if i else .09)), m.dark) for i in range(5)]
    for s, n in ((-1, 26), (1, 16)):
        for i in range(n): a = R.uniform(.12, 1.25); b = math.pi - a if s < 0 else a; q = Vector((math.cos(b) * (r - .1), -.02 + R.uniform(-.1, .06), sp + math.sin(b) * (r - .1))); L = R.uniform(.06, .3); k.tube([q, q + Vector((0, .01, -L))], .003, m.bark, sides=4, steps=1); [k.leaves(q + Vector((R.uniform(-.02, .02), 0, -L * t)), (.035, .025, .04), 16, .03, m.leaf if (i + int(t * 4)) % 3 else m.leaf2, vary=.5) for t in (0, .35, .7, 1)]
    for i in range(16): k.leaves((-r + .04, -.05 + R.uniform(-.12, .1), .1 + i * .05), (.03, .07, .06), 26, .034, m.leaf if i % 3 else m.leaf2, vary=.5)
    tufts(k, m, [(s * (.93 + R.uniform(-.03, .02)), R.uniform(-3, 0)) for s in (-1, 1) for _ in range(40)], h=.05); [k.leaves((R.uniform(-.9, .9), R.uniform(-2.6, .1), .036), (.012, .012, .002), 2, .03, m.dry, vary=.6) for _ in range(46)]


@model('arch_street', persp=CAM, shadow=False, sheet='arch', gain=2.6)
def arch_street(k):
    m = S(k); R = k.rng; from town import arcade_arc; from people import person, tone
    P_ = [(-3.4 + i * .1 + .05 * (j % 2), .12 + j * .07, .2 * math.sin(i * .2)) for j in range(66) for i in range(62) if (-3.4 + i * .1) < 2.7]; paving(k, m.cobble, P_, (.095, .064)); k.box((0, 6, -.03), (16, 14, .04), m.pave)
    arcade_arc(k, m, 3.7, 17, 88, 6.4, 1.6, 1.7, low=True)
    # the house on the right: a stone gable with a tall arched window, a shop below with its awning and sign
    x, y, w, d, h = 1.3, 3.0, 1.34, 1.7, 1.3; f = y - d / 2; k.box((x, y, h / 2), (w, d, h), m.peel); gable(k, m, (x, y, h), w, d, .55, over=.05, along='y', end=m.peel, mat=m.slate, tile=(.06, .08)); [quoins(k, m, x - w / 2 if s < 0 else x + w / 2, f, .05, h) for s in ()]
    for i in range(10): a = .09 + i * .13; q = .13 if i % 2 else .09; k.box((x - w / 2 + q / 2 - .01, f + .02, a), (q, .1, .118), m.carve, bevel=.008, var=.07)
    window(k, m, (x - .16, f, 1.12), .26, .34, 'y', arch=True, bars=(3, 5)); window(k, m, (x - .1, f, 1.62), .1, .12, 'y', arch=True, bars=(1, 2), sill=False); put(k, 'y', (x, f, 0), 0, .03, .78, w, .07, .05, m.carve)
    at = (x, f, 0); put(k, 'y', at, 0, .02, .36, w * .94, .05, .66, m.oak, bevel=.006); [put(k, 'y', at, a, .05, .36, .3, .012, .46, m.lit if i % 2 else m.glass) for i, a in enumerate((-.52, -.18, .5))]; [put(k, 'y', at, a + e, .06, .36, .012, .014, .46, m.dark) for a in (-.52, -.18, .5) for e in (-.05, .05)]; door(k, m, (x + .17, f - .045, .02), .22, .48, 'y', mat=m.wood); put(k, 'y', at, 0, .075, .69, w * .96, .09, .12, m.dark, bevel=.006); [put(k, 'y', at, -.42 + i * .085, .124, .69, .045 if i % 3 else .03, .006, .055, m.chalk) for i in range(10)]
    from town import awning; awning(k, m, 'y', (x - .3, f - .1, .62), .8, .3, .12, 9); window(k, m, (x - w / 2, y - .3, .95), .2, .3, 'y') if False else None
    for i, (a, t) in enumerate(((-.6, 0), (-.42, 1), (-.2, 2))): k.box((x + a, f - .24, .09), (.16, .15, .1), m.wood, bevel=.004); [k.ball((x + a + (i_ - 1) * .045, f - .24 + (j - 1) * .042, .15), .026, (m.petal, m.leaf, m.clay)[t], detail=2) for i_ in range(3) for j in range(3)]
    # beyond: roofs, a church spire, the first telegraph pole
    k.box((.55, 6.4, .9), (1.1, 1.0, 1.8), m.plaster); gable(k, m, (.55, 6.4, 1.8), 1.1, 1.0, .5, along='x', end=m.plaster); [window(k, m, (.55 + a, 5.9, z), .16, .28, 'y', lit=(a > 0) == (z > 1)) for a in (-.33, 0, .33) for z in (.6, 1.3)]; k.box((-.35, 7.9, 1.3), (.6, .6, 2.6), m.castle); k.mesh([(-.35 + a * .33, 7.9 + b * .33, 2.6) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(-.35, 7.9, 3.9)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m.slates); window(k, m, (-.35, 7.6, 2.1), .2, .34, 'y', arch=True)
    [k.tube([(px, py, 0), (px, py, 1.7)], [.03, .022], m.wood, sides=9, steps=1) or [k.box((px, py, z), (.5, .03, .03), m.woodx) or [k.lathe([(.008, 0), (.018, .012), (.012, .03), (.016, .045), (0, .055)], m.white, at=(px + a, py, z + .015), sides=8) for a in (-.22, -.12, .12, .22)] for z in (1.6, 1.45)] for px, py in ((.42, 2.3), (.18, 5.0))]
    [k.tube([(.42 + a, 2.3, 1.655), ((.3 + a), 3.65, 1.6), (.18 + a, 5.0, 1.655)], .002, m.cable, sides=4, steps=5) for a in (-.22, .22)]; [k.tube([(.42 + a, 2.3, 1.655), (.2 + a * .6, 1.6, 1.62), (-1.5, .8, 1.9)], .002, m.cable, sides=4, steps=6) for a in (-.22, .22)]
    lampx, lampy = -.5, 2.2; k.lathe([(.055, 0), (.05, .04), (.028, .1), (.02, .16), (.014, .2), (.012, .82), (.02, .85), (.012, .88)], m.iron, at=(lampx, lampy, .02), sides=10); lantern(k, m, (lampx, lampy, .95), 1.6)
    def stand(px, py, turn, f_, **kw):
        J = k.empty((px, py, .03), rot=(0, 0, turn)); old, k.root = k.root, J; pose = person(k, **kw); pose(f_); k.root = old
    stand(.02, 1.1, .7, 0, top=.88, vest=.2, legs=.28, hat=('cap', .25), sleeves='rolled', hair=.2, belt=.1); stand(.2, 1.14, -.9, 4, skin=.42, top=.82, skirt=.24, scarf=.9, hairdo='braid', hair=.03, carry='basket', h=.4); stand(.1, 1.36, .1, 0, top=.2, skirt=.12, hairdo='long', hair=.4, skin=.75, h=.41); stand(-.1, 2.9, 2.6, 2, top=.45, coat=.2, legs=.2, hat=('brim', .3), hair=.9, carry='cane', stoop=.12, h=.39); stand(-.75, 3.6, -.6, 1, top=.92, coat=.1, legs=.1, hairdo='bun', hair=.1, carry='case'); stand(-.62, 1.5, 1.2, 6, h=.29, top=.75, legs=.35, scarf=.15, hair=.1)
    [k.cyl((-1.05 + e, 2.6, .22), .1, .012, m.slab, sides=16) or k.cyl((-1.05 + e, 2.6, 0), .01, .22, m.iron, sides=6) or [k.box((-1.05 + e + t, 2.6, .12), (.07, .07, .012), m.wood) or k.box((-1.05 + e + t * 1.25, 2.6, .2), (.012, .07, .14), m.wood) or [k.tube([(-1.05 + e + t + a * .03, 2.6 + b * .03, 0), (-1.05 + e + t + a * .03, 2.6 + b * .03, .12)], .004, m.iron, sides=4, steps=1) for a in (-1, 1) for b in (-1, 1)] for t in (-.17, .17)] for e in (0,)]
    for i in range(7): a = R.uniform(0, 6.2); [k.ball((-.2 + R.uniform(-.4, .5), 1.15 + R.uniform(-.2, .5), .06), (.018, .028, .018), tone(k, 'f', .5), detail=2)]
