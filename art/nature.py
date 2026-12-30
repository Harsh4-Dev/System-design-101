"""Trees, plants, stones: many species, each with its own way of growing."""
import math
from mathutils import Vector
from ink import model
from stuff import *


def grow(k, m, base, r, h, mat, lean=.1, roots=5, tip=.35):
    """A trunk with flaring roots. Returns its top."""
    x, y, z = base; R = k.rng; a = R.uniform(0, TAU); p = [(x, y, z - .02)]
    for i in range(1, 5): t = i / 4; p.append((x + math.cos(a) * lean * t * t + R.uniform(-.02, .02), y + math.sin(a) * lean * t * t + R.uniform(-.02, .02), z + h * t))
    k.tube(p, [r * 1.25, r, r * .85, r * .65, r * tip], mat, sides=14); [k.tube([(x + math.cos(b) * r * 2.4, y + math.sin(b) * r * 2.4, z - .01), (x + math.cos(b) * r * 1.2, y + math.sin(b) * r * 1.2, z + r * .5), (x, y, z + r * 2.4)], [r * .2, r * .42, r * .5], mat, sides=7) for b in (TAU * i / roots + R.uniform(-.3, .3) for i in range(roots))]; return Vector(p[-1])


def branch(k, a, b, r, mat, sag=.05): a, b = Vector(a), Vector(b); m_ = (a + b) / 2 + Vector((0, 0, sag)); k.tube([a, m_, b], [r, r * .7, r * .25], mat, sides=7); return b


