"""Who lives here: jointed figures walking in eight directions, animals, and what they ride."""
import math
from mathutils import Vector
from ink import model
from stuff import *


def tone(k, n, t, **kw): return k.mat(f'{n}{t}', tone=t, **kw)


def person(k, h=.42, skin=.62, hair=.08, top=.5, legs=.18, boots=.06, coat=None, skirt=None, apron=None, hat=None, hairdo='short', carry='', belt=None, scarf=None, sleeves='long', stout=1.0, beard=False, vest=None, stoop=0.0, stride=1.0):
    """A figure about five and a half heads tall, in layers. Returns pose(f) for an eight-frame walk; frame 0 is mid-stance."""
    u = h / 5.6; K = lambda t, soft=False, **kw: tone(k, 's' if soft else 'f', t, soft=soft, **kw); sk, hr, tp, lg, bt = K(skin), K(hair, True), K(top, photo='denim_fabric', scale=5.0, amount=.35, bump=.2), K(legs, photo='denim_fabric', scale=5.0, amount=.35, bump=.2), K(boots)
    J = k.empty((0, 0, u * 2.62)); spine = k.empty((0, 0, 0), J); chest = k.empty((0, 0, u * .75), spine); head = k.empty((0, -u * .02, u * 1.12), chest); s = stout
    k.lathe([(u * .44 * s, -u * .18), (u * .47 * s, u * .1), (u * .4 * s, u * .5), (u * .43 * s, u * .8)], tp, squash=.72, sides=18, parent=spine); k.lathe([(u * .42 * s, -u * .05), (u * .5 * s, u * .45), (u * .52 * s, u * .75), (u * .3, u * .98), (u * .15, u * 1.04)], tp, squash=.68, sides=18, parent=chest)
    k.cyl((0, 0, u * .95), u * .14, u * .28, sk, sides=10, parent=chest)
    # the head: skull, jaw, nose, brow, eyes, ears, mouth
    k.ball((0, 0, u * .42), (u * .4, u * .44, u * .5), sk, detail=3, parent=head); k.ball((0, -u * .12, u * .2), (u * .3, u * .32, u * .27), sk, detail=3, parent=head); k.ball((0, -u * .45, u * .36), (u * .065, u * .1, u * .1), sk, detail=2, parent=head)
    for q in (-1, 1): k.ball((q * u * .16, -u * .385, u * .46), (u * .075, u * .05, u * .062), K(.95), detail=2, parent=head); k.ball((q * u * .155, -u * .425, u * .455), (u * .042, u * .03, u * .05), K(.02), detail=2, parent=head); k.box((q * u * .16, -u * .42, u * .57), (u * .19, u * .05, u * .035), hr, rot=(0, q * -.12, 0), parent=head); k.ball((q * u * .4, 0, u * .38), (u * .06, u * .1, u * .13), sk, detail=2, parent=head)
    k.box((0, -u * .415, u * .155), (u * .17, u * .03, u * .03), K(.3), parent=head)
    if beard: [k.tube([(math.sin(a) * u * .3, -math.cos(a) * u * .33, u * .22), (math.sin(a) * u * .27, -math.cos(a) * u * .42, -u * .02), (math.sin(a) * u * .12, -math.cos(a) * u * .42, -u * .22)], [u * .09, u * .1, u * .03], hr, sides=6, parent=head) for a in (-1.1, -.7, -.35, 0, .35, .7, 1.1)]
    if hairdo != 'bald':
        k.ball((0, u * .06, u * .5), (u * .43, u * .45, u * .46), hr, detail=3, parent=head); L = {'short': .55, 'long': 1.5, 'bun': .5, 'braid': .55}[hairdo]
        for i in range(22):
            a = -2.3 + 4.6 * i / 21 + k.rng.uniform(-.08, .08); x, y = math.sin(a), math.cos(a); d = L * k.rng.uniform(.85, 1.1); k.tube([(x * u * .12, y * u * .12 - u * .1, u * .95), (x * u * .43, y * u * .44, u * .68), (x * u * .45, y * u * .5 + u * .04, u * (.68 - d * .5)), (x * u * .4, y * u * .52 + u * .06, u * (.68 - d))], [u * .06, u * .1, u * .1, u * .03], hr, sides=6, flat=.6, steps=3, parent=head)
        for i in range(5): a = -.7 + i * .35; k.tube([(0, 0, u * .96), (math.sin(a) * u * .3, -u * .36, u * .8), (math.sin(a) * u * .42, -u * .4, u * .62)], [u * .08, u * .09, u * .03], hr, sides=6, flat=.6, steps=3, parent=head)
        if hairdo == 'bun': k.ball((0, u * .48, u * .72), u * .22, hr, lumps=.2, detail=3, parent=head)
        if hairdo == 'braid': [k.ball((math.sin(i) * u * .04, u * (.5 + .02 * i), u * (.3 - i * .19)), (u * .13, u * .12, u * .14), hr, detail=2, parent=head) for i in range(8)]
    if hat: H = K(hat[1])
    if hat and hat[0] == 'cap': k.lathe([(u * .47, u * .62), (u * .5, u * .8), (u * .4, u * .98), (0, u * 1.02)], H, sides=18, parent=head); k.box((0, -u * .5, u * .66), (u * .56, u * .36, u * .05), H, rot=(.2, 0, 0), bevel=u * .02, parent=head)
    if hat and hat[0] == 'brim': k.lathe([(u * .85, u * .66), (u * .5, u * .7), (u * .44, u * .74), (u * .42, u * 1.06), (0, u * 1.12)], H, sides=22, parent=head); k.lathe([(u * .47, u * .73), (u * .47, u * .83)], K(.05), sides=22, parent=head)
    if hat and hat[0] == 'straw': k.lathe([(u * 1.05, u * .58), (u * .55, u * .72), (u * .46, u * .78), (u * .34, u * 1.12), (0, u * 1.18)], H, sides=22, folds=9, fold=.03, parent=head)
    if hat and hat[0] == 'hard': k.lathe([(u * .58, u * .6), (u * .5, u * .68), (u * .47, u * .9), (u * .28, u * 1.12), (0, u * 1.17)], H, sides=20, parent=head); k.box((0, 0, u * 1.12), (u * .1, u * .8, u * .1), H, bevel=u * .03, parent=head); k.box((0, -u * .52, u * .64), (u * .5, u * .3, u * .04), H, parent=head)
    if hat and hat[0] == 'pot': k.lathe([(u * .3, u * .98), (u * .55, u * 1.3), (u * .56, u * 1.6), (u * .26, u * 1.9), (u * .36, u * 2.02)], H, sides=20, parent=head)
    # legs and arms, each with a knee or elbow
    limbs = []
    for q in (-1, 1):
        a = k.empty((q * u * .22, 0, -u * .08), J); b = k.empty((0, 0, -u * 1.2), a); c = k.empty((0, 0, -u * 1.14), b)
        k.tube([(0, 0, u * .06), (0, -u * .04, -u * .6), (0, 0, -u * 1.22)], [u * .25 * s, u * .22, u * .17], lg, sides=10, parent=a); k.tube([(0, 0, u * .04), (0, u * .05, -u * .45), (0, 0, -u * 1.12)], [u * .17, u * .17, u * .11], lg if boots != 'tall' else bt, sides=10, parent=b)
        k.ball((0, -u * .14, -u * .08), (u * .15, u * .32, u * .12), bt, detail=3, parent=c); k.box((0, -u * .13, -u * .18), (u * .27, u * .62, u * .06), K(.03), bevel=u * .02, parent=c); k.tube([(0, 0, -u * .06), (0, 0, u * .24)], u * .15, bt, sides=10, parent=c)
        e = k.empty((q * u * .5 * s, 0, u * .74), chest); g = k.empty((0, 0, -u * .92), e); sl = tp if sleeves != 'none' else sk
        k.ball((0, 0, -u * .02), (u * .2, u * .2, u * .2), tp, detail=2, parent=e); k.tube([(0, 0, 0), (q * u * .04, u * .02, -u * .45), (0, 0, -u * .94)], [u * .18, u * .155, u * .13], sl, sides=9, parent=e); k.tube([(0, 0, u * .03), (0, -u * .02, -u * .4), (0, 0, -u * .8)], [u * .135, u * .12, u * .095], sl if sleeves == 'long' else sk, sides=9, parent=g)
        if sleeves == 'rolled': k.lathe([(u * .16, -u * .05), (u * .165, u * .06)], tp, sides=10, parent=g)
        k.ball((0, -u * .02, -u * .93), (u * .085, u * .12, u * .15), sk, detail=2, parent=g); k.tube([(-q * u * .06, -u * .08, -u * .87), (-q * u * .08, -u * .15, -u * .98)], u * .035, sk, sides=5, parent=g); limbs.append((a, b, c, e, g, q))
    if vest is not None: V = K(vest, photo='denim_fabric', scale=5.0, amount=.3); k.lathe([(u * .48 * s, -u * .1), (u * .5 * s, u * .3), (u * .545 * s, u * .7 * 1.7 - u * .4), (u * .4, u * 1.62)], V, squash=.74, sides=18, parent=spine); [k.lathe([(u * .52 * s, u * z), (u * .525 * s, u * (z + .1))], K(.97), squash=.74, sides=18, parent=spine) for z in (.25, .62)]
    if belt is not None: k.lathe([(u * .485 * s, -u * .1), (u * .485 * s, u * .06)], K(belt), squash=.74, sides=18, parent=spine); k.box((0, -u * .37 * s, -u * .02), (u * .14, u * .04, u * .12), K(.8), parent=spine)
    if scarf is not None: k.lathe([(u * .27, u * .78), (u * .33, u * .92), (u * .24, u * 1.04)], K(scarf, True), sides=14, folds=5, fold=.12, parent=chest); k.tube([(u * .1, -u * .3, u * .84), (u * .14, -u * .42, u * .5), (u * .12, -u * .4, u * .15)], [u * .1, u * .13, u * .12], K(scarf, True), sides=6, flat=.4, parent=chest)
    if apron is not None: k.sheet(lambda a, b: ((a - .5) * u * .74, -u * (.36 + .1 * b) - .02 * u * math.sin(a * 9), u * (.75 - 1.9 * b)), K(apron, True), 8, 8, parent=spine)
    drape = []
    if skirt is not None or coat is not None:
        long = skirt if skirt is not None else coat; ln = {True: 2.35, False: 1.35}[skirt is not None]; mat = K(long, photo='denim_fabric', scale=5.0, amount=.3, bump=.2); N = 26
        def cloth(sw, lag):
            V = []; rows = 9
            for r in range(rows + 1):
                t = r / rows; R_ = u * (.46 * s + (.42 if skirt is not None else .2) * t); z = u * (.05 - ln * t)
                for j in range(N): a = TAU * j / N; f = 1 + .07 * t * math.cos(7 * a + lag); V.append((math.cos(a) * R_ * f, math.sin(a) * R_ * .82 * f - math.sin(a) * 0 + sw * t * t * u * .3 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), z))
            return V
        F = [(r * N + j, r * N + (j + 1) % N, (r + 1) * N + (j + 1) % N, (r + 1) * N + j) for r in range(9) for j in range(N)]; o = k.mesh(cloth(0, 0), F, mat, parent=J, smooth=True); drape.append((o, cloth))
    if carry == 'pack': k.box((0, u * .52, u * .4), (u * .72, u * .4, u * .95), K(.3, photo='denim_fabric', scale=4.0), bevel=u * .1, parent=chest); k.box((0, u * .75, u * .2), (u * .5, u * .14, u * .42), K(.22), bevel=u * .05, parent=chest); k.lathe([(u * .3, 0), (u * .34, u * .06), (u * .3, u * .12)], K(.04), at=(0, u * .84, u * .55), rot=(math.pi / 2, 0, 0), sides=16, parent=chest); [k.tube([(q * u * .28, u * .35, u * .85), (q * u * .3, -u * .12, u * .98), (q * u * .32, -u * .37, u * .55), (q * u * .3, u * .2, u * .0)], u * .045, K(.1), sides=6, flat=.5, parent=chest) for q in (-1, 1)]
    if carry == 'satchel': k.box((u * .52 * s, u * .06, -u * .32), (u * .2, u * .62, u * .46), K(.24), bevel=u * .04, parent=spine); k.tube([(u * .5 * s, u * .1, -u * .1), (u * .1, -u * .42 * s, u * .85), (-u * .3, -u * .1, u * 1.72), (u * .1, u * .42 * s, u * .9), (u * .5 * s, u * .1, -u * .1)], u * .035, K(.12), sides=5, parent=spine)
    g = limbs[1][4]
    if carry == 'cane': k.tube([(0, -u * .06, -u * .9), (0, -u * .12, -u * 2.5)], u * .035, K(.12), sides=6, steps=1, parent=g)
    if carry == 'case': k.box((0, 0, -u * 1.42), (u * .16, u * .8, u * .56), K(.08), bevel=u * .03, parent=g); k.tube([(0, -u * .15, -u * 1.14), (0, 0, -u * 1.02), (0, u * .15, -u * 1.14)], u * .03, K(.4), sides=5, parent=g)
    if carry == 'basket': k.lathe([(u * .26, -u * 1.5), (u * .36, -u * 1.24), (u * .38, -u * 1.18)], K(.5, photo='thatch_roof_angled', scale=8), sides=14, parent=g); k.tube([(0, -u * .34, -u * 1.2), (0, 0, -u * .9), (0, u * .34, -u * 1.2)], u * .035, K(.4), sides=5, parent=g); [k.ball((k.rng.uniform(-.2, .2) * u, k.rng.uniform(-.2, .2) * u, -u * 1.14), u * .11, K(.85), detail=2, parent=g) for _ in range(5)]
    if carry == 'hoe': k.tube([(0, u * .5, -u * 1.0), (0, -u * .4, -u * .9), (0, -u * 1.9, -u * .7)], u * .04, K(.35), sides=5, steps=1, parent=g); k.box((0, -u * 1.9, -u * .86), (u * .3, u * .04, u * .3), K(.2), parent=g)
    if carry == 'laptop': k.box((-u * .1, -u * .05, -u * .55), (u * .08, u * .7, u * .5), K(.75), bevel=u * .02, parent=g)
    if carry == 'umbrella': k.tube([(0, -u * .05, -u * 1.0), (0, -u * .1, u * 2.0)], u * .03, K(.05), sides=5, steps=1, parent=chest, at=(u * .55, -u * .3, u * .2)); k.lathe([(u * 1.35, 0), (u * 1.1, u * .3), (u * .6, u * .52), (0, u * .6)], K(.12), sides=16, folds=8, fold=.05, at=(u * .55, -u * .4, u * 1.85), parent=chest)

    def pose(f):
        t = f / 8; w = TAU * t; st = .52 * stride
        for a, b, c, e, g_, q in limbs:
            ph = w + (0 if q < 0 else math.pi); sw = math.sin(ph); a.rotation_euler = (-sw * st, 0, 0); kn = max(0.0, math.cos(ph)) ** 1.3 * .95 * stride + .06; b.rotation_euler = (kn, 0, 0); c.rotation_euler = (-kn * .4 + sw * st * .55, 0, 0)
            still = (carry in ('case', 'basket', 'cane') and q > 0); arm = sw * .5 * stride * (.3 if still else 1); e.rotation_euler = (arm, q * -.09, 0); g_.rotation_euler = (-.28 - max(0, -sw) * .3, 0, 0)
            if carry in ('hoe', 'laptop', 'umbrella') and q > 0: e.rotation_euler = (-.35, .12 * q, 0); g_.rotation_euler = (-1.25, 0, 0)
            if hat and hat[0] == 'pot' and q < 0: e.rotation_euler = (-2.6, .35, 0); g_.rotation_euler = (-.7, 0, 0)
        J.location.z = u * 2.62 - u * .07 * stride * abs(math.sin(w)) ** 1.0 + u * .02; J.rotation_euler = (stoop, 0, 0); spine.rotation_euler = (0, .03 * math.sin(w), .07 * math.sin(w) * stride); chest.rotation_euler = (stoop, 0, -.15 * math.sin(w) * stride); head.rotation_euler = (-.2 - stoop, 0, .1 * math.sin(w))
        for o, cloth in drape:
            for v, c in zip(o.data.vertices, cloth(math.sin(w) * stride, w)): v.co = (c[0], c[1], c[2])
            o.data.update()
    return pose


