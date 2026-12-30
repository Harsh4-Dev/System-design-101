"""Renders 3D models to raw sprite passes, inside Blender, with no window.

  blender -b --factory-startup --python render_sprites.py -- --models models.py --out raw [--only house,oak]

(On a Microsoft Store install use blender-launcher.exe. Its console output is lost: read raw/render.log.)

models.py declares sprites with the kit (see example_models.py):

  @sprite('crate', size=(64, 72), pivot=(32, 52))
  def crate(k):
      oak = k.mat('oak', ramp=4, tex='wood', axis='x', bump=.6)
      for z in (.12, .36, .6): k.box((0, 0, z), (.8, .8, .22), oak, bevel=.02, var=.06)

Each frame is rendered at SS x the final size with flat emission materials, so NO light is baked in:
  data    R = palette ramp, G = height above the ground in art px (low byte), B = high bits + vote weight * 4
  normal  world normal with the texture's bumps in it, so grain and cracks answer to the game's lights
  extra   glow, gloss, thinness (light passing through leaves, paper, cloth)
  tone    texture + per-part variation + ambient occlusion, around 0.5
pack_sprites.py turns these into pixel art. Colour and light happen live, in the game's shader.
"""
import argparse, importlib.util, json, math, os, random, sys, time, traceback
import bpy, bmesh
from mathutils import Euler, Matrix, Vector, noise

SPRITES = []
TAU = math.tau


def sprite(name, size, pivot, dirs=1, frames=1, fps=10):
    """size: art px. pivot: the art px where the model's origin (its feet) lands. dirs: turns of the model, 0 facing the
    viewer, then clockwise seen from above. The function may return pose(t), t in 0..1, called before each frame."""
    def add(fn):
        SPRITES.append(dict(name=name, size=size, pivot=pivot, dirs=dirs, frames=frames, fps=fps, build=fn)); return fn
    return add


class Nodes:
    """Shorthand for wiring shader nodes."""
    def __init__(self, tree): self.t, self.n, self.l = tree, tree.nodes, tree.links

    def put(self, sock, v):
        if isinstance(v, (int, float, tuple, list)): sock.default_value = v
        else: self.l.new(v, sock)

    def math(self, op, a, b=0.0, c=0.0):
        x = self.n.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b, c)): self.put(x.inputs[i], v)
        return x.outputs[0]

    def add(self, *v):
        r = v[0]
        for x in v[1:]: r = self.math('ADD', r, x)
        return r

    def mul(self, a, b): return self.math('MULTIPLY', a, b)
    def off(self, a, k): return self.mul(self.math('SUBTRACT', a, .5), k)      # centred on zero, times k
    def below(self, a, b): return self.math('LESS_THAN', a, b)

    def xyz(self, v):
        s = self.n.new('ShaderNodeSeparateXYZ'); self.l.new(v, s.inputs[0]); return s.outputs[0], s.outputs[1], s.outputs[2]

    def vec(self, a, b, c):
        x = self.n.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((a, b, c)): self.put(x.inputs[i], v)
        return x.outputs[0]

    def vmath(self, op, a, b=(0, 0, 0), c=(0, 0, 0)):
        x = self.n.new('ShaderNodeVectorMath'); x.operation = op
        for i, v in enumerate((a, b, c)): self.put(x.inputs[i], v)
        return x.outputs['Value' if op in ('LENGTH', 'DOT_PRODUCT') else 'Vector']

    def noise(self, v, scale, detail=3, warp=0.0):
        x = self.n.new('ShaderNodeTexNoise'); self.l.new(v, x.inputs['Vector'])
        x.inputs['Scale'].default_value, x.inputs['Detail'].default_value, x.inputs['Distortion'].default_value = scale, detail, warp
        return x.outputs[0]

    def cells(self, v, scale, feature='DISTANCE_TO_EDGE'):
        x = self.n.new('ShaderNodeTexVoronoi'); x.feature = feature; self.l.new(v, x.inputs['Vector']); x.inputs['Scale'].default_value = scale
        return x.outputs['Distance']

    def switch(self, fac, a, b):
        """a where fac is 0, b where it is 1."""
        return self.math('ADD', self.mul(a, self.math('SUBTRACT', 1.0, fac)), self.mul(b, fac))


