"""Homes, streets and everything people put around them."""
import math
from mathutils import Vector
from ink import model
from stuff import *


@model('home', foot=(2, 2), sheet='start')
def home(k):
    """Asha's: a plastered cottage with a tiled roof, brick showing through, ivy, a flower box, a garden."""
    m = S(k); w, d, h = 1.05, 1.15, .82; z0 = .1; f, r = -d / 2, w / 2
    k.masonry((-w / 2 - .02, f - .02, 0), (w + .04, 0, 0), z0 + .06, .05, m.rubble, stone=(.13, .075), var=.1); k.masonry((r + .02, f - .02, 0), (0, d + .04, 0), z0 + .06, .05, m.rubble, stone=(.13, .075), var=.1); k.box((0, 0, h / 2 + z0), (w, d, h), m.plaster)
    for a, b, z in ((-.42, 0, .62), (.1, 0, .3), (.44, 0, .82)): k.masonry((a - .07, f - .004, z), (.15, 0, 0), .1, .012, m.brick, stone=(.06, .028), var=.1, bevel=.003)
    quoins(k, m, r, f, z0 + .06, z0 + h); quoins(k, m, -w / 2, f, z0 + .06, z0 + h); quoins(k, m, r, d / 2, z0 + .06, z0 + h)
    gable(k, m, (0, 0, z0 + h), w, d, .62, along='y', end=m.plaster, tile=(.07, .1))
    door(k, m, (-.24, f, z0 + .02), .22, .44, 'y', arch=True, steps=2, lamp=True); window(k, m, (.2, f, z0 + .42), .24, .3, 'y', lit=True, shutters=m.oak, box=True); window(k, m, (0, f, z0 + h + .2), .17, .2, 'y', arch=True, bars=(2, 2))
    window(k, m, (r, -.3, z0 + .42), .22, .3, 'x', shutters=m.oak, box=True); window(k, m, (r, .28, z0 + .42), .22, .3, 'x', lit=True, shutters=m.oak)
    chimney(k, m, (-.22, .3, z0 + h + .28), .18, .42)
    # a dormer on the slope that faces us
    k.box((.3, -.02, z0 + h + .33), (.3, .26, .26), m.plaster); window(k, m, (.45, -.02, z0 + h + .34), .15, .16, 'x', bars=(2, 2), sill=False, lit=True); gable(k, m, (.28, -.02, z0 + h + .46), .36, .28, .13, over=.04, along='x', tile=(.05, .07), verge=False)
    k.tube([(r + .02, f + .05, z0 + h - .05), (r + .035, f + .05, z0 + h - .15), (r + .035, f + .05, .1)], .014, m.lead, sides=6); barrel(k, m, (r + .1, f + .08, 0), .06, .15)
    ivy(k, m, 'x', (r, .5, z0), .16, .95, 7); k.tube([(-.4, .1, z0 + h + .6), (-.4, .1, z0 + h + 1.0)], .007, m.iron, sides=5); [k.box((-.4, .1, z0 + h + .86 + i * .04), (.2 - i * .04, .008, .008), m.iron) for i in range(4)]
    fence(k, m, (-.86, -.95), (-.45, -.95)); fence(k, m, (-.1, -.95), (.86, -.95)); fence(k, m, (.86, -.95), (.86, .1)); flags(k, m, [(-.28 + k.rng.uniform(-.03, .03), -.7 - i * .11) for i in range(4)])
    for x, y, s in ((.2, -.76, .1), (.42, -.78, .08), (.62, -.8, .11), (.72, -.4, .1), (.7, -.1, .08), (-.62, -.76, .1)): k.leaves((x, y, s * .7), (s, s, s * .8), 90, .045, m.leaf, vary=.5, heart=m.leaf2); [k.ball((x + k.rng.uniform(-s, s) * .8, y + k.rng.uniform(-s, s) * .8, s * 1.4), .014, m.petal, detail=2) for _ in range(5)]
    crate(k, m, (.76, .32, 0), .13, .2); crate(k, m, (.74, .33, .14), .11, -.3); tufts(k, m, round_edge(k, w + .1, d + .1, 46, .1) + round_edge(k, 1.72, 1.9, 40, .05))


def walls(k, m, w, d, h, mat, z0=0.08, base='rubble', corner=True, at=(0, 0)):
    """Four walls on a stone footing with dressed corners."""
    x, y = at; k.box((x, y, z0 + h / 2), (w, d, h), mat); b = getattr(m, base)
    k.masonry((x - w / 2 - .015, y - d / 2 - .015, 0), (w + .03, 0, 0), z0 + .05, .045, b, stone=(.12, .07), var=.1); k.masonry((x + w / 2 + .015, y - d / 2 - .015, 0), (0, d + .03, 0), z0 + .05, .045, b, stone=(.12, .07), var=.1)
    if corner: [quoins(k, m, x + a * w / 2, y + b_ * d / 2, z0 + .05, z0 + h) for a, b_ in ((1, -1), (-1, -1), (1, 1))] if at == (0, 0) else None


def awning(k, m, face, at, w, out=.24, drop=.12, n=9):
    for i in range(n): a0 = -w / 2 + i * w / n; k.sheet(lambda u, v: P(face, at, a0 + u * w / n, .01 + v * out, -drop * v - (.03 * (1 - (2 * u - 1) ** 2) if v > .95 else 0) * 0), m.sail if i % 2 else m.oak, 2, 5); k.sheet(lambda u, v: P(face, at, a0 + u * w / n, .01 + out, -drop - v * .04 * (1 - (2 * u - 1) ** 2 * .7)), m.sail if i % 2 else m.oak, 4, 2)
    [k.tube([P(face, at, s * w * .48, .01, -drop * 1.6), P(face, at, s * w * .48, out, -drop)], .006, m.iron, sides=5, steps=1) for s in (-1, 1)]


def balcony(k, m, face, at, w, out=.13):
    put(k, face, at, 0, out / 2, 0, w, out, .03, m.slab, bevel=.004); [put(k, face, at, s * w * .38, out * .35, -.05, .035, out * .6, .07, m.carve, bevel=.006) for s in (-1, 1)]; n = int(w / .028); [k.tube([P(face, at, -w / 2 + .01 + i * (w - .02) / n, out - .008, .015), P(face, at, -w / 2 + .01 + i * (w - .02) / n, out - .008 + .012 * (i % 2), .07), P(face, at, -w / 2 + .01 + i * (w - .02) / n, out - .008, .13)], .0035, m.iron, sides=4, steps=1) for i in range(n + 1)]; k.tube([P(face, at, -w / 2, 0, .135), P(face, at, -w / 2, out - .008, .135), P(face, at, w / 2, out - .008, .135), P(face, at, w / 2, 0, .135)], .006, m.iron, sides=5, steps=1)


@model('home2', foot=(2, 2), sheet='start')
def home2(k):
    """Ben's street: a pair of tall brick terraces with bays, railings and a shared chimney."""
    m = S(k); h = 1.3
    for i, x in enumerate((-.43, .43)):
        w, d = .84, 1.05; f = -d / 2; mat = m.brick2 if i else m.brick; walls(k, m, w, d, h, mat, at=(x, 0)); gable(k, m, (x, 0, h + .08), w, d, .4, over=.04, along='y', end=mat, mat=m.slate, tile=(.06, .08)); [k.box((x + s * w * .49, f, h / 2 + .1), (.05, .05, h), m.carve, bevel=.006) for s in (-1, 1)]
        door(k, m, (x - .2, f, .1), .18, .42, 'y', steps=3, arch=bool(i), lamp=not i, mat=m.dark if i else m.oak); b = (x + .16, f - .06, 0); k.box((x + .16, f - .05, .34), (.34, .12, .5), m.carve); window(k, m, (x + .16, f - .11, .4), .26, .32, 'y', lit=bool(i), lintel=False); k.box((x + .16, f - .06, .62), (.4, .17, .04), m.slab, bevel=.006)
        [window(k, m, (x + q, f, .98), .17, .28, 'y', lit=(i + (q > 0)) % 2 == 0, shutters=None, box=q > 0) for q in (-.2, .17)]; window(k, m, (x, f, h + .22), .13, .15, 'y', arch=True, bars=(2, 2), sill=False); put(k, 'y', (x, f, 0), 0, .02, .76, w, .05, .035, m.carve)
        [k.tube([(x - w / 2 + .04 + j * .05, f - .36, 0), (x - w / 2 + .04 + j * .05, f - .36, .15)], .005, m.iron, sides=5, steps=1) for j in range(16) if not .1 < j * .05 < .28]; [k.tube([(x + a, f - .36, .13), (x + b_, f - .36, .13)], .006, m.iron, sides=5, steps=1) for a, b_ in ((-.4, -.32), (-.1, .4))]
    chimney(k, m, (0, .2, h + .15), .24, .56, 3); at = (.85, 0, 0); [window(k, m, (.85, y, z), .2, .3, 'x', arch=z > .8, lit=(y > 0) == (z > .8)) for y in (-.27, .27) for z in (.45, .98)]; k.tube([(.87, -.48, 1.3), (.88, -.48, 1.1), (.88, -.48, .05)], .013, m.lead, sides=6); ivy(k, m, 'x', (.85, .02, .1), .2, 1.1, 6); flags(k, m, [(-.8 + i * .17, -.98) for i in range(11)], .16); tufts(k, m, round_edge(k, 1.75, 1.8, 40)); barrel(k, m, (.98, .35, 0)); [k.leaves((x, -.72, .07), (.08, .06, .08), 70, .035, m.leaf, vary=.5, heart=m.leaf2) for x in (-.1, .12, .72)]


