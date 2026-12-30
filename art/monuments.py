"""Real places, standing in the world as they stand in ours, a little smaller."""
import math
from mathutils import Vector
from ink import model
from stuff import *
C, S_ = math.cos, math.sin


def around(n, r, a0=0.0, at=(0, 0)): return [(at[0] + C(a0 + TAU * i / n) * r, at[1] + S_(a0 + TAU * i / n) * r, a0 + TAU * i / n) for i in range(n)]


def disc(k, mat, r, z, h, sides=48, at=(0, 0), **kw): return k.cyl((at[0], at[1], z), r, h, mat, sides=sides, **kw)


def cornice(k, m, r, z, sides=48, s=1.0, at=(0, 0), dent=0, mat=None):
    mat = mat or m.carve; [disc(k, mat, r + a * s, z + b * s, c * s, sides, at) for a, b, c in ((.02, 0, .03), (.05, .03, .025), (.09, .055, .035))]
    for x, y, a in around(dent, r + .045 * s, 0, at) if dent else (): k.box((x, y, z + .018 * s), (.05 * s, .03 * s, .03 * s), mat, rot=(0, 0, a))


def figure(k, mat, at, h, turn=0.0):
    """A draped statue."""
    x, y, z = at; o = k.empty(at, rot=(0, 0, turn)); k.lathe([(h * .15, 0), (h * .12, h * .3), (h * .09, h * .5), (h * .125, h * .74), (h * .05, h * .82)], mat, sides=14, folds=6, fold=.1, parent=o); k.ball((0, 0, h * .9), (h * .06, h * .065, h * .08), mat, detail=2, parent=o); [k.tube([(q * h * .11, 0, h * .74), (q * h * .17, -h * .05, h * .56), (q * h * .07, -h * .13, h * .5)], [h * .04, h * .035, h * .025], mat, sides=6, parent=o) for q in (-1, 1)]


@model('rotunda', foot=(6, 6), res=.85, sheet='wonders')
def rotunda(k):
    """The Palace of Fine Arts in San Francisco: an open octagon under a great dome, with paired Corinthian columns."""
    m = S(k); n, R = 8, 1.5; disc(k, m.slab, 2.35, 0, .08); disc(k, m.slab, 2.2, .08, .08); disc(k, m.pave, 2.05, .16, .06); H = 1.75; a0 = math.pi / 8
    for i in range(n):
        a = a0 + TAU * (i + .5) / n; w = 2 * R * math.tan(math.pi / n); arch_wall(k, m, (C(a) * R, S_(a) * R, .22), w, H, .36, w * .62, .92, m.carved2, rot=a + math.pi / 2)
        b = a0 + TAU * i / n; [column(k, m, (C(b) * (R + .3) + C(b + math.pi / 2) * s * .13, S_(b) * (R + .3) + S_(b + math.pi / 2) * s * .13, .32), .075, 1.5, flutes=12, order='corinth') for s in (-1, 1)]; k.box((C(b) * (R + .26), S_(b) * (R + .26), .27), (.5, .56, .12), m.carve, rot=(0, 0, b), bevel=.01); k.box((C(b) * (R + .26), S_(b) * (R + .26), 1.9), (.46, .54, .14), m.carve, rot=(0, 0, b), bevel=.01); k.box((C(b) * R * .99, S_(b) * R * .99, 1.1), (.3, .3, H), m.carved2, rot=(0, 0, b))
    cornice(k, m, R + .22, 1.97, 8, 1.5, dent=0); disc(k, m.carved2, R + .12, 2.1, .62, 8)
    for i in range(n):                                                   # the attic: relief panels between draped figures
        a = a0 + TAU * (i + .5) / n; c = R * C(math.pi / n) + .16; w = .9; k.box((C(a) * c, S_(a) * c, 2.42), (.05, w, .44), m.slab, rot=(0, 0, a)); [figure(k, m.carve, (C(a) * (c + .03) + C(a + math.pi / 2) * q, S_(a) * (c + .03) + S_(a + math.pi / 2) * q, 2.24), .36, a + math.pi / 2 + k.rng.uniform(-.5, .5)) for q in (-.32, -.16, 0, .16, .32)]; b = a0 + TAU * i / n; figure(k, m.carve, (C(b) * (R + .32), S_(b) * (R + .32), 1.97), .62, b + math.pi / 2); k.box((C(b) * (R + .08), S_(b) * (R + .08), 2.42), (.22, .28, .62), m.carve, rot=(0, 0, b), bevel=.01)
    cornice(k, m, R + .16, 2.72, 8, 1.3); disc(k, m.carved2, R * .98, 2.84, .16, 8); disc(k, m.carve, R * .95, 2.98, .06, 40); P_ = [(R * .93, 3.02), (R * .9, 3.25), (R * .8, 3.52), (R * .62, 3.78), (R * .36, 3.95), (.12, 4.02), (0, 4.03)]; k.lathe(P_, m.clay, sides=56); [k.tube([(C(a) * r * 1.004, S_(a) * r * 1.004, z + .006) for r, z in P_[:-1]], .012, m.lead, sides=4, steps=3) for _, _, a in around(24, 1)]; [k.tube([(C(a) * r * 1.005, S_(a) * r * 1.005, z) for _, _, a in around(40, 1)] + [(r * 1.005, 0, z)], .014, m.carve, sides=4, steps=1) for r, z in ((P_[1][0], P_[1][1]), (P_[2][0], P_[2][1]))]
    [k.leaves((x, y, .16), (.2, .18, .17), 260, .035, m.leaf, vary=.5, heart=m.leaf2) for x, y, a in around(13, 2.25, .3) if k.rng.random() < .8]; tufts(k, m, [(x, y) for x, y, _ in around(60, 2.42)])


