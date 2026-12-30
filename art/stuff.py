"""Shared parts, in tiles (one tile is about five metres). Front faces are -Y (lower left on screen) and +X (lower right)."""
import math
from mathutils import Vector
TAU = math.tau


class S:
    """The materials: one set per model, each a real scanned surface."""
    LIST = dict(
        ashlar=dict(tone=.72, photo='white_sandstone_blocks_02', scale=1.6, bump=.8, grime=.35), castle=dict(tone=.5, photo='castle_brick_01', scale=1.1, bump=1.0, grime=.4), rubble=dict(tone=.56, photo='stone_wall', scale=1.2, bump=1.0, grime=.4, over=('mossy_cobblestone', .25, 'low')),
        slab=dict(tone=.66, photo='sandstone_cracks', scale=1.3, bump=.7), carve=dict(tone=.82, photo='sandstone_cracks', scale=1.6, amount=.7, bump=.5), carved2=dict(tone=.6, photo='concrete_wall_003', scale=1.1, amount=.9, bump=.6, grime=.3), marble=dict(tone=.9, photo='marble_01', scale=.8, amount=.8, bump=.15), white=dict(tone=.9, photo='white_plaster_02', scale=1.0, amount=.45, bump=.3),
        brick=dict(tone=.4, photo='red_brick_03', scale=1.7, bump=.9, grime=.3), brick2=dict(tone=.5, photo='brick_wall_006', scale=1.0, bump=.8, grime=.3), plaster=dict(tone=.82, photo='white_plaster_02', scale=.9, amount=1.1, bump=.6, grime=.45), peel=dict(tone=.7, photo='cracked_concrete_wall', scale=.55, amount=1.0, bump=.6, grime=.4),
        clay=dict(tone=.34, photo='cracked_concrete_wall', scale=1.6, amount=.8, bump=.5, over=('mossy_cobblestone', .2, 'any')), slate=dict(tone=.26, photo='rock_face_03', scale=1.5, amount=.9, bump=.6), slates=dict(tone=.36, photo='roof_slates_02', scale=1.4, bump=.9), thatch=dict(tone=.42, photo='thatch_roof_angled', scale=1.4, bump=1.0), lead=dict(tone=.5, photo='rusty_metal_02', scale=.7, amount=.7, bump=.3),
        wood=dict(tone=.36, photo='rough_wood', scale=1.3, bump=.8), woodx=dict(tone=.36, photo='rough_wood', scale=1.3, bump=.8, turn=90), dark=dict(tone=.09, photo='metal_plate_02', scale=.9, amount=.6, bump=.2, spec=.25), oak=dict(tone=.2, photo='dark_wood', scale=1.5, bump=.8), bark=dict(tone=.26, photo='bark_brown_02', scale=2.2, amount=1.0, bump=1.0), pine=dict(tone=.24, photo='pine_bark', scale=2.4, amount=1.0, bump=1.0),
        cobble=dict(tone=.46, photo='cobblestone_floor_04', scale=1.0, bump=1.0), pave=dict(tone=.56, photo='stone_tiles_02', scale=1.0, bump=.8), soil=dict(tone=.24, photo='brown_mud_leaves_01', scale=1.0, amount=1.0, bump=.8), grass=dict(tone=.4, photo='leafy_grass', scale=1.0, bump=.8, soft=True), sand=dict(tone=.7, photo='coast_sand_01', scale=.8, bump=.4), rock=dict(tone=.46, photo='rock_face_03', scale=.9, amount=1.1, bump=1.0, over=('mossy_cobblestone', .15, 'up')), snow=dict(tone=.92, photo='snow_02', scale=.8, bump=.4),
        steel=dict(tone=.42, photo='metal_plate_02', scale=1.1, amount=.6, bump=.15, spec=.45), pale=dict(tone=.72, photo='rusty_metal_02', scale=.8, amount=.35, bump=.1, spec=.35), rust=dict(tone=.3, photo='rusty_metal_02', scale=1.1, amount=1.1, bump=.4), tread=dict(tone=.24, photo='metal_plate', scale=1.6, bump=.6, spec=.3), shutter=dict(tone=.5, photo='painted_metal_shutter', scale=1.4, bump=.8, spec=.2), grate=dict(tone=.2, photo='metal_grate_rusty', scale=2.0, bump=.9),
        concrete=dict(tone=.58, photo='concrete_wall_003', scale=.7, amount=.8, bump=.5, grime=.3), cloth=dict(tone=.6, photo='denim_fabric', scale=2.0, amount=.5, bump=.3), sail=dict(tone=.85, photo='denim_fabric', scale=1.2, amount=.35, bump=.2), rope=dict(tone=.4, photo='thatch_roof_angled', scale=5.0, bump=.6),
        black=dict(tone=.02, spec=.3), glass=dict(tone=.035, spec=.9), lit=dict(tone=.5, glow=.75), led=dict(tone=.9, glow=1.0), iron=dict(tone=.05, photo='metal_plate_02', scale=2, amount=.5, bump=.3, spec=.35), cable=dict(tone=.045, spec=.2), cable2=dict(tone=.75), pcb=dict(tone=.17, photo='metal_grate_rusty', scale=3.0, amount=.6, bump=.3), chalk=dict(tone=.93),
        stone=dict(tone=.74, photo='sandstone_cracks', scale=1.4, bump=.7), stone2=dict(tone=.54, photo='concrete_wall_003', scale=1.0, amount=.9, bump=.6, grime=.3), roof=dict(tone=.34, photo='cracked_concrete_wall', scale=1.6, amount=.8, bump=.5), pale_cable=dict(tone=.75),
        leaf=dict(tone=.36, soft=True), leaf2=dict(tone=.18, soft=True), leaf3=dict(tone=.55, soft=True), dry=dict(tone=.62, soft=True), petal=dict(tone=.9, soft=True), water=dict(tone=.5, spec=.9))

    def __init__(s, k): s.k = k
    def __getattr__(s, n):
        if n.startswith('_') or n not in S.LIST: raise AttributeError(n)
        m = s.k.mat(n, **S.LIST[n]); setattr(s, n, m); return m