@model('home3', foot=(2, 2), sheet='town')
def home3(k):
    """A half-timbered house, each floor leaning out over the one below."""
    m = S(k); z = .08; walls(k, m, 1.0, 1.0, .5, m.rubble, corner=False)
    for s, (w, h) in enumerate(((1.12, .46), (1.22, .4))):
        z = .58 + s * .5; k.box((0, 0, z + h / 2 + .02), (w, w, h), m.plaster); k.box((0, 0, z), (w + .03, w + .03, .05), m.oak, bevel=.006); [k.box((0 if f == 'y' else w / 2 + .005, -w / 2 - .005 if f == 'y' else 0, z - .02), (.0001,) * 3, m.oak) for f in 'yx']
        for f in 'yx':
            at = (0, -w / 2, z) if f == 'y' else (w / 2, 0, z); [put(k, f, at, -w / 2 + i * w / 6, .008, h / 2 + .02, .045, .03, h, m.oak, bevel=.004, var=.04) for i in range(7)]; [put(k, f, at, 0, .008, e, w, .03, .04, m.oak) for e in (h * .5, h)]; [put(k, f, at, (i - 5) * w / 11, .02, -.03, .04, .08, .045, m.oak) for i in range(11)]
            for i in (0, 5): a = -w / 2 + (i + .5) * w / 6; k.tube([P(f, at, a - w / 14, .014, .03), P(f, at, a + w / 14, .014, h * .5)], .016, m.oak, sides=4, steps=1); k.tube([P(f, at, a + w / 14, .014, h * .52), P(f, at, a - w / 14, .014, h)], .016, m.oak, sides=4, steps=1)
            [window(k, m, P(f, at, a, .004, h * .55), .22, .24, f, lit=(s + i) % 2 == 0, frame=m.oak, bars=(3, 3), sill=False, lintel=False, box=s == 0) for i, a in enumerate((-w / 6, w / 6))]
    gable(k, m, (0, 0, 1.52), 1.22, 1.22, .72, over=.07, along='y', end=m.plaster, tile=(.065, .09)); [k.tube([(a, -.625, 1.54), (b, -.625, c)], .018, m.oak, sides=4, steps=1) for a, b, c in ((-.4, 0, 2.1), (.4, 0, 2.1), (0, 0, 2.18), (-.3, .3, 1.82))]; window(k, m, (0, -.615, 1.72), .16, .16, 'y', bars=(2, 2), frame=m.oak, sill=False, lintel=False, lit=True)
    door(k, m, (-.22, -.5, .1), .22, .38, 'y', arch=True, lamp=True); window(k, m, (.22, -.5, .34), .28, .24, 'y', bars=(4, 3), frame=m.oak); window(k, m, (.5, .1, .34), .3, .22, 'x', bars=(4, 3), frame=m.oak, lit=True); chimney(k, m, (.3, .3, 1.9), .18, .5, 1, m.rubble); k.tube([(-.42, -.64, 1.0), (-.42, -.95, 1.02)], .01, m.iron, sides=5, steps=1); k.box((-.42, -.86, .9), (.012, .18, .14), m.oak, bevel=.004); k.box((-.434, -.86, .9), (.006, .13, .09), m.chalk)
    barrel(k, m, (.62, -.42, 0)); barrel(k, m, (.63, -.28, 0)); crate(k, m, (.66, .4, 0), .14, .1); flags(k, m, [(-.5 + i * .15, -.72 - (i % 2) * .1) for i in range(8)]); tufts(k, m, round_edge(k, 1.1, 1.1, 40))


@model('home4', foot=(2, 2), sheet='town')
def home4(k):
    """A thatched cottage with a well-kept vegetable patch."""
    m = S(k); w, d, h = 1.25, .85, .55; walls(k, m, w, d, h, m.peel, corner=False); hw = d / 2 + .13; n = 40
    straw = [k.rng.random() for _ in range(400)]
    def roof(u, v):
        a = math.pi * v; e = min(v, 1 - v) * 2; lay = (e * 4.2) % 1; r = 1 + .035 * (1 - lay) + .03 * straw[int(u * 190) % 400] + .012 * straw[int(u * 190 + e * 37) % 400]; x = (u - .5) * (w + .24)
        return (x + .012 * math.sin(e * 40 + u * 9), -math.cos(a) * hw * r, h + math.sin(a) ** .8 * .55 * r - .03 * (1 - e) * straw[int(u * 60) % 400])
    k.sheet(roof, m.thatch, 190, 44); k.sheet(lambda u, v: ((u - .5) * (w + .24), -math.cos(math.pi * v) * hw * .92, h - .03 + math.sin(math.pi * v) ** .8 * .48), m.oak, n, 20); [k.mesh([(q * (w / 2 + .1), -math.cos(math.pi * i / 16) * hw * .95, h - .02 + math.sin(math.pi * i / 16) ** .8 * .52) for i in range(17)], [tuple(range(17))], m.thatch) for q in (-1, 1)]
    k.tube([((i / 12 - .5) * (w + .26), 0, h + .57 + .012 * (i % 2)) for i in range(13)], .035, m.dry, sides=8); [k.tube([((i / 9 - .5) * w * 1.1, -.13, h + .53), ((i / 9 - .44) * w * 1.1, -.2, h + .47)], .007, m.oak, sides=4, steps=1) for i in range(9)]; f = -d / 2
    door(k, m, (-.05, f, .06), .2, .38, 'y', lamp=True); window(k, m, (-.4, f, .36), .2, .2, 'y', lit=True, shutters=m.wood); window(k, m, (.38, f, .36), .2, .2, 'y', shutters=m.wood, box=True); window(k, m, (w / 2, 0, .36), .22, .22, 'x', lit=True); chimney(k, m, (.36, .1, h + .4), .16, .36, 1, m.rubble)
    k.box((.45, -.78, .02), (.75, .3, .04), m.soil); [k.leaves((.14 + i * .1, -.86 + j * .1, .06), (.04, .04, .035), 26, .035, m.leaf if j % 2 else m.leaf3, vary=.4) for i in range(7) for j in range(3)]; fence(k, m, (-.9, -.98), (-.2, -.98), .16); fence(k, m, (.02, -.98), (.9, -.98), .16); [k.tube([(-.6 + i * .12, -.75, 0), (-.6 + i * .12, -.72, .3)], .006, m.wood, sides=4, steps=1) for i in range(4)]; [k.leaves((-.6 + i * .12, -.73, .17), (.04, .04, .13), 60, .035, m.leaf, vary=.5) for i in range(4)]; flags(k, m, [(-.06, -.6 - i * .12) for i in range(4)]); tufts(k, m, round_edge(k, 1.3, .9, 46) + round_edge(k, 1.8, 1.96, 30))


@model('home5', foot=(2, 2), sheet='town')
def home5(k):
    """A tall stuccoed town house with balconies, shutters and washing on the line, as in the second reference painting."""
    m = S(k); w, d, h = 1.15, 1.05, 2.0; walls(k, m, w, d, h, m.peel, base='ashlar'); f, r = -d / 2, w / 2; k.box((0, 0, h + .1), (w + .12, d + .12, .06), m.carve, bevel=.01); [k.box((x, f - .05, h + .055), (.03, .07, .04), m.carve) for x in [-w / 2 + .04 + i * (w - .08) / 13 for i in range(14)]]; [k.box((r + .05, y, h + .055), (.07, .03, .04), m.carve) for y in [-d / 2 + .04 + i * (d - .08) / 12 for i in range(13)]]
    k.shingles((-w / 2 - .1, 0, h + .42), (w + .2, 0, 0), (0, -d / 2 - .12, -.3), m.clay, tile=(.06, .09), arch=.014, thick=.012, var=.09); k.shingles((-w / 2 - .1, 0, h + .42), (w + .2, 0, 0), (0, d / 2 + .12, -.3), m.clay, tile=(.06, .09), arch=.014, thick=.012, var=.09); k.mesh([(r, f, h + .12), (r, d / 2, h + .12), (r, 0, h + .42)], [(0, 1, 2)], m.peel)
    [put(k, fc, at, 0, .015, z, L, .04, .035, m.carve) for fc, at, L in (('y', (0, f, 0), w), ('x', (r, 0, 0), d)) for z in (.72, 1.35)]; door(k, m, (-.28, f, .08), .22, .46, 'y', arch=True, steps=2, lamp=True); window(k, m, (.2, f, .42), .3, .36, 'y', arch=True, lit=True)
    for i, z in enumerate((1.02, 1.64)): [window(k, m, (x, f, z), .17, .32, 'y', shutters=m.wood if (i + (x > 0)) % 2 else m.oak, lit=(i + (x > 0)) % 2 == 0, lintel=True, sill=not (x < 0 and i == 0)) for x in (-.28, .27)]; [window(k, m, (r, y, z), .17, .32, 'x', shutters=m.oak, lit=(i + (y > 0)) % 2 == 1, box=y > 0) for y in (-.26, .24)]
    balcony(k, m, 'y', (-.28, f, .84), .42); [k.leaves((-.4 + i * .12, f - .1, .9), (.05, .04, .05), 50, .032, m.leaf, vary=.5) for i in range(3)]; balcony(k, m, 'x', (r, -.26, .84), .38); window(k, m, (r, 0, .4), .26, .3, 'x', bars=(3, 3)); chimney(k, m, (-.3, .2, h + .2), .15, .4, 2); [k.tube([(r + .13, -.42, 1.36 + e), (r + .15, 0, 1.33 + e), (r + .13, .42, 1.36 + e)], .003, m.cable, sides=4) for e in (0,)]; [k.sheet(lambda u, v: (r + .145 + .012 * math.sin(u * 5 + i), -.34 + i * .15 + u * .11, 1.335 - v * (.13 + .04 * (i % 2))), m.sail if i % 2 else m.cloth, 4, 5) for i in range(5)]
    k.tube([(r + .02, f + .03, h), (r + .025, f + .03, .06)], .013, m.lead, sides=6, steps=1); tufts(k, m, round_edge(k, w, d, 26)); flags(k, m, [(-.7 + i * .15, f - .3) for i in range(10)], .14); crate(k, m, (.72, .35, 0), .12)