@model('taj', foot=(7, 7), res=.75, sheet='wonders')
def taj(k):
    """The Taj Mahal: white marble on a raised terrace, four leaning-out minarets, the great iwans, the onion dome."""
    m = S(k); W = m.marble; k.box((0, 0, .06), (6.3, 6.3, .12), m.clay, bevel=.01); k.box((0, 0, .3), (5.6, 5.6, .42), W, bevel=.012); B = .51; [k.box((s * 2.8 * (f == 0) + (i - 12) * .22 * (f == 1), s * 2.8 * (f == 1) + (i - 12) * .22 * (f == 0), .3), (.012 if f == 0 else .15, .012 if f == 1 else .15, .3), m.carve, var=.05) for s in (-1, 1) for f in (0, 1) for i in range(25)]; k.box((0, -2.95, .2), (1.0, .4, .3), W, bevel=.01); [k.box((0, -3.0 - i * .07, .36 - i * .07), (1.0, .3, .06), W) for i in range(5)]
    b, c = 1.45, .5; O = [(b, -b + c), (b, b - c), (b - c, b), (-b + c, b), (-b, b - c), (-b, -b + c), (-b + c, -b), (b - c, -b)]; H = 1.42; k.mesh([(x, y, B) for x, y in O] + [(x, y, B + H) for x, y in O], [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)] + [tuple(range(8, 16))], W)
    def niche(f, at, w, h, dep=.09):                                     # a pointed iwan: frame, deep shade, a half dome, a screen and an inlaid border
        r = w / 2; A = [(-r, 0)] + [(-r * C(math.pi * .5 * i / 7) ** .85, h * .62 + S_(math.pi * .5 * i / 7) * h * .36) for i in range(8)]; pt = A + [(-x, z) for x, z in reversed(A[:-1])]; V = [f(at, x, .006, z) for x, z in pt]; k.mesh(V, [tuple(range(len(V)))], m.dark); k.mesh(V, [tuple(reversed(range(len(V))))], m.dark)
        V2 = [f(at, x * .8, .012, z * .84) for x, z in pt]; k.mesh(V2 + V, [(i, i + 1, len(V2) + i + 1, len(V2) + i) for i in range(len(V) - 1)], m.carve); k.tube([f(at, x * 1.05, .012, z * 1.02) for x, z in pt], .009, m.carve, sides=5, steps=2); [k.box(Vector(f(at, x, .014, h * .52)), (.012,) * 2 + (h * 1.18,), m.carve) for x in (-r * 1.22, r * 1.22)]
        k.tube([f(at, -r * 1.22, .014, h * 1.12), f(at, r * 1.22, .014, h * 1.12)], .009, m.carve, sides=5, steps=1); [k.tube([f(at, x * w * .1, .016, 0), f(at, x * w * .1, .016, h * .5)], .004, W, sides=4, steps=1) for x in range(-3, 4)]
    def Face(a): u, o = Vector((-S_(a), C(a), 0)), Vector((C(a), S_(a), 0)); return lambda at, x, out, z: tuple(o * (at[0] + out) + u * (at[1] + x) + Vector((0, 0, at[2] + z)))
    for i in range(4):
        f = Face(math.pi / 2 * i); a = math.pi / 2 * i; k.box(Vector(f((b, 0, B + .86), 0, .03, 0)), (.12, 1.02, 1.72), W, rot=(0, 0, a), bevel=.006); niche(f, (b + .092, 0, B), .68, 1.42); [niche(f, (b, q * .73, B + z), .2, .5) for q in (-1, 1) for z in (.06, .74)]; g = Face(a + math.pi / 4); d = (b - c / 2) * math.sqrt(2); [niche(g, (d, 0, B + z), .34, .5) for z in (.06, .74)]; [k.lathe([(.022, 0), (.02, 1.86), (.034, 1.9), (.014, 1.98), (.004, 2.06)], W, at=f((b + .08, q * .5, B), 0, 0, 0), sides=8) for q in (-1, 1)]; [k.lathe([(.018, 0), (.016, 1.5), (.028, 1.54), (.003, 1.66)], W, at=f((b, q * (b - c), B), 0, 0, 0), sides=8) for q in (-1, 1)]
    k.box((0, 0, B + H + .03), (2.7, 2.7, .05), W); onion = lambda r, x, y, z, s=40: k.lathe([(r * .9, 0), (r * 1.02, r * .28), (r * 1.08, r * .62), (r * .98, r * 1.05), (r * .68, r * 1.5), (r * .28, r * 1.86), (r * .06, r * 2.06), (r * .03, r * 2.1)], W, at=(x, y, z), sides=s); disc(k, W, .66, B + H, .52, 40); [disc(k, m.carve, .68, B + H + z, .03, 40) for z in (.1, .44)]; onion(.72, 0, 0, B + H + .5); z = B + H + .5 + .72 * 2.05; k.lathe([(.12, -.06), (.05, .02), (.06, .08), (.02, .14), (.045, .2), (.012, .26), (.03, .32), (.004, .42)], m.lead, at=(0, 0, z), sides=12)
    def chhatri(x, y, z, r): disc(k, W, r * 1.25, z, .03, 16, (x, y)); [k.cyl((a, b_, z + .03), r * .09, r * 1.3, W, sides=8) for a, b_, _ in around(8, r, 0, (x, y))]; disc(k, W, r * 1.45, z + .03 + r * 1.3, .025, 16, (x, y)); disc(k, W, r * 1.05, z + .05 + r * 1.3, .03, 16, (x, y)); onion(r * .95, x, y, z + .08 + r * 1.3, 24); k.lathe([(.02, 0), (.025, .03), (.004, .1)], m.lead, at=(x, y, z + .08 + r * 3.25), sides=8)
    [chhatri(x, y, B + H + .05, .21) for x, y, _ in around(4, 1.23, math.pi / 4)]
    for x, y, a in around(4, 2.55 * math.sqrt(2) * .98, math.pi / 4):
        k.lathe([(.3, B), (.3, B + .1), (.215, B + .14), (.17, B + 2.75)], W, at=(x, y, 0), sides=20); [(k.lathe([(.18, 0), (.29, .06), (.29, .12)], W, at=(x, y, B + z), sides=20), [k.box((p, q, B + z + .15), (.01, .02, .06), W, rot=(0, 0, t)) for p, q, t in around(16, .28, 0, (x, y))]) for z in (.95, 1.85, 2.7)]; chhatri(x, y, B + 2.82, .15); [disc(k, m.carve, .2 - .012 * i, B + .3 + i * .3, .008, 20, (x, y)) for i in range(8)]
    [cy(k, m, x, -3.0 + 0 * x) for x in (-2.6, -1.9, 1.9, 2.6)]


def cy(k, m, x, y, h=.8): k.leaves((x, y, h * .5), (.11, .11, h * .5), 320, .032, m.leaf2, vary=.4, droop=-.6, heart=m.leaf2)