def who(name, **kw):
    model(name, foot=(1, 1), frames=8, dirs=8, res=1.35, sheet='people')(lambda k: person(k, **kw))


who('engineer', top=.7, legs=.2, coat=.16, belt=.3, scarf=.85, hat=('brim', .14), carry='pack', boots=.05, hair=.06)
who('asha', skin=.42, top=.82, skirt=.3, scarf=.9, hairdo='braid', hair=.03, carry='basket', sleeves='rolled', h=.4)
who('ben', top=.88, vest=.22, legs=.32, hat=('cap', .25), carry='satchel', sleeves='rolled', hair=.2, belt=.1)
who('kid', h=.29, top=.75, legs=.4, scarf=.15, hair=.1, stride=1.35, sleeves='none')
who('elder', top=.45, coat=.3, legs=.25, hat=('brim', .4), hair=.9, beard=True, carry='cane', stoop=.12, stride=.6, h=.39)
who('clerk', top=.92, coat=.09, legs=.09, hairdo='bun', hair=.1, carry='case', skin=.7)
who('tech', top=.4, vest=.86, legs=.14, hat=('hard', .95), carry='laptop', belt=.6, skin=.38)
who('farmer', top=.62, legs=.36, hat=('straw', .74), carry='hoe', sleeves='rolled', skin=.45, stout=1.12)
who('carrier', skin=.34, top=.3, skirt=.78, scarf=.8, hairdo='bun', hair=.03, hat=('pot', .45), sleeves='none', h=.4)
who('lady', top=.2, skirt=.12, hairdo='long', hair=.4, carry='umbrella', skin=.75, h=.41)