def crown(k, m, top, r, h, n, clump, leaf, count, mats, bark, squash=.8, low=.25, hang=0.0):
    """Limbs reaching out of a trunk, each carrying clumps of separate leaves; darker inside and underneath."""
    R = k.rng; c = top + Vector((0, 0, h * .42)); hub = top - Vector((0, 0, h * .12))
    for i in range(n):
        z = 1 - (1 + low) * (i + .5) / n; q = math.sqrt(max(0, 1 - z * z)); a = i * 2.39996 + R.uniform(-.25, .25); d = R.uniform(.72, 1.0); p = c + Vector((math.cos(a) * q * r * d, math.sin(a) * q * r * d, z * h * .55 * d)); branch(k, hub + Vector((0, 0, R.uniform(-.1, .3) * h * .5)), p, .02 * r / .5, bark, .04); s = clump * R.uniform(.75, 1.3)
        k.leaves(p, (s, s, s * squash), int(count * (s / clump) ** 2), leaf, mats[0] if R.random() < .62 else mats[1], vary=.5, droop=.25 + hang, heart=mats[1])
    for i in range(max(3, n // 4)): a = R.uniform(0, TAU); k.leaves(c + Vector((math.cos(a) * r * .35, math.sin(a) * r * .35, R.uniform(-.1, .2) * h)), (clump * 1.2,) * 3, count, leaf, mats[1], vary=.4, heart=mats[1])


def skirt(k, m, r, n=14): tufts(k, m, [(math.cos(a) * r * k.rng.uniform(.3, 1), math.sin(a) * r * k.rng.uniform(.3, 1)) for a in (TAU * i / n for i in range(n))], h=.05)


@model('oak', sheet='start')
def oak(k): m = S(k); t = grow(k, m, (0, 0, 0), .075, .62, m.bark); crown(k, m, t, .55, .95, 24, .2, .042, 210, (m.leaf, m.leaf2), m.bark); skirt(k, m, .3)


@model('oak2', sheet='start')
def oak2(k): m = S(k); t = grow(k, m, (0, 0, 0), .06, .5, m.bark, .16); crown(k, m, t, .42, .8, 18, .17, .042, 190, (m.leaf, m.leaf2), m.bark); skirt(k, m, .24)


@model('birch', sheet='start')
def birch(k):
    m = S(k); w = k.mat('birch', .82, photo='marble_01', scale=2.0, amount=.5, bump=.3)
    for x, y, h in ((0, 0, 1.0), (.13, .08, .8)):
        t = grow(k, m, (x, y, 0), .032, h, w, .1, 4, .4); [k.box((x + k.rng.uniform(-.012, .012), y - .026, .1 + i * .09), (.026, .012, .009), m.oak) for i in range(int(h / .1))]; crown(k, m, t, .27, .62, 13, .12, .034, 130, (m.leaf3, m.leaf), w, hang=.3)
    skirt(k, m, .2)


@model('fir', sheet='start')
def fir(k): firs(k, 1.75, .36)


@model('fir2', sheet='start')
def fir2(k): firs(k, 1.25, .28)


@model('firsnow', sheet='nature')
def firsnow(k): firs(k, 1.55, .34, True)


def firs(k, H, R0, snow=False):
    """Whorls of drooping boughs, needles on both sides."""
    m = S(k); R = k.rng; grow(k, m, (0, 0, 0), .045, H * .97, m.pine, .02, 5, .1); V, F, T = [], [], []; rows = 17
    for r in range(rows):
        t = r / (rows - 1); z = H * (.14 + .84 * t); L = R0 * (1 - t) ** .85 + .035; n = max(5, int(13 - 7 * t))
        for i in range(n):
            a = TAU * (i + .5 * (r % 2)) / n + R.uniform(-.15, .15); l = L * R.uniform(.82, 1.15); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); p = lambda u: Vector((0, 0, z)) + d * l * u + Vector((0, 0, -.34 * l * u * u + .07 * l * u)); tone_ = R.uniform(-.06, .08)
            for j in range(11):
                u = (j + 1) / 11; q = p(u); w = l * .3 * (1 - u * .72)
                for e in (-1, 1): b = len(V); f = d * w * .75 + s * e * w; V += [q, q + f * .5 + Vector((0, 0, -.022)), q + f + Vector((0, 0, -.03 - .15 * w)), q + f * .55 + d * .018 + Vector((0, 0, .004))]; F.append((b, b + 1, b + 2, b + 3)); T += [tone_ - .05, tone_, tone_ + .1, tone_]
            if snow and i % 1 == 0: q = p(.55); k.ball(q + Vector((0, 0, .02)), (l * .33, l * .2, .028), m.snow, lumps=.2, detail=2, rot=(0, 0, a))
    k.mesh(V, F, m.leaf2, tones=T); [k.leaves((0, 0, H * (.2 + .13 * i)), (R0 * (.62 - .09 * i),) * 2 + (H * .09,), 90, .05, m.leaf2, vary=.3) for i in range(6)]; skirt(k, m, .16)


@model('cypress', sheet='town')
def cypress(k): m = S(k); grow(k, m, (0, 0, 0), .04, .4, m.bark, .01); [k.leaves((k.rng.uniform(-.02, .02), k.rng.uniform(-.02, .02), .2 + i * .16), (.15 * math.sin(math.pi * (i + 1.4) / 11.6) ** .7,) * 2 + (.16,), 260, .034, m.leaf2 if i % 3 else m.leaf, vary=.4, droop=-.6, heart=m.leaf2) for i in range(10)]; skirt(k, m, .16)


@model('willow', sheet='nature')
def willow(k):
    m = S(k); t = grow(k, m, (0, 0, 0), .08, .6, m.bark, .12); crown(k, m, t, .4, .5, 10, .2, .036, 160, (m.leaf, m.leaf2), m.bark); V, F, T = [], [], []; R = k.rng
    for i in range(150):
        a = R.uniform(0, TAU); q = R.uniform(.25, .58); x, y = t.x + math.cos(a) * q, t.y + math.sin(a) * q; z = t.z + .42 - q * .35; L = R.uniform(.35, z - .06); tn = R.uniform(-.1, .14)
        for j in range(int(L / .035)): s = 1 if j % 2 else -1; zz = z - j * .035; b = len(V); f = Vector((-math.sin(a), math.cos(a), 0)) * s * .02; o = Vector((x + math.cos(a) * .05 * math.sin(j * .3), y + math.sin(a) * .05 * math.sin(j * .3), zz)); V += [o, o + f + Vector((0, 0, -.02)), o + f * .6 + Vector((0, 0, -.05)), o + Vector((0, 0, -.02))]; F.append((b, b + 1, b + 2, b + 3)); T += [tn] * 4
    k.mesh(V, F, m.leaf, tones=T); skirt(k, m, .3)


@model('palm', sheet='nature')
def palm(k):
    m = S(k); R = k.rng; H = 1.25; P_ = [(0, 0, 0), (.04, 0, H * .35), (.12, .02, H * .7), (.2, .03, H)]; k.tube(P_, [.06, .042, .036, .034], m.bark, sides=12); [k.lathe([(.05 - .012 * i / 22, 0), (.042 - .01 * i / 22, .03)], m.bark, at=(.2 * (i / 22) ** 1.6, .03 * i / 22, H * i / 22), sides=10) for i in range(22)]; c = Vector(P_[-1]); V, F, T = [], [], []
    for i in range(17):
        a = i * 2.4; up = R.uniform(.15, .95); L = R.uniform(.5, .66); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); p = lambda u: c + d * L * u * (1 - .15 * up) + Vector((0, 0, L * (up * u * .8 - 1.05 * u * u))); k.tube([p(j / 5) for j in range(6)], [.012, .01, .008, .006, .004, .002], m.leaf3, sides=4, steps=2); tn = R.uniform(-.1, .1)
        for j in range(26):
            u = .12 + .88 * j / 25; q = p(u); w = .15 * math.sin(math.pi * min(1, u * .9 + .08)) ** .6
            for e in (-1, 1): b = len(V); f = s * e * w + d * w * .5 + Vector((0, 0, -w * .45)); V += [q, q + f * .5 + d * .012, q + f, q + f * .5 - d * .006]; F.append((b, b + 1, b + 2, b + 3)); T += [tn, tn + .05, tn + .1, tn - .08]
    k.mesh(V, F, m.leaf, tones=T); [k.ball(c + Vector((math.cos(i * 1.3) * .05, math.sin(i * 1.3) * .05, -.05)), .036, m.oak, detail=2) for i in range(5)]; skirt(k, m, .16)