@model('eiffel', foot=(4, 4), res=.8, sheet='wonders')
def eiffel(k):
    """The Eiffel Tower: four lattice legs curving into one, three platforms, the arches between the feet."""
    m = S(k); I = k.mat('puddled', .24, photo='rusty_metal_02', scale=.9, amount=.6, bump=.2, spec=.2); H = 8.2; hw = lambda z: 1.72 * math.exp(-z / H * 3.05) + .035; th = lambda z: max(.0, .47 * (1 - z / (H * .56))) + .06
    for x, y, _ in around(4, 1.5 * math.sqrt(2), math.pi / 4): k.box((x, y, .1), (.78, .78, .2), m.ashlar, bevel=.012); k.box((x * .99, y * .99, .24), (.62, .62, .1), m.carve, bevel=.01)
    n = 30; Z = [H * .93 * (1 - (1 - i / n) ** 1.45) for i in range(n + 1)]; bar = lambda a, b, r: k.tube([a, b], r, I, sides=4, steps=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            def cor(z): o = hw(z); i = max(o - th(z), .0); return [Vector((sx * a, sy * b, .28 + z)) for a, b in ((o, o), (i, o), (i, i), (o, i))]
            for j in range(n):
                A, B = cor(Z[j]), cor(Z[j + 1]); f = 1 - .6 * j / n
                if Z[j] < H * .56:
                    for q in range(4): bar(A[q], B[q], .026 * f); r = (q + 1) % 4; bar(A[q], B[r], .011 * f); bar(A[r], B[q], .011 * f); bar(B[q], B[r], .013 * f)
                else: bar(A[0], B[0], .02 * f)
    for j in range(n):
        if Z[j] >= H * .3:
            a, b = hw(Z[j]), hw(Z[j + 1]); z0, z1 = .28 + Z[j], .28 + Z[j + 1]; f = 1 - .55 * j / n
            for q in range(4): p = lambda s, w, z: Vector((s * w, -w, z)) if q == 0 else Vector((w, s * w, z)) if q == 1 else Vector((s * w, w, z)) if q == 2 else Vector((-w, s * w, z)); bar(p(-1, a, z0), p(1, b, z1), .01 * f); bar(p(1, a, z0), p(-1, b, z1), .01 * f); bar(p(-1, b, z1), p(1, b, z1), .012 * f)
    for z, w, h in ((1.32, 1.22, .22), (2.75, .8, .17), (7.55, .19, .12)):
        k.box((0, 0, z + .28), (w * 2, w * 2, h * .5), I, bevel=.01); k.box((0, 0, z + .28 + h * .45), (w * 2.1, w * 2.1, .03), m.dark); c = int(w * 26)
        for q in range(4):
            for i in range(c + 1): s = (i / c * 2 - 1) * w * 1.03; p = [(s, -w * 1.03), (w * 1.03, s), (s, w * 1.03), (-w * 1.03, s)][q]; k.box((*p, z + .28 + h * .62), (.012, .012, .09), I); k.box((*[v * .985 for v in p], z + .28), (.03, .03, h * .45), m.carved2 if i % 2 else I)
            k.tube([[(-w * 1.03, -w * 1.03), (w * 1.03, -w * 1.03)], [(w * 1.03, -w * 1.03), (w * 1.03, w * 1.03)], [(-w * 1.03, w * 1.03), (w * 1.03, w * 1.03)], [(-w * 1.03, -w * 1.03), (-w * 1.03, w * 1.03)]][q][e] + (z + .28 + h * .62 + .045,) for e in (0, 1)) if False else None
    for q in range(4):                                                   # the decorative arches
        for r, t in ((1.0, .03), (.9, .022)):
            pts = [(C(a) * r * 1.02, .3 + S_(a) * r * 1.12) for a in (math.pi * i / 22 for i in range(23))]; o = 1.4; k.tube([[(x, -o - .0 + z * .2, z), (o - z * .2, x, z), (x, o - z * .2, z), (-o + z * .2, x, z)][q] for x, z in pts], t, I, sides=5, steps=1)
        for i in range(23): a = math.pi * i / 22; a1, a2 = [(C(a) * r * 1.02, .3 + S_(a) * r * 1.12) for r in (.9, 1.0)]; o = 1.4; f = lambda x, z: [(x, -o + z * .2, z), (o - z * .2, x, z), (x, o - z * .2, z), (-o + z * .2, x, z)][q]; bar(Vector(f(*a1)), Vector(f(*a2)), .01)
    disc(k, I, .13, 7.95, .16, 12); disc(k, m.lit, .1, 8.1, .1, 10); k.lathe([(.12, 8.2), (.08, 8.32), (.03, 8.4)], I, sides=12); k.tube([(0, 0, 8.35), (0, 0, 9.05)], .018, I, sides=5, steps=1); [k.box((0, 0, 8.5 + i * .1), (.12 - i * .015, .012, .012), I) for i in range(5)]
    tufts(k, m, [(k.rng.uniform(-1.9, 1.9), k.rng.uniform(-1.9, 1.9)) for _ in range(60)])


@model('colosseum', foot=(8, 7), res=.68, sheet='wonders')
def colosseum(k):
    """The Colosseum: three storeys of arches and an attic, the outer wall broken away to show the ring behind, and the arena floor."""
    m = S(k); A, B_, N = 3.1, 2.6, 44; T = m.sandy = k.mat('travertine', .66, photo='white_sandstone_blocks_02', scale=1.1, amount=1.0, bump=1.0, over=('mossy_cobblestone', .15, 'any')); dk = k.mat('ruin', .5, photo='castle_brick_01', scale=1.0, amount=1.1, bump=1.0)
    def ring_(a, b, z, h, keep, spring, op, dep, col=True, mat=T):
        for i in range(N):
            if not keep(i): continue
            t0, t1 = TAU * i / N, TAU * (i + 1) / N; p0, p1 = Vector((C(t0) * a, S_(t0) * b, z)), Vector((C(t1) * a, S_(t1) * b, z)); c = (p0 + p1) / 2; d = p1 - p0; w = d.length; an = math.atan2(d.y, d.x); arch_wall(k, m, tuple(c), w * 1.03, h, dep, w * op, h * spring, mat, rot=an, key=False, n=10); o = Vector((d.y, -d.x, 0)).normalized()
            if col: q = p0 + o * dep * .55; k.cyl(tuple(q), .032, h * .82, m.carve, sides=8, r2=.028); k.box((q.x, q.y, z + h * .85), (.09, .09, .05), m.carve, rot=(0, 0, an)); k.box((c.x + o.x * dep * .5, c.y + o.y * dep * .5, z + h * .94), (w * 1.04, .09, h * .1), m.carve, rot=(0, 0, an), bevel=.006)
    whole = lambda i: 12 < i < 41 or i < 0; out = lambda i: (i % N) in set(list(range(0, 6)) + list(range(17, 44)))
    k.mesh([(0, 0, .02)] + [(C(t) * (A + .5), S_(t) * (B_ + .5), .012) for t in (TAU * i / 60 for i in range(60))], [(0, i + 1, (i + 1) % 60 + 1) for i in range(60)], m.pave)
    for s, h in enumerate((.62, .6, .58)): z = .05 + sum((.62, .6, .58)[:s]); ring_(A, B_, z, h, out, .5, .56, .2)
    z = 1.85
    for i in range(N):
        if out(i) and out(i + 1) and out(i - 1): t = TAU * (i + .5) / N; an = math.atan2(C(t) * B_, -S_(t) * A); hh = .52; k.box((C(t) * A, S_(t) * B_, z + hh / 2), (A * TAU / N * 1.02, .17, hh), T, rot=(0, 0, an)); k.box((C(t) * (A + .1), S_(t) * (B_ + .1), z + hh + .02), (A * TAU / N * 1.03, .22, .05), m.carve, rot=(0, 0, an)); k.box((C(t) * (A + .092), S_(t) * (B_ + .092), z + hh * .5), (.1, .012, .12), m.dark, rot=(0, 0, an)) if i % 2 else None
    for s, h in enumerate((.62, .56)): ring_(A - .5, B_ - .5, .05 + s * .62, h, lambda i: True, .5, .52, .18, False, dk)
    for r in range(7):                                                   # the seating, worn down to its vaults
        a, b, zz = A - .72 - r * .22, B_ - .72 - r * .22, 1.0 - r * .145; n = 60
        for i in range(n):
            if k.rng.random() < .13: continue
            t = TAU * (i + .5) / n; an = math.atan2(C(t) * b, -S_(t) * a); L = math.hypot(S_(t) * a, C(t) * b) * TAU / n; k.box((C(t) * a, S_(t) * b, zz / 2 + .03), (L * .96, .2, zz * k.rng.uniform(.88, 1.03)), dk if (i * 7 + r) % 3 else T, rot=(0, 0, an), var=.08, rough=.012)
    [k.box((x, y, .12), (.035, 2 * math.sqrt(max(0, 1 - (x / 1.05) ** 2)) * .72, .22), dk) for x, y in ((i * .12 - .9, 0) for i in range(16))]; k.box((.62, 0, .25), (.75, 1.1, .03), m.sand)
    [k.rock((C(t) * (A + r), S_(t) * (B_ + r), .02), (.09, .07, .06), T) for t, r in ((k.rng.uniform(.85, 2.4), k.rng.uniform(-.3, .3)) for _ in range(22))]; tufts(k, m, [(C(t) * (A + .45), S_(t) * (B_ + .45)) for t in (k.rng.uniform(0, TAU) for _ in range(60))])


@model('bigben', foot=(5, 2), res=.95, sheet='wonders')
def bigben(k):
    """The clock tower at Westminster, with a wing of the palace."""
    m = S(k); L = k.mat('anston', .62, photo='sandstone_cracks', scale=1.2, amount=1.0, bump=.6, grime=.3); x0 = 1.55; w = .74; H = 3.7; k.box((x0, 0, .1), (w + .22, w + .22, .2), m.ashlar, bevel=.01); k.box((x0, 0, H / 2), (w, w, H), L)
    for f in 'yx':
        at = (x0, -w / 2, 0) if f == 'y' else (x0 + w / 2, 0, 0)
        for i in range(7): put(k, f, at, (i - 3) * w / 6.4, .018, H / 2, .032 if i in (0, 6) else .02, .045, H, m.carve)
        for z in range(9): put(k, f, at, 0, .02, .3 + z * .4, w, .04, .03, m.carve); [put(k, f, at, (i - 2.5) * w / 6.4, .004, .3 + z * .4 + .2, w / 6.4 * .5, .01, .24, m.glass) for i in range(6) if (z + i) % 7]
        c = P(f, at, 0, .1, 4.12); put(k, f, at, 0, .03, 4.12, w * 1.14, .13, .82, L); k.cyl(P(f, at, 0, .09, 4.12), .31, .03, m.led if False else m.chalk, sides=40, rot=(math.pi / 2, 0, 0) if f == 'y' else (0, math.pi / 2, 0)); ring(k, m.iron, P(f, at, 0, .125, 4.12), .3, .335, .03, f, 0, TAU, 36); ring(k, m.dark, P(f, at, 0, .125, 4.12), .215, .228, .012, f, 0, TAU, 36); ring(k, m.carve, P(f, at, 0, .12, 4.12), .35, .38, .04, f, 0, TAU, 36)
        for i in range(12): a = TAU * i / 12; k.tube([P(f, at, S_(a) * .24, .125, 4.12 + C(a) * .24), P(f, at, S_(a) * .29, .125, 4.12 + C(a) * .29)], .009, m.black, sides=4, steps=1)
        k.tube([P(f, at, -.02, .135, 4.08), P(f, at, .1, .135, 4.27)], .013, m.black, sides=5, steps=1); k.tube([P(f, at, .02, .14, 4.15), P(f, at, -.2, .14, 4.0)], .009, m.black, sides=5, steps=1)
        for i in range(8): put(k, f, at, (i - 3.5) * .098, .05, 4.72, .045, .06, .3, m.carve); put(k, f, at, (i - 3.5) * .098 + .049, .01, 4.7, .05, .01, .26, m.black)
    k.box((x0, 0, 4.57), (w + .22, w + .22, .05), m.carve, bevel=.008); k.box((x0, 0, 4.72), (w * .92, w * .92, .3), m.black); k.box((x0, 0, 4.89), (w + .2, w + .2, .05), m.carve, bevel=.008)
    def spire(z, a, b, h, mat): k.mesh([(x0 + p * a, q * a, z) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x0 + p * b, q * b, z + h) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)] + [(4, 5, 6, 7)], mat)
    spire(4.91, .46, .27, .42, m.slates); k.box((x0, 0, 5.42), (.5, .5, .2), m.lit); [k.box((x0 + p * .23, q * .23, 5.42), (.05, .05, .22), m.carve) for p in (-1, 1) for q in (-1, 1)]; k.box((x0, 0, 5.54), (.62, .62, .035), m.carve); spire(5.55, .31, .03, .85, m.slates); k.lathe([(.03, 0), (.045, .05), (.01, .1), (.006, .28)], m.lead, at=(x0, 0, 6.38), sides=8); [k.lathe([(.05, 0), (.04, .22), (.055, .25), (.004, .5)], m.carve, at=(x0 + p * .43, q * .43, 4.6), sides=8) for p in (-1, 1) for q in (-1, 1)]; [k.lathe([(.05, 0), (.035, .1), (.004, .24)], m.slates, at=(x0 + p * .33 * (f == 0), q * .33 * (f == 1), 5.05), sides=8) for f in (0, 1) for p in (-1, 1) for q in (-1, 1)]
    W, D, h = 3.2, .95, 1.35; k.box((-.45, .05, h / 2), (W, D, h), L); gable(k, m, (-.45, .05, h), W, D, .42, over=.03, along='x', mat=m.slate, end=L, tile=(.06, .07), verge=False)
    for i in range(12):
        x = -.45 - W / 2 + (i + .5) * W / 12; at = (x, .05 - D / 2, 0); put(k, 'y', at, W / 24, .05, h / 2, .05, .1, h, m.carve); k.lathe([(.032, 0), (.026, .16), (.036, .18), (.002, .36)], m.carve, at=(x + W / 24, -.48, h), sides=6); [window(k, m, (x, .05 - D / 2, z), .13, .3, 'y', arch=True, bars=(2, 3), sill=False, lit=(i * 3 + int(z * 5)) % 4 == 0) for z in (.32, .86)]; put(k, 'y', at, 0, .02, 1.28, W / 12, .05, .05, m.carve)
    [put(k, 'y', (-.45, .05 - D / 2, 0), 0, .015, z, W, .04, .03, m.carve) for z in (.1, .64)]; tufts(k, m, round_edge(k, 4.2, 1.1, 50))