# ------------------------------------------------------------------ animals
def beast(k, L, H, body, legs, neck, headlen, coat, mane=None, tail='hair', ears='horse', horns=False, spots=None, wool=False, rider=None, thick=1.0, nod=0.0):
    """A four-legged animal. Returns its walk."""
    M_ = tone(k, 'b', coat, photo='denim_fabric', scale=3.0, amount=.25); D_ = tone(k, 'b', max(.03, coat * .45)); mn = tone(k, 'm', mane if mane is not None else coat * .4, soft=True); J = k.empty((0, 0, H)); r = body
    k.tube([(0, L * .52, r * .1), (0, L * .3, r * .12), (0, 0, -r * .06), (0, -L * .3, r * .06), (0, -L * .52, r * .25)], [r * .6, r * 1.02, r * .96, r * 1.02, r * .6], M_, sides=16, parent=J)
    if wool: k.leaves((0, 0, r * .1), (r * 1.25, L * .62, r * 1.2), 420, .035, tone(k, 'w', .9, soft=True), vary=.2, heart=M_, parent=J, under=-1)
    if spots is not None: [k.ball((q * r * .7, y * L, r * z), (r * .42, L * .14, r * .45), tone(k, 'p', spots), detail=3, lumps=.3, parent=J) for q, y, z in ((1, .25, .2), (1, -.2, .35), (-1, .1, .3), (-1, -.3, .1), (1, .02, -.2))]
    N = k.empty((0, -L * .46, r * .4), J); top = Vector((0, -neck * .62, neck * .8)); k.tube([(0, L * .06, -r * .2), top * .5 + Vector((0, 0, neck * .06)), top], [r * .72 * thick, r * .5 * thick, r * .36 * thick ** .5], M_, sides=12, parent=N); hd = k.empty(top, N); hl = headlen
    k.tube([(0, hl * .16, 0), (0, -hl * .25, hl * .04), (0, -hl * .7, -hl * .22), (0, -hl, -hl * .38)], [r * .36, r * .38, r * .24, r * .19], M_, sides=12, parent=hd); k.ball((0, -hl, -hl * .4), r * .19, D_, detail=2, parent=hd)
    for q in (-1, 1):
        k.ball((q * r * .3, -hl * .32, hl * .1), r * .07, tone(k, 'f', .02), detail=2, parent=hd); z = hl * .2
        if ears == 'horse': k.tube([(q * r * .2, 0, z), (q * r * .28, -hl * .03, z + hl * .3)], [r * .12, r * .02], M_, sides=6, steps=2, parent=hd)
        elif ears == 'flop': k.tube([(q * r * .25, 0, z * .8), (q * r * .5, -hl * .05, z * .5), (q * r * .48, -hl * .08, -hl * .15)], [r * .13, r * .17, r * .08], D_, sides=6, flat=.5, parent=hd)
        else: k.tube([(q * r * .25, 0, z * .7), (q * r * .75, 0, z * .75)], [r * .12, r * .05], M_, sides=6, steps=2, parent=hd)
        if horns: k.tube([(q * r * .2, 0, z), (q * r * .6, -hl * .05, z + hl * .2), (q * r * .55, -hl * .15, z + hl * .55)], [r * .09, r * .07, r * .02], tone(k, 'f', .85), sides=6, parent=hd)
    if mane is not None:
        back = Vector((0, .8, .62))
        for i in range(15):                                                         # locks along the crest, falling to one side
            t = .06 + i / 14 * .98; R = r * (.72 * thick * (1 - t) + .36 * thick ** .5 * t); c = top * t + Vector((0, 0, neck * .24 * t * (1 - t))); u = k.rnd.uniform(-.12, .12) if hasattr(k, 'rnd') else math.sin(i * 7.3) * .12
            k.tube([c + back * R * .86, c + back * R * 1.12 + Vector((R * .45, 0, 0)), c + back * R * .55 + Vector((R * 1.02, 0, 0)), c - back * R * (.15 + u) + Vector((R * 1.12, 0, -r * .1))], [r * .1, r * .13, r * .1, r * .02], mn, sides=5, flat=.6, parent=N)
        k.tube([top + Vector((0, -hl * .02, hl * .2)), top + Vector((0, -hl * .2, hl * .2)), top + Vector((0, -hl * .36, hl * .02))], [r * .1, r * .1, r * .02], mn, sides=5, flat=.6, parent=N)
    tl = k.empty((0, L * .55, r * .35), J); k.tube([(0, 0, 0), (0, r * .4, -r * .3), (0, r * .5, -r * (2.0 if tail == 'hair' else 1.0))], [r * .13, r * .2 if tail == 'hair' else r * .08, r * .04], mn if tail == 'hair' else M_, sides=7, parent=tl); G = []
    for y in (-L * .36, L * .4):
        for q in (-1, 1):
            a = k.empty((q * r * .5, y, -r * .2), J); l = H - r * .2; b = k.empty((0, 0, -l * .52), a); back = y > 0
            k.tube([(0, 0, r * .3), (0, (r * .1 if back else 0), -l * .26), (0, 0, -l * .54)], [r * .42, r * .3, r * .15], M_, sides=9, parent=a); k.tube([(0, 0, 0), (0, 0, -l * .4)], [r * .14, r * .1], M_, sides=8, steps=2, parent=b); k.cyl((0, -r * .02, -l * .48), r * .15, l * .1, D_, r2=r * .11, sides=9, parent=b); G.append((a, b, q, back))
    if rider: k.box((0, 0, r * 1.02), (r * 1.1, L * .34, r * .22), tone(k, 'f', .1), bevel=r * .08, parent=J); [k.tube([(q * r * .8, 0, r * .9), (q * r * 1.05, 0, -r * .7)], r * .06, tone(k, 'f', .1), sides=5, steps=1, parent=J) for q in (-1, 1)]

    def pose(f):
        w = TAU * f / 8
        for a, b, q, back in G: ph = w + (0 if q < 0 else math.pi) + (math.pi * .55 if back else 0); a.rotation_euler = (-math.sin(ph) * .42, 0, 0); b.rotation_euler = ((1 if not back else -1) * max(0, math.cos(ph)) * .75, 0, 0)
        J.location.z = H + r * .05 * math.sin(2 * w); N.rotation_euler = (.07 * math.sin(2 * w), 0, 0); hd.rotation_euler = (nod + .05 * math.sin(2 * w + 1), 0, 0); tl.rotation_euler = (.2, .2 * math.sin(w), 0)
    return pose