@model('shop', foot=(2, 2), sheet='town')
def shop(k):
    """A corner grocer: an awning, crates of fruit, a sign, flats above."""
    m = S(k); w, d, h = 1.25, 1.15, 1.35; walls(k, m, w, d, h, m.brick2, base='ashlar'); f, r = -d / 2, w / 2; k.box((0, 0, h + .11), (w + .1, d + .1, .07), m.carve, bevel=.008); k.box((0, 0, h + .2), (w - .02, d - .02, .14), m.brick2); k.box((0, 0, h + .28), (w + .04, d + .04, .03), m.slab)
    for fc, at, L in (('y', (0, f, 0), w), ('x', (r, 0, 0), d)): put(k, fc, at, 0, .025, .33, L * .92, .05, .56, m.oak, bevel=.004); [put(k, fc, at, a, .053, .37, L * .24, .01, .4, m.lit) for a in (-L * .31, L * .31 if fc == 'y' else 0, L * .31)]; [put(k, fc, at, a + e, .06, .37, .012, .012, .4, m.oak) for a in (-L * .31, L * .31) for e in (-.05, .05)]; put(k, fc, at, 0, .04, .68, L * .94, .07, .1, m.dark, bevel=.004); put(k, fc, at, 0, .078, .68, L * .6, .006, .055, m.chalk); awning(k, m, fc, P(fc, at, 0, .03, .64), L * .9)
    door(k, m, (0, f - .045, .04), .2, .44, 'y', mat=m.wood); [window(k, m, (x, f, 1.05), .2, .34, 'y', lit=x < 0, box=x > 0) for x in (-.36, 0, .36)]; [window(k, m, (r, y, 1.05), .2, .34, 'x', lit=y > 0) for y in (-.3, .3)]
    for i, (x, y) in enumerate(((-.5, -.8), (-.32, -.8), (.32, -.8), (.5, -.8), (.86, -.3), (.86, -.12), (.86, .28))): k.box((x, y, .1), (.15, .15, .1), m.wood, rot=(0, 0, 0), bevel=.003); [k.ball((x + (a - 1) * .042, y + (b - 1) * .042, .155), .024, (m.petal, m.leaf, m.clay, m.dry)[i % 4], detail=2) for a in range(3) for b in range(3)]
    k.box((.2, .2, h + .4), (.3, .26, .22), m.steel, bevel=.006); chimney(k, m, (-.4, .3, h + .2), .14, .3, 2); k.lathe([(.02, 0), (.02, .3)], m.steel, at=(.45, -.3, h + .28), sides=6); [k.lathe([(.1, 0), (.1, .2), (.0, .26)], m.wood, at=(-.1, .35, h + .42), sides=16), [k.tube([(-.1 + math.cos(a) * .09, .35 + math.sin(a) * .09, h + .28), (-.1 + math.cos(a) * .09, .35 + math.sin(a) * .09, h + .43)], .008, m.oak, sides=4, steps=1) for a in (.5, 2, 3.6, 5.2)]]; flags(k, m, [(-.85 + i * .16, -.95 + (i % 2) * .03) for i in range(12)], .15); tufts(k, m, round_edge(k, 1.9, 1.95, 24))


@model('stall', foot=(1, 1), sheet='town')
def stall(k):
    m = S(k); k.box((0, 0, .2), (.72, .34, .03), m.wood, bevel=.004); [k.box((x, y, .3), (.022, .022, .6), m.oak) for x in (-.34, .34) for y in (-.15, .15)]; [k.sheet(lambda u, v, i=i: (-.4 + (i + u) * .1, -.28 + v * .56, .66 - abs(v - .5) * .22 - .012 * math.sin(math.pi * u)), m.sail if i % 2 else m.oak, 3, 10) for i in range(8)]; [k.box((-.27 + i * .18, 0, .24), (.16, .28, .06), m.woodx, bevel=.003) for i in range(4)]; [k.ball((-.27 + i * .18 + (a - 1.5) * .036, (b - 2.5) * .042, .285), .02, (m.petal, m.leaf2, m.clay, m.leaf3)[i], detail=1) for i in range(4) for a in range(4) for b in range(6)]; barrel(k, m, (.45, .1, 0)); crate(k, m, (-.46, -.1, 0), .12, .3); k.lathe([(.06, 0), (.08, .06), (.05, .16), (.03, .17)], m.cloth, at=(.44, -.12, 0), sides=12)


