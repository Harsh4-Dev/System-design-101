"""The machines, one function each, and the same machines with the lid off."""
import math
from mathutils import Vector
from ink import model
from hard import *


@model('server_l', foot=(2, 2), sheet='machines')
def server_l(k):
    m = S(k); yard(k, m, 1.95, 1.95, 'dlt'); plinth(k, m, 1.7, 1.7, .14, 2)
    rack(k, m, 0, 0, .14, fill=[('patch', 1), ('sw', 1), ('sw', 1), ('blank', 1)] + [('srv', 2)] * 6 + [('srv1', 1)] * 6 + [('srv', 2)] * 4 + [('disk', 4)] * 2 + [('blank', 2)])
    k.tube([(.2, -.52, 2.42), (.36, -.62, 2.1), (.37, -.6, 1.2), (.34, -.55, .6)], .014, m.cable, sides=6); k.tube([(.24, -.52, 2.36), (.4, -.6, 2.0), (.4, -.58, 1.4), (.36, -.55, .9)], .012, m.pale_cable, sides=6)


@model('dns', foot=(3, 3), sheet='machines')
def dns(k):
    m = S(k); yard(k, m, 2.95, 2.95, 'og'); n = 12; R = 1.0; k.cyl((0, 0, 0), 1.42, .1, m.stone, sides=48); k.cyl((0, 0, .1), 1.3, .09, m.stone, sides=48); k.cyl((0, 0, .19), 1.18, .06, m.stone2, sides=48)
    for i in range(n):
        a = TAU * i / n; c, s = math.cos(a), math.sin(a); w = 2 * R * math.tan(math.pi / n)
        arch_wall(k, m, (c * R, s * R, .25), w + .02, 1.02, .12, w * .58, .5, m.stone, rot=a + math.pi / 2)
        b = a + math.pi / n; p = (math.cos(b) * (R + .1), math.sin(b) * (R + .1)); k.cyl((*p, .25), .052, .95, m.white, r2=.044, sides=12); k.box((*p, .28), (.14, .14, .06), m.stone, rot=(0, 0, b)); k.box((*p, 1.2), (.14, .14, .06), m.stone, rot=(0, 0, b))
    k.cyl((0, 0, .25), .84, .98, m.black, sides=32)
    for z, r, h, q in ((1.24, 1.2, .09, m.stone), (1.33, 1.26, .05, m.white), (1.38, 1.1, .2, m.stone2), (1.58, 1.16, .05, m.white)): k.cyl((0, 0, z), r, h, q, sides=48)
    for i in range(24): a = TAU * (i + .5) / 24; k.box((math.cos(a) * 1.1, math.sin(a) * 1.1, 1.48), (.02, .12, .1), m.white, rot=(0, 0, a))
    k.lathe([(1.04, 1.63), (1.0, 1.82), (.86, 2.04), (.62, 2.22), (.34, 2.32), (.16, 2.35)], m.lead, sides=40)
    for i in range(16): a = TAU * i / 16; k.tube([(math.cos(a) * r, math.sin(a) * r, z + .012) for r, z in ((1.04, 1.63), (1.0, 1.82), (.86, 2.04), (.62, 2.22), (.34, 2.32), (.16, 2.35))], .012, m.steel, sides=5, steps=3)
    k.cyl((0, 0, 2.34), .17, .06, m.stone, sides=16); k.cyl((0, 0, 2.4), .11, .2, m.lit, sides=10); k.lathe([(.16, 2.6), (.12, 2.68), (.03, 2.76), (.012, 2.95)], m.dark, sides=16)



# ------------------------------------------------------------------ people who send requests


@model('mobile', foot=(2, 2), sheet='machines')
def mobile(k):
    m = S(k); yard(k, m, 1.8, 1.8, 'pcg'); plinth(k, m, 1.2, 1.2, .1); H = 3.1; b, t = .42, .1
    P = lambda i, z: (lambda q: ((-1, 1, 1, -1)[i] * q, (-1, -1, 1, 1)[i] * q, .1 + z))(b + (t - b) * z / H); n = 8
    for i in range(4):
        k.tube([P(i, 0), P(i, H)], .028, m.steel, sides=6, steps=1)
        for s in range(n):
            z0, z1 = H * (1 - (1 - s / n) ** 1.25), H * (1 - (1 - (s + 1) / n) ** 1.25)
            k.tube([P(i, z0), P((i + 1) % 4, z1)], .013, m.dark, sides=5, steps=1); k.tube([P((i + 1) % 4, z0), P(i, z1)], .013, m.dark, sides=5, steps=1); k.tube([P(i, z1), P((i + 1) % 4, z1)], .013, m.steel, sides=5, steps=1)
    for a in range(3):
        for z in (2.95, 2.45): q = TAU * a / 3 - .6; k.box((math.cos(q) * .27, math.sin(q) * .27, z), (.06, .15, .44), m.white, rot=(0, .08, q)); k.tube([(0, 0, z), (math.cos(q) * .25, math.sin(q) * .25, z)], .014, m.dark, sides=5, steps=1)
    k.lathe([(.02, 0), (.16, .05), (.2, .12)], m.pale, at=(.16, -.2, 2.1), rot=(1.4, 0, .6), sides=20); k.tube([(0, 0, 3.1), (0, 0, 3.55)], .012, m.dark, sides=5); k.box((.36, -.36, .3), (.3, .24, .4), m.pale); k.box((.36, -.49, .32), (.22, .02, .28), m.steel)


# ------------------------------------------------------------------ machines
@model('server_s', foot=(2, 2), sheet='machines')
def server_s(k):
    m = S(k); yard(k, m, 1.95, 1.5, 'bl'); k.box((0, 0, .5), (1.5, .8, .05), m.wood)
    for x in (-.68, .68):
        for y in (-.33, .33): k.box((x, y, .24), (.06, .06, .48), m.wood)
    k.box((0, .3, .32), (1.3, .03, .2), m.wood)
    k.box((.42, -.02, .87), (.32, .62, .68), m.pale)                                        # the old beige tower
    for z in (1.12, 1.02): k.box((.42, -.335, z), (.25, .02, .07), m.white)
    k.box((.42, -.335, .92), (.16, .02, .03), m.black); k.box((.36, -.335, .84), (.05, .02, .05), m.led); k.box((.46, -.335, .84), (.04, .02, .02), m.led)
    for i in range(6): k.box((.42, -.335, .60 + i * .03), (.24, .012, .012), m.black)
    for i in range(5): k.box((.585, .05, .7 + i * .05), (.012, .3, .015), m.black)
    k.box((-.3, .08, .56), (.3, .26, .06), m.pale); k.box((-.3, .1, .86), (.6, .4, .5), m.pale); k.box((-.3, -.105, .87), (.5, .02, .4), m.lit); k.box((-.3, .33, .86), (.4, .14, .36), m.steel)
    for i in range(4): k.box((-.36, -.12, .98 - i * .06), (.3 - .05 * (i % 3), .012, .018), m.dark)
    k.box((-.3, -.28, .54), (.56, .18, .03), m.white)
    for r in range(3): k.box((-.3, -.33 + r * .05, .56), (.5, .035, .012), m.pale, var=.1)
    k.tube([(.45, .3, .7), (.5, .42, .3), (.7, .3, .02), (1.0, .1, .015)], .02, m.cable, sides=6)