def animal(name, **kw): model(name, foot=(1, 1), frames=8, dirs=8, res=1.0, sheet='people')(lambda k: beast(k, **kw))


animal('horse', L=.35, H=.255, body=.08, legs=.2, neck=.115, headlen=.115, coat=.2, mane=.05, rider=True, thick=1.35, nod=.38)
animal('cow', L=.32, H=.2, body=.085, legs=.14, neck=.08, headlen=.1, coat=.85, spots=.08, tail='thin', ears='cow', horns=True)
animal('sheep', L=.17, H=.11, body=.05, legs=.08, neck=.05, headlen=.06, coat=.25, wool=True, tail='thin', ears='cow')
animal('dog', L=.13, H=.085, body=.028, legs=.06, neck=.045, headlen=.055, coat=.5, tail='thin', ears='flop')


# ------------------------------------------------------------------ wheels, hulls and rails
def wheel(k, m, at, r, w, mat, spokes=0, parent=None):
    x, y, z = at; rot = (0, math.pi / 2, 0)
    if spokes:
        k.tube([(x, y + math.cos(TAU * i / 20) * r, z + math.sin(TAU * i / 20) * r) for i in range(21)], w, mat, sides=6, steps=1, parent=parent); [k.tube([(x, y, z), (x, y + math.cos(TAU * i / spokes) * r, z + math.sin(TAU * i / spokes) * r)], w * .4, mat, sides=4, steps=1, parent=parent) for i in range(spokes)]; k.cyl((x - w * 1.5, y, z), r * .16, w * 3, m.iron, sides=8, rot=rot, parent=parent)
    else: k.cyl((x - w / 2, y, z), r, w, m.black, sides=22, rot=rot, bevel=r * .1, parent=parent); k.cyl((x - w * .56, y, z), r * .58, w * 1.12, m.pale, sides=14, rot=rot, parent=parent); k.cyl((x - w * .6, y, z), r * .18, w * 1.2, m.iron, sides=8, rot=rot, parent=parent)