@model('church', foot=(3, 3), sheet='town')
def church(k):
    """A stone parish church with a tower, buttresses and lancet windows."""
    m = S(k); w, d, h = 1.05, 1.9, .95; k.box((-.2, .2, h / 2), (w, d, h), m.castle); gable(k, m, (-.2, .2, h), w, d, .62, over=.05, along='y', mat=m.slate, end=m.castle, tile=(.06, .08)); r = -.2 + w / 2; [k.box((r + .05, -.6 + i * .42, .36), (.14, .1, .72), m.ashlar, taper=.75, bevel=.006) for i in range(5)]; [window(k, m, (r, -.39 + i * .42, .52), .14, .42, 'x', arch=True, lit=i % 2 == 0, bars=(2, 4)) for i in range(4)]
    t = .62; x, y = .32, -1.02; H = 1.9; k.box((x, y, H / 2), (t, t, H), m.castle); [quoins(k, m, x + a * t / 2 if a > 0 else x - t / 2, y + b * t / 2, 0, H) for a, b in ()]; [k.box((x + a * t / 2, y + b * t / 2, .55), (.13, .13, 1.1), m.ashlar, taper=.7, bevel=.006) for a in (-1, 1) for b in (-1, 1)]; [k.box((x, y, z), (t + .05, t + .05, .04), m.carve, bevel=.006) for z in (.7, 1.3, H)]
    for fc, at in (('y', (x, y - t / 2, 0)), ('x', (x + t / 2, y, 0))): window(k, m, P(fc, at, 0, 0, 1.56), .2, .28, fc, arch=True, bars=(2, 5)); k.cyl(P(fc, at, 0, .01, 1.05), .12, .02, m.chalk, sides=24, rot=(math.pi / 2, 0, 0) if fc == 'y' else (0, math.pi / 2, 0)); ring(k, m.carve, P(fc, at, 0, .02, 1.05), .12, .15, .03, fc, 0, TAU, 20); k.tube([P(fc, at, 0, .035, 1.05), P(fc, at, .03, .035, 1.13)], .006, m.black, sides=4, steps=1); k.tube([P(fc, at, 0, .035, 1.05), P(fc, at, -.06, .035, 1.02)], .006, m.black, sides=4, steps=1); [put(k, fc, at, (i - 2) * .15, .0, H + .1, .08, .06, .16, m.castle, bevel=.004) for i in range(5)]
    k.mesh([(x + a * .27, y + b * .27, H + .06) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y, H + 1.15)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m.slates); k.tube([(x, y, H + 1.1), (x, y, H + 1.42)], .01, m.lead, sides=5, steps=1); k.box((x, y, H + 1.33), (.12, .014, .014), m.lead); door(k, m, (x, y - t / 2, .03), .24, .38, 'y', arch=True, steps=3); f = .2 - d / 2; k.cyl((-.38, f - .005, 1.0), .15, .02, m.lit, sides=22, rot=(math.pi / 2, 0, 0)); ring(k, m.carve, (-.38, f - .012, 1.0), .15, .19, .04, 'y', 0, TAU, 16); [k.tube([(-.38, f - .02, 1.0), (-.38 + math.cos(a) * .15, f - .02, 1.0 + math.sin(a) * .15)], .007, m.carve, sides=4, steps=1) for a in (TAU * i / 8 for i in range(8))]
    for i in range(9): a, b = .72 + (i % 3) * .22, .1 + (i // 3) * .32; k.box((a, b, .09), (.12, .03, .18), m.slab, rot=(k.rng.uniform(-.1, .1), k.rng.uniform(-.08, .08), k.rng.uniform(-.1, .1)), bevel=.012); fence(k, m, (1.35, -.4), (1.35, 1.3), .15); tufts(k, m, round_edge(k, 1.2, 2.1, 50, .12) + [(k.rng.uniform(.6, 1.3), k.rng.uniform(0, 1.0)) for _ in range(30)]); flags(k, m, [(x, -1.5 - i * .0 + .06 * (i % 2)) for i in range(2)], .2)


@model('office', foot=(2, 2), sheet='town')
def office(k):
    """An iron-framed office block with carved bands, a water tank and a flag."""
    m = S(k); w, h = 1.4, 2.5; k.box((0, 0, .05), (1.75, 1.75, .1), m.pave, bevel=.01); k.box((0, 0, .1 + h / 2), (w, w, h), m.ashlar)
    for fc, at in (('y', (0, -w / 2, .1)), ('x', (w / 2, 0, .1))):
        put(k, fc, at, 0, .02, .25, w, .06, .5, m.carve); [put(k, fc, at, (i - 1.5) * w / 4, .045, .23, w / 4 * .72, .02, .4, m.lit if i % 2 else m.glass) for i in range(4)]; [put(k, fc, at, (i - 1.5) * w / 4 + e * w / 24, .058, .23, .01, .01, .4, m.dark) for i in range(4) for e in (-1, 1)]; [put(k, fc, at, (i - 2) * w / 4, .04, .25, .07, .07, .5, m.carve, bevel=.008) for i in range(5)]; awning(k, m, fc, P(fc, at, 0, .05, .5), w * .5, .18, .07, 7)
        for f in range(5): [window(k, m, P(fc, at, (i - 2) * w / 5.1, 0, .78 + f * .36), .17, .25, fc, lit=(i * 3 + f * 5 + (fc == 'x')) % 4 == 0, sill=True, lintel=f != 4, arch=f == 4) for i in range(5)]; put(k, fc, at, 0, .012, .58 + f * .36, w, .035, .025, m.carve)
        [put(k, fc, at, (i - 2.5) * w / 5.1, .015, 1.55, .035, .04, 1.95, m.carve) for i in range(6)]; [put(k, fc, at, (i - 9.5) * w / 20, .05, h - .02, .03, .09, .06, m.carve) for i in range(20)]
    k.box((0, 0, h + .13), (w + .2, w + .2, .06), m.carve, bevel=.01); [k.box((0, s * (w / 2 - .03), h + .23), (w, .06, .15), m.ashlar) for s in (-1, 1)]; [k.box((s * (w / 2 - .03), 0, h + .23), (.06, w, .15), m.ashlar) for s in (-1, 1)]; k.box((0, 0, h + .16), (w - .1, w - .1, .02), m.concrete); k.box((.3, .25, h + .32), (.34, .4, .3), m.brick2, bevel=.006); k.box((.3, .25, h + .48), (.4, .46, .03), m.slab); [k.box((-.35 + i * .24, -.3, h + .24), (.18, .2, .14), m.steel, bevel=.006) for i in range(3)]; from hard import fan; [fan(k, m, (-.35 + i * .24, -.3, h + .315), .07, 'z') for i in range(3)]
    k.lathe([(.17, 0), (.175, .15), (.17, .3)], m.wood, at=(-.35, .3, h + .4), sides=18); [k.lathe([(.178, 0), (.178, .012)], m.iron, at=(-.35, .3, h + .4 + z), sides=18) for z in (.05, .15, .25)]; k.lathe([(.2, .3), (.1, .4), (0, .45)], m.slate, at=(-.35, .3, h + .4), sides=16); [k.tube([(-.35 + math.cos(a) * .14, .3 + math.sin(a) * .14, h + .16), (-.35 + math.cos(a) * .14, .3 + math.sin(a) * .14, h + .4)], .012, m.iron, sides=5, steps=1) for a in (.8, 2.4, 3.9, 5.5)]; k.tube([(.62, -.62, h + .3), (.62, -.62, h + .95)], .008, m.pale, sides=5, steps=1); k.sheet(lambda u, v: (.62 + u * .3, -.62 + .03 * math.sin(u * 7), h + .72 + v * .2 - .02 * u), m.sail, 10, 5)


@model('deco', foot=(3, 3), res=.8, sheet='city')
def deco(k):
    """A stepped skyscraper of the 1930s."""
    m = S(k); z = .08; k.box((0, 0, .04), (2.3, 2.3, .08), m.pave); T = ((1.9, 1.4), (1.5, 2.6), (1.15, 1.7), (.8, .9), (.5, .5))
    for s, (w, h) in enumerate(T):
        k.box((0, 0, z + h / 2), (w, w, h), m.ashlar)
        for fc, at in (('y', (0, -w / 2, z)), ('x', (w / 2, 0, z))):
            n = max(3, round(w / .16)); [put(k, fc, at, (i - n / 2) * w / n, .02, h / 2 + .03, .042, .05, h + .06, m.carve) for i in range(n + 1)]
            for i in range(n):
                a = (i - n / 2 + .5) * w / n
                for f in range(int(h / .2)): put(k, fc, at, a, .002, .12 + f * .2, w / n * .52, .012, .13, m.lit if (i * 7 + f * 5 + s * 3 + (fc == 'x')) % 6 == 0 else m.glass); put(k, fc, at, a, .008, .215 + f * .2, w / n * .55, .015, .05, m.carved2)
                if i % 2 == 0: k.box(P(fc, at, a, .01, h + .05), (w / n * .6, .05, .12) if fc == 'y' else (.05, w / n * .6, .12), m.carve, bevel=.006)
        z += h
    k.lathe([(.24, 0), (.2, .2), (.12, .5), (.05, .8), (.02, 1.0)], m.pale, at=(0, 0, z), sides=16); [k.tube([(math.cos(a) * .25, math.sin(a) * .25, z), (math.cos(a) * .06, math.sin(a) * .06, z + .8)], .014, m.steel, sides=4, steps=1) for a in (TAU * i / 8 for i in range(8))]; k.tube([(0, 0, z + .95), (0, 0, z + 1.7)], .012, m.steel, sides=5, steps=1); k.box((0, -.97, .28), (.5, .05, .4), m.lit); [k.box((x, -.99, .3), (.04, .06, .46), m.pale) for x in (-.25, 0, .25)]; k.box((0, -1.05, .52), (.7, .22, .04), m.pale, bevel=.008)


@model('glass', foot=(3, 3), res=.8, sheet='city')
def glass_(k):
    """A curtain-walled tower with a lifted corner and plant on the roof."""
    m = S(k); k.box((0, 0, .04), (2.3, 2.3, .08), m.pave); w, H = 1.4, 6.6; k.box((0, 0, H / 2 + .5), (w, w, H - .8), m.glass); [k.cyl((x, y, .08), .05, .85, m.concrete, sides=12) for x in (-.6, 0, .6) for y in (-.6, 0, .6)]; k.box((0, 0, .45), (.8, .8, .8), m.lit); n = 11; fl = int((H - .8) / .2)
    for fc, at in (('y', (0, -w / 2, .9)), ('x', (w / 2, 0, .9))):
        [put(k, fc, at, (i - n / 2) * w / n, .012, (H - .8) / 2, .012, .03, H - .8, m.pale) for i in range(n + 1)]; [put(k, fc, at, 0, .008, f * .2, w, .022, .03, m.steel) for f in range(fl + 1)]
        for f in range(fl): [put(k, fc, at, (i - n / 2 + .5) * w / n, .003, f * .2 + .11, w / n * .9, .008, .14, m.lit if (i * 5 + f * 3 + (i * f) % 7) % 5 == 0 else m.steel) for i in range(n) if (i * 5 + f * 3 + (i * f) % 7) % 5 == 0 or (i * 3 + f * 7) % 11 == 0]
    k.box((0, 0, H + .16), (w + .05, w + .05, .1), m.pale, bevel=.01); k.box((.15, .1, H + .35), (.7, .8, .3), m.shutter); from hard import fan; [fan(k, m, (-.45, -.45 + i * .3, H + .24), .1, 'z') for i in range(4)]; k.tube([(.5, .5, H + .2), (.5, .5, H + 1.3)], .015, m.steel, sides=5, steps=1); [k.lathe([(.12, 0), (.16, .12), (.15, .2)], m.concrete, at=(x, -.98, .08), sides=14) or k.leaves((x, -.98, .42), (.16, .16, .16), 180, .04, m.leaf, vary=.4, heart=m.leaf2) for x in (-.9, -.3, .3, .9)]


@model('flats', foot=(3, 2), res=.9, sheet='city')
def flats(k):
    """A slab of apartments: balconies with bicycles, plants and washing."""
    m = S(k); w, d, h = 2.4, .95, 2.9; k.box((0, 0, h / 2 + .06), (w, d, h), m.concrete); k.box((0, 0, .03), (2.7, 1.4, .06), m.pave)
    for f in range(7):
        z = .16 + f * .4
        for i in range(6):
            x = -w / 2 + (i + .5) * w / 6; at = (x, -d / 2, z); put(k, 'y', at, -.06, .002, .16, .2, .012, .28, m.lit if (i * 3 + f * 5) % 4 == 0 else m.glass); put(k, 'y', at, -.06, .008, .16, .012, .014, .28, m.white); put(k, 'y', at, .11, .002, .18, .08, .012, .2, m.glass); put(k, 'y', at, 0, .08, 0, w / 6 * .94, .16, .025, m.slab, bevel=.004); put(k, 'y', at, 0, .155, .07, w / 6 * .94, .012, .11, m.shutter if (i + f) % 3 else m.pale); put(k, 'y', at, w / 12 * .96, .08, .19, .02, .16, .38, m.concrete); c = (i * 7 + f * 11) % 5
            if c == 0: k.sheet(lambda u, v: (x - .13 + u * .22, -d / 2 - .165, z + .12 - v * .13), m.sail, 5, 4)
            if c == 1: k.leaves(P('y', at, .08, .12, .16), (.06, .04, .05), 60, .032, m.leaf, vary=.5)
            if c == 2: k.box(P('y', at, .1, .06, .1), (.07, .05, .12), m.pale, bevel=.003)
        for j in range(3): window(k, m, (w / 2, -.3 + j * .3, z + .2), .15, .2, 'x', sill=False, lintel=False, lit=(j + f) % 4 == 0, bars=(2, 1))
    k.box((0, 0, h + .09), (w + .06, d + .06, .06), m.slab); k.box((-.6, .1, h + .26), (.4, .4, .3), m.concrete, bevel=.006); [k.lathe([(.05, .3), (.12, .36), (.13, .4)], m.pale, at=(.3 + i * .3, -.2, h - .15), rot=(.0, 0, 0), sides=14) for i in range(3)]; [k.box((.2 + i * .28, .2, h + .2), (.24, .3, .015), m.glass, rot=(.5, 0, 0)) for i in range(4)]; [k.tube([(x, .3, h + .1), (x, .3, h + .6)], .006, m.steel, sides=4, steps=1) for x in (-1, .0, 1)]


@model('factory', foot=(3, 3), res=.9, sheet='city')
def factory(k):
    """Saw-tooth roofs, brick stacks, a loading bay."""
    m = S(k); w, d, h = 2.0, 1.9, .8; walls(k, m, w, d, h, m.brick, corner=False); f = -d / 2
    for i in range(4): x = -w / 2 + i * w / 4; q = w / 4; k.mesh([(x, f, h + .08), (x + q, f, h + .08), (x, f, h + .5), (x, d / 2, h + .08), (x + q, d / 2, h + .08), (x, d / 2, h + .5)], [(0, 1, 2), (5, 4, 3)], m.brick); k.shingles((x, f - .02, h + .51), (0, d + .04, 0), (q, 0, -.42), m.slate, tile=(.08, .09), arch=.004, thick=.008); k.box((x - .005, 0, h + .28), (.02, d * .94, .34), m.glass); [k.box((x - .02, -d / 2 + (j + .5) * d / 9, h + .28), (.02, .015, .34), m.white) for j in range(9)]
    [window(k, m, (-w / 2 + (i + .5) * w / 5, f, .52), .24, .34, 'y', arch=True, bars=(4, 4), lit=i % 3 == 1) for i in range(5) if i != 2]; k.box((0, f - .01, .3), (.36, .03, .48), m.shutter); k.box((0, f - .1, .06), (.5, .22, .12), m.slab, bevel=.008); [window(k, m, (w / 2, -.7 + i * .35, .52), .22, .34, 'x', arch=True, bars=(4, 4), lit=i == 3) for i in range(5)]
    for x, y, H in ((-.6, .5, 2.7), (.2, .65, 2.3)): k.lathe([(.17, 0), (.15, .4), (.115, H - .12), (.14, H - .08), (.14, H)], m.brick, at=(x, y, h), sides=20); [k.lathe([(.158 - .015 * i, 0), (.158 - .015 * i, .02)], m.iron, at=(x, y, h + .5 + i * .6), sides=20) for i in range(3)]; k.cyl((x, y, h + H - .01), .1, .015, m.black, sides=16)
    crate(k, m, (.42, f - .22, 0), .16, .1); crate(k, m, (.6, f - .2, 0), .14, .4); crate(k, m, (.45, f - .22, .17), .13, .6); barrel(k, m, (-.4, f - .2, 0)); barrel(k, m, (-.52, f - .15, 0)); tufts(k, m, round_edge(k, w, d, 40)); flags(k, m, [(-.9 + i * .2, f - .42) for i in range(10)], .18)


@model('station', foot=(4, 2), res=.95, sheet='town')
def station(k):
    """A small railway station with an iron canopy over its platform."""
    m = S(k); k.box((0, -.05, .07), (3.7, 1.7, .14), m.pave, bevel=.01); k.box((0, -.88, .13), (3.7, .06, .03), m.chalk); w, d, h = 2.2, .6, .7; k.box((0, .35, .14 + h / 2), (w, d, h), m.brick); gable(k, m, (0, .35, .14 + h), w, d, .3, over=.06, along='x', mat=m.slate, end=m.brick, tile=(.06, .08)); k.box((.0, .35, .5), (.55, .74, 1.0), m.brick2); gable(k, m, (0, .35, 1.0), .55, .74, .34, over=.05, along='y', mat=m.slate, end=m.brick2, tile=(.05, .07))
    k.cyl((0, -.03, 1.12), .1, .02, m.chalk, sides=20, rot=(math.pi / 2, 0, 0)); ring(k, m.carve, (0, -.035, 1.12), .1, .125, .03, 'y', 0, TAU, 16); k.tube([(0, -.045, 1.12), (0, -.045, 1.19)], .005, m.black, sides=4, steps=1); door(k, m, (0, -.02, .15), .24, .4, 'y', arch=True, steps=0); [window(k, m, (x, .05, .52), .18, .3, 'y', arch=True, lit=i % 2 == 0) for i, x in enumerate((-.85, -.52, .52, .85))]; window(k, m, (1.1, .35, .52), .18, .3, 'x', arch=True, lit=True)
    for i in range(7): x = -1.5 + i * .5; column(k, m, (x, -.62, .14), .022, .72, m.iron); [k.tube([(x, -.62, .72), (x + s * .1, -.62, .82), (x + s * .2, -.62, .85)], .009, m.iron, sides=5) for s in (-1, 1)]; k.tube([(x, -.62, .72), (x, -.5, .84), (x, -.4, .86)], .009, m.iron, sides=5)
    k.box((0, -.42, .89), (3.3, .72, .02), m.shutter, rot=(.08, 0, 0)); [k.box((-1.64 + i * .083, -.785, .835), (.05, .008, .06), m.white) for i in range(40)]; [k.box((x, -.3, .23), (.36, .09, .015), m.wood) or k.box((x, -.25, .3), (.36, .012, .09), m.wood) or [k.box((x + s * .15, -.29, .18), (.015, .09, .09), m.iron) for s in (-1, 1)] for x in (-1.2, 1.25)]; [k.box((x, -.55, .2 + z * .08), (.1, .07, .08), m.oak, bevel=.005, rot=(0, 0, .3 * z)) for x in (.75,) for z in range(3)]; [lantern(k, m, (x, -.62, .68), .8) for x in (-1.0, 0, 1.0)]


@model('track', foot=(1, 1), sheet='town', shadow=False)
def track(k):
    m = S(k); b = k.mat('ballast', .4, photo='gravel_floor_02', scale=1.6, amount=1.0, bump=.8); V = [(x, y, z) for x in (-.5, .5) for y, z in ((-.27, 0), (-.2, .035), (.2, .035), (.27, 0))]; k.mesh(V, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], b); [k.box((-.44 + i * .125, 0, .045), (.06, .36, .025), m.oak, rot=(0, 0, k.rng.uniform(-.04, .04)), var=.07, bevel=.003) for i in range(8)]; [k.box((0, y, .068), (1.0, .014, .026), m.pale) for y in (-.11, .11)]