def texture(g, kind, v, axis, s):
    """(tone around 0, height 0..1) of a surface. Feature sizes suit about 48 art px per metre; `s` scales them.
    Keep features 2-4 art px wide: anything finer shrinks to noise."""
    along = lambda k, sc=1.0: g.vmath('MULTIPLY', v, tuple((k if a == axis.lower() else 1.0) * sc for a in 'xyz'))
    if kind == 'wood':                                    # long wavering grain, a few dark streaks, slow patches
        n = g.noise(along(.09), 7 * s, 3, .5); ring = g.math('SINE', g.mul(n, 34.0)); deep = g.below(g.noise(along(.05, 1.0), 13 * s, 2), .37)
        return g.add(g.mul(ring, .13), g.off(g.noise(v, 2.2 * s), .5), g.mul(deep, -.2)), g.add(g.mul(ring, .3), g.mul(deep, -.6))
    if kind == 'bark':                                    # deep furrows between raised plates
        r = g.math('ABSOLUTE', g.off(g.noise(along(.22), 6.5 * s, 3, .7), 2.0)); f = g.math('MINIMUM', g.mul(r, 2.6), 1.0)
        return g.add(g.mul(f, .5), -.34, g.off(g.noise(v, 9 * s), .4)), f
    if kind == 'stone':                                   # mottling, pits and the odd crack
        n = g.noise(v, 3.2 * s, 5); w = g.vmath('ADD', v, g.vec(g.mul(n, .5), g.mul(n, -.4), g.mul(n, .3))); c = g.below(g.cells(w, 1.5 * s), .028); pit = g.below(g.noise(v, 11 * s, 2), .36)
        return g.add(g.off(n, .95), g.off(g.noise(v, 12 * s), .3), g.mul(c, -.3), g.mul(pit, -.14)), g.add(n, g.mul(c, -.8), g.mul(pit, -.4))
    if kind == 'plaster':                                 # rain stains, trowel marks, hairline cracks
        n = g.noise(v, 1.5 * s, 4); drip = g.noise(along(.14), 5 * s, 3); c = g.mul(g.below(g.cells(g.vmath('ADD', v, g.vec(g.mul(n, .6), 0.0, g.mul(n, .5))), .9 * s), .012), g.math('GREATER_THAN', n, .5))
        return g.add(g.off(n, .42), g.off(drip, .3), g.off(g.noise(v, 10 * s), .16), g.mul(c, -.26)), g.add(g.mul(g.noise(v, 7 * s), .6), g.mul(c, -.8))
    if kind == 'cloth':                                   # soft creases that hang, over a fine weave
        x, y, z = g.xyz(v); fold = g.noise(along(.28), 4.5 * s, 2, .3); w = g.mul(g.math('SINE', g.mul(g.add(x, y), 70.0 * s)), g.math('SINE', g.mul(z, 70.0 * s)))
        return g.add(g.off(fold, .5), g.mul(w, .05)), fold
    if kind == 'hair':                                    # strands with glints
        n = g.noise(along(.12), 17 * s, 2, .25); return g.off(n, 1.0), n
    if kind == 'tile':                                    # fired clay: kiln clouds, streaks, chips
        n = g.noise(v, 3 * s, 4); chip = g.below(g.noise(v, 10 * s, 2), .33); return g.add(g.off(n, .55), g.off(g.noise(along(.2), 9 * s), .3), g.mul(chip, .14)), g.add(n, g.mul(chip, -.5))
    if kind == 'metal':                                   # hammered, with scratches
        n = g.cells(v, 9 * s, 'F1'); return g.add(g.off(n, .4), g.off(g.noise(along(.1), 22 * s), .3)), n
    if kind == 'leather':
        n = g.cells(v, 13 * s, 'F1'); return g.add(g.off(n, .4), g.off(g.noise(v, 2.5 * s), .5)), n
    if kind == 'moss':
        n = g.noise(v, 12 * s, 4); return g.off(n, 1.2), n
    if kind == 'skin':
        return g.off(g.noise(v, 5 * s), .12), 0.0
    raise ValueError(f'unknown texture {kind!r}')