@model('van', foot=(1, 1), dirs=8, sheet='people')
def van(k):
    m = S(k); w, l = .3, .62; b = tone(k, 'f', .82, spec=.3); k.box((0, .06, .24), (w, l * .72, .26), b, bevel=.025); k.box((0, -l * .37, .19), (w * .98, .2, .17), b, bevel=.03); k.mesh([(-w * .46, -l * .44, .27), (w * .46, -l * .44, .27), (w * .44, -l * .3, .37), (-w * .44, -l * .3, .37)], [(0, 1, 2, 3)], m.glass); k.box((0, .02, .105), (w * .96, l * .98, .05), m.dark, bevel=.01)
    for q in (-1, 1): [wheel(k, m, (q * w * .47, y, .075), .072, .05, m.black) for y in (-l * .33, l * .3)]; k.box((q * w * .502, -l * .28, .28), (.006, .1, .09), m.glass, bevel=.002); k.box((q * w * .502, .08, .28), (.004, .3, .1), m.dark); k.ball((q * w * .34, -l * .53, .19), .026, m.led, detail=2); k.box((q * w * .56, -l * .36, .3), (.03, .02, .05), m.dark, bevel=.004); k.box((q * w * .4, l * .425, .24), (.04, .01, .07), m.lit)
    k.box((0, -l * .53, .15), (w * .5, .015, .05), m.dark); [k.box((0, -l * .54, .135 + i * .015), (w * .46, .008, .005), m.pale) for i in range(3)]; k.box((0, -l * .54, .1), (w * 1.02, .03, .03), m.pale, bevel=.006)