def P(face, at, a, o, z):
    """A point on a wall: `a` along it, `o` out of it, `z` up. face 'y' looks lower left, 'x' lower right."""
    x, y, h = at; return (x + a, y - o, h + z) if face == 'y' else (x + o, y + a, h + z)


def put(k, face, at, a, o, z, w, dep, h, mat, **kw):
    """A box on a wall."""
    return k.box(P(face, at, a, o, z), (w, dep, h) if face == 'y' else (dep, w, h), mat, **kw)


def ring(k, mat, at, r0, r1, depth, face='y', a0=0.0, a1=math.pi, n=14, var=0.0, key=0.0):
    """An arch of separate voussoirs. key: how far the keystone stands proud."""
    for i in range(n):
        p = [a0 + (a1 - a0) * (i + e) / n for e in (.035, .965)]; V = []; top = r1 + (key if i == n // 2 else 0); dd = depth + (key * .5 if i == n // 2 else 0)
        for o in (-dd / 2, dd / 2):
            for a, r in ((p[0], r0), (p[1], r0), (p[1], top), (p[0], top)): V.append(P(face, at, math.cos(a) * r, -o, math.sin(a) * r))
        k.mesh(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat, var=var)


def window(k, m, at, w, h, face='y', arch=False, lit=False, bars=(2, 3), sill=True, shutters=None, box=False, frame=None, lintel=True):
    """A deep reveal, glass set back, glazing bars, stone surround, sill, and if asked shutters hung on hinges and a flower box."""
    f = frame or m.white; t = max(.012, w * .07); put(k, face, at, 0, .001, 0, w, .012, h, m.lit if lit else m.glass)
    for s in (-1, 1): put(k, face, at, s * w / 2, .016, 0, t, .045, h + t, f, bevel=.003)
    put(k, face, at, 0, .016, -h / 2, w + t, .045, t, f, bevel=.003)
    if not arch: put(k, face, at, 0, .016, h / 2, w + t, .045, t, f, bevel=.003)
    for i in range(1, bars[0]): put(k, face, at, -w / 2 + i * w / bars[0], .009, 0, t * .42, .014, h, f)
    for i in range(1, bars[1]): put(k, face, at, 0, .009, -h / 2 + i * h / bars[1], w, .014, t * .42, f)
    if arch:
        r = w / 2; n = 12; V = [P(face, at, math.cos(math.pi * i / n) * r, .007, h / 2 + math.sin(math.pi * i / n) * r) for i in range(n + 1)]
        k.mesh(V, [tuple(range(n + 1)) if face == 'x' else tuple(reversed(range(n + 1)))], m.lit if lit else m.glass); ring(k, f, P(face, at, 0, .01, h / 2), r, r + t, .045, face, n=9)
        ring(k, m.carve, P(face, at, 0, .012, h / 2), r + t, r + t + w * .16, .05, face, n=9, var=.06, key=w * .08); put(k, face, at, 0, .01, h / 2 + r * .5, t * .42, .014, r, f)
    elif lintel:
        n = 5
        for i in range(n): a = (i - 2) * (w * 1.25) / n; put(k, face, at, a, .014, h / 2 + t + w * .1, w * 1.25 / n - .004, .05, w * (.2 + (.07 if i == 2 else 0)), m.carve, var=.06, bevel=.004)
    if sill: put(k, face, at, 0, .035, -h / 2 - t, w * 1.3, .1, t * 1.6, m.slab, bevel=.005); [put(k, face, at, s * w * .45, .025, -h / 2 - t * 2.6, t * 1.4, .06, t * 2, m.carve) for s in (-1, 1)]
    if shutters:
        for s in (-1, 1):
            q = s * (w * .5 + w * .28 + t); put(k, face, at, q, .02, 0, w * .5, .022, h * 1.04, shutters, bevel=.003, var=.05)
            for i in range(9): put(k, face, at, q, .034, -h * .44 + i * h * .11, w * .4, .012, h * .06, shutters, var=.06)
            for z in (-.32, .32): put(k, face, at, s * (w * .5 + t * 1.2), .036, z * h, w * .1, .012, .012, m.iron)
    if box:
        z = -h / 2 - t * 1.2; put(k, face, at, 0, .085, z + .02, w * 1.15, .08, .06, m.wood, bevel=.004); c = Vector(P(face, at, 0, .085, z + .075)); r = (w * .55, .05, .05) if face == 'y' else (.05, w * .55, .05); k.leaves(c, r, 70, .045, m.leaf, vary=.5, heart=m.leaf2)
        for i in range(7): a = k.rng.uniform(-.5, .5) * w; k.ball(P(face, at, a, .1 + k.rng.uniform(-.02, .03), z + .1 + k.rng.uniform(0, .03)), .016, m.petal, detail=2)


def door(k, m, at, w, h, face='y', arch=False, mat=None, steps=1, lamp=False):
    """Planks, straps, nails, a ring; stone jambs; worn steps. at: the middle of the threshold."""
    mat = mat or m.oak; n = 5; put(k, face, at, 0, -.01, h / 2, w, .02, h, m.black)
    for i in range(n): put(k, face, at, -w / 2 + (i + .5) * w / n, .004, h / 2, w / n - .004, .02, h, mat, var=.05)
    for z in (.2, .75): put(k, face, at, 0, .018, h * z, w * .92, .008, .022, m.iron); [put(k, face, at, -w * .38 + i * w * .19, .024, h * z, .01, .008, .01, m.pale) for i in range(5)]
    c = P(face, at, w * .3, .026, h * .48); k.ball(c, .013, m.iron, detail=2); nn = max(4, round(h / .09))
    for s in (-1, 1):
        for i in range(nn): put(k, face, at, s * (w / 2 + .03), .012, (i + .5) * h / nn, .06 + .02 * (i % 2), .05, h / nn - .005, m.carve, var=.07, bevel=.005)
    if arch:
        r = w / 2; V = [P(face, at, math.cos(math.pi * i / 12) * r, .002, h + math.sin(math.pi * i / 12) * r) for i in range(13)]; k.mesh(V, [tuple(range(13)) if face == 'x' else tuple(reversed(range(13)))], m.glass)
        for i in range(1, 6): a = math.pi * i / 6; k.tube([P(face, at, 0, .01, h), P(face, at, math.cos(a) * r, .01, h + math.sin(a) * r)], .006, m.white, sides=5, steps=1)
        ring(k, m.carve, P(face, at, 0, .014, h), r, r + .075, .06, face, n=11, var=.07, key=.03)
    else: put(k, face, at, 0, .02, h + .035, w + .16, .07, .07, m.carve, bevel=.006)
    for i in range(steps): put(k, face, at, 0, .06 + .07 * (steps - 1 - i) / 1, (i + .5) * .04 - steps * .04 + .0, w + .1 + .08 * (steps - 1 - i), .12 + .1 * (steps - 1 - i), .04, m.slab, bevel=.008, var=.04)
    if lamp: lantern(k, m, P(face, at, w / 2 + .14, .08, h * .92))


def lantern(k, m, at, s=1.0):
    x, y, z = at; k.cyl((x, y, z - .045 * s), .022 * s, .075 * s, m.led, r2=.03 * s, sides=6); k.lathe([(.042 * s, .032 * s), (.024 * s, .058 * s), (.004 * s, .075 * s)], m.iron, at=at, sides=6); k.cyl((x, y, z - .055 * s), .026 * s, .012 * s, m.iron, sides=6)
    for i in range(6): a = TAU * i / 6; k.tube([(x + math.cos(a) * .023 * s, y + math.sin(a) * .023 * s, z - .045 * s), (x + math.cos(a) * .032 * s, y + math.sin(a) * .032 * s, z + .03 * s)], .003 * s, m.iron, sides=4, steps=1)


def quoins(k, m, x, y, z0, z1, s=.09, mat=None):
    """Alternating corner stones."""
    z = z0; i = 0
    while z < z1 - .03: h = min(.075, z1 - z); a, b = (s * 1.5, s) if i % 2 else (s, s * 1.5); k.box((x - (a / 2 - .012) * (1 if x > 0 else -1), y + (b / 2 - .012) * (1 if y < 0 else -1), z + h / 2), (a, b, h - .005), mat or m.carve, bevel=.006, var=.07); z += h; i += 1


def gable(k, m, at, w, d, h, over=.09, mat=None, along='x', end=None, tile=(.075, .11), verge=True):
    """A pitched roof of separate overlapping tiles, ridge caps, barge boards, rafter ends and gutters."""
    x, y, z = at; mat = mat or m.clay; hw, L = ((d if along == 'x' else w) / 2), (w if along == 'x' else d); sl = h / hw; e = hw + over; drop = over * sl; Lo = L + 2 * over * .8
    Q = lambda a, b, c: Vector((x + a, y + b, z + c)) if along == 'x' else Vector((x + b, y + a, z + c))
    for s in (-1, 1): k.shingles(Q(-Lo / 2, 0, h + .02), Q(Lo / 2, 0, h + .02) - Q(-Lo / 2, 0, h + .02), Q(0, s * e, -drop) - Q(0, 0, h), mat, tile=tile, arch=.012, thick=.012, var=.09, jitter=.004)
    V = [Q(a * L / 2, b, c) for a in (-1, 1) for b, c in ((-hw, 0), (hw, 0), (0, h))]; k.mesh(V, [(0, 1, 2), (5, 4, 3)], end or m.plaster); n = max(3, round(Lo / .1))
    for i in range(n): p = Q(-Lo / 2 + (i + .5) * Lo / n, 0, h + .025); k.cyl(p - (Vector((Lo / n / 2, 0, 0)) if along == 'x' else Vector((0, Lo / n / 2, 0))), .026, Lo / n * 1.05, mat, r2=.023, sides=8, rot=(0, math.pi / 2, 0) if along == 'x' else (-math.pi / 2, 0, 0), var=.08)
    if verge:
        for a in (-1, 1):
            for s in (-1, 1): k.tube([Q(a * Lo / 2, 0, h - .015), Q(a * Lo / 2, s * e, -drop - .015)], .02, m.oak, sides=4, steps=1)
    for s in (-1, 1):
        for i in range(max(3, round(L / .16))): nn = max(3, round(L / .16)); k.box(Q(-L / 2 + (i + .5) * L / nn, s * (e - .05), -drop + .015), (.022, .1, .03) if along == 'x' else (.1, .022, .03), m.oak)
        k.tube([Q(-Lo / 2, s * (e + .015), -drop - .01), Q(Lo / 2, s * (e + .015), -drop - .01)], .016, m.lead, sides=6, steps=1)


def chimney(k, m, at, w=.17, h=.4, pots=2, mat=None):
    x, y, z = at; k.masonry((x - w / 2, y - w / 2, z), (w, 0, 0), h, .02, mat or m.brick, stone=(.07, .032), var=.09, bevel=.003); k.masonry((x + w / 2, y - w / 2, z), (0, w, 0), h, .02, mat or m.brick, stone=(.07, .032), var=.09, bevel=.003); k.box((x, y, z + h / 2), (w - .005, w - .005, h), mat or m.brick)
    k.box((x, y, z + h + .012), (w + .05, w + .05, .026), m.slab, bevel=.004); k.box((x, y, z + h - .03), (w + .025, w + .025, .02), m.carved2)
    for i in range(pots): k.lathe([(.032, 0), (.028, .05), (.03, .1), (.036, .115), (.03, .125)], m.clay, at=(x + (i - (pots - 1) / 2) * .075, y, z + h + .025), sides=12)


def plinth(k, m, w, d, h=.12, steps=1, at=(0, 0), slab=.34, mat=None):
    """A dressed base of separate worn slabs with a rougher course beneath."""
    for i in range(steps):
        g = (steps - 1 - i) * .1; z = i * h / steps; W, D, H = w + 2 * g, d + 2 * g, h / steps; nx, ny = max(1, round(W / slab)), max(1, round(D / slab))
        k.box((at[0], at[1], z + H * .3), (W - .02, D - .02, H * .6), m.carved2)
        for a in range(nx):
            for b in range(ny):
                if 0 < a < nx - 1 and 0 < b < ny - 1 and i < steps - 1: continue
                k.box((at[0] - W / 2 + (a + .5) * W / nx, at[1] - D / 2 + (b + .5) * D / ny, z + H * .72), (W / nx - .007, D / ny - .007, H * .56), mat or m.slab, var=.07, bevel=.008, rough=.003)


def column(k, m, at, r, h, mat=None, flutes=0, order='doric'):
    """Base, shaft with entasis and flutes, capital and abacus."""
    mat = mat or m.carve; x, y, z = at; k.box((x, y, z + r * .16), (r * 2.9, r * 2.9, r * .32), mat); k.lathe([(r * 1.35, 0), (r * 1.4, r * .15), (r * 1.15, r * .3), (r * 1.2, r * .42), (r * 1.02, r * .55)], mat, at=(x, y, z + r * .3), sides=20)
    a, b = z + r * .8, z + h - r * (1.6 if order == 'corinth' else 1.0); n = flutes or 16; V, F = [], []; N = n * (3 if flutes else 1)
    for i in range(6):
        t = i / 5; rr = r * (1 - .16 * t + .05 * math.sin(t * math.pi))
        for j in range(N): an = TAU * j / N; q = rr * (1 - (.09 if flutes and j % 3 == 1 else 0)); V.append((x + math.cos(an) * q, y + math.sin(an) * q, a + (b - a) * t))
    for i in range(5):
        for j in range(N): p, q = i * N + j, i * N + (j + 1) % N; F.append((p, q, q + N, p + N))
    k.mesh(V, F, mat, smooth=not flutes)
    if order == 'corinth':
        k.lathe([(r * .86, 0), (r * .95, r * .3), (r * 1.1, r * .8), (r * 1.45, r * 1.25)], mat, at=(x, y, b), sides=16)
        for j in range(10):
            for t in (0, 1): an = TAU * (j + t * .5) / 10; k.tube([(x + math.cos(an) * r * .9, y + math.sin(an) * r * .9, b + r * .45 * t), (x + math.cos(an) * r * 1.1, y + math.sin(an) * r * 1.1, b + r * (.4 + .45 * t)), (x + math.cos(an) * r * 1.42, y + math.sin(an) * r * 1.42, b + r * (.42 + .5 * t))], [r * .2, r * .17, r * .05], mat, sides=5, steps=2)
    else: k.lathe([(r * .86, 0), (r * .92, r * .15), (r * 1.3, r * .5), (r * 1.34, r * .62)], mat, at=(x, y, b), sides=20)
    k.box((x, y, z + h - r * .17), (r * 2.9, r * 2.9, r * .34), mat, bevel=r * .04)


def arch_wall(k, m, at, w, h, depth, open_w, spring, mat, rot=0.0, key=True, n=18, trim=None):
    """A wall panel pierced by a round arch, at its foot's centre, facing -Y before turning by rot."""
    r = open_w / 2; C, S_ = math.cos(rot), math.sin(rot); X, Y, Z = at
    def Pt(a, o, z): return (X + a * C - o * S_, Y + a * S_ + o * C, Z + z)
    inn = [(-r, 0)] + [(-r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(r, 0)]; out = [(-w / 2, 0)] + [(-w / 2 + w * i / n, h) for i in range(n + 1)] + [(w / 2, 0)]; V, F = [], []; N = len(inn)
    for o in (-depth / 2, depth / 2): V += [Pt(a, o, z) for a, z in inn] + [Pt(a, o, z) for a, z in out]
    B = 2 * N
    for i in range(N - 1): F += [(i, i + 1, N + i + 1, N + i), (B + i, B + N + i, B + N + i + 1, B + i + 1), (i, B + i, B + i + 1, i + 1), (N + i, N + i + 1, B + N + i + 1, B + N + i)]
    F += [(0, N, B + N, B), (N - 1, B + N - 1, B + 2 * N - 1, 2 * N - 1)]; k.mesh(V, F, mat); trim = trim or m.carve
    if key:
        c = 13
        for i in range(c):
            a0, a1 = math.pi * (i + .04) / c, math.pi * (i + .96) / c; q = []; big = 1.32 if i == c // 2 else 1.2
            for o in (-depth / 2 - .02, -depth / 2 + .01):
                for a, rr in ((a0, r), (a1, r), (a1, r * big), (a0, r * big)): q.append(Pt(-rr * math.cos(a), o, spring + rr * math.sin(a)))
            k.mesh(q, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], trim, var=.07)
        for s in (-1, 1): k.box(Pt(s * r * 1.08, -depth / 2 - .008, spring - r * .06), (r * .34, .05, r * .12), trim, rot=(0, 0, rot))


def ivy(k, m, face, at, w, h, n=9, leaf=.035):
    """Climbs a wall from its foot, thick below, thin above."""
    R = k.rng
    for i in range(n):
        a = R.uniform(-w / 2, w / 2); top = h * R.uniform(.35, 1); pts = []; z = 0
        while z < top: pts.append(P(face, at, a, .012, z)); a += R.uniform(-.06, .06); z += .1
        if len(pts) < 2: continue
        k.tube(pts, .006, m.bark, sides=4, steps=2)
        for j, p in enumerate(pts): s = .075 * (1 - .5 * j / len(pts)) * R.uniform(.7, 1.3); r = (s, .025, s) if face == 'y' else (.025, s, s); k.leaves(P(face, p, R.uniform(-.03, .03), .012, 0), r, int(34 * s / .07) + 8, leaf, m.leaf if (i + j) % 3 else m.leaf2, vary=.5, under=-1)


def tufts(k, m, spots, h=.06, n=9, mat=None):
    """Grass that grows where walls meet the ground."""
    V, F, T = [], [], []; R = k.rng
    for x, y in spots:
        t = R.uniform(-.1, .12)
        for i in range(n): a = R.uniform(0, TAU); q = R.uniform(0, .04); H = h * R.uniform(.5, 1.3); l = R.uniform(.2, .8) * H; bx, by = x + math.cos(a) * q, y + math.sin(a) * q; b = len(V); px, py = -math.sin(a) * .007, math.cos(a) * .007; V += [(bx - px, by - py, 0), (bx + px, by + py, 0), (bx + math.cos(a) * l * .4, by + math.sin(a) * l * .4, H * .65), (bx + math.cos(a) * l, by + math.sin(a) * l, H)]; F += [(b, b + 1, b + 2), (b + 1, b + 3, b + 2), (b + 2, b + 3, b)]; T += [t] * 4
    if V: k.mesh(V, F, mat or m.leaf, tones=T)


def round_edge(k, w, d, n=40, out=.06):
    """Spots scattered round a w by d footprint, for tufts and stones."""
    R = k.rng; L = []
    for i in range(n):
        q = R.random() * 2 * (w + d); s = R.uniform(0, out)
        if q < w: L.append((q - w / 2, -d / 2 - s))
        elif q < w + d: L.append((w / 2 + s, q - w - d / 2))
        elif q < 2 * w + d: L.append((q - w - d - w / 2, d / 2 + s))
        else: L.append((-w / 2 - s, q - 2 * w - d - d / 2))
    return L


def barrel(k, m, at, r=.055, h=.14):
    x, y, z = at; k.lathe([(r * .82, 0), (r, h * .3), (r * 1.04, h * .5), (r, h * .7), (r * .82, h)], m.wood, at=at, sides=14); [k.lathe([(r * q, 0), (r * q, .012)], m.iron, at=(x, y, z + h * t), sides=14) for t, q in ((.16, .95), (.78, .96))]; k.cyl((x, y, z + h - .008), r * .78, .006, m.oak, sides=14)


def crate(k, m, at, s=.13, rot=0.0):
    x, y, z = at; k.box((x, y, z + s / 2), (s * .94, s * .94, s * .94), m.wood, rot=(0, 0, rot)); C, S_ = math.cos(rot), math.sin(rot)
    for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        for q in (-1, 1): X, Y = a * s / 2 + b * q * s * .42, b * s / 2 + a * q * s * .42; k.box((x + X * C - Y * S_, y + X * S_ + Y * C, z + s / 2), (.02, .02, s), m.woodx, rot=(0, 0, rot), var=.06)
    for q in (.03, s - .015): k.box((x, y, z + q), (s + .012, s + .012, .022), m.woodx, rot=(0, 0, rot), var=.05)


def fence(k, m, a, b, h=.2, gap=.07):
    a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; d = (b - a) / L; ang = math.atan2(d.y, d.x)
    for i in range(int(L / gap) + 1): p = a + d * min(L, i * gap); H = h * k.rng.uniform(.9, 1.08); k.box((p.x, p.y, H / 2), (.03, .014, H), m.wood, rot=(k.rng.uniform(-.04, .04), k.rng.uniform(-.04, .04), ang), var=.09)
    for z in (.32, .75): k.box(((a.x + b.x) / 2, (a.y + b.y) / 2, h * z), (L, .016, .022), m.woodx, rot=(0, 0, ang))


def flags(k, m, pts, s=.12, h=.02, mat=None):
    """Loose paving stones."""
    for x, y in pts: k.box((x, y, h / 2), (s * k.rng.uniform(.75, 1.2), s * k.rng.uniform(.7, 1.1), h), mat or m.slab, rot=(0, 0, k.rng.uniform(-.3, .3)), bevel=.006, var=.09)