@model('pisa', foot=(3, 3), res=1.0, sheet='wonders')
def pisa(k):
    """The leaning tower: eight storeys, six of them open galleries."""
    m = S(k); W = m.marble; disc(k, m.slab, 1.05, 0, .05); disc(k, m.pave, .95, .05, .03); J = k.empty((0, 0, .05), rot=(0, math.radians(5.4), .5)); k.root, old = J, k.root; R = .52; H = [.62] + [.4] * 6 + [.42]; z = 0
    for s, h in enumerate(H):
        r = R if s < 7 else R * .78; disc(k, W, r * (.98 if s == 0 or s == 7 else .8), z, h, 30); n = 15 if s == 0 else 30 if s < 7 else 12
        for x, y, a in around(n, r * (1 if s == 0 else .97)):
            k.cyl((x, y, z + .02), .026 if s == 0 else .015, h * .72, W, sides=8, r2=.022 if s == 0 else .013); k.box((x, y, z + h * .76), (.055, .05, .03), W, rot=(0, 0, a)); b = a + math.pi / n; w = TAU * r / n; q = 7
            pts = [(C(a + (b - a) * 2 * i / q) * r * 1.0, S_(a + (b - a) * 2 * i / q) * r * 1.0, z + h * .77 + S_(math.pi * i / q) * w * .5) for i in range(q + 1)]; k.tube(pts, .017, W, sides=5, steps=1)
            if s == 0 or s == 7: k.box((C(b) * r * .985, S_(b) * r * .985, z + h * .42), (.012, w * .42, h * .3), m.dark, rot=(0, 0, b))
            else: k.box((C(b) * r * .803, S_(b) * r * .803, z + h * .4), (.01, w * .5, h * .5), m.carved2, rot=(0, 0, b))
        z += h; cornice(k, m, r, z - .03, 40, .55, mat=W)
        if s == 6: [k.box((x, y, z + .05), (.008, .012, .07), m.iron, rot=(0, 0, a)) for x, y, a in around(36, R * .98)]
    disc(k, W, R * .74, z, .05, 30); [k.box((x, y, z + .08), (.008, .012, .08), m.iron, rot=(0, 0, a)) for x, y, a in around(28, R * .74)]; k.tube([(0, 0, z), (0, 0, z + .34)], .008, m.iron, sides=5, steps=1); k.sheet(lambda u, v: (.01 + u * .2, .02 * math.sin(u * 6), z + .2 + v * .12), m.sail, 8, 4); k.root = old; tufts(k, m, [(x, y) for x, y, _ in around(40, 1.1)])