@model('banyan', foot=(2, 2), sheet='nature')
def banyan(k):
    m = S(k); R = k.rng; t = grow(k, m, (0, 0, 0), .16, .55, m.bark, .05, 9, .8); crown(k, m, t, .95, .85, 36, .26, .044, 260, (m.leaf, m.leaf2), m.bark, squash=.65, low=.1)
    for i in range(26): a = R.uniform(0, TAU); q = R.uniform(.25, .85); x, y = math.cos(a) * q, math.sin(a) * q; k.tube([(x, y, .85), (x + R.uniform(-.03, .03), y, .45), (x + R.uniform(-.04, .04), y, R.choice((-.01, -.01, .25)))], [.008, R.uniform(.008, .022), R.uniform(.006, .026)], m.bark, sides=6)
    skirt(k, m, .5, 24)


@model('cherry', sheet='nature')
def cherry(k): m = S(k); t = grow(k, m, (0, 0, 0), .06, .42, m.oak, .2); crown(k, m, t, .46, .62, 20, .17, .03, 260, (m.petal, m.dry), m.oak, squash=.7); R = k.rng; [k.box((R.gauss(0, .3), R.gauss(0, .3), .006), (.018, .012, .004), m.petal, rot=(0, 0, R.uniform(0, 3))) for _ in range(60)]


@model('dead', sheet='nature')
def dead(k):
    m = S(k); R = k.rng; t = grow(k, m, (0, 0, 0), .06, .5, m.bark, .16)
    def fork(p, d, L, r, n):
        q = p + d * L; k.tube([p, p + d * L * .5 + Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), .02)), q], [r, r * .8, r * .55], m.bark, sides=6)
        if n: [fork(q, (d + Vector((R.uniform(-.8, .8), R.uniform(-.8, .8), R.uniform(-.1, .6)))).normalized(), L * R.uniform(.6, .85), r * .55, n - 1) for _ in range(3 if n > 1 else 2)]
    [fork(t, Vector((math.cos(a), math.sin(a), 1.0)).normalized(), .26, .026, 3) for a in (.4, 2.5, 4.6)]; skirt(k, m, .2)


