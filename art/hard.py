"""Real rack hardware: servers, switches, cabinets, cable trays, fans, containers. Built from the parts one can point at."""
import math
from mathutils import Vector
from stuff import *


def screw(k, m, x, y, z, r=.006): k.cyl((x, y, z), r, .006, m.pale, sides=6, rot=(math.pi / 2, 0, 0))


def drives(k, m, x, y, z, w, h, n, tall=True):
    """Hot-swap carriers: a dark well, each with a perforated face, a latch lever, a release button, two LEDs and a label."""
    k.box((x, y - .004, z), (w, .012, h), m.black); s = w / n
    for i in range(n):
        cx = x - w / 2 + (i + .5) * s; out = .012 if (i * 7 + int(z * 91)) % 23 == 0 else 0
        k.box((cx, y - .013 - out, z), (s * .86, .02, h * .9), m.pale if (i * 7 + int(z * 50)) % 6 else m.steel, var=.07, bevel=.002)
        if tall:
            k.box((cx, y - .026 - out, z - h * .2), (s * .5, .008, h * .34), m.dark); k.box((cx + s * .3, y - .027 - out, z), (s * .1, .01, h * .7), m.steel, bevel=.001)
            for j in range(3): k.box((cx - s * .04, y - .031 - out, z - h * (.09 + j * .1)), (s * .4, .004, h * .035), m.black)
            k.box((cx - s * .06, y - .025 - out, z + h * .16), (s * .4, .004, h * .12), m.chalk)
        k.box((cx - s * .24, y - .026 - out, z + h * .33), (s * .16, .006, h * .09), m.led if (i * 5 + int(z * 77)) % 7 else m.black); k.box((cx + s * .02, y - .026 - out, z + h * .33), (s * .1, .006, h * .07), m.led if i % 3 == 0 else m.dark)


def vents(k, m, x, y, z, w, h, nx, nz):
    k.box((x, y - .003, z), (w, .008, h), m.black)
    for i in range(nx + 1): k.box((x - w / 2 + i * w / nx, y - .009, z), (w / nx * .28, .006, h), m.steel)
    for j in range(nz + 1): k.box((x, y - .009, z - h / 2 + j * h / nz), (w, .006, h / nz * .28), m.steel)


def server(k, m, x, y, z, w, d, u, bays=8, U=.056, face=None):
    """A rack server of u units: ears with thumbscrews, bezel, drive bays, a vent grille, a service tag, power and ID buttons, USB."""
    h = u * U - .007; k.box((x, y, z + h / 2), (w, d, h), face or m.steel, var=.05, bevel=.002); f = y - d / 2
    for s in (-1, 1):
        k.box((x + s * w * .487, f - .015, z + h / 2), (w * .034, .032, h * .96), m.dark, bevel=.002); screw(k, m, x + s * w * .487, f - .034, z + h * .72); screw(k, m, x + s * w * .487, f - .034, z + h * .28)
        if u > 1: k.tube([(x + s * w * .465, f - .02, z + h * .22), (x + s * w * .465, f - .055, z + h * .3), (x + s * w * .465, f - .055, z + h * .7), (x + s * w * .465, f - .02, z + h * .78)], .007, m.pale, sides=6, steps=2)
    if bays: drives(k, m, x - w * .1, f, z + h / 2, w * .66, h * .84, bays, u > 1)
    vents(k, m, x + w * .315, f, z + h * .52, w * .13, h * .72, 5, 3 if u > 1 else 2); k.box((x + w * .425, f - .008, z + h * .72), (w * .035, .012, h * .2), m.led, bevel=.001); k.cyl((x + w * .425, f - .004, z + h * .36), h * .12, .012, m.pale, sides=10, rot=(math.pi / 2, 0, 0))


def plug(k, m, x, y, z, s, mat): k.box((x, y - .012, z), (s * .75, .03, s * .7), m.chalk if mat is m.cable2 else m.steel, bevel=.002)