@model('pyramid', foot=(8, 8), res=.6, sheet='wonders')
def pyramid(k):
    """The Great Pyramid with its last casing stones, two queens' pyramids, and the Sphinx."""
    m = S(k); B = k.mat('giza', .6, photo='sandstone_blocks_05', scale=.8, amount=1.0, bump=1.0); R = k.rng
    def pyr(x, y, w, n, cap):
        h = w * .63 / n
        for i in range(n):
            q = w * (1 - i / n); z = i * h; c = max(3, round(q / (h * 2.0))); k.box((x, y, z + h / 2), (q - .04, q - .04, h), B)
            for f in range(2):
                for j in range(c):
                    if R.random() < .05 and i < n * .85: continue
                    s = -q / 2 + (j + .5) * q / c; g = R.uniform(-.012, .012); k.box((x + s, y - q / 2 + .03 + g, z + h / 2) if f == 0 else (x + q / 2 - .03 + g, y + s, z + h / 2), ((q / c - .008, .09, h - .006) if f == 0 else (.09, q / c - .008, h - .006)), B, var=.1, rough=.008)
        if cap: z = n * h * .8; q = w * .2; t = n * h * 1.02; k.mesh([(x - q / 2 - .02, y - q / 2 - .02, z), (x + q / 2 + .02, y - q / 2 - .02, z), (x + q / 2 + .02, y + q / 2 + .02, z), (x - q / 2 - .02, y + q / 2 + .02, z), (x, y, t)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m.carve)
    k.ball((0, 0, -.12), (4.4, 4.4, .2), m.sand, lumps=.1, detail=4); pyr(-.5, .7, 4.4, 26, True); pyr(2.9, 1.9, 1.35, 10, False); pyr(2.95, .2, 1.2, 9, False)
    J = k.empty((1.5, -2.75, .02), rot=(0, 0, math.pi * .5 - .6)); s = k.mat('sphinx', .56, photo='rock_face_03', scale=1.0, amount=1.0, bump=1.0); k.box((0, .35, .06), (.95, 2.0, .12), s, parent=J, rough=.03); k.tube([(0, 1.1, .3), (0, .6, .36), (0, 0, .4), (0, -.25, .45)], [.24, .3, .27, .22], s, sides=14, parent=J); [k.tube([(q * .22, -.15, .2), (q * .22, -.5, .16), (q * .22, -1.0, .15)], [.13, .11, .11], s, sides=9, parent=J) for q in (-1, 1)]; [k.ball((q * .26, .85, .24), (.16, .32, .22), s, detail=3, parent=J) for q in (-1, 1)]
    k.ball((0, -.38, .86), (.155, .16, .2), s, detail=3, parent=J); k.mesh([(-.18, -.28, 1.04), (.18, -.28, 1.04), (.3, -.24, .55), (-.3, -.24, .55), (-.14, -.12, 1.08), (.14, -.12, 1.08), (.26, -.05, .5), (-.26, -.05, .5)], [(0, 1, 2, 3), (5, 4, 7, 6), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], s, parent=J); [k.ball((q * .06, -.52, .9), (.03, .02, .018), m.dark, detail=2, parent=J) for q in (-1, 1)]; k.box((0, -.54, .77), (.09, .02, .018), m.dark, parent=J); k.ball((0, -.54, .84), (.028, .03, .04), s, detail=2, parent=J); [k.box((q * .21, -.262, .62 + i * .05), (.13, .02, .02), s, parent=J, rot=(0, q * .2, 0)) for q in (-1, 1) for i in range(7)]


@model('liberty', foot=(3, 3), res=.95, sheet='wonders')
def liberty(k):
    """The Statue of Liberty on her star-shaped fort."""
    m = S(k); G_ = k.mat('verdigris', .52, photo='rusty_metal_02', scale=1.0, amount=.6, bump=.2); V = []; n = 11
    for i in range(n * 2): a = TAU * i / (n * 2); r = 1.32 if i % 2 else .98; V.append((C(a) * r, S_(a) * r))
    N = n * 2; k.mesh([(x, y, 0) for x, y in V] + [(x * .97, y * .97, .3) for x, y in V], [(i, (i + 1) % N, (i + 1) % N + N, i + N) for i in range(N)] + [tuple(range(N, 2 * N))], m.castle); [k.tube([(V[i][0], V[i][1], .31), (V[(i + 1) % N][0], V[(i + 1) % N][1], .31)], .02, m.carve, sides=5, steps=1) for i in range(N)]
    for w, z, h, t in ((1.05, .3, .16, m.ashlar), (.86, .46, .2, m.ashlar), (.68, .66, 1.1, m.ashlar)): k.box((0, 0, z + h / 2), (w, w, h), t, taper=.94, bevel=.008)
    for f in 'yx': at = (0, -.34, .66) if f == 'y' else (.34, 0, .66); [put(k, f, at, (i - 1.5) * .13, .008, .74, .06, .05, .46, m.carve) for i in range(4)]; [put(k, f, at, (i - 1) * .13, .0, .74, .07, .01, .44, m.black) for i in range(3)]; put(k, f, at, 0, .01, .28, .6, .05, .05, m.carve); [k.cyl(P(f, at, (i - 2) * .125, -.0, .16), .03, .02, m.carve, sides=12, rot=(math.pi / 2, 0, 0) if f == 'y' else (0, math.pi / 2, 0)) for i in range(5)]
    k.box((0, 0, 1.8), (.76, .76, .07), m.carve, bevel=.01); k.box((0, 0, 1.87), (.56, .56, .08), m.ashlar); J = k.empty((0, 0, 1.91), rot=(0, 0, .35)); z = 0
    k.lathe([(.235, 0), (.225, .3), (.19, .65), (.165, .95), (.18, 1.2), (.15, 1.36), (.075, 1.44)], G_, sides=60, folds=13, fold=.16, squash=.85, parent=J); k.sheet(lambda u, v: ((-.2 + .42 * u) + .0, -.19 - .035 * math.sin(u * 16) - .03 * math.sin(v * 3), 1.3 - v * (.75 + .3 * u)), G_, 24, 12, parent=J); k.tube([(.17, .0, 1.32), (0, -.2, 1.0), (-.2, -.1, .7), (-.18, .12, .5)], [.05, .06, .06, .04], G_, sides=8, flat=.5, parent=J)
    k.ball((0, -.01, 1.6), (.095, .1, .125), G_, detail=3, parent=J); k.ball((0, .03, 1.63), (.105, .11, .11), G_, detail=3, lumps=.12, lump_scale=5, parent=J); k.lathe([(.1, 1.66), (.115, 1.68), (.11, 1.72)], G_, sides=20, parent=J); [k.mesh([(C(a) * .1, S_(a) * .1 * .2 - .02, 1.7 + abs(S_(a)) * .02), (C(a) * .1, S_(a) * .02 + .012, 1.7), (C(a) * .3, -.02, 1.7 + S_(a) * .24)], [(0, 1, 2)], G_, parent=J) for a in (math.pi * i / 6 for i in range(7))]; k.box((0, -.105, 1.6), (.03, .03, .05), G_, parent=J, bevel=.008); [k.box((q * .035, -.098, 1.625), (.03, .012, .012), m.dark, parent=J) for q in (-1, 1)]
    k.tube([(-.13, 0, 1.33), (-.22, -.02, 1.55), (-.2, -.04, 1.95)], [.065, .05, .034], G_, sides=9, parent=J); k.lathe([(.012, 0), (.02, .1), (.05, .16), (.055, .19)], G_, at=(-.2, -.04, 1.93), sides=12, parent=J); k.lathe([(.035, 0), (.05, .05), (.025, .12), (0, .17)], m.led, at=(-.2, -.04, 2.12), sides=10, parent=J); k.tube([(.14, 0, 1.3), (.24, -.1, 1.08), (.17, -.2, 1.0)], [.06, .05, .04], G_, sides=8, parent=J); k.box((.2, -.19, 1.08), (.05, .2, .3), G_, rot=(.15, .1, .3), bevel=.006, parent=J); tufts(k, m, [(x, y) for x, y, _ in around(50, 1.36)])


@model('gateway_india', foot=(5, 3), res=.95, sheet='wonders')
def gateway_india(k):
    """The Gateway of India on the Bombay waterfront: basalt, a great pointed arch, four turrets, pierced screens."""
    m = S(k); B = k.mat('basalt', .54, photo='sandstone_blocks_05', scale=1.4, amount=1.0, bump=.8, grime=.3); [k.box((0, 0, .04 + i * .06), (4.2 - i * .16, 2.2 - i * .16, .07), m.slab, bevel=.008) for i in range(3)]; z = .2; H = 1.5
    def parch(x, y, w, h, op, sp, d, f='y'):                             # a wall with a pointed arch through it
        r = op / 2; c = [(-r, 0)] + [(-r * C(math.pi / 2 * i / 8) ** .9, sp + S_(math.pi / 2 * i / 8) * (h * .9 - sp) * .92) for i in range(9)]; inn = c + [(-a, b) for a, b in reversed(c[:-1])]; n = len(inn); out = [(-w / 2, 0)] + [(-w / 2 + w * i / (n - 3), h) for i in range(n - 2)] + [(w / 2, 0)]; V = []
        for o in (-d / 2, d / 2): V += [((x + a, y + o, z + b) if f == 'y' else (x - o, y + a, z + b)) for a, b in inn + out]
        F = []; Q = 2 * n
        for i in range(n - 1): F += [(i, i + 1, n + i + 1, n + i), (Q + i, Q + n + i, Q + n + i + 1, Q + i + 1), (i, Q + i, Q + i + 1, i + 1), (n + i, n + i + 1, Q + n + i + 1, Q + n + i)]
        F += [(0, n, Q + n, Q), (n - 1, Q + n - 1, Q + 2 * n - 1, 2 * n - 1)]; k.mesh(V, F, B); [k.tube([((x + a * q, y - d / 2 - .012, z + b * (1 + (q - 1) * .5)) if f == 'y' else (x + d / 2 + .012, y + a * q, z + b * (1 + (q - 1) * .5))) for a, b in inn[1:-1]], t, m.carve, sides=5, steps=1) for q, t in ((1.05, .016), (1.16, .01))]
    parch(0, 0, 1.5, H + .32, .86, .72, 1.4); [parch(q * 1.24, 0, 1.0, H, .5, .55, 1.3) for q in (-1, 1)]; parch(1.7, 0, 1.3, H, .5, .5, .12, 'x')
    for q in (-1, 1): [k.box((q * 1.24, -.67, z + .2 + i * .0), (.0001,) * 3, m.dark) for i in range(0)]; k.box((q * 1.24, -.6, z + .95), (.46, .02, .2), m.dark); [k.box((q * 1.24 + (i - 4) * .05, -.655, z + 1.3), (.028, .02, .15), m.black) for i in range(9)]
    for w, d, zz, h in ((3.62, 1.46, H, .07), (3.5, 1.34, H + .07, .1), (1.66, 1.56, H + .32, .08), (1.54, 1.44, H + .4, .12)): k.box((0, 0, z + zz + h / 2), (w, d, h), m.carve if h < .1 else B, bevel=.008)
    [k.box((-1.74 + i * .124, -.69, z + H + .22), (.07, .05, .1), m.carve, bevel=.004) for i in range(29) if abs(-1.74 + i * .124) > .85]; [k.box((1.77, -.6 + i * .124, z + H + .22), (.05, .07, .1), m.carve, bevel=.004) for i in range(11)]; [k.box((-.7 + i * .117, -.72, z + H + .56), (.06, .04, .1), m.carve) for i in range(13)]; [k.box((-1.72 + i * .1, -.715, z + H - .05), (.03, .1, .07), m.carve) for i in range(35) if abs(-1.72 + i * .1) > .8]
    for x, y, h in ((-.72, -.68, 2.36), (.72, -.68, 2.36), (-.72, .68, 2.36), (.72, .68, 2.36), (-1.72, -.64, 1.78), (1.72, -.64, 1.78), (1.72, .64, 1.78)): k.lathe([(.12, 0), (.11, h * .8), (.14, h * .82), (.11, h * .84), (.1, h * .93), (.15, h * .95)], B, at=(x, y, z), sides=8); [k.cyl((a, b, z + h * .95), .012, .12, m.carve, sides=6) for a, b, _ in around(8, .1, 0, (x, y))]; k.lathe([(.16, 0), (.13, .03), (.125, .09), (.07, .17), (.012, .22), (.004, .32)], m.carve, at=(x, y, z + h * .95 + .12), sides=16)
    k.lathe([(.52, 0), (.52, .12), (.46, .28), (.28, .42), (.05, .5), (.02, .6)], B, at=(0, 0, z + H + .5), sides=30); [k.box((x, y, .3), (.05, .05, .26), m.iron) for x, y in ((-1.9, -1.02), (-1.0, -1.02), (1.0, -1.02), (1.9, -1.02))]


@model('parthenon', foot=(5, 4), res=.85, sheet='wonders')
def parthenon(k):
    """The Parthenon as it stands: columns whole and broken, half a pediment, fallen drums."""
    m = S(k); L, W, h = 3.6, 1.9, 1.05; k.rock((0, 0, -.22), (2.5, 1.75, .42), m.rock, 34); [k.box((0, 0, .1 + i * .06), (L + .5 - i * .14, W + .5 - i * .14, .062), m.slab, bevel=.006) for i in range(3)]; z = .26; R = k.rng
    for i in range(12):
        for j in range(6):
            if 0 < i < 11 and 0 < j < 5: continue
            x, y = -L / 2 + i * L / 11, -W / 2 + j * W / 5; gone = (j == 0 and i in (5, 6)) or (i == 11 and j == 4) or (j == 5 and i in (3, 4, 7)); hh = h * (.35 if gone and (i + j) % 2 else .6 if gone else 1)
            if gone: k.lathe([(.078, 0), (.072, hh * .95), (.06, hh)], m.marble, at=(x, y, z), sides=16); continue
            column(k, m, (x, y, z), .072, h, m.marble, flutes=14)
    for y, xs in ((-W / 2, ((-L / 2, -.5), (.62, L / 2))), (W / 2, ((-L / 2, -1.0), (.8, L / 2)))): [k.box(((a + b) / 2, y, z + h + dz), (b - a + .16, .24 + e, t), m.marble, bevel=.006) for a, b in xs for dz, t, e in ((.05, .1, 0), (.15, .09, -.02), (.22, .05, .1))]
    for x in (-L / 2, L / 2): [k.box((x, 0, z + h + dz), (.24 + e, W + .16, t), m.marble, bevel=.006) for dz, t, e in ((.05, .1, 0), (.15, .09, -.02), (.22, .05, .1))]
    [put(k, 'y', (-L / 2, -W / 2 - .1, z + h), i * .11, .006, .15, .05, .03, .085, m.carve) for i in range(33) if not 1.3 < i * .11 < 2.45]; [put(k, 'x', (L / 2 + .1, -W / 2, z + h), i * .12, .006, .15, .055, .03, .085, m.carve) for i in range(17)]
    q = W / 2 + .1; k.mesh([(L / 2 + s, y, z + h + .25 + e) for s in (-.12, .14) for y, e in ((-q, 0), (.35, 0), (.35, .3), (.0, .4))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], m.marble); [figure(k, m.carve, (L / 2 + .16, -.5 + i * .16, z + h + .25), .12 + .05 * i, 1.57) for i in range(4)]; k.box((-.2, .1, z + .42), (1.8, .05, .84), m.castle); k.box((-.9, .1, z + .3), (.05, 1.0, .6), m.castle)
    for x, y, a in ((.1, -1.28, .4), (.42, -1.36, 1.2), (-.3, -1.3, 2.2), (1.4, -1.32, .2), (2.2, -.7, .9), (2.15, .3, 2.0)): k.cyl((x, y, .22), .075, .14, m.marble, sides=14, rot=(math.pi / 2, 0, a))
    [k.box((R.uniform(-1.8, 2.0), R.uniform(-1.45, -1.2), .15), (.12, .09, .08), m.marble, rot=(R.uniform(0, 1), 0, R.uniform(0, 3)), bevel=.01) for _ in range(14)]; tufts(k, m, [(R.uniform(-2.3, 2.3), R.uniform(-1.6, -1.2)) for _ in range(34)])


@model('stonehenge', foot=(4, 4), res=.85, sheet='wonders')
def stonehenge(k):
    m = S(k); R = k.rng; s = k.mat('sarsen', .5, photo='rock_face_03', scale=1.1, amount=1.1, bump=1.0, over=('mossy_cobblestone', .3, 'up')); n = 24; r = 1.45
    def stone(x, y, w, d, h, a, tilt=0.0): o = k.rock((x, y, h * .5), (w / 2 * 1.35, d / 2 * 1.4, h * .62), s, 18, rot=(tilt, R.uniform(-.04, .04), a)); return o
    up = set(range(n)) - {3, 4, 8, 13, 14, 19}
    for i in range(n):
        a = TAU * i / n; x, y = C(a) * r, S_(a) * r
        if i in up: stone(x, y, .17, .26, .66, a)
        elif i in (4, 13): k.rock((x * 1.1, y * 1.1, .08), (.34, .14, .1), s, 14, rot=(0, 0, a + .6))
        if i in up and (i + 1) % n in up and i not in (10, 21): b = a + TAU / n / 2; k.box((C(b) * r, S_(b) * r, .77), (.2, r * TAU / n * 1.0, .14), s, rot=(R.uniform(-.02, .02), 0, b), bevel=.03, rough=.014)
    for a in (.5, 1.6, 2.7, 3.9): [stone(C(a + q * .19) * .82, S_(a + q * .19) * .82, .2, .24, .98, a) for q in (-1, 1)]; k.box((C(a) * .82, S_(a) * .82, 1.06), (.24, .52, .16), s, rot=(0, 0, a), bevel=.035, rough=.014)
    [stone(x, y, .1, .13, .3, a) for x, y, a in around(19, 1.14, .2) if R.random() < .75]; k.rock((.1, -.1, .05), (.36, .13, .08), s, 14, rot=(0, 0, .8)); stone(0, -1.86, .2, .2, .55, 0, .12); tufts(k, m, [(x * R.uniform(.7, 1.1), y * R.uniform(.7, 1.1)) for x, y, _ in around(80, 1.6)], h=.07)


@model('pagoda', foot=(3, 3), res=1.0, sheet='wonders')
def pagoda(k):
    """The five-storey pagoda of a Kyoto temple."""
    m = S(k); k.box((0, 0, .08), (1.9, 1.9, .16), m.ashlar, bevel=.01); k.box((0, 0, .19), (1.7, 1.7, .06), m.slab, bevel=.008); [k.box((0, -.95 - i * .06, .15 - i * .05), (.5, .1, .05), m.slab) for i in range(3)]; z = .22
    for s in range(5):
        w = .86 - s * .075; h = .4 - s * .012; e = w / 2 + .36 - s * .022; k.box((0, 0, z + h / 2), (w - .05, w - .05, h), m.white)
        for f in 'yx':
            at = (0, -w / 2 + .02, z) if f == 'y' else (w / 2 - .02, 0, z); [put(k, f, at, (i - 1.5) * w / 3.1, .015, h / 2, .045, .05, h, m.oak) for i in range(4)]; put(k, f, at, 0, .01, h * .42, w * .3, .02, h * .72, m.oak); [put(k, f, at, (i - 2) * w * .055, .024, h * .5, .008, .008, h * .5, m.pale) for i in range(5)]; [put(k, f, at, q * w * .33, .008, h * .5, w * .2, .012, h * .36, m.dark) for q in (-1, 1)]; [put(k, f, at, q * w * .33 + j * w * .032, .016, h * .5, .008, .008, h * .36, m.wood) for q in (-1, 1) for j in (-2, -1, 0, 1, 2)]; put(k, f, at, 0, .1, .05, w + .26, .2, .02, m.wood); [put(k, f, at, (i - 5) * (w + .24) / 10, .19, .1, .012, .012, .09, m.oak) for i in range(11)]; put(k, f, at, 0, .19, .145, w + .28, .016, .016, m.oak); [put(k, f, at, (i - 4) * w / 7.5, .08 + .06 * j, h - .03 + .035 * j, .04, .1, .03, m.wood) for i in range(9) for j in range(3)]
        zz = z + h + .06; rise = .24
        for q in range(4):                                               # a hipped, up-swept roof in tile rows, rafters beneath
            a = math.pi / 2 * q; ca, sa = C(a), S_(a); f = lambda u, v: (lambda t, x, zc: (x * ca + t * sa, x * sa - t * ca, zz + zc))((e * (1 - v) + (w * .3) * v), u * (e * (1 - v) + w * .3 * v), rise * v ** 1.25 + .1 * abs(u) ** 3.2 * (1 - v) ** 1.5); n = 23; k.sheet(lambda p, v: f(p * 2 - 1, v), m.slate, 24, 9); [k.tube([f(-1 + 2 * (i + .5) / n, v) for v in (0, .25, .5, .75, 1)], .011, m.slate, sides=5, steps=2) for i in range(n)]; k.tube([f(-1 + 2 * i / 12, 0) for i in range(13)], .016, m.slate, sides=5, steps=1); [k.tube([f(-1 + 2 * (i + .5) / 17, .02), (lambda p: (p[0] * .72, p[1] * .72, zz - .02))(f(-1 + 2 * (i + .5) / 17, .02))], .008, m.oak, sides=4, steps=1) for i in range(17)]; k.tube([f(1, v) for v in (0, .3, .6, 1)], .022, m.slate, sides=6, steps=2); p = f(1, 0); k.lathe([(.014, 0), (.018, -.04), (.022, -.05)], m.lead, at=(p[0] * .97, p[1] * .97, p[2] - .03), sides=8)
        z = zz + rise - .06
    k.box((0, 0, z + .08), (.2, .2, .06), m.lead); k.tube([(0, 0, z), (0, 0, z + .95)], .014, m.lead, sides=6, steps=1); [k.lathe([(.075 - i * .004, 0), (.08 - i * .004, .012), (.075 - i * .004, .024)], m.lead, at=(0, 0, z + .2 + i * .06), sides=16) for i in range(9)]; k.ball((0, 0, z + .9), .035, m.lead, detail=2); [k.leaves((x, y, .13), (.13, .13, .12), 200, .03, m.leaf, vary=.4, heart=m.leaf2) for x, y in ((-1.1, -1.05), (1.12, -.7), (1.1, .8))]; [k.lathe([(.07, 0), (.045, .06), (.04, .22), (.1, .26), (.1, .29)], m.carved2, at=(x, -1.12, 0), sides=6) or k.box((x, -1.12, .35), (.12, .12, .11), m.lit) or k.lathe([(.15, .4), (.09, .45), (.02, .5)], m.carved2, at=(x, -1.12, 0), sides=6) for x in (-.5, .5)]


@model('torii', foot=(3, 1), res=1.0, sheet='wonders')
def torii(k):
    m = S(k); r = k.mat('vermilion', .22, photo='rough_wood', scale=1.2, amount=.7, bump=.5); [k.tube([(q * .72, 0, -.05), (q * .69, 0, .9), (q * .66, 0, 1.55)], [.1, .085, .08], r, sides=16) for q in (-1, 1)]; [k.tube([(q * .74, e * .34, -.05), (q * .72, e * .3, .75)], .05, r, sides=12) or k.box((q * .73, 0, .5), (.05, .85, .07), r) for q in (-1, 1) for e in (-1, 1)]
    k.box((0, 0, 1.22), (1.72, .07, .13), r, bevel=.006); k.box((0, 0, 1.4), (.14, .04, .24), m.dark, bevel=.004); k.box((0, -.024, 1.4), (.09, .01, .18), m.chalk); [k.tube([(-1.08, y, 1.72 + dz), (-.5, y, 1.62 + dz), (0, y, 1.6 + dz), (.5, y, 1.62 + dz), (1.08, y, 1.72 + dz)], t, mt, sides=6) for y, dz, t, mt in ((0, 0, .075, r), (-.04, .0, .06, r), (.04, 0, .06, r), (-.05, .09, .05, m.slate), (.05, .09, .05, m.slate), (0, .11, .05, m.slate))]


@model('arc', foot=(4, 3), res=.9, sheet='wonders')
def arc(k):
    """The Arc de Triomphe."""
    m = S(k); W, D, H = 2.3, 1.15, 2.4; st = k.mat('lutetian', .68, photo='white_sandstone_blocks_02', scale=1.0, amount=.8, bump=.6, grime=.25); [k.cyl((0, 0, i * .035), 1.75 - i * .08, .036, m.pave, sides=48) for i in range(2)]; z = .07; arch_wall(k, m, (0, 0, z), W, H * .76, D, .76, .95, st)
    k.box((W / 2 + .004, 0, z + .42), (.03, .5, .84), m.black); ring(k, m.black, (W / 2 + .004, 0, z + .84), 0, .25, .03, 'x', n=10); ring(k, m.carve, (W / 2 + .01, 0, z + .84), .25, .32, .06, 'x', n=11, var=.06)
    for q in (-1, 1): k.box((q * .77, -D / 2 - .03, z + .16), (.7, .12, .32), m.ashlar, bevel=.008); [figure(k, m.carve, (q * .77 + (i - 2) * .11, -D / 2 - .06, z + .32), .42 + .1 * (2 - abs(i - 2)), k.rng.uniform(-.4, .4)) for i in range(5)]; k.box((q * .77, -D / 2 - .012, z + 1.42), (.56, .03, .3), m.carve, bevel=.004); [figure(k, m.carve, (q * .77 + (i - 4) * .06, -D / 2 - .03, z + 1.29), .22, 0) for i in range(9)]; k.box((W / 2 + .02, q * .4, z + 1.42), (.03, .26, .3), m.carve)
    for w, zz, h in ((.05, .76, .05), (.0, .81, .1), (.09, .855, .04)): k.box((0, 0, z + H * zz + h / 2), (W + w * 2, D + w * 2, h), m.carve, bevel=.006)
    k.box((0, 0, z + H * .94), (W - .04, D - .04, H * .13), st); [k.cyl((x, -D / 2 - .0, z + H * .94), .055, .035, m.carve, sides=16, rot=(math.pi / 2, 0, 0)) for x in [-W / 2 + .14 + i * (W - .28) / 13 for i in range(14)]]; [k.cyl((W / 2 - .02, y, z + H * .94), .055, .035, m.carve, sides=16, rot=(0, math.pi / 2, 0)) for y in [-D / 2 + .12 + i * (D - .24) / 6 for i in range(7)]]; k.box((0, 0, z + H * 1.01), (W + .1, D + .1, .05), m.carve, bevel=.006); [k.box((x, -D / 2 - .01, z + H * .835), (.03, .03, .09), m.carve) for x in [-W / 2 + i * W / 30 for i in range(31)]]; [k.box((x, -D / 2 - .02, z + H * 1.05), (.06, .05, .05), m.carve) for x in [-W / 2 + i * W / 20 for i in range(21)]]; [k.lathe([(.03, 0), (.034, .1), (.02, .13)], m.iron, at=(x, y, 0), sides=8) for x, y, _ in around(26, 1.7)]


@model('opera', foot=(6, 5), res=.75, sheet='wonders')
def opera(k):
    """The Sydney Opera House: two rows of tiled shells on a granite podium."""
    m = S(k); t = k.mat('tiles', .92, photo='marble_tiles', scale=3.0, amount=.25, bump=.2, spec=.2); [k.box((0, 0, .08 + i * .13), (4.6 - i * .2, 3.4 - i * .16, .15), m.concrete, bevel=.01) for i in range(3)]; [k.box((-2.4 - i * .05, 0, .34 - i * .045), (.16, 2.2, .05), m.slab) for i in range(8)]; z = .42
    def shell(x, y, w, h, l, way, mat=t):                                # two spherical triangles meeting at a ridge, glass in the mouth
        n = 14; V = lambda q: [(lambda u, v: (x + way * (l * (1 - v) * (1 - u * .15) - l * .4 + h * .32 * v * v), y + q * w * .5 * (1 - v ** 1.7) * (.55 + .45 * (1 - u)) , z + h * v ** .72 * (1 - .82 * u ** 1.6)))(i / n, j / n) for j in range(n + 1) for i in range(n + 1)]
        for q in (-1, 1):
            P_ = [Vector((x + way * (l * .55 * (1 - 2 * a) + h * .42 * b * (1 - a)), y + q * w * .5 * math.cos(math.pi * .5 * b) * (1 - .35 * a), z + h * math.sin(math.pi * .5 * b) * (1 - a) ** .62)) for a in [i / n for i in range(n + 1)] for b in [j / n for j in range(n + 1)]]; k.mesh(P_, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], mat, smooth=True); [k.tube([P_[i * (n + 1) + j] + Vector((0, q * .004, .004)) for i in range(n + 1)], .005, m.carved2, sides=4, steps=1) for j in range(1, n, 2)]; k.tube([P_[j] for j in range(n + 1)], .018, m.carve, sides=5, steps=1)
        G_ = [Vector((x + way * (l * .5 + h * .4 * b), y + q * w * .47 * math.cos(math.pi * .5 * b), z + h * .96 * math.sin(math.pi * .5 * b))) for q in (-1, 1) for b in ([j / n for j in range(n + 1)] if q < 0 else [1 - j / n for j in range(n + 1)])]; k.mesh(G_, [tuple(range(len(G_)))], m.glass); [k.tube([(p.x + way * .008, p.y, z), (p.x + way * .008, p.y, p.z)], .006, m.pale, sides=4, steps=1) for p in G_[1:-1:2]]
    [shell(x, -.72, w, h, l, s) for x, w, h, l, s in ((1.45, 1.15, .95, .8, 1), (.72, 1.35, 1.45, 1.0, 1), (-.2, 1.35, 1.65, 1.15, 1), (-1.25, 1.05, .85, .8, -1))]; [shell(x, .8, w, h, l, s) for x, w, h, l, s in ((1.65, 1.2, 1.05, .85, 1), (.85, 1.45, 1.65, 1.1, 1), (-.2, 1.5, 1.95, 1.3, 1), (-1.35, 1.1, .95, .85, -1))]; shell(-1.85, -1.25, .5, .5, .45, 1); [k.box((-2.1 + i * .3, -1.62, .3), (.16, .02, .1), m.lit) for i in range(14)]; [k.box((2.2, -1.4 + i * .3, .3), (.02, .16, .1), m.lit) for i in range(10)]