@model('windmill', foot=(2, 2), sheet='town')
def windmill(k):
    """A Dutch smock mill. The game turns the sails."""
    m = S(k); k.lathe([(.55, 0), (.52, .3), (.5, .5)], m.brick, sides=8); k.lathe([(.8, .5), (.8, .54)], m.wood, sides=16); [k.tube([(math.cos(a) * .52, math.sin(a) * .52, .28), (math.cos(a) * .76, math.sin(a) * .76, .5)], .016, m.oak, sides=5, steps=1) for a in (TAU * i / 12 for i in range(12))]; [k.box((math.cos(a) * .77, math.sin(a) * .77, .6), (.014, .014, .12), m.oak) for a in (TAU * i / 24 for i in range(24))]; k.tube([(math.cos(a) * .77, math.sin(a) * .77, .665) for a in (TAU * i / 24 for i in range(25))], .01, m.oak, sides=4, steps=1); V = []; n = 8
    for a in range(n):                                                   # thatched smock in courses
        for r in range(9): t0, t1 = r / 9, (r + 1) / 9; R = lambda t: .5 - .2 * t; b0, b1 = TAU * (a + .5) / n, TAU * (a + 1.5) / n; z = lambda t: .54 + 1.15 * t; o = .014; k.mesh([(math.cos(b0) * (R(t0) + o), math.sin(b0) * (R(t0) + o), z(t0)), (math.cos(b1) * (R(t0) + o), math.sin(b1) * (R(t0) + o), z(t0)), (math.cos(b1) * R(t1), math.sin(b1) * R(t1), z(t1) + .01), (math.cos(b0) * R(t1), math.sin(b0) * R(t1), z(t1) + .01)], [(0, 1, 2, 3)], m.thatch, var=.09)
    k.lathe([(.34, 1.69), (.34, 1.76)], m.oak, sides=16); k.lathe([(.35, 0), (.33, .16), (.22, .32), (0, .4)], m.thatch, at=(0, 0, 1.76), sides=20, squash=1.05); k.tube([(-.05, .1, 1.95), (-.05, -.5, 1.98)], .035, m.oak, sides=8, steps=1); k.tube([(0, .32, 1.86), (.0, .85, .62)], .02, m.oak, sides=5, steps=1); [k.tube([(0, .32, 1.86), (q * .4, .62, .56)], .015, m.oak, sides=5, steps=1) for q in (-1, 1)]; door(k, m, (0, -.51, .02), .2, .34, 'y', arch=False); [window(k, m, (0, -.5 + .055 * i, .85 + i * .36), .13, .16, 'y', bars=(2, 2), sill=False, lintel=False, lit=i == 0) for i in range(3)]; window(k, m, (.48 - .06, .0, .85), .13, .16, 'x', bars=(2, 2), sill=False, lintel=False); tufts(k, m, [(math.cos(a) * .62, math.sin(a) * .62) for a in (TAU * i / 40 for i in range(40))]); [k.lathe([(.06, 0), (.08, .06), (.05, .16), (.03, .17)], m.cloth, at=(.35 + i * .13, -.62 + i * .1, 0), sides=12) for i in range(3)]