class Kit:
    """Modelling helpers. Units are metres, z up, -y towards the viewer. Every part takes var= (random tone per part)."""

    def __init__(self, ppu, seed=1): self.ppu, self.rng, self.mats, self.root = ppu, random.Random(seed), {}, None

    # ------------------------------------------------------------ materials: a palette ramp and a surface, never a colour
    def mat(self, name, ramp, tone=.5, tex=None, amount=1.0, scale=1.0, axis='z', bump=.5, image=None, over=None, trim=None, grime=0.0,
            glow=0.0, gloss=0.0, thin=0.0, ao=.5, keep=1.0):
        """tex: wood bark stone plaster cloth hair tile metal leather moss skin; axis: the way its grain runs.
        image: a greyscale-readable picture used instead (box-projected, `scale` repeats per metre): CC0 scans, hand-painted strips.
        over: (ramp, cover 0..1, 'up'|'low'|'any') a second material growing over the first: moss, snow, rust, lichen.
        trim: (axis, from, to, ramp) in the part's own coordinates: hems, painted bands.   grime: darkening towards the ground.
        glow, gloss, thin: 0..1, read live by the shader.   keep: vote weight while shrinking; 2+ saves eyes, ropes, glazing bars."""
        if name in self.mats: return self.mats[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; g = Nodes(m.node_tree); n, l = g.n, g.l; n.clear()

        def shade(tag, col): e = n.new('ShaderNodeEmission'); e.name = tag; l.new(col, e.inputs['Color'])
        def attr(a, out): x = n.new('ShaderNodeAttribute'); x.attribute_name = a; return x.outputs[out]
        out = n.new('ShaderNodeOutputMaterial'); out.name = 'OUT'
        geo = n.new('ShaderNodeNewGeometry'); _, _, wz = g.xyz(geo.outputs['Position']); _, _, nz = g.xyz(geo.outputs['Normal'])
        obj = n.new('ShaderNodeTexCoord').outputs['Object']; rnd = n.new('ShaderNodeObjectInfo').outputs['Random']
        v = g.vmath('ADD', obj, g.vec(g.mul(rnd, 31.0), g.mul(rnd, 17.0), g.mul(rnd, 47.0)))          # no two parts share a pattern

        tone_, high = 0.0, 0.0
        if image:
            im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(image, check_existing=True); im.image.colorspace_settings.name = 'Non-Color'
            im.projection, im.projection_blend = 'BOX', .2; l.new(g.vmath('MULTIPLY', v, (scale,) * 3), im.inputs['Vector'])
            bw = n.new('ShaderNodeRGBToBW'); l.new(im.outputs['Color'], bw.inputs[0]); high = bw.outputs[0]; tone_ = g.off(high, 1.0)
        elif tex: tone_, high = texture(g, tex, v, axis, scale)

        r = float(ramp)
        if trim: a, lo, hi, r2 = trim; c = g.xyz(obj)['xyz'.index(a)]; r = g.switch(g.mul(g.math('GREATER_THAN', c, lo), g.below(c, hi)), r, float(r2))
        if over:
            r2, cover, where = over; mask = g.add(g.mul(g.noise(geo.outputs['Position'], 1.3, 2), .55), g.mul(g.noise(geo.outputs['Position'], 5.5, 4), .45))   # patches with ragged edges
            lean = g.mul(nz, .3) if where == 'up' else g.mul(g.math('MAXIMUM', g.math('SUBTRACT', 1.0, g.mul(wz, 1.6)), 0.0), .4) if where == 'low' else 0.0
            grown = g.math('GREATER_THAN', g.add(mask, lean), (.92 if where == 'up' else .84 if where == 'low' else .68) - cover * .38)
            r = g.switch(grown, r, float(r2)); fuzz = g.noise(v, 13, 3)
            tone_ = g.switch(grown, tone_, g.add(g.off(fuzz, 1.1), .06)); high = g.switch(grown, high, g.add(fuzz, .5))
        px = g.math('FLOOR', g.add(g.mul(g.math('MAXIMUM', wz, 0.0), self.ppu), .5)); hi_ = g.math('FLOOR', g.math('DIVIDE', px, 256.0))
        lo_ = g.math('SUBTRACT', px, g.mul(hi_, 256.0))
        shade('data', g.vec(g.math('DIVIDE', r, 255.0), g.math('DIVIDE', lo_, 255.0), g.math('DIVIDE', g.add(hi_, 4.0 * round(min(keep, 6) * 10)), 255.0)))
        shade('extra', g.vec(float(glow), float(gloss), float(thin)))

        # normals: with a 'nrm' attribute (foliage) a mesh is lit as the soft mass it stands for, not leaf by leaf
        face = geo.outputs['Normal']
        if (tex or image) and bump:
            b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = min(1.0, bump); b.inputs['Distance'].default_value = .035
            g.put(b.inputs['Height'], high); face = b.outputs[0]
        soft = attr('nrm', 'Vector'); tr = n.new('ShaderNodeVectorTransform'); tr.vector_type = 'NORMAL'; tr.convert_from, tr.convert_to = 'OBJECT', 'WORLD'; l.new(soft, tr.inputs[0])
        has = g.math('GREATER_THAN', g.vmath('LENGTH', soft), .01); mix = n.new('ShaderNodeMix'); mix.data_type = 'VECTOR'
        sock = {s.identifier: s for s in list(mix.inputs) + list(mix.outputs)}              # by identifier: names repeat for every data type
        l.new(has, sock['Factor_Float']); l.new(face, sock['A_Vector']); l.new(tr.outputs[0], sock['B_Vector'])
        shade('normal', g.vmath('MULTIPLY_ADD', sock['Result_Vector'], (.5, .5, .5), (.5, .5, .5)))

        t = g.add(g.mul(tone_, amount) if not isinstance(tone_, float) else tone_, tone, attr('var', 'Fac'))
        if grime: t = g.math('SUBTRACT', t, g.mul(g.math('MAXIMUM', g.math('SUBTRACT', 1.0, g.mul(wz, 1.3)), 0.0), g.mul(g.add(g.noise(geo.outputs['Position'], 3.0), .3), grime)))
        if ao:
            a = n.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = .45; a.samples = 8
            t = g.math('SUBTRACT', t, g.mul(g.math('SUBTRACT', 1.0, a.outputs['AO']), ao))
        t = g.math('MINIMUM', g.math('MAXIMUM', t, 0.0), 1.0); shade('tone', g.vec(t, t, t))
        self.mats[name] = m
        return m

    # ------------------------------------------------------------ meshes
    def _finish(self, me, mat, at, rot, parent, smooth, var):
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if var and 'var' not in me.attributes:
            t = self.rng.uniform(-var, var); me.attributes.new('var', 'FLOAT', 'POINT').data.foreach_set('value', [t] * len(me.vertices))
        me.materials.append(mat); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.parent = at, Euler(rot), parent or self.root
        return o

    def _bm(self, bm, mat, at, rot, parent, smooth=False, var=0.0):
        me = bpy.data.meshes.new('part'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        return self._finish(me, mat, at, rot, parent, smooth, var)

    def empty(self, at=(0, 0, 0), parent=None, rot=(0, 0, 0)):
        """A joint: parent limbs to it and turn it in pose()."""
        o = bpy.data.objects.new('joint', None); bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.parent = at, Euler(rot), parent or self.root
        return o

    def box(self, at, size, mat, rot=(0, 0, 0), bevel=0.0, taper=1.0, parent=None, var=0.0, rough=0.0):
        """bevel catches light along edges: use it on nearly everything. rough: random push of the corners, metres."""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); j = lambda: self.rng.uniform(-rough, rough)
        for v in bm.verts:
            k = taper if v.co.z > 0 else 1.0; v.co = Vector((v.co.x * size[0] * k + j(), v.co.y * size[1] * k + j(), v.co.z * size[2] + j()))
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.6)
        return self._bm(bm, mat, at, rot, parent, var=var)

    def cyl(self, at, r, h, mat, r2=None, sides=16, rot=(0, 0, 0), bevel=0.0, parent=None, var=0.0):
        """at: the centre of the base when upright."""
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r if r2 is None else r2, depth=h)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4], offset=bevel, segments=2, affect='EDGES')
        return self._bm(bm, mat, at, rot, parent, var=var, smooth=False)

    def ball(self, at, r, mat, lumps=0.0, lump_scale=1.5, detail=4, rot=(0, 0, 0), parent=None, var=0.0):
        """r: a radius or three. lumps: displacement; under .2 a body, over .4 a boulder."""
        r = Vector((r, r, r) if isinstance(r, (int, float)) else r); s = Vector([self.rng.uniform(0, 99) for _ in range(3)])
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
        for v in bm.verts:
            k = 1 + (noise.fractal(v.co * lump_scale + s, 1, 2, 3) * lumps if lumps else 0); v.co = Vector((v.co.x * r.x, v.co.y * r.y, v.co.z * r.z)) * k
        return self._bm(bm, mat, at, rot, parent, smooth=True, var=var)

    def rock(self, at, r, mat, cuts=14, rot=(0, 0, 0), parent=None, var=0.0):
        """Planes hewn off a sphere: real facets, which hold light far better than a noisy ball."""
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); planes = []
        for _ in range(cuts):
            d = Vector([self.rng.gauss(0, 1) for _ in range(3)]).normalized(); planes.append((d, self.rng.uniform(.62, .92)))
        for v in bm.verts:
            for d, h in planes:
                over = v.co.dot(d) - h
                if over > 0: v.co -= d * over
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        return self._bm(bm, mat, at, rot, parent, var=var)

    def mesh(self, verts, faces, mat, at=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=False, var=0.0, tones=None):
        me = bpy.data.meshes.new('part'); me.from_pydata([tuple(v) for v in verts], [], faces)
        if tones: me.attributes.new('var', 'FLOAT', 'POINT').data.foreach_set('value', tones)
        me.update(); return self._finish(me, mat, at, rot, parent, smooth, var)

    def tube(self, pts, radii, mat, sides=12, flat=1.0, steps=5, parent=None, at=(0, 0, 0), var=0.0):
        """A smooth sweep through points: limbs, branches, hair locks, straps, ropes, scarves. flat < 1 squashes it."""
        P = [Vector(p) for p in pts]; R = list(radii) if hasattr(radii, '__len__') else [radii] * len(P); line, rad = [], []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for s in range(steps + (i == len(P) - 2)):
                t = s / steps; line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); rad.append(R[i] + (R[i + 1] - R[i]) * t)
        V, F = [], []; side = None
        for i, p in enumerate(line):
            d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
            side = d.orthogonal().normalized() if side is None else (side - d * side.dot(d)).normalized(); up = d.cross(side)
            for j in range(sides): a = TAU * j / sides; V.append(p + (side * math.cos(a) + up * math.sin(a) * flat) * rad[i])
        for i in range(len(line) - 1):
            for j in range(sides): a, b = i * sides + j, i * sides + (j + 1) % sides; F.append((a, b, b + sides, a + sides))
        F += [tuple(reversed(range(sides))), tuple(range(len(V) - sides, len(V)))]
        return self.mesh(V, F, mat, at, parent=parent, smooth=True, var=var)

    def lathe(self, prof, mat, sides=48, squash=1.0, folds=0, fold=0.0, phase=0.0, at=(0, 0, 0), rot=(0, 0, 0), parent=None, var=0.0):
        """Turns a profile [(radius, z), ...] round z: pots, barrels, hats, skirts. folds/fold: pleats that deepen towards the first point."""
        V, F = [], []; P = [Vector((r, z)) for r, z in prof]; line = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for s in range(4 + (i == len(P) - 2)): t = s / 4; line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        for i, p in enumerate(line):
            k = (1 - i / (len(line) - 1)) ** 1.4
            for j in range(sides):
                a = TAU * j / sides; r = max(p.x, 0) * (1 + (math.cos(folds * a + phase) + .45 * math.cos(folds * 1.7 * a + 1.3)) * fold * k if folds else 1); V.append((math.cos(a) * r, math.sin(a) * r * squash, p.y))
        for i in range(len(line) - 1):
            for j in range(sides): a, b = i * sides + j, i * sides + (j + 1) % sides; F.append((a, b, b + sides, a + sides))
        F += [tuple(reversed(range(sides))), tuple(range(len(V) - sides, len(V)))]
        return self.mesh(V, F, mat, at, rot, parent, smooth=True, var=var)

    def sheet(self, fn, mat, nu=20, nv=20, parent=None, at=(0, 0, 0)):
        """A cloth from fn(u, v) -> point: capes, banners, awnings, sails."""
        V = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; w = nu + 1
        return self.mesh(V, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)], mat, at, parent=parent, smooth=True)

    def shingles(self, corner, across, down, mat, tile=(.24, .3), lap=.62, arch=.035, thick=.035, var=.1, jitter=.012, stagger=True, parent=None, skip=None):
        """Real overlapping tiles on a slope. corner: its top-left point; across, down: its edges as vectors."""
        c, A, D = Vector(corner), Vector(across), Vector(down); a, d = A.normalized(), D.normalized(); up = a.cross(d); up = up if up.z > 0 else -up
        V, F, T = [], [], []; rows = round(D.length / (tile[1] * lap)); cols = round(A.length / tile[0]); w = A.length / cols; step = D.length / rows; rng = self.rng
        for r in range(rows):
            for q in range(cols + (stagger and r % 2)):
                x0 = (q - (.5 if stagger and r % 2 else 0)) * w; x1 = min(x0 + w, A.length); x0 = max(x0, 0)
                if x1 - x0 < .03 or (skip and skip((x0 + x1) / 2 / A.length, (r + .5) / rows)): continue
                y0, y1 = r * step, min(r * step + tile[1], D.length + .04); t = rng.gauss(0, var * .6); j = rng.uniform(-jitter, jitter); yj = rng.uniform(-jitter, jitter); b = len(V); n = 4
                for y, lift in ((y0, .004), (y1 + yj, thick + .012 + j), (y1 + yj, .002 + j)):
                    for i in range(n + 1): f = i / n; V.append(c + a * (x0 + .006 + (x1 - x0 - .012) * f) + d * y + up * (lift + arch * math.sin(math.pi * f))); T.append(t)
                for row in range(2):
                    for i in range(n): k = b + row * (n + 1) + i; F.append((k, k + n + 1, k + n + 2, k + 1))
        self.mesh([c - up * .05, c + A - up * .05, c + A + D - up * .05, c + D - up * .05, c, c + A, c + A + D, c + D], [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], mat, parent=parent)
        return self.mesh(V, F, mat, parent=parent, tones=T)

    def masonry(self, corner, along, height, depth, mat, stone=(.34, .2), mortar=.018, var=.1, rough=.012, bevel=.022, parent=None):
        """Courses of separate stones or bricks facing `along` x up."""
        c, A = Vector(corner), Vector(along); a = A.normalized(); L = A.length; z = 0; ang = math.atan2(a.y, a.x); r = 0
        while z < height - .03:
            h = min(stone[1] * self.rng.uniform(.85, 1.15), height - z); x = -stone[0] * .5 * (r % 2); r += 1
            if height - z - h < stone[1] * .4: h = height - z
            while x < L - .02:
                w = stone[0] * self.rng.uniform(.75, 1.3); x0, x1 = max(x, 0), min(x + w, L); x += w
                if x1 - x0 < .05: continue
                p = c + a * ((x0 + x1) / 2) + Vector((0, 0, z + h / 2))
                self.box(p, (x1 - x0 - mortar, depth + self.rng.uniform(0, .025), h - mortar), mat, rot=(0, 0, ang), bevel=min(bevel, h * .25), rough=rough, var=var, parent=parent)
            z += h

    def leaves(self, at, r, count, leaf, mat, spread=.2, vary=.2, droop=.25, heart=None, parent=None, under=-.6):
        """A leafy mass: many separate folded leaves round an ellipsoid, lit as one soft volume.
        r: three radii. leaf: length in metres; 4-6 art px reads as a leaf. heart: a darker solid core, so gaps show shade, not sky."""
        rng = self.rng; rad = Vector(r); V, F, N, T = [], [], [], []
        for i in range(count):
            z = 1 - 2 * (i + .5) / count; q = math.sqrt(1 - z * z); a = i * 2.399963
            d = Vector((math.cos(a) * q, math.sin(a) * q, z)); deep = rng.random() < .35       # a third sit deeper and darker, filling the gaps
            if d.z < under: continue
            c = Vector((d.x * rad.x, d.y * rad.y, d.z * rad.z)) * (rng.uniform(.7, .86) if deep else 1 + rng.uniform(-spread, spread * .5)); s = leaf * rng.uniform(.7, 1.25)
            tip = (d + Vector([rng.uniform(-.9, .9) for _ in range(3)]) - Vector((0, 0, droop))).normalized(); face = (d + Vector([rng.uniform(-.5, .5) for _ in range(3)])).normalized()
            side = tip.cross(face).normalized(); face = side.cross(tip); b = len(V); v = max(-.3, min(.34, rng.gauss(0, vary * .55))) - .16 * deep
            V += [c, c + tip * s * .45 + side * s * .3 + face * s * .06, c + tip * s, c + tip * s * .45 - side * s * .3 + face * s * .06, c + tip * s * .5 - face * s * .03]
            F += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]
            for k in (0, 1, -.4, -1, 0): N.append((d * .8 + face * .4 + side * k * .22).normalized())      # each half leans its own way: a visible midrib
            T += [v - .06, v + .05, v + .1, v - .05, v - .02]
        me = bpy.data.meshes.new('leaves'); me.from_pydata([tuple(v) for v in V], [], F)
        me.attributes.new('nrm', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', [x for v in N for x in v])
        me.attributes.new('var', 'FLOAT', 'POINT').data.foreach_set('value', T); o = self._finish(me, mat, at, (0, 0, 0), parent, False, 0)
        if heart: self.ball(at, rad * .66, heart, lumps=.3, parent=parent)
        return o


def setup():
    sc = bpy.context.scene; r = sc.render
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):                                    # 4.2-4.5 used the second name
        try: r.engine = e; break
        except TypeError: continue
    r.film_transparent = True; r.filter_size = .01; r.dither_intensity = 0              # no blur between px, no noise in the data
    r.resolution_percentage = 100; r.use_compositing = r.use_sequencer = False; s = r.image_settings
    if hasattr(s, 'media_type'): s.media_type = 'IMAGE'
    s.file_format, s.color_mode, s.color_depth, s.compression = 'PNG', 'RGBA', '8', 15
    w = sc.view_settings; w.view_transform, w.look, w.exposure, w.gamma = 'Raw', 'None', 0, 1    # numbers out = numbers in
    return sc


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--models', required=True); ap.add_argument('--out', required=True); ap.add_argument('--only', default='')
    ap.add_argument('--ppu', type=float, default=48, help='art px per metre'); ap.add_argument('--elev', type=float, default=40, help='camera degrees above the horizon; the game must use the same')
    ap.add_argument('--ss', type=int, default=6, help='supersampling per art px'); ap.add_argument('--dirs', default='', help='e.g. 0-3: some directions only, to share a long render between processes')
    ap.add_argument('--draft', action='store_true', help='first frame of four directions only, at ss 4: for judging a model')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); os.makedirs(a.out, exist_ok=True); only = {s for s in a.only.split(',') if s}; tag = ('-'.join(sorted(only)) or 'all') + (f'-d{a.dirs}' if a.dirs else ''); lines = []

    def say(s): lines.append(s); print(s, flush=True); open(os.path.join(a.out, f'render-{tag}.log'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')

    try:
        sys.modules['render_sprites'] = sys.modules[__name__]                            # so models.py can import from here
        spec = importlib.util.spec_from_file_location('models', a.models); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        e = math.radians(a.elev); up, look = Vector((0, math.sin(e), math.cos(e))), Vector((0, math.cos(e), -math.sin(e)))
        if only - {s['name'] for s in SPRITES}: raise SystemExit(f"no such sprite: {only - {s['name'] for s in SPRITES}}")
        for s in SPRITES:
            if only and s['name'] not in only: continue
            if a.draft: a.ss, s['frames'], s['dirs'] = 4, 1, min(s['dirs'], 4)
            t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = setup()
            k = Kit(a.ppu, seed=sum(map(ord, s['name']))); k.root = bpy.data.objects.new('root', None); sc.collection.objects.link(k.root)
            pose = s['build'](k); (w, h), (px, py) = s['size'], s['pivot']
            cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
            c = cam.data; c.type, c.sensor_fit, c.ortho_scale, c.clip_end = 'ORTHO', 'HORIZONTAL', w / a.ppu, 400
            cam.rotation_euler = (math.pi / 2 - e, 0, 0); cam.location = Vector(((w / 2 - px) / a.ppu, 0, 0)) + up * ((py - h / 2) / a.ppu) - look * 200
            sc.render.resolution_x, sc.render.resolution_y = w * a.ss, h * a.ss
            turns = [int(x) for x in a.dirs.split('-')] if a.dirs else [0, s['dirs'] - 1]
            for d in range(turns[0], min(turns[-1], s['dirs'] - 1) + 1):
                k.root.rotation_euler.z = -d * TAU / s['dirs']
                for f in range(s['frames']):
                    if callable(pose): pose(f / s['frames'])
                    for p, spl in (('data', 1), ('normal', 1), ('extra', 1), ('tone', 24 if s['dirs'] * s['frames'] < 9 else 12)):
                        for m in k.mats.values(): t = m.node_tree; t.links.new(t.nodes[p].outputs[0], t.nodes['OUT'].inputs['Surface'])
                        sc.eevee.taa_render_samples = spl; sc.render.filepath = os.path.join(a.out, f"{s['name']}_{d}_{f}_{p}.png"); bpy.ops.render.render(write_still=True)
            json.dump(dict(ppu=a.ppu, elev=a.elev, ss=a.ss, size=[w, h], pivot=[px, py], dirs=s['dirs'], frames=s['frames'], fps=s['fps']), open(os.path.join(a.out, s['name'] + '.json'), 'w'))
            say(f"{s['name']}: {s['dirs']}x{s['frames']} in {time.time() - t0:.1f}s")
        say('OK')
    except BaseException: say('FAILED\n' + traceback.format_exc()); sys.exit(1)


if __name__ == '__main__': main()