@model('car', foot=(1, 1), dirs=8, sheet='people')
def car(k):
    m = S(k); w, l = .26, .54; b = tone(k, 'f', .16, spec=.5); k.box((0, 0, .13), (w, l, .1), b, bevel=.03); k.box((0, .03, .215), (w * .84, l * .48, .1), b, bevel=.03, taper=.8); k.box((0, .03, .215), (w * .86, l * .4, .065), m.glass, taper=.86); k.box((0, .03, .215), (w * .7, l * .5, .06), m.glass, taper=.86)
    for q in (-1, 1): [wheel(k, m, (q * w * .46, y, .065), .064, .045, m.black) for y in (-l * .32, l * .32)]; [k.tube([(q * w * .5, y - .085, .09), (q * w * .53, y - .05, .14), (q * w * .53, y + .05, .14), (q * w * .5, y + .085, .09)], .014, b, sides=6) for y in (-l * .32, l * .32)]; k.ball((q * w * .34, -l * .5, .14), .024, m.led, detail=2); k.box((q * w * .36, l * .5, .14), (.04, .012, .025), m.lit); k.box((q * w * .49, 0, .15), (.006, .035, .008), m.pale)
    k.box((0, -l * .505, .125), (w * .34, .015, .05), m.pale, bevel=.004); [k.box((-w * .14 + i * w * .07, -l * .515, .125), (.005, .006, .045), m.dark) for i in range(5)]; [k.box((0, y * l * .51, .085), (w * .96, .025, .022), m.pale, bevel=.006) for y in (-1, 1)]


@model('bike', foot=(1, 1), frames=8, dirs=8, res=1.35, sheet='people')
def bike(k):
    """A cyclist: the legs follow the pedals."""
    m = S(k); r = .068; J = k.empty((0, 0, 0)); I = m.iron; W = [k.empty((0, y, r), J) for y in (-.13, .13)]; [wheel(k, m, (0, 0, 0), r, .006, m.black, 12, parent=w) for w in W]; c = (0, .015, .075)
    for a, b in (((0, .13, r), c), (c, (0, .05, .17)), ((0, .05, .165), (0, -.1, .165)), (c, (0, -.105, .15)), ((0, .13, r), (0, .05, .16)), ((0, -.13, r), (0, -.1, .2))): k.tube([a, b], .0055, I, sides=5, steps=1, parent=J)
    k.box((0, .055, .185), (.03, .06, .014), m.black, bevel=.004, parent=J); k.tube([(-.05, -.085, .215), (0, -.105, .205), (.05, -.085, .215)], .005, m.pale, sides=5, parent=J); k.lathe([(.035, .15), (.045, .2), (.047, .205)], tone(k, 'f', .5, photo='thatch_roof_angled', scale=8), at=(0, -.155, .02), sides=12, parent=J); crank = k.empty(c, J); top, leg = tone(k, 'f', .85), tone(k, 'f', .15); sk = tone(k, 'f', .5)
    k.tube([(0, .05, .2), (0, .02, .27), (0, -.015, .325)], [.036, .038, .03], top, sides=12, flat=.8, parent=J); k.ball((0, -.04, .378), (.028, .031, .035), sk, detail=3, parent=J); k.ball((0, -.034, .392), (.031, .034, .028), tone(k, 's', .05, soft=True), detail=3, parent=J); k.lathe([(.034, .398), (.03, .415), (0, .42)], tone(k, 'f', .3), at=(0, -.036, 0), sides=14, parent=J)
    [k.tube([(q * .035, -.01, .315), (q * .055, -.05, .26), (q * .045, -.088, .222)], [.014, .012, .009], top, sides=7, parent=J) for q in (-1, 1)]; L = [(k.tube([(0, 0, 0), (0, 0, -1)], [.02, .014], leg, sides=8, steps=3, parent=J), k.tube([(0, 0, 0), (0, 0, -1)], [.0145, .01], leg, sides=8, steps=3, parent=J), k.box((0, 0, 0), (.024, .055, .02), m.black, bevel=.005, parent=J), q) for q in (-1, 1)]
    def pose(f):
        w = TAU * f / 8
        for x in W: x.rotation_euler = (w * 1.0, 0, 0)
        for th, sh, ft, q in L:
            a = w + (0 if q < 0 else math.pi); p = Vector((q * .022, c[1] - math.cos(a) * .03, c[2] + math.sin(a) * .03)); hip = Vector((q * .022, .045, .195)); d = p - hip; D = d.length; A = .078; B = .078; e = min(D * .5, A * .999); h_ = math.sqrt(max(A * A - e * e, 0)); n = Vector((0, d.z, -d.y)).normalized(); n = n if n.y < 0 else -n; kn = hip + d * .5 + n * h_
            for o, s0, s1 in ((th, hip, kn), (sh, kn, p)): v = s1 - s0; o.location = s0; o.scale = (1, 1, v.length); o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
            ft.location = p + Vector((0, -.008, -.004))
    return pose


@model('cart', foot=(1, 1), dirs=8, sheet='people')
def cart(k):
    """A farm cart, drawn by the horse."""
    m = S(k); k.box((0, .1, .16), (.26, .5, .02), m.wood, bevel=.003); [k.box((q * .13, .1, .21), (.014, .5, .09), m.wood, rot=(0, q * .12, 0)) for q in (-1, 1)]; [k.box((q * .135, -.1 + i * .13, .2), (.02, .02, .12), m.oak) for q in (-1, 1) for i in range(4)]; [wheel(k, m, (q * .165, .13, .12), .118, .01, m.oak, 10) for q in (-1, 1)]; [k.tube([(q * .1, -.15, .15), (q * .1, -.6, .19)], .01, m.oak, sides=6, steps=1) for q in (-1, 1)]
    k.leaves((0, .1, .27), (.13, .24, .1), 380, .05, m.dry, vary=.4, heart=m.dry); [k.lathe([(.035, 0), (.045, .03), (.04, .09), (.02, .1)], m.cloth, at=(.03 * i, -.08 + i * .03, .17), sides=10) for i in (-1, 1)]