@model('sails', foot=(1, 1), frames=12, sheet='town', shadow=False)
def sails(k):
    m = S(k); J = k.empty((0, -.52, 0)); [k.tube([(0, 0, 0), (math.cos(a) * .92, 0, math.sin(a) * .92)], .016, m.oak, sides=5, steps=1, parent=J) for a in (0, TAU / 4, TAU / 2, TAU * .75)]; k.ball((0, 0, 0), .05, m.iron, detail=2, parent=J)
    for a in (0, TAU / 4, TAU / 2, TAU * .75):
        d, s = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); [k.tube([d * r - s * .02, d * r + s * .17], .006, m.oak, sides=4, steps=1, parent=J) for r in [.2 + i * .066 for i in range(11)]]; [k.tube([d * .2 + s * w, d * .87 + s * w], .006, m.oak, sides=4, steps=1, parent=J) for w in (.06, .115, .17)]; k.sheet(lambda u, v: tuple(d * (.22 + u * .62) + s * (.01 + v * .155) + Vector((0, .012 + .012 * math.sin(math.pi * v), 0))), m.sail, 6, 4, parent=J)
    def pose(f): J.rotation_euler = (0, TAU / 4 * f / 12, 0)
    return pose


@model('lighthouse', foot=(2, 2), sheet='town')
def lighthouse(k):
    m = S(k); [k.rock((math.cos(a) * .72, math.sin(a) * .7, .02), (.28, .25, .2), m.rock) for a in (TAU * i / 9 for i in range(9))]; k.lathe([(.55, 0), (.52, .16)], m.castle, sides=32); H = 2.6; R = lambda t: .37 - .15 * t
    for i in range(7): t0, t1 = i / 7, (i + 1) / 7; k.lathe([(R(t0), .16 + H * t0), (R(t1), .16 + H * t1)], m.white if i % 2 == 0 else m.clay, sides=36)
    [window(k, m, (.0, -R(z / H) + .012, .16 + z), .1, .15, 'y', bars=(2, 2), lit=z > 1, arch=True) for z in (.75, 1.4, 2.0)]; door(k, m, (0, -.37, .16), .18, .32, 'y', arch=True, steps=2); z = .16 + H; k.lathe([(.22, z - .06), (.34, z), (.34, z + .04)], m.carve, sides=30); [k.box((math.cos(a) * .32, math.sin(a) * .32, z + .1), (.01, .01, .13), m.iron) for a in (TAU * i / 22 for i in range(22))]; k.tube([(math.cos(a) * .32, math.sin(a) * .32, z + .165) for a in (TAU * i / 22 for i in range(23))], .008, m.iron, sides=4, steps=1); k.cyl((0, 0, z + .04), .17, .34, m.glass, sides=10); k.cyl((0, 0, z + .1), .1, .2, m.led, sides=12); [k.box((math.cos(a) * .172, math.sin(a) * .172, z + .21), (.014, .014, .34), m.white) for a in (TAU * i / 10 for i in range(10))]; k.lathe([(.21, z + .38), (.19, z + .42), (.08, z + .56), (.03, z + .6)], m.lead, sides=24); k.ball((0, 0, z + .62), .035, m.lead, detail=2); k.box((.55, .35, .32), (.55, .5, .4), m.white); gable(k, m, (.55, .35, .52), .55, .5, .24, over=.05, along='x', tile=(.05, .07)); window(k, m, (.55, .1, .34), .14, .17, 'y', lit=True, bars=(2, 2)); tufts(k, m, [(k.rng.uniform(-.8, .8), k.rng.uniform(-.8, -.5)) for _ in range(20)])


def arcade_arc(k, m, R, n, a0, da, X, Y, low=False):
    """Bays of an arcade standing on an arc, facing its centre. low: two storeys, not three."""
    for i in range(n):
        a = math.radians(a0 + i * da); c, s = math.cos(a), math.sin(a); w = R * math.radians(da); q = lambda r, z=0: (c * r + X, s * r + Y, z); r_ = a - math.pi / 2; arch_wall(k, m, q(R), w + .02, 1.3, .2, w * .62, .74, m.ashlar, rot=r_); k.box(q(R + .36, .65), (.5, w + .1, 1.3), m.black, rot=(0, 0, a)); b = a + math.radians(da / 2); column(k, m, (math.cos(b) * (R - .15) + X, math.sin(b) * (R - .15) + Y, 0), .045, 1.22, order='corinth'); [k.box(q(R + .15 + e, z), (.62 + .1 * t, w + .07, .05), m.carve, rot=(0, 0, a), bevel=.006) for z, e, t in ((1.3, 0, 0), (1.36, -.02, 1), (2.2, .02, 0), (2.26, 0, 1), (2.92, .05, 1))[:4 if low else 5]]
        k.box(q(R + .24, 1.78), (.5, w + .06, .84), m.plaster, rot=(0, 0, a)); top = 2.32 if low else 2.98; low or k.box(q(R + .28, 2.58), (.48, w + .06, .66), m.plaster, rot=(0, 0, a)); u = Vector((-s, c, 0)); o = Vector((-c, -s, 0))
        for z, hh in ((1.76, .5), (2.56, .36))[:1 if low else 2]:
            f = Vector(q(R - .012 if z < 2 else R + .04, z)); k.box(f, (.02, w * .4, hh), m.lit if (i * 3 + int(z)) % 4 == 0 else m.glass, rot=(0, 0, a)); [k.box(f + o * .015 + u * e * w * .2, (.03, .02, hh), m.white, rot=(0, 0, a)) for e in (-1, 0, 1)]; [k.box(f + o * .015 + Vector((0, 0, e * hh / 2)), (.03, w * .44, .02), m.white, rot=(0, 0, a)) for e in (-1, 0, 1)]; k.mesh([f + o * .05 + u * w * .28 + Vector((0, 0, hh * .56)), f + o * .05 - u * w * .28 + Vector((0, 0, hh * .56)), f + o * .05 + Vector((0, 0, hh * .56 + .1)), f + u * w * .28 + Vector((0, 0, hh * .56)), f - u * w * .28 + Vector((0, 0, hh * .56)), f + Vector((0, 0, hh * .56 + .1))], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], m.carve); [k.box(f + o * .02 + u * e * w * .34, (.03, w * .14, hh), m.wood, rot=(0, 0, a)) for e in (-1, 1)]
        [k.lathe([(.016, 0), (.026, .05), (.014, .1), (.02, .13)], m.carve, at=Vector(q(R - .08, 1.39)) + u * (j - 2) * w / 5, sides=8) for j in range(5)]; k.box(q(R - .08, 1.54), (.07, w + .04, .03), m.carve, rot=(0, 0, a)); [k.lathe([(.016, 0), (.026, .05), (.014, .1), (.02, .13)], m.carve, at=Vector(q(R + .0, top - .03)) + u * (j - 2) * w / 5, sides=8) for j in range(5)]; k.box(q(R + .0, top + .12), (.08, w + .04, .035), m.carve, rot=(0, 0, a)); p0, p1 = math.radians(a0 + (i - .5) * da), math.radians(a0 + (i + .5) * da); k.shingles((math.cos(p0) * (R + .62) + X, math.sin(p0) * (R + .62) + Y, top + .32), (math.cos(p1) * (R + .62) - math.cos(p0) * (R + .62), math.sin(p1) * (R + .62) - math.sin(p0) * (R + .62), 0), (-c * .55, -s * .55, -.32), m.clay, tile=(.07, .1))
        if i % 3 == 1: k.lathe([(.06, 0), (.05, .12), (.055, .28), (.02, .33)], m.carve, at=q(R + .0, top + .14), sides=10); k.ball(q(R + .0, top + .5), .032, m.carve, detail=2)
        if i % 3 == 0: lantern(k, m, q(R - .3, 1.0), 1.2); k.tube([q(R - .12, 1.12), q(R - .3, 1.09)], .008, m.iron, sides=4, steps=1)
        if i % 4 == 2: [k.cyl((q(R - .5)[0] + e, q(R - .5)[1], .15), .07, .012, m.slab, sides=12) or k.cyl((q(R - .5)[0] + e, q(R - .5)[1], 0), .008, .15, m.iron, sides=5) or [k.box((q(R - .5)[0] + e + t, q(R - .5)[1], .08), (.05, .05, .012), m.wood) or k.box((q(R - .5)[0] + e + t * 1.25, q(R - .5)[1], .14), (.01, .05, .1), m.wood) for t in (-.12, .12)] for e in (0,)]
    for e, o in ((a0 - da / 2, -1), (a0 + (n - .5) * da, 1)):
        e = math.radians(e); c, s = math.cos(e), math.sin(e); k.box((c * (R + .3) + X - s * .06 * o, s * (R + .3) + Y + c * .06 * o, .66), (.66, .07, 1.33), m.ashlar, rot=(0, 0, e), bevel=.01)


@model('arcade', foot=(6, 6), res=.85, sheet='town')
def arcade(k):
    """The curving arcaded street of the first reference painting: three storeys, balustrade, statues against the sky."""
    arcade_arc(k, S(k), 3.4, 13, 98, 7.6, .8, -.6)