@model('moai', foot=(3, 1), res=1.0, sheet='wonders')
def moai(k):
    m = S(k); s = k.mat('tuff', .4, photo='rock_face_03', scale=1.4, amount=1.2, bump=1.0, over=('mossy_cobblestone', .25, 'any')); k.masonry((-1.35, -.32, 0), (2.7, 0, 0), .2, .64, m.rubble, stone=(.22, .1), var=.1); k.masonry((1.36, -.3, 0), (0, .6, 0), .2, .04, m.rubble, stone=(.2, .1), var=.1); k.box((0, 0, .1), (2.66, .6, .19), m.rubble)
    for i, (x, h) in enumerate(((-1.05, .95), (-.52, 1.12), (.02, 1.0), (.55, 1.2), (1.05, .9))):
        J = k.empty((x, 0, .2), rot=(k.rng.uniform(-.03, .05), k.rng.uniform(-.03, .03), k.rng.uniform(-.1, .1))); k.lathe([(h * .2, 0), (h * .21, h * .25), (h * .19, h * .42), (h * .12, h * .47)], s, squash=.7, sides=16, parent=J); k.box((0, -h * .02, h * .7), (h * .28, h * .26, h * .52), s, bevel=h * .06, parent=J, taper=.9); k.box((0, -h * .17, h * .84), (h * .3, h * .1, h * .06), s, bevel=h * .02, parent=J); k.box((0, -h * .19, h * .7), (h * .08, h * .12, h * .24), s, bevel=h * .025, parent=J, taper=.6); k.box((0, -h * .15, h * .53), (h * .15, h * .06, h * .03), s, bevel=h * .01, parent=J); [k.box((q * h * .075, -h * .148, h * .78), (h * .08, h * .02, h * .06), m.dark, parent=J) for q in (-1, 1)]; [k.box((q * h * .16, 0, h * .7), (h * .05, h * .12, h * .32), s, bevel=h * .015, parent=J) for q in (-1, 1)]; [k.tube([(q * h * .2, 0, h * .36), (q * h * .21, -h * .08, h * .16), (q * h * .07, -h * .16, h * .08)], h * .035, s, sides=6, parent=J) for q in (-1, 1)]
        if i in (1, 3): k.cyl((0, 0, h * .95), h * .16, h * .16, m.clay, sides=16, bevel=h * .02, parent=J)
    tufts(k, m, round_edge(k, 2.8, .75, 60))