@model('bamboo', sheet='nature')
def bamboo(k):
    m = S(k); R = k.rng; V, F, T = [], [], []
    for i in range(17):
        a = i * 2.4; q = .035 * math.sqrt(i) * 1.5; x, y = math.cos(a) * q, math.sin(a) * q; H = R.uniform(1.1, 1.75); lx, ly = R.uniform(-.2, .2), R.uniform(-.2, .2); p = lambda t: Vector((x + lx * t * t, y + ly * t * t, H * t)); k.tube([p(j / 5) for j in range(6)], [.016, .016, .015, .012, .008, .003], m.leaf3, sides=8); [k.lathe([(.019 - .01 * j / 9, 0), (.019 - .01 * j / 9, .008)], m.pale, at=p(j / 10), sides=8) for j in range(1, 9)]
        for j in range(26):
            c = p(R.uniform(.42, 1)); d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.5, .3))).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); c = c + d * R.uniform(0, .1); L = R.uniform(.05, .1); b = len(V); V += [c, c + d * L * .4 + s * .009, c + d * L - Vector((0, 0, .02)), c + d * L * .4 - s * .009]; F.append((b, b + 1, b + 2, b + 3)); T += [R.uniform(-.12, .12)] * 4
    k.mesh(V, F, m.leaf, tones=T); skirt(k, m, .22)


@model('bush', sheet='start')
def bush(k): m = S(k); [k.leaves((x, y, r * .72), (r, r, r * .82), int(5200 * r * r) + 60, .036, m.leaf if i % 2 else m.leaf2, vary=.5, heart=m.leaf2) for i, (x, y, r) in enumerate(((0, 0, .2), (.19, .05, .14), (-.17, .07, .15), (.05, -.16, .12), (-.1, -.12, .1)))]; skirt(k, m, .3)


@model('hedge', foot=(1, 1), sheet='town')
def hedge(k): m = S(k); [k.leaves((-.45 + i * .1, k.rng.uniform(-.015, .015), .12 + k.rng.uniform(-.01, .015)), (.085, .085, .13), 170, .032, m.leaf if i % 3 else m.leaf2, vary=.45, heart=m.leaf2) for i in range(10)]; skirt(k, m, .45, 20)


def blades(k, m, n, w, h, mat, spread=.4, bend=.5, head=None):
    R = k.rng; V, F, T = [], [], []
    for i in range(n):
        a = R.uniform(0, TAU); q = spread * math.sqrt(R.random()); x, y = math.cos(a) * q, math.sin(a) * q; b = R.uniform(0, TAU); d = Vector((math.cos(b), math.sin(b), 0)); s = Vector((-d.y, d.x, 0)) * w; H = h * R.uniform(.6, 1.25); L = H * bend * R.uniform(.3, 1.2); o = Vector((x, y, 0)); c = len(V); V += [o - s, o + s, o + d * L * .3 + s * .8 + Vector((0, 0, H * .6)), o + d * L * .3 - s * .8 + Vector((0, 0, H * .6)), o + d * L + Vector((0, 0, H))]; F += [(c, c + 1, c + 2, c + 3), (c + 3, c + 2, c + 4)]; T += [R.uniform(-.14, .14)] * 5
        if head and R.random() < head[1]: k.ball(o + d * L * .96 + Vector((0, 0, H)), head[0], head[2], detail=1)
    k.mesh(V, F, mat, tones=T)


@model('grass', sheet='start', shadow=False)
def grass(k): m = S(k); blades(k, m, 90, .0055, .1, m.leaf)


@model('grass2', sheet='start', shadow=False)
def grass2(k): m = S(k); blades(k, m, 60, .005, .16, m.dry, .3, .7)


@model('flowers', sheet='start', shadow=False)
def flowers(k): m = S(k); blades(k, m, 60, .005, .085, m.leaf, .36); blades(k, m, 26, .003, .13, m.leaf, .34, .3, (.0145, 1, m.petal))


@model('poppies', sheet='start', shadow=False)
def poppies(k): m = S(k); blades(k, m, 50, .005, .08, m.leaf, .36); blades(k, m, 22, .003, .14, m.leaf2, .34, .3, (.018, 1, m.leaf2))