@model('sail', foot=(2, 2), dirs=8, sheet='people')
def sail(k):
    """A clinker-built fishing boat under sail."""
    m = S(k); hull(k, m, .62, .2, .14, m.wood, m.oak); k.tube([(0, -.05, .06), (0, -.05, .85)], .012, m.oak, sides=6, steps=1); k.tube([(0, -.05, .2), (.02, .3, .22)], .009, m.oak, sides=5, steps=1)
    k.sheet(lambda u, v: (.075 * math.sin(math.pi * v) * (1 - u * .5) * math.sin(math.pi * min(1, u + .2)), -.045 + u * .33 * (1 - v * .72), .24 + v * .56), m.sail, 12, 14); k.sheet(lambda u, v: (.05 * math.sin(math.pi * v), -.06 - u * .24 * (1 - v), .2 + v * .55), m.sail, 8, 10); [k.tube([(q * .1, 0, .14), (0, -.05, .8)], .003, m.dark, sides=4, steps=1) for q in (-1, 1)]; barrel(k, m, (.02, .16, .07), .03, .07); crate(k, m, (-.04, .2, .07), .07)


def hull(k, m, L, W, D, mat, rim, n=18, strakes=6):
    V, F, T = [], [], []
    for s in (-1, 1):
        for r in range(strakes):
            for i in range(n):
                q = []
                for (a, b) in ((i, r), (i + 1, r), (i + 1, r + 1.12), (i, r + 1.12)): t = a / n * 2 - 1; h = min(1, b / strakes); w = W / 2 * (1 - abs(t) ** (2.6 if t < 0 else 4)) * math.sin(h * math.pi * .5) ** .7; q.append((s * (w + .004 * (r % 2)), t * L / 2 * (1 + .1 * h * (t < 0)), -.03 + (D + .06 * t * t) * h + .03 * abs(t) ** 4))
                b = len(V); V += q; F.append((b, b + 1, b + 2, b + 3)); T += [k.rng.uniform(-.05, .05) if i % 6 == 0 else 0] * 4
    k.mesh(V, F, mat, tones=T); k.mesh([(s * W / 2 * .9 * (1 - abs(t) ** 3), t * L / 2 * .96, D * .45) for s in (-1, 1) for t in [i / 9 - 1 for i in range(19)]], [(i, i + 1, 20 + i, 19 + i) for i in range(18)], rim)
    for s in (-1, 1): k.tube([(s * W / 2 * (1 - abs(t) ** (2.6 if t < 0 else 4)), t * L / 2 * (1 + (.1 if t < 0 else 0)), -.03 + D + .06 * t * t + .03 * abs(t) ** 4 + .004) for t in [i / 8 - 1 for i in range(17)]], .009, rim, sides=5, steps=2)
    [k.box((0, y * L, D * .72), (W * .86, .035, .012), rim) for y in (-.2, .05, .28)]


@model('ship', foot=(4, 4), dirs=8, sheet='people')
def ship(k):
    """A cable ship: a great drum tank amidships, bow sheaves, cranes, a white bridge."""
    m = S(k); L, W, D = 2.7, .52, .34; b = tone(k, 'f', .13, photo='metal_plate_02', scale=1.2); w = m.white; n = 20; V = []
    for r in range(5):
        for i in range(n + 1): t = i / n * 2 - 1; h = r / 4; V += [(s * W / 2 * (1 - max(0, -t) ** 3.2 * (1 - .15 * h)) * (1 - max(0, t) ** 9 * .6) * (.72 + .28 * h), t * L / 2 * (1 + (.09 * h if t < 0 else 0)), -.05 + (D + (.12 * max(0, -t) ** 2)) * h) for s in (-1, 1)]
    F = [(r * 2 * (n + 1) + 2 * i + s, r * 2 * (n + 1) + 2 * i + 2 + s, (r + 1) * 2 * (n + 1) + 2 * i + 2 + s, (r + 1) * 2 * (n + 1) + 2 * i + s) for r in range(4) for i in range(n) for s in (0, 1)]; Q = 4 * 2 * (n + 1); F += [(Q + 2 * i, Q + 2 * i + 2, Q + 2 * i + 3, Q + 2 * i + 1) for i in range(n)]; k.mesh(V, F, b, smooth=True); z = D - .05
    k.tube([(W * .5 * .9, y * L, z * .82) for y in [i / 10 - .38 for i in range(9)]], .006, w, sides=4)
    for i, (d, h) in enumerate(((.52, .15), (.42, .14), (.34, .13), (.28, .08))): zz = z + sum((.15, .14, .13, .08)[:i]); k.box((0, .72 - i * .03, zz + h / 2), (W * (.86 - i * .08), d, h), w, bevel=.012); k.box((0, .72 - i * .03 - d / 2 - .002, zz + h * .6), (W * (.74 - i * .08), .008, h * .3), m.glass); [k.box((q * W * (.43 - i * .04), .72 - i * .03 - d * .35 + j * d * .18, zz + h * .55), (.008, d * .09, h * .3), m.lit if (i + j) % 3 else m.glass) for q in (-1, 1) for j in range(5)]
    k.cyl((0, .8, z + .48), .06, .2, b, sides=14); k.lathe([(.062, .6), (.062, .64)], w, at=(0, .8, z), sides=14); k.tube([(0, .6, z + .5), (0, .6, z + .85)], .01, m.pale, sides=5, steps=1); k.box((0, .6, z + .74), (.16, .02, .03), m.pale); k.ball((.1, .7, z + .56), .035, w, detail=2)
    for y, r in ((-.02, .19), (-.5, .16)): k.cyl((0, y, z), r, .1, m.pale, sides=30, bevel=.008); k.cyl((0, y, z + .1), r * .9, .015, m.cable, sides=30); [k.tube([(math.cos(a) * q * r, y + math.sin(a) * q * r, z + .118) for a in (TAU * i / 24 for i in range(25))], .006, m.cable, sides=4, steps=1) for q in (.82, .66, .5)]
    for y in (-.28, .28): k.cyl((W * .2, y, z), .025, .2, m.pale, sides=10); k.tube([(W * .2, y, z + .2), (W * .05, y - .2, z + .42), (-W * .1, y - .34, z + .46)], [.02, .016, .01], m.pale, sides=6)
    for q in (-1, 1): k.cyl((q * .08 - .03, -L * .55, z + .14), .075, .05, m.pale, sides=20, rot=(0, math.pi / 2, 0)); k.tube([(q * .08, -L * .55, z + .21), (q * .06, -.95, z + .16), (0, -.6, z + .13)], .009, m.cable, sides=5); k.tube([(q * W * .46, y * L, z + .05 + .1 * max(0, -y * 2) ** 2) for y in (-.4, -.2, 0, .2, .4)], .004, w, sides=4); [k.tube([(q * W * .46, (i / 11 - .42) * L, z), (q * W * .46, (i / 11 - .42) * L, z + .05)], .003, w, sides=4, steps=1) for i in range(11)]
    [k.ball((q * W * .4, .5 + i * .16, z + .2), (.03, .07, .03), tone(k, 'f', .7), detail=2) for q in (-1, 1) for i in range(2)]