@model('gg_tower', foot=(2, 2), res=.9, sheet='wonders')
def gg_tower(k):
    """One tower of the Golden Gate Bridge. The game hangs the cables and lays the road."""
    m = S(k); o = k.mat('orange', .36, photo='painted_metal_shutter', scale=.6, amount=.4, bump=.3, spec=.15); k.box((0, 0, .0), (.95, 2.0, .5), m.concrete, bevel=.03); H = 5.2
    for y in (-.62, .62):
        for i, (w, z, h) in enumerate(((.42, .2, 1.4), (.36, 1.6, 1.2), (.31, 2.8, 1.1), (.27, 3.9, .95), (.23, 4.85, .5))): k.box((0, y, z + h / 2), (w, w * .92, h), o, bevel=.01); [k.box((w * q * .28, y - w * .46, z + h / 2), (w * .12, .03, h * .96), o) for q in (-1, 1)]; [k.box((w / 2, y + w * q * .26, z + h / 2), (.03, w * .12, h * .96), o) for q in (-1, 1)]; k.box((0, y, z + h), (w * 1.1, w * 1.02, .05), o, bevel=.006)
    for z, h in ((1.55, .34), (2.7, .32), (3.8, .3), (4.8, .3)): k.box((0, 0, z), (.2, 1.0, h), o, bevel=.01); [k.box((.105, -.38 + i * .127, z), (.012, .05, h * .8), m.dark) for i in range(7)]; k.box((0, 0, z + h / 2 + .02), (.26, 1.05, .04), o)
    [k.tube([(0, -.42 * s, .3), (0, .42 * s, 1.3)], .05, o, sides=6, steps=1) for s in (-1, 1)]; [k.box((0, y, 5.4), (.2, .12, .12), m.dark) or k.ball((0, y, 5.5), .035, m.led, detail=2) for y in (-.62, .62)]