@model('reeds', sheet='nature', shadow=False)
def reeds(k): m = S(k); blades(k, m, 60, .006, .36, m.leaf, .24, .3); [k.tube([(x, y, 0), (x * 1.1, y * 1.1, .34)], .004, m.dry, sides=4, steps=1) or k.lathe([(.0, .3), (.014, .32), (.014, .39), (0, .41)], m.oak, at=(x * 1.12, y * 1.12, 0), sides=7) for x, y in ((k.rng.uniform(-.2, .2), k.rng.uniform(-.2, .2)) for _ in range(9))]


@model('wheat', sheet='nature', shadow=False)
def wheat(k):
    m = S(k); R = k.rng; blades(k, m, 150, .003, .17, m.dry, .5, .25); [k.lathe([(0, 0), (.009, .012), (.009, .03), (0, .048)], m.dry, at=(R.uniform(-.42, .42), R.uniform(-.42, .42), .165 + R.uniform(-.02, .02)), rot=(R.uniform(-.5, .5), R.uniform(-.5, .5), 0), sides=5) for _ in range(120)]


@model('rice', sheet='nature', shadow=False)
def rice(k):
    m = S(k); [k.mesh([(x + math.cos(a + d) * .004, y + math.sin(a + d) * .004, 0) for d in (0, 2.1)] + [(x + math.cos(a) * .04, y + math.sin(a) * .04, .09)], [(0, 1, 2)], m.leaf) for x in [-.42 + i * .12 for i in range(8)] for y in [-.42 + j * .12 for j in range(8)] for a in (0, 1.2, 2.5, 3.8, 5.1)]


@model('cactus', sheet='nature')
def cactus(k):
    m = S(k)
    def arm(P_, r): k.tube(P_, r, m.leaf, sides=20); [k.tube([Vector(p) + Vector((math.cos(a) * r[min(i, len(r) - 1)] * 1.03, math.sin(a) * r[min(i, len(r) - 1)] * 1.03, 0)) for i, p in enumerate(P_)], .0045, m.leaf3, sides=4) for a in (TAU * j / 10 for j in range(10))]
    arm([(0, 0, 0), (0, 0, .4), (.01, 0, .8), (.01, 0, .86)], [.07, .075, .06, .02]); arm([(.05, 0, .34), (.2, 0, .37), (.24, 0, .52), (.24, 0, .66)], [.045, .05, .046, .016]); arm([(-.05, .02, .48), (-.17, .03, .5), (-.2, .03, .62), (-.2, .03, .74)], [.038, .042, .038, .014]); [k.rock((x, y, .02), (.06, .05, .04), m.rock) for x, y in ((.16, -.14), (-.15, -.1))]


@model('rock1', sheet='start')
def rock1(k): m = S(k); k.rock((0, 0, .13), (.3, .25, .24), m.rock, 18); k.rock((.28, -.1, .06), (.15, .13, .12), m.rock); k.rock((-.2, -.2, .03), (.09, .08, .07), m.rock); skirt(k, m, .4)


@model('rock2', sheet='start')
def rock2(k): m = S(k); [k.rock((x, y, r * .35), (r, r * .85, r * .7), m.rock, 12) for x, y, r in ((0, 0, .13), (.17, .05, .09), (-.12, .1, .07), (.05, -.15, .06), (-.17, -.08, .05))]; skirt(k, m, .25)


@model('crag', foot=(2, 2), sheet='nature')
def crag(k):
    m = S(k); R = k.rng
    for x, y, r, h in ((0, 0, .5, 1.25), (-.45, .15, .4, .8), (.42, .1, .38, .95), (.1, -.42, .33, .55), (-.3, -.38, .24, .36), (.5, -.35, .2, .28)): k.rock((x, y, h * .3), (r, r * .9, h * .75), m.rock, 26)
    [k.rock((R.uniform(-.85, .85), R.uniform(-.85, -.4), .02), (.08, .07, .06), m.rock) for _ in range(8)]; [k.leaves((x, y, z), (.1, .1, .07), 90, .034, m.leaf, vary=.5, heart=m.leaf2) for x, y, z in ((-.5, -.3, .5), (.3, -.4, .55), (.6, .0, .7), (-.1, -.15, 1.15))]; skirt(k, m, .8, 30)