@model('server_m', foot=(2, 2), sheet='machines')
def server_m(k):
    m = S(k); yard(k, m, 1.8, 1.8, 'cv'); plinth(k, m, 1.4, 1.4, .1)
    rack(k, m, 0, 0, .1, units=18, U=.066, fill=[('sw', 1), ('patch', 1), ('srv', 2), ('srv', 2), ('srv', 2), ('blank', 1), ('srv', 2), ('disk', 4), ('blank', 1)])
    k.box((0, .05, 1.48), (.5, .5, .12), m.steel); fan(k, m, (0, .05, 1.55), .19, 'z')


@model('server_xl', foot=(2, 2), sheet='machines')
def server_xl(k):
    m = S(k); yard(k, m, 2.2, 2.0, 'vdl'); plinth(k, m, 1.9, 1.7, .12, 1); f = [('patch', 1), ('sw', 1), ('sw', 1)] + [('srv1', 1)] * 14 + [('blank', 1)] + [('srv', 2)] * 8 + [('disk', 4)] * 2
    rack(k, m, -.44, 0, .12, w=.8, fill=f, side=False); rack(k, m, .44, 0, .12, w=.8, fill=f[:3] + f[18:] + f[3:18])
    tray(k, m, (-1.0, -.1), (1.0, -.1), 2.82, .3)
    for x in (-.7, .7): k.tube([(x, -.1, 2.6), (x, -.1, 2.82)], .015, m.steel, sides=5)
    for i in range(5): k.tube([(-.6 + i * .3, -.1, 2.8), (-.6 + i * .3, -.44, 2.7), (-.6 + i * .3, -.5, 2.45)], .012, m.cable if i % 2 else m.pale_cable, sides=5)