@model('loco', foot=(1, 2), dirs=8, sheet='people')
def loco(k):
    """A steam locomotive: boiler bands, domes, connecting rods, a cab one can see into."""
    m = S(k); b = tone(k, 'f', .06, photo='metal_plate_02', scale=1.4, amount=.5, spec=.4); k.box((0, 0, .15), (.26, 1.0, .05), m.dark, bevel=.006); k.cyl((0, -.42, .3), .115, .66, b, sides=26, rot=(-math.pi / 2, 0, 0)); [k.cyl((0, -.36 + i * .14, .3), .119, .012, m.pale, sides=26, rot=(-math.pi / 2, 0, 0)) for i in range(5)]; k.cyl((0, -.5, .3), .122, .1, b, sides=26, rot=(-math.pi / 2, 0, 0)); k.cyl((0, -.505, .3), .085, .012, m.dark, sides=22, rot=(-math.pi / 2, 0, 0)); k.box((0, -.52, .3), (.09, .01, .012), m.pale)
    k.lathe([(.04, .4), (.036, .5), (.052, .56), (.06, .575)], b, at=(0, -.4, 0), sides=16); k.lathe([(.055, .4), (.05, .45), (.02, .475), (0, .48)], m.pale, at=(0, -.16, 0), sides=16); k.lathe([(.04, .41), (.036, .45), (0, .465)], b, at=(0, .04, 0), sides=14); k.cyl((0, -.53, .44), .03, .05, m.led, sides=12, rot=(math.pi / 2, 0, 0))
    k.box((0, .37, .33), (.3, .26, .32), b, bevel=.008); k.box((0, .37, .51), (.35, .34, .025), m.dark, bevel=.008); [k.box((q * .152, .36, .4), (.006, .12, .11), m.lit) for q in (-1, 1)]; [k.box((q * .08, .237, .42), (.07, .006, .08), m.glass) for q in (-1, 1)]
    for q in (-1, 1): [wheel(k, m, (q * .135, y, .1), .098, .014, m.dark, 12) for y in (-.12, .1, .32)]; wheel(k, m, (q * .135, -.4, .06), .056, .012, m.dark, 8); k.box((q * .165, .1, .075), (.012, .48, .022), m.pale, bevel=.003); k.box((q * .16, -.36, .15), (.06, .16, .08), b, bevel=.01); k.box((q * .168, -.2, .1), (.01, .3, .014), m.pale); k.tube([(q * .1, -.46, .42), (q * .12, .22, .42)], .006, m.pale, sides=5, steps=1); k.cyl((q * .08, -.56, .14), .024, .03, m.pale, sides=10, rot=(math.pi / 2, 0, 0))
    k.mesh([(-.14, -.52, .12), (.14, -.52, .12), (.15, -.62, .02), (-.15, -.62, .02)], [(0, 1, 2, 3)], m.iron); [k.box((-.12 + i * .04, -.575, .07), (.008, .1, .008), m.pale, rot=(.78, 0, 0)) for i in range(7)]


@model('wagon', foot=(1, 2), dirs=8, sheet='people')
def wagon(k):
    m = S(k); b = tone(k, 'f', .32, photo='rough_wood', scale=1.8); k.box((0, 0, .15), (.26, 1.04, .05), m.dark, bevel=.006); k.box((0, 0, .32), (.3, 1.02, .3), b, bevel=.01); k.lathe([(.17, -.52), (.172, .52)], m.lead, sides=24, squash=.42, rot=(math.pi / 2, 0, 0), at=(0, 0, .46)); k.box((0, 0, .29), (.306, 1.03, .012), m.pale)
    for q in (-1, 1): [k.box((q * .152, -.42 + i * .14, .38), (.006, .09, .12), m.lit if i % 3 else m.glass, bevel=.001) for i in range(7)]; [k.box((q * .154, -.42 + i * .14, .2), (.004, .1, .1), m.oak) for i in range(7)]; [wheel(k, m, (q * .13, y, .065), .06, .012, m.dark, 8) for y in (-.42, -.28, .28, .42)]