@model('peak', foot=(4, 4), res=.62, sheet='nature')
def peak(k):
    m = S(k); from_ = k.mat('peak', .5, photo='rock_face_03', scale=.32, amount=1.3, bump=1.0, over=('snow_02', .75, 'up')); from_low = k.mat('scree', .4, photo='aerial_rocks_02', scale=.4, amount=1.0, bump=1.0)
    for x, y, r, h in ((0, 0, 1.2, 3.3), (-.9, .4, 1.0, 2.2), (.95, .3, .95, 2.5), (.3, -.8, .85, 1.5)): o = k.rock((x, y, 0), (r, r, h), from_, 40); [setattr(v.co, 'z', max(v.co.z * (1 - .35 * min(1, math.hypot(v.co.x, v.co.y) / r)), 0)) for v in o.data.vertices]
    [k.rock((math.cos(a) * 1.55, math.sin(a) * 1.45, .02), (.28, .25, .22), from_low, 12) for a in (TAU * i / 15 for i in range(15))]


@model('log', sheet='nature')
def log(k): m = S(k); k.tube([(-.35, 0, .06), (0, .02, .07), (.36, -.02, .055)], [.062, .058, .05], m.bark, sides=14); [k.cyl((s, y, .06), .05, .008, m.pale, sides=14, rot=(0, math.pi / 2, 0)) for s, y in ((-.36, 0), (.355, -.02))]; k.tube([(.05, 0, .08), (.1, -.1, .16)], [.02, .012], m.bark, sides=6); k.leaves((-.1, .02, .12), (.14, .05, .025), 90, .02, m.leaf, vary=.4); [k.lathe([(.006, 0), (.006, .03), (.022, .032), (0, .05)], m.white, at=(x, -.09, 0), sides=9) for x in (-.2, -.15, .2)]; skirt(k, m, .3)


@model('stump', sheet='nature')
def stump(k): m = S(k); grow(k, m, (0, 0, 0), .085, .16, m.bark, 0, 7, .92); k.cyl((0, 0, .155), .078, .012, m.pale, sides=18); [k.tube([(math.cos(a) * r, math.sin(a) * r, .169) for a in (TAU * i / 16 for i in range(17))], .002, m.oak, sides=4, steps=1) for r in (.02, .038, .056)]; k.box((.03, 0, .27), (.012, .012, .24), m.wood, rot=(.3, .5, 0)); k.box((-.02, -.01, .185), (.07, .014, .045), m.steel, rot=(.3, .5, 0)); skirt(k, m, .2)


@model('hay', sheet='nature')
def hay(k): m = S(k); k.lathe([(.27, 0), (.3, .1), (.25, .27), (.1, .42), (0, .46)], m.thatch, sides=90, folds=41, fold=.05); [k.tube([(math.cos(a) * r * .8, math.sin(a) * r * .8, z + .1), (math.cos(a) * (r + .02), math.sin(a) * (r + .02), z - .06)], .006, m.dry, sides=3, steps=1, var=.3) for a, r, z in ((k.rng.random() * 6.283, .3 - .55 * max(0, t - .12), t) for t in (.04 + .36 * k.rng.random() for _ in range(260)))]; k.tube([(0, 0, .4), (0, 0, .56)], .01, m.wood, sides=5, steps=1); skirt(k, m, .32)


@model('lily', sheet='nature', shadow=False)
def lily(k): m = S(k); R = k.rng; [k.mesh([(x, y, .004)] + [(x + math.cos(a0 + TAU * j / 15) * r, y + math.sin(a0 + TAU * j / 15) * r, .006) for j in range(15)], [(0, j + 1, j + 2) for j in range(14)], m.leaf, var=.12) for x, y, r, a0 in ((R.uniform(-.38, .38), R.uniform(-.38, .38), R.uniform(.04, .075), R.uniform(0, 6)) for _ in range(14))]; [k.leaves((x, y, .02), (.028, .028, .024), 26, .028, m.petal, droop=-1.2) for x, y in ((-.1, .05), (.2, -.12))]