@model('gate', foot=(3, 2), sheet='start')
def gate(k):
    """The town gate of the second reference painting: a brick arch through old masonry, a house grown over it."""
    m = S(k); arch_wall(k, m, (0, 0, 0), 1.9, 1.35, .9, .86, .62, m.rubble, key=False); at = (0, -.45, .62); [ring(k, m.brick, (0, -.47, .62), r0, r0 + .075, .1, 'y', n=n, var=.12) for r0, n in ((.43, 25), (.51, 29))]; ring(k, m.carve, (0, -.47, .62), .59, .63, .08, 'y', n=21, var=.05)
    [k.box((s * .5, -.47, .62), (.2, .08, .05), m.carve, bevel=.006) for s in (-1, 1)]; [k.masonry((s * .5 - .07, -.49, 0), (.14, 0, 0), .6, .06, m.ashlar, stone=(.14, .1), var=.1) for s in (-1, 1)]; k.box((-.06, 0, 1.38), (2.04, 1.02, .07), m.carve, bevel=.01); z = 1.42; k.box((-.1, 0, z + .4), (1.7, .92, .8), m.plaster); gable(k, m, (-.1, 0, z + .8), 1.7, .92, .34, over=.1, along='x', end=m.plaster, tile=(.06, .09))
    f = -.46; [window(k, m, (x, f, z + zz), .16, .24, 'y', shutters=m.white, lit=(i + j) % 3 == 0) for j, zz in enumerate((.2, .58)) for i, x in enumerate((-.72, -.24, .3))]; [window(k, m, (.75, y, z + zz), .15, .24, 'x', shutters=m.white, lit=y > 0) for y in (-.2, .22) for zz in (.24, .6)]; k.box((.42, f - .1, z + .42), (.34, .24, .62), m.peel); k.shingles((.2, f + .03, z + .87), (.44, 0, 0), (0, -.3, -.15), m.clay, tile=(.06, .09)); window(k, m, (.42, f - .22, z + .44), .16, .26, 'y', lit=True); [k.tube([(x, f, z - .04), (x, f - .2, z + .1)], .018, m.oak, sides=5, steps=1) for x in (.29, .55)]
    chimney(k, m, (-.55, .15, z + .95), .15, .34, 2); k.masonry((-1.02, -.5, 0), (.36, 0, 0), .5, .1, m.rubble, stone=(.16, .1), var=.12); ivy(k, m, 'y', (-.8, -.52, .05), .3, 1.5, 10); ivy(k, m, 'x', (.96, .1, .05), .5, 1.0, 8); lantern(k, m, (0, -.62, 1.16), 1.4); k.tube([(0, -.45, 1.26), (0, -.62, 1.24)], .008, m.iron, sides=5, steps=1); flags(k, m, [(R_, y) for R_ in (-.28, -.14, 0, .14, .28) for y in (-.75, -.6, -.45, -.3, -.15, 0, .15, .3, .45, .6)], .13); tufts(k, m, round_edge(k, 1.9, .9, 40)); barrel(k, m, (.72, -.62, 0)); crate(k, m, (.88, -.56, 0), .12, .3)


@model('clock', foot=(2, 2), sheet='town')
def clock(k):
    """A town clock tower with a belfry."""
    m = S(k); plinth(k, m, 1.2, 1.2, .16, 2); w = .74; k.box((0, 0, 1.2), (w, w, 2.1), m.castle); [quoins(k, m, a * w / 2, b * w / 2, .16, 2.2, .1) for a, b in ((1, -1), (-1, -1), (1, 1))]; [k.box((0, 0, z), (w + e, w + e, .05), m.carve, bevel=.008) for z, e in ((.9, .05), (1.55, .05), (2.27, .16), (2.33, .1))]; k.box((0, 0, 2.62), (.68, .68, .56), m.ashlar); k.box((0, 0, 2.92), (.86, .86, .05), m.carve, bevel=.008)
    for f in 'yx':
        at = (0, -w / 2, 0) if f == 'y' else (w / 2, 0, 0); c = P(f, at, 0, -.02, 2.62); k.cyl(c, .23, .03, m.chalk, sides=32, rot=(math.pi / 2, 0, 0) if f == 'y' else (0, math.pi / 2, 0)); ring(k, m.dark, P(f, at, 0, .01, 2.62), .215, .245, .04, f, 0, TAU, 24); [k.tube([P(f, at, math.sin(a) * .17, .015, 2.62 + math.cos(a) * .17), P(f, at, math.sin(a) * .2, .015, 2.62 + math.cos(a) * .2)], .006, m.black, sides=4, steps=1) for a in (TAU * i / 12 for i in range(12))]; k.tube([P(f, at, 0, .02, 2.62), P(f, at, .06, .02, 2.74)], .009, m.black, sides=4, steps=1); k.tube([P(f, at, 0, .025, 2.62), P(f, at, -.17, .025, 2.6)], .006, m.black, sides=4, steps=1); window(k, m, P(f, at, 0, 0, 1.86), .22, .4, f, arch=True, bars=(2, 6)); window(k, m, P(f, at, 0, 0, 1.2), .16, .3, f, arch=True, lit=f == 'x')
        [k.box(P(f, at, s * .3, -.05, 2.62), (.07, .07, .56), m.carve, bevel=.008) for s in (-1, 1)]
    door(k, m, (0, -w / 2, .16), .24, .4, 'y', arch=True); [k.cyl((a * .3, b * .3, 2.94), .035, .3, m.carve, sides=10) for a in (-1, 1) for b in (-1, 1)]; k.lathe([(.11, 3.0), (.1, 3.06), (.05, 3.16), (.02, 3.18)], m.lead, sides=16); k.box((0, 0, 3.26), (.8, .8, .04), m.carve, bevel=.008); q = [(-.42, -.42), (.42, -.42), (.42, .42), (-.42, .42)]; [k.shingles((0 + 0 * i, 0, 4.0), (.0001, 0, 0), (.0001, 0, 0), m.slate) for i in ()]; k.mesh([(x, y, 3.28) for x, y in q] + [(0, 0, 4.05)], [(i, (i + 1) % 4, 4) for i in range(4)], m.slates); k.tube([(0, 0, 4.0), (0, 0, 4.36)], .01, m.lead, sides=5, steps=1); k.box((.05, 0, 4.26), (.16, .008, .05), m.lead)


@model('bridge', foot=(5, 2), sheet='town')
def bridge(k):
    m = S(k); n = 3; [arch_wall(k, m, (-1.6 + i * 1.6, 0, -.1), 1.62, 1.0, 1.0, 1.22, .15, m.castle) for i in range(n)]
    for i in range(4): x = -2.4 + i * 1.6; [k.mesh([(x - .17, s * .5, -.1), (x + .17, s * .5, -.1), (x, s * .78, -.1), (x - .17, s * .5, .62), (x + .17, s * .5, .62), (x, s * .78, .62), (x, s * .52, .8)], [(0, 2, 5, 3), (2, 1, 4, 5), (3, 5, 6), (5, 4, 6), (0, 3, 4, 1)], m.ashlar) for s in (-1, 1)]
    k.box((0, 0, .93), (4.9, 1.06, .08), m.cobble); [k.masonry((-2.45, y, .95), (4.9, 0, 0), .2, .1, m.castle, stone=(.16, .08), var=.09) or k.box((0, y, 1.17), (4.92, .14, .04), m.slab, bevel=.008) for y in (-.5, .5)]; [k.tube([(x, -.5, 1.18), (x, -.5, 1.5)], .012, m.iron, sides=5, steps=1) or lantern(k, m, (x, -.5, 1.55)) for x in (-1.6, 0, 1.6)]


def simple(name, **kw): return model(name, foot=(1, 1), sheet='start', **kw)


@simple('lamp')
def lamp(k): m = S(k); k.lathe([(.055, 0), (.05, .04), (.028, .1), (.02, .16), (.014, .2), (.012, .72), (.02, .75), (.012, .78)], m.iron, sides=10); k.tube([(-.08, 0, .74), (.08, 0, .74)], .006, m.iron, sides=5, steps=1); lantern(k, m, (0, 0, .84), 1.5); tufts(k, m, [(.04, .02), (-.05, -.02)])


@simple('pole')
def pole(k): m = S(k); k.tube([(0, 0, 0), (.01, 0, .7), (0, 0, 1.45)], [.034, .028, .022], m.wood, sides=9); [k.box((0, 0, z), (.5, .03, .03), m.woodx, bevel=.003) for z in (1.36, 1.2)]; [k.lathe([(.008, 0), (.016, .012), (.012, .03), (.016, .04), (0, .05)], m.white, at=(x, 0, z + .015), sides=8) for z in (1.36, 1.2) for x in (-.22, -.12, .12, .22)]; [k.box((.03, 0, .3 + i * .12), (.05, .01, .01), m.iron) for i in range(6)]; tufts(k, m, [(.03, .02), (-.04, -.03)])


@simple('sign')
def sign(k):
    m = S(k); k.box((0, 0, .32), (.03, .03, .64), m.oak, bevel=.004)
    for z, a, s in ((.56, .5, 1), (.45, -.7, -1), (.34, 2.0, 1)): J = k.empty((0, 0, z), rot=(0, 0, a)); k.mesh([(0, -.012, -.04), (s * .26, -.012, -.04), (s * .31, -.012, 0), (s * .26, -.012, .04), (0, -.012, .04), (0, -.03, -.04), (s * .26, -.03, -.04), (s * .31, -.03, 0), (s * .26, -.03, .04), (0, -.03, .04)], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4)], m.pale, parent=J); [k.box((s * (.06 + i * .04), -.033, 0), (.022, .003, .03), m.dark, parent=J) for i in range(4)]
    tufts(k, m, [(.03, .02), (-.03, -.03), (.05, -.02)])


@simple('well')
def well(k):
    m = S(k); n = 14
    for r in range(4): [k.box((math.cos(a) * .22, math.sin(a) * .22, .04 + r * .065), (.075, .1, .06), m.rubble, rot=(0, 0, a), bevel=.01, rough=.006, var=.1) for a in (TAU * (i + .5 * (r % 2)) / n for i in range(n))]
    k.cyl((0, 0, .1), .2, .02, m.black, sides=20); [k.box((s * .24, 0, .42), (.035, .035, .7), m.oak, bevel=.004) for s in (-1, 1)]; k.tube([(-.26, 0, .58), (.32, 0, .58)], .022, m.wood, sides=8, steps=1); k.tube([(.32, 0, .58), (.32, 0, .49), (.38, 0, .49)], .008, m.iron, sides=5, steps=1); [k.lathe([(.026, 0), (.026, .008)], m.rope, at=(-.05 + i * .012, 0, .58), rot=(0, math.pi / 2, 0), sides=10) for i in range(8)]; k.tube([(0, -.024, .58), (0, -.024, .36)], .005, m.rope, sides=4, steps=1); k.lathe([(.035, 0), (.045, .07)], m.wood, at=(0, -.024, .28), sides=12); gable(k, m, (0, 0, .74), .56, .3, .16, over=.05, along='x', tile=(.045, .06), mat=m.clay, end=m.oak); tufts(k, m, [(math.cos(a) * .3, math.sin(a) * .3) for a in (TAU * i / 16 for i in range(16))]); flags(k, m, [(math.cos(a) * .38, math.sin(a) * .38) for a in (TAU * i / 9 for i in range(9))], .13)