@model('switch', foot=(2, 2), sheet='machines')
def switch_(k):
    m = S(k); yard(k, m, 1.95, 1.6, 'dc'); plinth(k, m, 1.7, 1.2, .1)
    for x in (-.5, .5): k.box((x, .05, .25), (.16, .7, .3), m.stone2)
    k.box((0, .05, .55), (1.5, .8, .3), m.dark); f = -.35
    for b in range(4):
        for r in (0, 1):
            for i in range(3): X = -.62 + b * .29 + i * .085; k.box((X, f - .004, .48 + r * .13), (.07, .014, .085), m.black); k.box((X - .02, f - .012, .535 + r * .13), (.018, .01, .014), m.led)
    for i in range(4): k.box((.53 + (i % 2) * .1, f - .006, .49 + (i // 2) * .12), (.08, .016, .09), m.pale)
    for i in range(14): k.box((.755, -.2 + i * .035, .56), (.012, .014, .18), m.black)
    for i, X in enumerate((-.62, -.535, -.33, -.245, -.045, .24, .33)):
        k.tube([(X, f, .48 + (i % 2) * .13), (X, f - .12, .46 + (i % 2) * .1), (X + .03 * (i - 3), f - .26, .2), (X + .08 * (i - 3), f - .5, .02)], .017, m.cable if i % 3 else m.pale_cable, sides=6); k.box((X, f - .02, .48 + (i % 2) * .13), (.05, .05, .055), m.white)


@model('router', foot=(2, 2), sheet='machines')
def router(k):
    m = S(k); yard(k, m, 1.8, 1.75, 'lv'); plinth(k, m, 1.5, 1.4, .12, 1); w, d, h = .95, .85, 1.35; z = .12
    k.box((0, 0, z + h / 2), (w, d, h), m.pale); f = -d / 2
    k.box((0, f - .003, z + h * .60), (w * .9, .012, h * .62), m.black)
    for i in range(10):                                                                        # line cards, two of them supervisors
        x = -w * .41 + i * w * .091; sup = i in (4, 5); k.box((x, f - .016, z + h * .60), (w * .083, .03, h * .6), m.steel if sup else m.dark, var=.05)
        for j in range(12 if not sup else 5): zz = z + h * .345 + j * (.0635 if not sup else .14); k.box((x, f - .034, zz), (w * .056, .012, .046), m.pale); k.box((x, f - .04, zz), (w * .04, .012, .03), m.black if not sup or j else m.lit); k.box((x + w * .036, f - .034, zz + .012), (.007, .01, .012), m.led if (i * 3 + j) % 4 else m.dark)
        for e in (.305, .895): k.box((x, f - .04, z + h * e), (w * .07, .03, .035), m.white)
    for i in range(3): fan(k, m, (-w * .3 + i * w * .3, f - .004, z + h * .14), .12, 'y')
    for i in range(16): k.box((w / 2 + .004, -.3 + i * .04, z + h * .55), (.01, .018, h * .7), m.black)
    for i in range(5): k.tube([(-.34 + i * .17, f - .03, z + .75 + (i % 3) * .15), (-.34 + i * .17, f - .2, z + .7), (-.3 + i * .18, f - .24, z + .1), (-.4 + i * .24, f - .5, .02)], .014, m.pale_cable if i % 2 else m.cable, sides=6)
    k.box((0, 0, z + h + .03), (w * 1.03, d * 1.03, .05), m.dark, bevel=.006); [fan(k, m, (-.24 + i * .24, .08, z + h + .06), .085, 'z') for i in range(3)]; k.box((0, f - .02, z + h * .955), (w * .5, .014, .04), m.chalk); [k.box((s * w * .5, f - .03, z + h * .6), (.03, .06, h * .7), m.steel, bevel=.004) for s in (-1, 1)]; [k.box((w / 2 + .012, s * .36, z + h * e), (.02, .05, .09), m.steel, bevel=.004) for s in (-1, 1) for e in (.12, .88)]


@model('lb', foot=(3, 3), sheet='machines')
def lb(k):
    m = S(k); yard(k, m, 2.95, 2.95, 'og'); k.cyl((0, 0, 0), 1.42, .08, m.stone, sides=48); k.cyl((0, 0, .08), 1.3, .07, m.stone2, sides=48); n = 8; R = 1.08
    for i in range(n):
        a = TAU * (i + .5) / n; c, s = math.cos(a), math.sin(a); w = 2 * R * math.tan(math.pi / n); hh = .74 if (i in (4, 5)) else .74
        arch_wall(k, m, (c * R, s * R, .15), w + .02, hh, .13, w * .62, .32, m.stone, rot=a + math.pi / 2); b = a + math.pi / n
        k.box((math.cos(b) * R, math.sin(b) * R, .15 + hh / 2 + .04), (.17, .17, hh + .08), m.white, rot=(0, 0, b)); k.box((math.cos(b) * R, math.sin(b) * R, .15 + hh + .1), (.22, .22, .05), m.stone, rot=(0, 0, b))
    rack(k, m, 0, 0, .15, w=.9, d=.85, units=26, U=.066, fill=[('sw', 1), ('patch', 1), ('lb', 4), ('blank', 1), ('lb', 4), ('blank', 1), ('sw', 2), ('srv', 2), ('srv', 2), ('blank', 2), ('disk', 4)])


@model('gateway', foot=(3, 3), sheet='machines')
def gateway(k):
    m = S(k); yard(k, m, 2.95, 2.2, 'lb'); plinth(k, m, 2.7, 1.5, .08); arch_wall(k, m, (0, 0, .08), 1.5, 1.95, .8, .9, .85, m.stone)
    for s in (-1, 1):
        k.box((s * 1.02, 0, 1.16), (.62, 1.0, 2.16), m.stone2); k.masonry((s * 1.02 - .31, -.52, .08), (.62, 0, 0), 2.0, .05, m.stone, stone=(.3, .16), var=.08); k.box((s * 1.02, 0, 2.28), (.72, 1.1, .09), m.white)
        window(k, m, (s * 1.02, -.56, 1.5), .16, .34, 'y', arch=True, sill=False)
        for i in range(3): k.box((s * 1.02 - .22 + i * .22, -.0, 2.4), (.13, 1.0, .16), m.stone, var=.05)
    k.masonry((1.34, -.5, .08), (0, 1.0, 0), 2.0, .05, m.stone, stone=(.3, .16), var=.08); k.box((0, 0, 2.08), (1.5, .92, .09), m.white); k.box((0, 0, 2.2), (1.42, .8, .16), m.stone2)
    server(k, m, 0, -.02, 2.28, .8, .62, 3, 0, .07, m.dark); k.box((-.12, -.335, 2.4), (.34, .014, .1), m.lit)
    k.box((-.62, -.86, .3), (.14, .14, .5), m.steel); k.box((.02, -.86, .5), (1.24, .05, .07), m.white)
    for i in range(5): k.box((-.44 + i * .24, -.888, .5), (.11, .012, .07), m.black)
    k.box((.62, -.86, .25), (.05, .05, .4), m.dark)


@model('cache', foot=(2, 2), sheet='machines')
def cache(k):
    m = S(k); yard(k, m, 1.95, 1.95, 'cv'); plinth(k, m, 1.7, 1.7, .12, 1); k.box((0, 0, .3), (1.45, 1.45, .34), m.steel); k.box((0, 0, .475), (1.38, 1.38, .02), m.pcb)
    for s in (-1, 1): k.box((s * .71, 0, .52), (.03, 1.45, .12), m.steel); k.box((0, s * .71, .52), (1.45, .03, .12), m.steel)
    for cy in (-.02,):
        for cx in (-.0,):
            k.box((cx, cy, .52), (.42, .42, .06), m.pale)
            for i in range(9): k.box((cx - .18 + i * .045, cy, .68), (.018, .4, .28), m.white)
    for bank in (-1, 1):
        for i in range(4):                                                                       # memory sticks, far enough apart to read one by one
            x = bank * (.29 + i * .118); k.box((x, 0, .51), (.05, 1.2, .05), m.black); h = .62; k.box((x, 0, .53 + h / 2), (.02, 1.12, h), m.pale)
            for j in range(8): k.box((x + .014, -.48 + j * .137, .53 + h * .56), (.014, .1, h * .5), m.black); k.box((x, -.565, .53 + h * .56), (.012, .012, h * .3), m.led)
            k.box((x, 0, .53 + h), (.03, 1.12, .03), m.dark)
            for e in (-1, 1): k.box((x, e * .6, .64), (.04, .04, .24), m.white)
    for i in range(6): k.box((-.55 + i * .22, -.735, .3), (.17, .012, .2), m.black); k.box((-.6 + i * .22, -.745, .36), (.03, .01, .02), m.led)


@model('db', foot=(2, 2), sheet='machines')
def db(k):
    m = S(k); yard(k, m, 2.05, 2.0, 'ltv'); plinth(k, m, 1.8, 1.7, .2, 2)
    f = [('srv', 2), ('blank', 1)] + [('disk', 4)] * 7 + [('blank', 1)]
    rack(k, m, -.42, 0, .2, w=.8, units=32, fill=f, side=False); rack(k, m, .42, 0, .2, w=.8, units=32, fill=f)
    k.box((0, .1, 2.18), (1.74, 1.05, .1), m.stone); k.box((0, .1, 2.27), (1.6, .9, .08), m.white)
    for i in range(4): k.cyl((-.6 + i * .4, .1, 2.31), .13, .1, m.pale, sides=20); k.cyl((-.6 + i * .4, .1, 2.41), .04, .03, m.dark, sides=10)


@model('replica', foot=(2, 2), sheet='machines')
def replica(k):
    m = S(k); yard(k, m, 1.75, 1.75, 'cp'); plinth(k, m, 1.4, 1.4, .14, 1); rack(k, m, 0, 0, .14, w=.84, units=26, fill=[('srv', 2), ('blank', 1)] + [('disk', 4)] * 5 + [('blank', 3)]); k.box((0, .02, 1.74), (.92, 1.0, .09), m.stone)
    for x in (-.2, .2): k.cyl((x, .05, 1.785), .13, .09, m.pale, sides=20)


@model('nosql', foot=(3, 3), sheet='machines')
def nosql(k):
    m = S(k); yard(k, m, 2.95, 2.95, 'dg'); k.cyl((0, 0, 0), 1.42, .1, m.stone, sides=48); k.cyl((0, 0, .1), 1.0, .012, m.stone2, sides=48)
    P = [(0, .66), (-.78, -.1), (.72, -.2), (-.02, -.86)]
    for i, (x, y) in enumerate(P): rack(k, m, x, y, .1, w=.62, d=.6, units=15, U=.062, fill=[('sw', 1), ('srv', 2), ('disk', 4), ('srv', 2), ('disk', 4), ('blank', 2)])
    R = [(math.cos(TAU * i / 24) * 1.16, math.sin(TAU * i / 24) * 1.16, .13) for i in range(25)]; k.tube(R, .03, m.dark, sides=6, steps=2)
    k.tube([(p[0], p[1], 1.14) for p in P] and [(0, .66, 1.12), (-.45, .4, 1.3), (-.78, -.1, 1.12)], .018, m.cable, sides=6); k.tube([(-.78, -.1, 1.12), (-.5, -.6, 1.3), (-.02, -.86, 1.12)], .018, m.pale_cable, sides=6); k.tube([(-.02, -.86, 1.12), (.45, -.65, 1.3), (.72, -.2, 1.12)], .018, m.cable, sides=6); k.tube([(.72, -.2, 1.12), (.5, .4, 1.3), (0, .66, 1.12)], .018, m.pale_cable, sides=6)


@model('object', foot=(3, 3), sheet='machines')
def object_(k):
    m = S(k); yard(k, m, 2.95, 2.9, 'cl'); plinth(k, m, 2.8, 2.6, .1, 1, slab=.7)
    for r, y in enumerate((-.75, .15, 1.0)):
        L, H = 2.4, 1.5
        for x in range(5): k.box((-L / 2 + x * L / 4, y - .26, .1 + H / 2), (.05, .05, H), m.dark); k.box((-L / 2 + x * L / 4, y + .26, .1 + H / 2), (.05, .05, H), m.dark)
        for s in range(4):
            z = .2 + s * .36; k.box((0, y, z), (L, .56, .035), m.steel)
            for i in range(12):                                                               # top-loaded disk drawers
                if (i * 7 + s * 3 + r) % 11 == 0: continue
                X = -L / 2 + (i + .5) * L / 12; k.box((X, y, z + .15), (L / 12 - .03, .5, .24), m.pale if (i + s) % 4 else m.white, var=.1); k.box((X, y - .256, z + .16), (.1, .012, .05), m.black); k.box((X + .05, y - .258, z + .08), (.02, .01, .02), m.led)
        k.box((0, y, .1 + H + .02), (L + .06, .6, .04), m.dark)
    k.box((1.32, -.3, .8), (.06, .06, 1.4), m.steel); k.box((1.32, -.3, 1.2), (.3, .2, .16), m.dark); k.box((1.32, 0, .13), (.08, 2.4, .04), m.dark)


@model('queue', foot=(3, 2), sheet='machines')
def queue(k):
    m = S(k); yard(k, m, 2.95, 1.6, 'v'); k.box((0, 0, .06), (2.7, 1.1, .12), m.stone); L = 2.5
    for x in (-1.1, -.4, .4, 1.1):
        for y in (-.24, .24): k.box((x, y, .3), (.06, .06, .4), m.dark)
    for y in (-.27, .27): k.box((0, y, .53), (L, .04, .12), m.steel)
    for i in range(20): k.cyl((-L / 2 + (i + .5) * L / 20, -.25, .55), .04, .5, m.pale, sides=10, rot=(-math.pi / 2, 0, 0))
    k.box((0, .0, .88), (.86, .82, .62), m.steel); k.box((0, 0, 1.22), (.94, .9, .06), m.dark)
    for y in (-.415,): server(k, m, 0, .0, .95, .74, .8, 3, 6, .07, m.dark)
    k.box((-.435, 0, .74), (.02, .52, .3), m.black); k.box((.435, 0, .74), (.02, .52, .3), m.black)
    for i in range(5):
        for e in (-1, 1): k.box((e * .447, -.2 + i * .1, .77), (.012, .09, .25), m.pale if i % 2 else m.white)
    k.box((0, -.05, .565), (L, .5, .012), m.cable); [k.box((-1.2 + i * .6, -.3, .47), (.05, .03, .05), m.led) for i in range(5)]


@model('worker', foot=(2, 2), sheet='machines')
def worker(k):
    m = S(k); yard(k, m, 1.75, 1.7, 'tp'); plinth(k, m, 1.4, 1.3, .1); w, d, h = 1.0, .8, .84; k.box((0, 0, .1 + h / 2), (w, d, h), m.steel); f = -d / 2
    for i in range(8):                                                                           # a blade enclosure
        x = -w * .43 + i * w * .123; k.box((x, f - .015, .1 + h * .6), (w * .112, .035, h * .66), m.dark, var=.05); k.box((x, f - .036, .1 + h * .8), (w * .06, .01, .07), m.black); k.box((x, f - .037, .1 + h * .66), (w * .03, .01, .025), m.led); k.box((x, f - .05, .1 + h * .42), (w * .05, .03, .16), m.pale)
    for i in range(6): k.box((-w * .4 + i * w * .16, f - .012, .1 + h * .13), (w * .14, .02, h * .17), m.pale); k.box((-w * .4 + i * w * .16, f - .024, .1 + h * .13), (w * .07, .01, h * .08), m.black)
    fan(k, m, (w / 2 + .005, -.18, .1 + h * .5), .17, 'x'); fan(k, m, (w / 2 + .005, .19, .1 + h * .5), .17, 'x')
    k.box((0, 0, h + .13), (w * 1.02, d * 1.02, .05), m.dark); k.box((-.2, .1, h + .25), (.4, .4, .2), m.pale); fan(k, m, (-.2, .1, h + .36), .15, 'z')


@model('cdn', foot=(2, 2), sheet='machines')
def cdn(k):
    m = S(k); yard(k, m, 1.95, 1.85, 'dl'); plinth(k, m, 1.7, 1.4, .1); k.box((-.1, 0, .72), (1.15, .85, 1.2), m.white); k.box((-.1, -.01, 1.37), (1.35, 1.05, .07), m.steel); f = -.43
    for s in (-1, 1):                                                                            # an outdoor street cabinet with both doors open to its rack
        k.box((-.1 + s * .28, f + .02, .7), (.52, .03, 1.06), m.black)
    for i in range(6): switch(k, m, -.1, .0, .24 + i * .17, 1.0, .86, .066, 24, 1) if i % 2 else server(k, m, -.1, .0, .24 + i * .17, 1.0, .86, 2, 8, .066)
    k.box((-.72, f - .24, .7), (.04, .5, 1.06), m.pale); k.box((.52, f - .24, .7), (.04, .5, 1.06), m.pale)
    k.box((.5, .1, .9), (.05, .5, .5), m.steel); fan(k, m, (.53, .1, .9), .19, 'x'); k.tube([(.62, .42, .1), (.62, .42, 2.5)], .035, m.steel, sides=8, steps=1)
    for z in (2.3, 1.95): k.box((.62, .36, z), (.14, .06, .3), m.white)
    k.lathe([(.02, 0), (.18, .05), (.24, .13)], m.pale, at=(.62, .3, 1.62), rot=(1.3, 0, -.5), sides=20)


def container(k, m, at, size=(1.0, .42, .42), mat=None, ribs=11, parent=None):
    x, y, z = at; w, d, h = size; mat = mat or m.pale; o = [k.box((x, y, z + h / 2), (w, d, h), mat, var=.12, parent=parent)]
    for i in range(ribs): X = x - w / 2 + (i + .5) * w / ribs; o.append(k.box((X, y - d / 2 - .006, z + h / 2), (w / ribs * .45, .016, h * .84), mat, parent=parent))
    for s in (-1, 1): o.append(k.box((x + w / 2 + .006, y + s * d * .25, z + h / 2), (.014, d * .45, h * .88), mat, parent=parent)); o.append(k.box((x + w / 2 + .018, y + s * d * .09, z + h / 2), (.012, .02, h * .86), m.dark, parent=parent))
    for a in (-1, 1):
        for b in (0, 1): o.append(k.box((x + a * w / 2, y - d / 2, z + b * (h - .04) + .02), (.05, .05, .05), m.dark, parent=parent))
    return o


@model('docker', foot=(2, 2), sheet='machines')
def docker(k):
    m = S(k); yard(k, m, 1.95, 1.8, 'bc'); plinth(k, m, 1.7, 1.5, .1); server(k, m, 0, 0, .1, 1.5, 1.2, 4, 12, .08, m.steel); z = .42
    for i, (x, y, l, q) in enumerate(((-.3, -.3, 0, 'pale'), (-.3, .2, 0, 'steel'), (-.25, -.28, 1, 'dark'), (-.3, .2, 1, 'white'), (-.28, -.05, 2, 'pale'))): container(k, m, (x, y, z + l * .37), (.92, .4, .36), getattr(m, q))
    container(k, m, (.55, -.05, z), (.36, .8, .36), m.white, 4); container(k, m, (.55, -.05, z + .37), (.36, .8, .36), m.steel, 4)


@model('k8s', foot=(3, 3), sheet='machines')
def k8s(k):
    m = S(k); yard(k, m, 2.98, 2.9, 'lpv'); plinth(k, m, 2.8, 2.6, .1, 1, slab=.7)
    for i, (x, y, l, q) in enumerate(((-.8, -.55, 0, 'pale'), (-.8, -.08, 0, 'dark'), (-.8, .4, 0, 'white'), (-.8, -.55, 1, 'steel'), (-.8, .0, 1, 'white'), (.32, .4, 0, 'pale'), (.32, -.08, 0, 'white'), (.32, .4, 1, 'dark'))): container(k, m, (x, y, .1 + l * .37), (.95, .42, .36), getattr(m, q))
    server(k, m, .1, -1.02, .1, 1.9, .36, 4, 14, .07, m.steel)
    for y in (-.82, .82):                                                                      # the gantry
        for x in (-1.3, 1.3): k.box((x, y, 1.1), (.1, .1, 2.0), m.dark); k.box((x, y, .14), (.3, .16, .1), m.black)
        k.box((0, y, 2.12), (2.8, .1, .14), m.steel)
        for i in range(9): k.tube([(-1.3 + i * .29, y - .05, 2.05), (-1.15 + i * .29, y - .05, 2.18), (-1.01 + i * .29, y - .05, 2.05)], .012, m.dark, sides=5, steps=1)
    for x in (-1.3, 1.3): k.box((x, 0, 1.5), (.07, 1.6, .07), m.dark)
    [k.box((x, 0, 2.21), (.05, 1.7, .05), m.steel) for x in (-1.3, 1.3)]; k.box((1.3, -.95, 1.5), (.3, .26, .34), m.pale, bevel=.01); k.box((1.3, -1.085, 1.53), (.24, .012, .2), m.glass); k.tube([(1.38, -.86, .1), (1.38, -.86, 1.35)], .01, m.steel, sides=5, steps=1); [k.box((1.38, -.88, .2 + i * .1), (.09, .012, .012), m.steel) for i in range(12)]
    for y in (-.82, .82): [k.tube([(x, y, 1.7), (x * .72, y, 2.05)], .022, m.dark, sides=6, steps=1) for x in (-1.3, 1.3)]


@model('trolley', foot=(1, 2), sheet='machines', shadow=False)
def trolley(k):
    m = S(k); k.box((0, 0, 0), (.4, 1.78, .1), m.pale, bevel=.01); k.box((0, -.08, .13), (.26, .34, .2), m.dark, bevel=.01); k.cyl((-.13, -.08, .12), .08, .26, m.steel, sides=14, rot=(0, math.pi / 2, 0)); [k.cyl((a, b, .05), .035, .03, m.iron, sides=10) for a in (-.14, .14) for b in (-.85, .85)]; k.box((0, .3, .1), (.2, .18, .12), m.steel, bevel=.006)


@model('box', foot=(1, 1), sheet='machines', shadow=False)
def box_(k):
    m = S(k); container(k, m, (0, 0, 0), (.95, .42, .36), m.pale); k.box((0, 0, .385), (.86, .38, .035), m.dark, bevel=.004); [k.box((a, b, .42), (.05, .05, .05), m.iron) for a in (-.38, .38) for b in (-.15, .15)]


@model('parcel', foot=(1, 1), sheet='machines', shadow=False)
def parcel(k):
    m = S(k); k.box((0, 0, .12), (.28, .34, .24), m.wood, bevel=.004); k.box((0, 0, .12), (.284, .05, .244), m.pale); k.box((-.02, -.171, .15), (.12, .006, .08), m.chalk); [k.box((-.02, -.176, .17 - i * .02), (.08 - .02 * i, .003, .007), m.dark) for i in range(3)]


@model('gpu', foot=(2, 2), sheet='machines')
def gpu(k):
    m = S(k); yard(k, m, 1.95, 1.95, 'vp'); plinth(k, m, 1.7, 1.6, .12, 1); H = 2.35; w, d = 1.05, 1.05; k.box((0, 0, .12 + H / 2), (w, d, H), m.dark); f = -d / 2
    for n in range(4):                                                                          # four eight-GPU nodes: mesh fronts, handles, fan modules
        z = .2 + n * .5; k.box((0, f - .012, z + .22), (w * .9, .03, .44), m.steel, var=.04)
        for r in range(5):
            for c in range(13): k.box((-w * .4 + c * w * .0665, f - .03, z + .08 + r * .072), (w * .046, .012, .046), m.black)
        for s in (-1, 1): k.box((s * w * .46, f - .05, z + .22), (.03, .06, .3), m.white)
        k.box((0, f - .034, z + .425), (w * .5, .014, .022), m.led)
    k.box((0, f - .012, .2 + 4 * .5 + .08), (w * .9, .03, .13), m.black); switch(k, m, 0, 0, 2.23, w * .88, d + .04, .1, 24, 1)
    for i, y in enumerate((-.3, -.12)):                                                         # liquid-cooling manifolds
        k.tube([(w / 2 + .08, y, .2), (w / 2 + .08, y, 2.4), (w / 2 + .02, y, 2.62), (0, y + .2, 2.66)], .045, m.white if i else m.steel, sides=10)
        for n in range(8): k.tube([(w / 2, y, .34 + n * .25), (w / 2 + .08, y, .34 + n * .25)], .022, m.dark, sides=6, steps=1)
    for i in range(3): k.box((w / 2 + .005, .3, .5 + i * .65), (.012, .34, .5), m.steel)


@model('search', foot=(2, 2), sheet='machines')
def search(k):
    m = S(k); yard(k, m, 1.95, 1.6, 'gb'); plinth(k, m, 1.7, 1.2, .1); w, d, h = 1.5, .7, 1.5; k.box((0, 0, .1 + h / 2), (w, d, h), m.wood); k.box((0, -.02, h + .13), (w + .1, d + .1, .07), m.wood); k.box((0, -.02, .2), (w + .06, d + .06, .1), m.wood); f = -d / 2
    for r in range(7):                                                                           # a library card catalogue: the first inverted index
        for c in range(8):
            x, z = -w * .43 + c * w * .123, .36 + r * .165; out = .34 if (r, c) in ((3, 2), (5, 6)) else 0
            k.box((x, f - .012 - out / 2, z), (w * .112, .03 + out, .14), m.wood if (r + c) % 2 else m.steel, var=.1); k.box((x, f - .03 - out, z + .03), (.08, .01, .045), m.white); k.cyl((x, f - .03 - out, z - .035), .013, .03, m.dark, sides=8, rot=(math.pi / 2, 0, 0))
            if out: k.box((x, f - .17, z + .075), (w * .09, .28, .02), m.white)
    k.tube([(.3, -.1, h + .16), (.3, -.1, h + .4)], .02, m.dark, sides=6); ring(k, m.dark, (.3, -.1, h + .56), .15, .185, .04, 'y', 0, TAU, 20); k.cyl((.3, -.09, h + .56), .15, .015, m.lit, sides=20, rot=(math.pi / 2, 0, 0))


@model('lake', foot=(3, 3), sheet='machines')
def lake(k):
    m = S(k); yard(k, m, 2.98, 2.95, 'cbg'); plinth(k, m, 2.8, 2.7, .08, 1, slab=.7); k.box((-.45, .1, .68), (1.6, 2.0, 1.2), m.brick)
    gable(k, m, (-.45, .1, 1.28), 1.6, 2.0, .5, along='y')
    for i in range(3): k.box((-1.0 + i * .55, -.91, .42), (.36, .03, .6), m.dark); ring(k, m.stone, (-1.0 + i * .55, -.92, .72), .18, .23, .05)
    for i in range(4): window(k, m, (.35, -.6 + i * .46, .85), .26, .4, 'x', arch=True, lit=i == 1)
    for x, y, r, h in ((.95, .75, .38, 1.9), (.95, -.1, .34, 1.6), (1.0, -.85, .28, 1.2)):         # silos
        k.cyl((x, y, .08), r, h, m.pale, sides=28); k.lathe([(r * 1.04, .08 + h), (r * .7, .08 + h + r * .4), (.05, .08 + h + r * .62), (.03, .08 + h + r * .8)], m.lead, at=(x, y, 0), sides=28)
        for i in range(int(h / .26)): k.cyl((x, y, .2 + i * .26), r * 1.02, .025, m.steel, sides=28)
    k.tube([(.95, .75, 2.2), (.3, .6, 2.1), (-.45, .4, 1.9)], .05, m.steel, sides=8)


@model('monitor', foot=(2, 2), sheet='machines')
def monitor(k):
    m = S(k); yard(k, m, 2.0, 2.0, 'og'); k.cyl((0, 0, 0), .95, .1, m.stone, sides=40); k.cyl((0, 0, .1), .78, .8, m.plaster, sides=8); k.cyl((0, 0, .9), .9, .07, m.stone2, sides=8)
    k.cyl((0, 0, .97), .66, .42, m.glass, sides=8)
    for i in range(8): a = TAU * i / 8; k.box((math.cos(a) * .66, math.sin(a) * .66, 1.18), (.05, .05, .44), m.white, rot=(0, 0, a))
    for i in range(8): a = TAU * (i + .5) / 8; k.box((math.cos(a) * .6, math.sin(a) * .6, 1.16), (.02, .3, .2), m.lit, rot=(0, 0, a))
    k.cyl((0, 0, 1.39), .78, .08, m.stone, sides=8); k.cyl((0, 0, 1.47), .16, .3, m.steel, sides=12)
    k.lathe([(.03, 0), (.3, .06), (.52, .2), (.6, .32)], m.pale, at=(0, -.05, 1.86), rot=(.8, 0, -.55), sides=32); k.tube([(0, -.05, 1.86), (-.2, -.34, 2.24)], .016, m.dark, sides=5, steps=1); k.ball((-.2, -.34, 2.24), .05, m.dark, detail=2)
    k.box((-.35, -.655, .42), (.24, .05, .6), m.dark, rot=(0, 0, -.4)); k.tube([(.5, .3, 1.4), (.5, .3, 2.5)], .014, m.dark, sides=5)


@model('vault', foot=(2, 2), sheet='machines')
def vault(k):
    m = S(k); yard(k, m, 2.0, 1.95, 'ol'); plinth(k, m, 1.8, 1.6, .16, 2); k.box((0, .05, .86), (1.4, 1.1, 1.4), m.stone2); k.masonry((-.7, -.52, .16), (1.4, 0, 0), 1.38, .06, m.stone, stone=(.36, .2)); k.masonry((.72, -.5, .16), (0, 1.1, 0), 1.38, .06, m.stone, stone=(.36, .2)); k.box((0, .05, 1.6), (1.56, 1.26, .1), m.white)
    V = [(-.72, -.5, 1.65), (.72, -.5, 1.65), (0, -.5, 1.98), (-.72, .6, 1.65), (.72, .6, 1.65), (0, .6, 1.98)]; k.mesh(V, [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], m.stone)
    c = (0, -.6, .82); r = (math.pi / 2, 0, 0); k.cyl(c, .5, .08, m.dark, sides=40, rot=r); k.cyl((0, -.68, .82), .43, .06, m.steel, sides=40, rot=r); k.cyl((0, -.74, .82), .16, .05, m.pale, sides=20, rot=r)
    for i in range(12): a = TAU * i / 12; k.cyl((math.cos(a) * .36, -.735, .82 + math.sin(a) * .36), .028, .03, m.black, sides=8, rot=r)
    for i in range(5): a = TAU * i / 5 + .3; k.tube([(0, -.8, .82), (math.cos(a) * .24, -.82, .82 + math.sin(a) * .24)], .017, m.white, sides=6, steps=1)
    ring(k, m.dark, (0, -.82, .82), .22, .25, .03, 'y', 0, TAU, 20)


@model('power', foot=(2, 2), sheet='machines')
def power(k):
    m = S(k); yard(k, m, 1.98, 1.9, 'pb'); plinth(k, m, 1.8, 1.6, .1); k.box((-.1, -.25, .5), (1.4, .6, .7), m.steel); k.box((-.1, -.25, .87), (1.46, .66, .05), m.dark)   # diesel generator
    for i in range(14): k.box((-.66 + i * .05, -.555, .52), (.025, .014, .46), m.black)
    k.box((.34, -.556, .56), (.4, .014, .5), m.pale); k.box((.34, -.57, .66), (.16, .012, .1), m.lit); fan(k, m, (.605, -.25, .52), .24, 'x'); k.tube([(-.5, -.25, .9), (-.5, -.25, 1.3), (-.62, -.25, 1.42)], .05, m.dark, sides=10)
    for i in range(3): k.box((-.5 + i * .5, .48, .65), (.46, .44, 1.1), m.pale); k.box((-.5 + i * .5, .252, .9), (.3, .014, .3), m.black); k.box((-.62 + i * .5, .25, 1.1), (.05, .01, .03), m.led)


@model('dc', foot=(4, 4), sheet='machines')
def dc(k):
    m = S(k); yard(k, m, 3.95, 3.95, 'lcdg'); plinth(k, m, 3.8, 3.8, .08, 1, slab=.95); w, d, h = 2.7, 3.2, 1.15; x0 = -.4
    k.box((x0, 0, .08 + h / 2), (w, d, h), m.plaster); k.box((x0, 0, h + .1), (w + .1, d + .1, .08), m.stone2)
    for i in range(9): arch_wall(k, m, (x0 - w / 2 + (i + .5) * w / 9, -d / 2 - .05, .08), w / 9, .95, .1, w / 9 * .62, .55, m.stone); 
    k.box((x0, -d / 2 + .02, .5), (w - .1, .05, .8), m.black)
    for i in range(10): u = -d / 2 + (i + .5) * d / 10; k.box((x0 + w / 2 + .01, u, .68), (.03, d / 10 * .55, .7), m.black); [k.box((x0 + w / 2 + .025, u, .4 + j * .1), (.02, d / 10 * .55, .03), m.pale) for j in range(6)]
    for i in range(3):
        for j in range(5): k.box((x0 - .8 + i * .8, -1.2 + j * .6, h + .3), (.6, .44, .3), m.steel, var=.06); fan(k, m, (x0 - .94 + i * .8, -1.2 + j * .6, h + .46), .13, 'z'); fan(k, m, (x0 - .66 + i * .8, -1.2 + j * .6, h + .46), .13, 'z')
    for y in (-1.1, 0.0, 1.1): k.lathe([(.46, .08), (.36, .5), (.31, .85), (.34, 1.25), (.37, 1.42)], m.white, at=(1.4, y, 0), sides=36); k.cyl((1.4, y, 1.3), .33, .1, m.black, sides=30)
    k.tube([(1.4, -1.55, .2), (1.4, -1.7, .25), (.8, -1.75, .25)], .05, m.steel, sides=8)


@model('landing', foot=(3, 3), sheet='machines')
def landing(k):
    m = S(k); yard(k, m, 2.9, 2.7, 'gc'); plinth(k, m, 2.6, 2.2, .1, 1, slab=.65); k.box((-.35, .35, .55), (1.5, 1.1, .9), m.plaster); k.box((-.35, .35, 1.03), (1.62, 1.22, .08), m.stone2)
    for i in range(3): window(k, m, (-.85 + i * .5, -.2, .62), .26, .36, 'y', arch=True, lit=i == 1)
    window(k, m, (.4, .3, .62), .26, .36, 'x', lit=True)
    for x, y, s in ((.85, -.55, .5), (-.35, -.72, .4)):                                       # cable drums
        for o in (-1, 1): k.cyl((x, y + o * .16 - .02, .1 + s), s, .04, m.wood, sides=28, rot=(math.pi / 2, 0, 0))
        k.cyl((x, y + .14, .1 + s), s * .8, .3, m.cable, sides=28, rot=(math.pi / 2, 0, 0)); k.cyl((x, y - .19, .1 + s), .07, .03, m.dark, sides=10, rot=(math.pi / 2, 0, 0))
    k.tube([(.85, -.6, .15), (1.2, -.9, .13), (1.5, -1.2, .06)], .05, m.cable, sides=8); k.lathe([(.04, 0), (.4, .08), (.62, .26), (.7, .4)], m.pale, at=(-.4, .4, 1.4), rot=(.7, 0, .7), sides=32); k.cyl((-.4, .4, 1.07), .09, .4, m.steel, sides=10); k.tube([(-.4, .4, 1.42), (.0, .02, 1.86)], .018, m.dark, sides=5, steps=1)


# ------------------------------------------------------------------ physics: a rack that lets go, solved by Blender's rigid bodies
@model('crash', foot=(2, 2), sheet='machines', frames=10, res=.72)
def crash(k):
    import bpy
    m = S(k); sc = bpy.context.scene; bodies = []
    def solid(o, kind='ACTIVE', mass=1.0):
        for s in bpy.context.selected_objects: s.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=kind); b = o.rigid_body; b.mass, b.friction, b.restitution, b.collision_shape = mass, .6, .12, 'BOX'
        return b
    bpy.ops.rigidbody.world_add(); sc.rigidbody_world.point_cache.frame_end = 80
    floor = k.box((0, 0, -.1), (12, 12, .2), k.mat('ground', tone=.93)); floor['ground'] = True; floor.hide_render = True; solid(floor, 'PASSIVE')
    for i in range(11):
        o = k.box((k.rng.uniform(-.03, .03), k.rng.uniform(-.03, .03), .12 + i * .2), (.78, .85, .17), m.steel if i % 3 else m.dark, rot=(0, 0, k.rng.uniform(-.05, .05))); solid(o, mass=2); bodies.append(o)
        for j in range(5): b = k.box((-.28 + j * .12, -.43, 0), (.08, .03, .12), m.pale if j % 2 else m.black, parent=o)
    ball = k.box((-1.5, .3, 1.7), (.3, .3, .3), m.dark); ball.hide_render = True; ball['ground'] = True; solid(ball, mass=9)
    ball.rigid_body.kinematic = True; ball.keyframe_insert('location', frame=1); ball.location = (-.2, .1, 1.5); ball.keyframe_insert('location', frame=9); ball.location = (-2.5, .3, 2.6); ball.keyframe_insert('location', frame=16)
    for i in range(14): solid(k.box((k.rng.uniform(-.3, .3), k.rng.uniform(-.3, .3), 2.4 + i * .05), (.09, .07, .05), m.black if i % 2 else m.white), mass=.1)
    at = [1]
    def pose(f):
        want = (1, 5, 8, 11, 14, 18, 22, 27, 34, 46)[f]
        while at[0] < want: at[0] += 1; sc.frame_set(at[0])
        if at[0] > want: at[0] = want; sc.frame_set(want)
    return pose


# ------------------------------------------------------------------ close-ups: lids off
def board(k, m, w, d, z): k.box((0, 0, z), (w, d, .03), m.pcb); [k.box((k.rng.uniform(-w / 2 + .1, w / 2 - .1), k.rng.uniform(-d / 2 + .1, d / 2 - .1), z + .03), (k.rng.uniform(.03, .08), k.rng.uniform(.03, .06), .03), m.black if i % 3 else m.pale) for i in range(46)]


def heatsink(k, m, at, w, d, h, n=12, mat=None): x, y, z = at; k.box((x, y, z + .02), (w, d, .05), m.pale); [k.box((x - w / 2 + (i + .5) * w / n, y, z + h / 2 + .03), (w / n * .42, d * .97, h), mat or m.white) for i in range(n)]


@model('x_server', foot=(5, 5), sheet='inside', view=(42, 34), res=1.7)
def x_server(k):
    m = S(k); w, d, h = 2.5, 4.0, .5; k.box((0, 0, .02), (w, d, .04), m.steel); board(k, m, w - .1, d * .62, .06)
    for s in (-1, 1): k.box((s * w / 2, 0, h / 2), (.04, d, h), m.steel)
    k.box((0, d / 2, h / 2), (w, .04, h), m.steel); f = -d / 2
    for i in range(12): x = -w / 2 + .12 + i * (w - .2) / 12 + .04; k.box((x, f + .4, h / 2), (.17, .8, h * .86), m.pale, var=.06); k.box((x, f - .01, h / 2), (.15, .03, h * .8), m.steel); k.box((x, f - .03, h * .3), (.09, .02, .14), m.black); k.box((x, f - .03, h * .78), (.03, .012, .025), m.led)
    for i in range(6): x = -w / 2 + .23 + i * .41; k.box((x, -.95, h / 2), (.38, .24, h * .9), m.dark); fan(k, m, (x, -.95, h * .96), .001, 'z'); k.cyl((x, -1.085, h / 2), .17, .02, m.black, sides=20, rot=(math.pi / 2, 0, 0))
    for sx in (-.6, .6):
        heatsink(k, m, (sx, -.2, .08), .5, .62, .32, 14)
        for i in range(6): 
            for q in (-1, 1): X = sx + q * (.33 + i * .042); k.box((X, -.2, .22), (.016, .92, .28), m.black if i % 2 else m.pcb); k.box((X, -.2, .3), (.026, .8, .1), m.black)
    for i in range(2): k.box((-1.0 + i * .33, 1.35, h * .42), (.3, 1.1, h * .8), m.steel); fan(k, m, (-1.0 + i * .33, 1.75, h * .83), .12, 'z', 6)
    for i in range(3): k.box((.1 + i * .3, 1.2, .3), (.03, 1.0, .4), m.pcb); heatsink(k, m, (.19 + i * .3, 1.1, .12), .12, .5, .16, 4, m.pale); k.box((.14 + i * .3, d / 2 + .01, .28), (.08, .03, .34), m.pale)
    k.box((1.02, 1.5, .16), (.3, .5, .12), m.black); [k.box((1.02 - .08 + i * .16, d / 2 + .02, .2), (.12, .04, .12), m.dark) for i in range(2)]
    k.mark('drives', (-.2, f, h)); k.mark('fans', (.2, -.95, h)); k.mark('cpu', (-.6, -.2, .46)); k.mark('ram', (1.02, -.2, .4)); k.mark('psu', (-.85, 1.35, h)); k.mark('nic', (.44, 1.2, .5))


@model('x_switch', foot=(5, 5), sheet='inside', view=(42, 34), res=1.7)
def x_switch(k):
    m = S(k); w, d, h = 3.4, 2.6, .36; k.box((0, 0, .02), (w, d, .04), m.steel); board(k, m, w - .1, d * .75, .06); f = -d / 2
    for s in (-1, 1): k.box((s * w / 2, 0, h / 2), (.04, d, h), m.steel)
    k.box((0, d / 2, h / 2), (w, .04, h), m.steel); k.box((0, f + .02, h / 2), (w, .04, h), m.dark)
    for r in (0, 1):
        for i in range(24): x = -w / 2 + .12 + i * .108 + (i // 6) * .03; k.box((x, f - .01, .1 + r * .15), (.09, .03, .11), m.black); k.box((x, f + .16, .1 + r * .13), (.092, .24, .1), m.pale); k.box((x - .02, f - .03, .165 + r * .15), (.02, .01, .015), m.led)
    for i in range(6): k.box((1.15 + (i % 3) * .17, f + .1, .1 + (i // 3) * .15), (.14, .4, .12), m.white); k.box((1.15 + (i % 3) * .17, f - .105, .1 + (i // 3) * .15), (.1, .02, .08), m.black)
    heatsink(k, m, (0, .1, .08), .8, .8, .3, 20); [k.box((-1.3 + i * .32, -.55, .1), (.2, .2, .05), m.black) for i in range(8)]; [k.box((-.75, -.1 + i * .2, .1), (.12, .16, .05), m.black) for i in range(4)]
    for i in range(2): k.box((1.2, .55 + i * .5 - .1, .19), (.8, .4, .3), m.steel); fan(k, m, (1.3, .45 + i * .5, .35), .13, 'z', 6)
    for i in range(4): k.box((-1.35 + i * .42, 1.1, .19), (.38, .3, .3), m.dark); fan(k, m, (-1.35 + i * .42, 1.1, .35), .13, 'z', 6)
    k.mark('ports', (-.6, f, .36)); k.mark('asic', (0, .1, .42)); k.mark('phy', (-1.0, -.55, .14)); k.mark('uplink', (1.3, f, .36)); k.mark('psu', (1.2, .7, .36)); k.mark('fans', (-.9, 1.1, .36))


@model('x_disk', foot=(5, 5), sheet='inside', view=(46, 30), res=1.9)
def x_disk(k):
    m = S(k); w, d = 1.9, 2.7; X = -.85; k.box((X, 0, .1), (w, d, .2), m.steel); k.box((X, 0, .2), (w - .12, d - .12, .04), m.dark)
    for z in (.24, .32, .4): k.cyl((X, -.35, z), .84, .025, m.white, sides=64)
    k.cyl((X, -.35, .24), .22, .24, m.pale, sides=32); [k.cyl((X + math.cos(a) * .13, -.35 + math.sin(a) * .13, .48), .025, .02, m.black, sides=8) for a in (TAU * i / 6 for i in range(6))]
    p = Vector((X + .62, .92, .46)); k.cyl(p - Vector((0, 0, .22)), .16, .28, m.pale, sides=20); q = Vector((X + .28, -.1, .46)); k.mesh([p + Vector((-.12, .0, .0)), p + Vector((.1, .08, .0)), q + Vector((.04, 0, 0)), q + Vector((-.04, 0, 0)), p + Vector((-.12, .0, .05)), p + Vector((.1, .08, .05)), q + Vector((.04, 0, .03)), q + Vector((-.04, 0, .03))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m.steel); k.box(q, (.07, .1, .05), m.black)
    k.box((X + .1, 1.0, .32), (.8, .5, .2), m.steel); k.box((X - .5, 1.05, .28), (.3, .4, .1), m.pcb)
    y = 0; k.box((1.0, 0, .05), (.72, 2.6, .05), m.pcb); [k.box((1.0, -.75 + i * .55, .12), (.52, .44, .08), m.black) for i in range(4)]; k.box((1.0, 1.05, .12), (.3, .28, .07), m.pale); [k.box((.76 + i * .055, -1.32, .06), (.035, .1, .06), m.white) for i in range(9)]
    k.mark('platter', (X - .5, -.6, .43)); k.mark('head', (q.x, q.y, .5)); k.mark('actuator', (p.x, p.y, .5)); k.mark('nand', (1.0, -.2, .16)); k.mark('controller', (1.0, 1.05, .16))


@model('x_gpu', foot=(5, 5), sheet='inside', view=(42, 34), res=1.8)
def x_gpu(k):
    m = S(k); w, d = 3.2, 3.6; k.box((0, 0, .02), (w, d, .05), m.steel); board(k, m, w - .1, d - .1, .06)
    for r in range(4):
        for c in (0, 1): x, y = -.78 + c * 1.0, -1.2 + r * .78; k.box((x, y, .13), (.8, .62, .1), m.dark); heatsink(k, m, (x, y, .18), .76, .58, .46, 17)
    for i in range(4): heatsink(k, m, (1.15, -1.2 + i * .78, .08), .42, .42, .22, 9, m.pale)
    for i in range(6): k.box((-1.2 + i * .48, 1.66, .16), (.36, .1, .16), m.black)
    for i in range(4): k.box((.72, -1.2 + i * .78, .1), (.08, .5, .05), m.white)
    k.mark('gpu', (-.78, -1.2, .66)); k.mark('hbm', (.22, -.42, .66)); k.mark('nvswitch', (1.15, -.42, .32)); k.mark('link', (.72, .36, .14)); k.mark('pcie', (-.24, 1.66, .26))


@model('x_router', foot=(5, 5), sheet='inside', view=(24, 32), res=1.5)
def x_router(k):
    m = S(k); w, d, h = 2.2, 1.5, 2.9; k.box((0, .1, h / 2), (w, d, h), m.pale); f = .1 - d / 2; k.box((0, f, h * .58), (w * .92, .03, h * .66), m.black)
    for i in range(10):
        x = -w * .415 + i * w * .0925; sup = i in (4, 5); o = -.55 if i == 7 else 0; k.box((x, f - .02 + o / 2, h * .58), (w * .084, .05 - o, h * .64), m.steel if sup else m.dark, var=.05)
        for j in range(12 if not sup else 4): k.box((x, f - .05 + o, h * .31 + j * (.14 if not sup else .4)), (w * .05, .014, .085), (m.led if (i + j) % 5 == 0 else m.black) if not sup else m.lit)
        for e in (.27, .89): k.box((x, f - .07 + o, h * e), (w * .07, .05, .05), m.white)
    for i in range(3): fan(k, m, (-w * .3 + i * w * .3, f - .005, h * .12), .25, 'y', 9)
    for i in range(4): k.tube([(-.72 + i * .2, f - .05, 1.2 + i * .3), (-.72 + i * .2, f - .3, 1.1 + i * .2), (-.8 + i * .22, f - .4, .2), (-1.0 + i * .3, f - .8, .03)], .025, m.pale_cable if i % 2 else m.cable, sides=8)
    k.mark('linecard', (.54, f - .6, 1.9)); k.mark('supervisor', (-.05, f, 2.5)); k.mark('fabric', (0, .1, h)); k.mark('fans', (-.65, f, .36)); k.mark('optics', (-.7, f, 1.4))