@model('gg_deck', foot=(1, 2), res=.9, sheet='wonders', shadow=False)
def gg_deck(k):
    m = S(k); o = k.mat('orange', .36, photo='painted_metal_shutter', scale=.6, amount=.4, bump=.3, spec=.15); k.box((0, 0, 1.0), (1.02, 1.3, .06), k.mat('tar', .2, photo='gravel_floor_02', scale=1.5, amount=.4, bump=.3)); [k.box((x, y, 1.032), (.2, .014, .004), m.chalk) for y in (-.2, .2) for x in (-.3, .2)]; k.box((0, 0, 1.032), (1.02, .02, .004), m.chalk)
    for y in (-.64, .64): k.box((0, y, 1.04), (1.02, .06, .1), o); [k.box((-.46 + i * .115, y, 1.12), (.014, .014, .12), o) for i in range(9)]; k.box((0, y, 1.18), (1.02, .024, .02), o); [k.tube([(-.51 + i * .255, y, .72 + .24 * (i % 2)), (-.51 + (i + 1) * .255, y, .72 + .24 * ((i + 1) % 2))], .02, o, sides=5, steps=1) for i in range(4)]; k.box((0, y, .72), (1.02, .05, .05), o)
    [k.box((x, 0, .94), (.04, 1.3, .06), o) for x in (-.4, 0, .4)]


@model('wall', foot=(2, 1), res=1.0, sheet='wonders')
def wall(k):
    """A stretch of the Great Wall. Lengths follow the ridge."""
    m = S(k); k.box((0, 0, .1), (2.06, .62, 1.0), m.castle, taper=.94); k.box((0, 0, .62), (2.04, .52, .05), m.cobble); [k.box((-.94 + i * .235, y, .74), (.15, .07, .2), m.castle, bevel=.006, var=.05) for i in range(9) for y in (-.25, .25)]; [k.box((0, y, .67), (2.04, .07, .07), m.castle) for y in (-.25, .25)]; tufts(k, m, round_edge(k, 2.0, .62, 40))


@model('wall_tower', foot=(2, 2), res=1.0, sheet='wonders')
def wall_tower(k):
    m = S(k); w = 1.15; k.box((0, 0, .6), (w, w, 1.6), m.castle, taper=.93); [window(k, m, (i * .3, -w / 2 + .025, .95), .14, .2, 'y', arch=True, sill=False, bars=(1, 1)) or window(k, m, (w / 2 - .025, i * .3, .95), .14, .2, 'x', arch=True, sill=False, bars=(1, 1)) for i in (-1, 0, 1)]; k.box((0, 0, 1.42), (w * 1.0, w * 1.0, .06), m.carve, bevel=.006); [k.box((x, y, 1.55), (.15, .08, .2) if abs(y) > .5 else (.08, .15, .2), m.castle, bevel=.006) for x, y in [(-.48 + i * .24, s * .53) for i in range(5) for s in (-1, 1)] + [(s * .53, -.48 + i * .24) for i in range(5) for s in (-1, 1)]]; k.box((0, 0, 1.62), (.66, .5, .36), m.brick); gable(k, m, (0, 0, 1.8), .66, .5, .24, over=.08, along='x', mat=m.slate, end=m.brick, tile=(.05, .06)); door(k, m, (0, -.25, 1.45), .14, .22, 'y'); tufts(k, m, round_edge(k, 1.2, 1.2, 40))