@model('fountain', foot=(2, 2), sheet='town')
def fountain(k):
    m = S(k); [k.cyl((0, 0, i * .05), .92 - i * .09, .05, m.slab, sides=40, bevel=.008) for i in range(2)]; k.lathe([(.7, .1), (.72, .28), (.76, .32), (.7, .34), (.64, .3), (.63, .16)], m.carve, sides=48); k.cyl((0, 0, .24), .66, .015, m.water, sides=40); k.lathe([(.14, .2), (.1, .34), (.075, .5), (.1, .58)], m.carve, sides=16); k.lathe([(.08, .56), (.34, .68), (.37, .73), (.33, .72), (.06, .66)], m.carve, sides=36); k.lathe([(.06, .66), (.045, .84), (.06, .9), (.18, .98), (.2, 1.01), (.03, .97)], m.carve, sides=24); from monuments import figure; figure(k, m.carve, (0, 0, .98), .42); [k.ball((math.cos(a) * .36, math.sin(a) * .36, .7), .03, m.carve, detail=2) for a in (TAU * i / 8 for i in range(8))]; [k.box((math.cos(a) * .73, math.sin(a) * .73, .2), (.03, .14, .14), m.carve, rot=(0, 0, a), bevel=.006) for a in (TAU * i / 12 for i in range(12))]


@model('statue', foot=(1, 1), sheet='town')
def statue(k):
    """Ada Lovelace, holding the notes that were the first program."""
    m = S(k); b = k.mat('bronze', .2, photo='rusty_metal_02', scale=1.5, amount=.8, bump=.2, spec=.35); [k.box((0, 0, .04 + i * .08), (.56 - i * .1, .56 - i * .1, .08), m.slab, bevel=.008) for i in range(2)]; k.box((0, 0, .38), (.32, .32, .46), m.marble, taper=.94, bevel=.006); k.box((0, 0, .62), (.38, .38, .04), m.carve, bevel=.006); k.box((0, -.165, .4), (.2, .01, .12), b); k.lathe([(.16, .64), (.145, .78), (.06, .98), (.075, 1.08), (.03, 1.15)], b, sides=24, folds=11, fold=.12); k.ball((0, -.005, 1.21), (.036, .04, .05), b, detail=3); k.ball((0, .03, 1.24), (.038, .036, .036), b, detail=2); [k.tube([(q * .07, 0, 1.08), (q * .1, -.04, .97), (q * .02, -.1, .97)], .02, b, sides=7) for q in (-1, 1)]; k.box((0, -.12, 1.0), (.1, .012, .07), m.pale, rot=(-.6, 0, 0))


@simple('bench')
def bench(k): m = S(k); [k.box((0, -.05 + i * .035, .14), (.46, .026, .012), m.woodx, bevel=.002, var=.06) for i in range(4)]; [k.box((0, .085, .19 + i * .035), (.46, .012, .026), m.woodx, rot=(-.15, 0, 0), var=.06) for i in range(3)]; [k.tube([(s * .19, -.07, 0), (s * .19, -.06, .13), (s * .19, .07, .13), (s * .19, .1, .28)], .01, m.iron, sides=5) or k.tube([(s * .19, .06, .13), (s * .19, .09, 0)], .01, m.iron, sides=5, steps=1) for s in (-1, 1)]


@model('pylon', foot=(1, 1), res=.9, sheet='city')
def pylon(k):
    m = S(k); H = 3.2; W = lambda z: .34 * (1 - z / H) ** 1.1 + .04; c = lambda i, z: Vector(((-1, 1, 1, -1)[i] * W(z), (-1, -1, 1, 1)[i] * W(z), z)); n = 11; Z = [H * (1 - (1 - i / n) ** 1.3) for i in range(n + 1)]
    for j in range(n):
        for i in range(4): a, b = Z[j], Z[j + 1]; k.tube([c(i, a), c(i, b)], .014, m.steel, sides=4, steps=1); k.tube([c(i, a), c((i + 1) % 4, b)], .007, m.steel, sides=4, steps=1); k.tube([c((i + 1) % 4, a), c(i, b)], .007, m.steel, sides=4, steps=1); k.tube([c(i, b), c((i + 1) % 4, b)], .007, m.steel, sides=4, steps=1)
    for z, w in ((2.1, .75), (2.5, .62), (2.9, .5)): [k.tube([(0, 0, z + .14), (s * w, 0, z), (0, 0, z - .02)], .01, m.steel, sides=4, steps=1) or k.lathe([(.012, 0), (.02, -.03), (.012, -.05), (.02, -.08), (.012, -.12)], m.white, at=(s * w, 0, z), sides=8) for s in (-1, 1)]
    [k.box((x, y, .04), (.12, .12, .1), m.concrete, bevel=.01) for x in (-.36, .36) for y in (-.36, .36)]


@model('turbine', foot=(1, 1), res=.8, sheet='city')
def turbine(k): m = S(k); k.lathe([(.11, 0), (.09, .6), (.05, 3.4)], m.white, sides=18); k.box((0, .03, 3.46), (.13, .34, .13), m.white, bevel=.03); k.cyl((0, 0, 0), .2, .05, m.concrete, sides=20); k.box((0, -.115, .16), (.07, .02, .16), m.dark); tufts(k, m, [(math.cos(a) * .22, math.sin(a) * .22) for a in (TAU * i / 14 for i in range(14))])


@model('rotor', foot=(1, 1), frames=12, res=.8, sheet='city', shadow=False)
def rotor(k):
    m = S(k); J = k.empty((0, -.2, 0)); k.ball((0, 0, 0), (.06, .09, .06), m.white, detail=3, parent=J)
    for q in range(3): a = TAU * q / 3; d, s = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); W = lambda t: .075 * (1 - t) ** .7 * min(1, t * 9 + .35) + .008; V = [d * (.04 + 1.45 * t) + s * W(t) * e + Vector((0, .02 * (1 - t) * (e > 0), 0)) for t in [i / 12 for i in range(13)] for e in (-.35, 1)]; k.mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)], m.white, parent=J)
    def pose(f): J.rotation_euler = (0, TAU / 3 * f / 12, 0)
    return pose


@model('barn', foot=(2, 2), sheet='town')
def barn(k): m = S(k); w, d, h = 1.2, 1.4, .75; k.box((0, 0, h / 2 + .06), (w, d, h), m.wood); [k.box((-w / 2 + (i + .5) * w / 13, -d / 2 - .008, h / 2 + .06), (w / 13 - .008, .02, h), m.wood, var=.09) for i in range(13)]; [k.box((w / 2 + .008, -d / 2 + (i + .5) * d / 15, h / 2 + .06), (.02, d / 15 - .008, h), m.wood, var=.09) for i in range(15)]; k.masonry((-w / 2, -d / 2 - .02, 0), (w, 0, 0), .1, .05, m.rubble, stone=(.13, .06)); k.masonry((w / 2 + .02, -d / 2, 0), (0, d, 0), .1, .05, m.rubble, stone=(.13, .06)); gable(k, m, (0, 0, h + .06), w, d, .6, along='y', end=m.wood, mat=m.slate, tile=(.07, .1)); [k.box((s * .16, -d / 2 - .025, .36), (.3, .02, .56), m.oak) or k.tube([(s * .16 - .13, -d / 2 - .04, .1), (s * .16 + .13, -d / 2 - .04, .62)], .014, m.white, sides=4, steps=1) or k.tube([(s * .16 + .13, -d / 2 - .04, .1), (s * .16 - .13, -d / 2 - .04, .62)], .014, m.white, sides=4, steps=1) or [k.box((s * .16, -d / 2 - .04, z), (.3, .014, .025), m.white) for z in (.1, .62)] for s in (-1, 1)]; k.box((0, -d / 2 - .012, 1.0), (.22, .02, .2), m.black); k.leaves((0, -d / 2 - .02, .94), (.1, .05, .05), 90, .05, m.dry, vary=.3); [k.lathe([(.12, 0), (.125, .22)], m.dry, at=(.82, -.4 + i * .28, .13), rot=(math.pi / 2, 0, 0), sides=18) for i in range(2)]; tufts(k, m, round_edge(k, w, d, 40))


@model('pier', foot=(2, 1), sheet='town')
def pier(k): m = S(k); [k.box((-.95 + i * .1, 0, .14), (.09, .6, .025), m.wood, var=.1, rot=(0, 0, k.rng.uniform(-.02, .02))) for i in range(20)]; [k.tube([(x, y, -.2), (x, y, .3)], .032, m.oak, sides=8, steps=1) or k.lathe([(.036, 0), (.036, .04)], m.rope, at=(x, y, .2), sides=8) for x in (-.9, -.3, .3, .9) for y in (-.31, .31)]; [k.box((0, y, .11), (2.0, .04, .05), m.oak) for y in (-.24, .24)]; crate(k, m, (.6, .1, .15), .13, .3); barrel(k, m, (.4, .15, .15)); [k.lathe([(.055, 0), (.065, .015), (.055, .03)], m.rope, at=(-.5, -.12, .15 + i * .02), sides=12) for i in range(3)]