def switch(k, m, x, y, z, w, d, U=.056, ports=24, u=1, cables=0):
    """A top-of-rack switch: port blocks of twelve with link lights, four optic cages, console port, status row. cables: how many are patched."""
    h = u * U - .007; k.box((x, y, z + h / 2), (w, d, h), m.dark, bevel=.002); f = y - d / 2; n = ports // 2; s = w * .7 / n
    for r in (0, 1):
        for i in range(n): X = x - w * .46 + (i + .5) * s + (i // 6) * w * .012; Z = z + h * (.3 + .4 * r); k.box((X, f - .004, Z), (s * .8, .012, h * .32), m.pale); k.box((X, f - .008, Z), (s * .56, .012, h * .22), m.black); k.box((X - s * .2, f - .012, Z + h * .19), (s * .18, .008, h * .05), m.led if (i * 3 + r) % 4 else m.dark)
    for i in range(4): k.box((x + w * (.3 + i * .05), f - .008, z + h * .5), (w * .042, .018, h * .66), m.pale); k.box((x + w * (.3 + i * .05), f - .016, z + h * .5), (w * .028, .01, h * .4), m.black)
    k.box((x + w * .478, f - .01, z + h * .5), (w * .02, .014, h * .5), m.steel)
    for i in range(cables):
        q = (i * 5) % n; X = x - w * .46 + (q + .5) * s + (q // 6) * w * .012; Z = z + h * (.3 + .4 * (i % 2)); mat = m.cable if i % 3 else m.cable2; side = -1 if X < x else 1; plug(k, m, X, f, Z, s * 1.1, mat)
        k.tube([(X, f - .02, Z), (X, f - .07 - .008 * (i % 4), Z - .02), (x + side * w * .5, f - .06 - .008 * (i % 4), Z - .05 - .01 * (i % 3)), (x + side * w * .53, f - .03, Z - .12)], .0065, mat, sides=5, steps=3)


def rack(k, m, x=0, y=0, z=0, w=.82, d=.95, units=42, U=.056, fill=(), side=True, looms=True):
    """A four-post cabinet on levelling feet: rails with holes, vented side panels with latches, cable looms down both posts, a power strip,
    a fan tray on the roof. fill: (kind, units) from the top down; kinds: sw srv srv1 disk blank patch lb."""
    H = units * U + .1; t = .035
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((x + sx * (w / 2 - t / 2), y + sy * (d / 2 - t / 2), z + H / 2), (t, t, H), m.dark, bevel=.003); k.cyl((x + sx * (w / 2 - .05), y + sy * (d / 2 - .05), z), .025, .035, m.pale, sides=10)
        for i in range(units): k.box((x + sx * (w / 2 - .046), y - d / 2 + .02, z + .06 + (i + .5) * U), (.014, .03, U * .8), m.steel, var=.05)
    k.box((x, y, z + H), (w + .01, d + .01, .03), m.dark, bevel=.004); k.box((x, y, z + .05), (w, d, .05), m.dark); k.box((x, y + d / 2 - .02, z + H / 2), (w - .04, .02, H - .04), m.black); k.box((x, y - d / 2 - .012, z + H - .03), (w * .5, .012, .035), m.chalk)
    k.box((x, y + .08, z + H + .035), (w * .62, d * .5, .05), m.steel, bevel=.004); [fan(k, m, (x + (i - .5) * w * .3, y + .08, z + H + .064), w * .12, 'z') for i in range(2)]
    if side:
        n = 3; X = x + w / 2
        for i in range(n):
            hh = (H - .1) / n; zz = z + .07 + (i + .5) * hh; k.box((X - .004, y, zz), (.016, d - .09, hh - .02), m.steel, var=.04, bevel=.003); [k.cyl((X + .002, y + s * (d * .5 - .08), zz + hh * .3), .012, .008, m.dark, sides=8, rot=(0, math.pi / 2, 0)) for s in (-1, 1)]
            for j in range(9): k.box((X + .007, y, zz - hh * .3 + j * hh * .035), (.007, d * .56, .008), m.black)
        k.box((x - w / 2 + .01, y, z + H / 2), (.016, d - .08, H - .08), m.dark)
    top = z + .06 + units * U; iw = w - .1; fd = d - .1; n = 0
    for kind, u in fill:
        top -= u * U; n += 1
        if kind == 'sw': switch(k, m, x, y - .01, top, iw, fd, U, 48, u, cables=9 if looms else 4)
        elif kind == 'srv': server(k, m, x, y - .01, top, iw, fd, u, 8 if u > 1 else 4, U)
        elif kind == 'srv1': server(k, m, x, y - .01, top, iw, fd, u, 4, U, face=m.pale)
        elif kind == 'disk':
            k.box((x, y - .01, top + u * U / 2), (iw, fd, u * U - .006), m.steel, bevel=.002); rows = max(1, u // 2)
            for r in range(rows): drives(k, m, x, y - .01 - fd / 2, top + (r + .5) * u * U / rows, iw * .95, u * U / rows * .88, 12, True)
        elif kind == 'patch':
            k.box((x, y - .01 - fd * .35, top + u * U / 2), (iw, fd * .3, u * U - .006), m.black); [k.box((x - iw * .45 + i * iw * .0815, y - .012 - fd / 2, top + u * U / 2), (iw * .05, .01, u * U * .5), m.pale) for i in range(12)]
        elif kind == 'blank': k.box((x, y - .01, top + u * U / 2), (iw, fd, u * U - .006), m.dark, var=.03, bevel=.002); [k.box((x, y - .014 - fd / 2, top + u * U * (.25 + .5 * j)), (iw * .8, .006, u * U * .1), m.black) for j in range(2)]
        elif kind == 'lb':
            h = u * U - .008; k.box((x, y - .02, top + h / 2), (iw, fd, h), m.pale, bevel=.004); f = y - .02 - fd / 2; k.box((x - iw * .28, f - .006, top + h * .6), (iw * .32, .014, h * .46), m.dark); k.box((x - iw * .28, f - .012, top + h * .6), (iw * .28, .01, h * .36), m.lit)
            for i in range(5): k.box((x - iw * .38 + i * iw * .05, f - .019, top + h * (.5 + .04 * ((i * 3) % 5))), (iw * .025, .004, h * (.1 + .05 * ((i * 3) % 5))), m.dark)
            for r in (0, 1):
                for i in range(8): k.box((x + iw * (.0 + i * .055), f - .006, top + h * (.2 + .24 * r)), (iw * .045, .014, h * .18), m.steel); k.box((x + iw * (.0 + i * .055), f - .012, top + h * (.2 + .24 * r)), (iw * .028, .01, h * .1), m.black if (i + r) % 3 else m.led)
            for i in range(3): fan(k, m, (x + iw * (.06 + i * .15), f - .001, top + h * .78), h * .17, 'y', 5)
    if looms:
        for sx in (-1, 1):
            for j in range(4): k.tube([(x + sx * (w / 2 - .022 - .012 * j), y - d / 2 - .015 - .006 * (j % 2), z + H - .1 - .05 * j), (x + sx * (w / 2 - .018 - .012 * j), y - d / 2 - .024, z + H * .5), (x + sx * (w / 2 - .024 - .01 * j), y - d / 2 - .015, z + .12)], .0075, m.cable if j % 3 else m.cable2, sides=5, steps=3)
            for i in range(7): k.box((x + sx * (w / 2 - .04), y - d / 2 - .02, z + .2 + i * (H - .3) / 6), (.07, .035, .01), m.pale)
    return H


def tray(k, m, a, b, z, w=.2):
    """Overhead ladder rack with looms of cable lying in it, tied every few rungs."""
    a, b = Vector((*a, z)), Vector((*b, z)); d = (b - a); L = d.length; ang = math.atan2(d.y, d.x); mid = (a + b) / 2; n = Vector((-d.y, d.x, 0)).normalized()
    for s in (-1, 1): k.box(mid + n * s * w / 2, (L, .016, .05), m.steel, rot=(0, 0, ang), bevel=.003)
    for i in range(int(L / .09)): k.box(a + d * ((i + .5) * .09 / L), (.018, w, .014), m.steel, rot=(0, 0, ang))
    for i in range(9): off = n * (i - 4) * w * .1; j = k.rng.uniform(-.01, .01); k.tube([a + off, a + d * .33 + off * (.8 + j) + Vector((0, 0, .012)), a + d * .66 + off * 1.1 + Vector((0, 0, .02)), b + off], .0105, m.cable if i % 3 else m.cable2, sides=6)


def fan(k, m, at, r, face='y', blades=7):
    """A pitched-blade fan in a square shroud behind a wire guard."""
    x, y, z = at; rot = (math.pi / 2, 0, 0) if face == 'y' else (0, math.pi / 2, 0) if face == 'x' else (0, 0, 0); at = Vector(at); out = Vector((0, -1, 0)) if face == 'y' else Vector((1, 0, 0)) if face == 'x' else Vector((0, 0, 1))
    U_, V_ = (Vector((1, 0, 0)), Vector((0, 0, 1))) if face == 'y' else (Vector((0, 1, 0)), Vector((0, 0, 1))) if face == 'x' else (Vector((1, 0, 0)), Vector((0, 1, 0)))
    s = r * 2.2; k.box(at + out * .002, (s, .012, s) if face == 'y' else (.012, s, s) if face == 'x' else (s, s, .012), m.dark, bevel=.003); k.cyl(at + out * .004, r, .008, m.black, sides=24, rot=rot)
    for i in range(blades):
        a = TAU * i / blades; q = []
        for t, e in ((.25, 0), (1, -.1), (.95, .62), (.25, .5)): p = at + (U_ * math.cos(a + e) + V_ * math.sin(a + e)) * r * .9 * t; q.append(p + out * (.012 + (.008 if e > .2 else 0)))
        k.mesh(q, [(0, 1, 2, 3)], m.steel, var=.08)
    k.cyl(at + out * .012, r * .26, .014, m.pale, sides=12, rot=rot)
    for q in (1.0, .74, .48): k.tube([at + out * .028 + (U_ * math.cos(t) + V_ * math.sin(t)) * r * q for t in (TAU * i / 16 for i in range(17))], .0035, m.pale, sides=4, steps=1)
    for a in range(4): t = TAU * (a + .5) / 4; k.tube([at + out * .028, at + out * .028 + (U_ * math.cos(t) + V_ * math.sin(t)) * r * 1.02], .0035, m.pale, sides=4, steps=1); k.cyl(at + out * .008 + (U_ * math.cos(t) + V_ * math.sin(t)) * r * 1.36, .008, .008, m.pale, sides=6, rot=rot)


def container(k, m, at, size=(1.0, .42, .42), mat=None, ribs=15, parent=None):
    """A shipping container: corrugated sides, corner castings, four locking bars with cam keepers, door hinges, a placard."""
    x, y, z = at; w, d, h = size; mat = mat or m.pale; o = [k.box((x, y, z + h / 2), (w * .99, d * .98, h * .98), mat, var=.12, parent=parent)]; A = o.append
    for i in range(ribs): X = x - w / 2 + (i + .5) * w / ribs; A(k.box((X, y - d / 2, z + h / 2), (w / ribs * .5, .018, h * .84), mat, parent=parent, bevel=.004)); A(k.box((X, y, z + h), (w / ribs * .5, d * .9, .01), mat, parent=parent))
    for zz in (.02, h - .02): A(k.box((x, y - d / 2 - .004, z + zz), (w, .024, .035), mat, parent=parent, bevel=.003)); A(k.box((x + w / 2 + .004, y, z + zz), (.024, d, .035), mat, parent=parent, bevel=.003))
    for s in (-1, 1):
        A(k.box((x + w / 2 + .004, y + s * d * .25, z + h / 2), (.014, d * .46, h * .88), mat, parent=parent, bevel=.003))
        for q in (.1, .34):
            Y = y + s * d * q; A(k.cyl((x + w / 2 + .02, Y, z + .03), .007, h - .06, m.pale, sides=6, parent=parent)); A(k.box((x + w / 2 + .024, Y + s * .025, z + h * .42), (.01, .06, .012), m.dark, parent=parent)); [A(k.box((x + w / 2 + .02, Y, z + h * e), (.018, .022, .02), m.dark, parent=parent)) for e in (.12, .5, .88)]
    A(k.box((x + w / 2 + .014, y + d * .25, z + h * .72), (.004, d * .2, h * .14), m.chalk, parent=parent)); A(k.box((x - w * .28, y - d / 2 - .012, z + h * .7), (w * .24, .006, h * .16), m.chalk, parent=parent))
    for a in (-1, 1):
        for b in (0, 1): [A(k.box((x + a * (w / 2 - .02), y + e * (d / 2 - .02), z + b * (h - .035) + .0175), (.05, .05, .036), m.dark, parent=parent, bevel=.004)) for e in (-1, 1)]
    return o


def yard(k, m, w, d, props='', cobble=True, at=(0, 0), z=.02):
    """The worked ground round a machine: cobbles, loose kerbstones, a cable trench with its lid, grass in the joints, and things people left."""
    X, Y = at; n = 26; V, F = [(X, Y, z)], []; R = k.rng; ph = [R.uniform(0, TAU) for _ in range(3)]
    for i in range(72): a = TAU * i / 72; c, s = math.cos(a), math.sin(a); q = (abs(c) ** 5 + abs(s) ** 5) ** -.2 * (1 + .025 * math.sin(5 * a + ph[0]) + .02 * math.sin(9 * a + ph[1])); V.append((X + c * w / 2 * q, Y + s * d / 2 * q, z * .5))
    k.mesh(V, [(0, i + 1, (i + 1) % 72 + 1) for i in range(72)], m.cobble if cobble else m.pave)
    for i in range(72):
        if R.random() < .55: p = V[i + 1]; k.box((p[0], p[1], .012), (.1 * R.uniform(.7, 1.3), .055, .03), m.slab, rot=(0, 0, TAU * (i + .5) / 72 + math.pi / 2 + R.uniform(-.2, .2)), bevel=.006, var=.12)
    tufts(k, m, [(p[0] * R.uniform(.98, 1.1), p[1] * R.uniform(.98, 1.1)) for p in V[1:] if R.random() < .7], h=.055)
    F_ = Y - d / 2; E = X + w / 2
    for c in props:
        if c == 'c': crate(k, m, (E - .16, F_ + .3, z), .15, .3); crate(k, m, (E - .13, F_ + .48, z), .12, -.2); crate(k, m, (E - .15, F_ + .32, z + .15), .1, .8)
        if c == 'b': [barrel(k, m, (X - w / 2 + .14 + i * .13, F_ + .16 + .05 * (i % 2), z)) for i in range(3)]
        if c == 'd':                                                         # a drum of cable
            c0 = Vector((X - w / 2 + .24, F_ + .24, z + .15)); [k.cyl(c0 + Vector((0, e, 0)), .15, .018, m.wood, sides=20, rot=(math.pi / 2, 0, 0)) for e in (-.06, .08)]; k.cyl(c0 + Vector((0, .07, 0)), .11, .13, m.cable, sides=20, rot=(math.pi / 2, 0, 0)); k.cyl(c0 + Vector((0, -.076, 0)), .03, .01, m.iron, sides=8, rot=(math.pi / 2, 0, 0)); k.tube([c0 + Vector((.1, 0, -.1)), (c0.x + .3, c0.y - .05, z + .012), (c0.x + .5, c0.y + .03, z + .012)], .01, m.cable, sides=5)
        if c == 'l': p = (E - .1, F_ + .1); k.cyl((*p, 0), .035, .05, m.iron, sides=8); k.tube([(*p, .04), (*p, .72)], .012, m.iron, sides=6, steps=1); lantern(k, m, (*p, .77), 1.25)
        if c == 't':                                                         # a ladder and a toolbox
            a0, a1 = Vector((X + .05, F_ + .1, z)), Vector((X + .05, F_ + .42, .95)); [k.tube([a0 + Vector((s, 0, 0)), a1 + Vector((s, 0, 0))], .01, m.wood, sides=5, steps=1) for s in (-.07, .07)]; [k.tube([a0.lerp(a1, (i + .7) / 9) + Vector((s, 0, 0)) for s in (-.07, .07)], .007, m.wood, sides=5, steps=1) for i in range(9)]; k.box((X + .3, F_ + .14, z + .035), (.14, .07, .07), m.dark, bevel=.006); k.tube([(X + .25, F_ + .14, z + .07), (X + .25, F_ + .14, z + .1), (X + .35, F_ + .14, z + .1), (X + .35, F_ + .14, z + .07)], .006, m.pale, sides=5, steps=1)
        if c == 'g': [k.leaves((X - w / 2 + .12 + i * .16, Y + d / 2 - .1, .07), (.09, .08, .08), 80, .04, m.leaf, vary=.5, heart=m.leaf2) for i in range(3)]
        if c == 'v':                                                         # a cable trench with a chequer-plate lid
            [k.box((X - w * .3 + i * .16, F_ + .05, z + .008), (.15, .12, .014), m.tread, bevel=.003, var=.05) for i in range(int(w * .6 / .16))]
        if c == 'p': k.box((E - .06, Y + d * .2, .22), (.05, .05, .4), m.dark, bevel=.004); k.box((E - .06, Y + d * .2 - .03, .44), (.2, .012, .13), m.chalk); [k.box((E - .06, Y + d * .2 - .038, .47 - i * .025), (.14 - .03 * i, .004, .009), m.dark) for i in range(3)]
        if c == 'o': [k.lathe([(.03, 0), (.034, .1), (.026, .13), (.036, .15), (.0, .17)], m.iron, at=(X - w / 2 + .1 + i * w / 4, F_ + .02, z), sides=10) for i in range(5)]
