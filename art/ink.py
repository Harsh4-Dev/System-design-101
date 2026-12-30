"""Renders every model of the game to raw passes, inside Blender, with no window.

  bash art/run.sh <out folder> [--only cottage,taj] [--res 2] [--spp 48] [--files town,people] [--part 1/3]

Surfaces are photo-scanned materials (art/textures, CC0) read as light and dark, because the world is ink on paper. Each
model gives: sunl / sunr (sunlight from the left and from the right, path traced, real cast shadows) and data (16 bit:
which part, how deep, does it glow) from which pack.py draws the pen lines. Isometric 2:1; one unit is one tile, about
five metres, 128 px wide on screen at zoom 1.
"""
import argparse, json, math, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Euler, Vector
from kit import Kit, Nodes, texture

ELEV, TURN, PX, TEX = math.radians(30), math.radians(45), 128 / math.sqrt(2), os.path.join(HERE, 'textures')
MEANS, MODELS, TAU = json.load(open(os.path.join(TEX, 'means.json'))), {}, math.tau


def model(name, foot=(1, 1), frames=1, dirs=1, res=1.0, view=None, shadow=True, sheet='town', persp=None, gain=1.0):
    """foot: tiles covered. frames: a loop. dirs: turned views. res: extra resolution. view: (elev, turn) in degrees.
    persp: (camera position, target, lens mm, w, h) for a painted scene instead of a sprite. sheet: which download it ships in."""
    def add(fn): MODELS[name] = dict(name=name, foot=foot, frames=frames, dirs=dirs, res=res, view=view, shadow=shadow, sheet=sheet, persp=persp, gain=gain, build=fn); return fn
    return add


class Ink(Kit):
    def mat(self, name, tone=.8, photo=None, scale=1.0, amount=.8, bump=.6, tex=None, axis='z', glow=0.0, spec=0.0, soft=False, over=None, grime=0.0, turn=0.0, uv=False, cut=1.0):
        """tone: how light it is, 0 ink to 1 paper. photo: a scan from art/textures, `scale` repeats per tile, `amount` of its own light and
        dark kept, `bump` of its relief. over: (photo, cover, 'up'|'low'|'any') a second scan growing over the first: moss, dirt, snow.
        grime: darker towards the ground. soft: painted, never outlined (leaves, cloth folds). turn: degrees, for grain along another axis."""
        if name in self.mats: return self.mats[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; g = Nodes(m.node_tree); n, l = g.n, g.l; n.clear()
        out = n.new('ShaderNodeOutputMaterial'); out.name = 'OUT'; tc = n.new('ShaderNodeTexCoord'); obj = tc.outputs['UV' if uv else 'Object']
        rnd = n.new('ShaderNodeObjectInfo').outputs['Random']; geo = n.new('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; _, _, nz = g.xyz(geo.outputs['Normal']); _, _, wz = g.xyz(pos)
        v = obj if uv else g.vmath('ADD', obj, g.vec(g.mul(rnd, 31.0), g.mul(rnd, 17.0), g.mul(rnd, 47.0)))
        if turn: mp = n.new('ShaderNodeMapping'); l.new(v, mp.inputs[0]); mp.inputs['Rotation'].default_value = (math.radians(turn), 0, math.radians(turn)); v = mp.outputs[0]
        var = n.new('ShaderNodeAttribute'); var.attribute_name = 'var'
        b = n.new('ShaderNodeBsdfPrincipled'); b.name = 'lit'; b.inputs['Roughness'].default_value = .3 if spec else .92; b.inputs['Specular IOR Level'].default_value = spec

        def scan(file, k, at):
            def im(kind):
                x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(TEX, f'{file}_{kind}.jpg'), check_existing=True); x.image.colorspace_settings.name = 'sRGB' if kind == 'diff' else 'Non-Color'
                if not uv: x.projection, x.projection_blend = 'BOX', .25
                l.new(g.vmath('MULTIPLY', at, (k,) * 3), x.inputs['Vector']); w = n.new('ShaderNodeRGBToBW'); l.new(x.outputs['Color'], w.inputs[0]); return w.outputs[0]
            mean = MEANS[file][0]; return g.math('DIVIDE', im('diff'), mean), (im('disp') if os.path.exists(os.path.join(TEX, f'{file}_disp.jpg')) else im('diff'))
        rel, high = 1.0, None
        if photo: rel, high = scan(photo, scale, v)
        elif tex: tt, high = texture(g, tex, v, axis, scale); rel = g.add(1.0, tt)
        base = g.add(float(tone), var.outputs['Fac'])
        def shade(b_, r_, a_): return g.mul(b_, g.add(1.0 - a_, g.mul(r_, a_))) if not isinstance(r_, float) else b_
        t = shade(base, rel, amount)
        if over:
            f2, cover, where = over; r2, h2 = scan(f2, scale * 1.3, pos if not uv else v); lean = g.mul(nz, .35) if where == 'up' else g.mul(g.math('MAXIMUM', g.math('SUBTRACT', 1.0, g.mul(wz, 1.4)), 0.0), .5) if where == 'low' else 0.0
            mask = g.add(g.mul(g.noise(pos, 1.7, 3), .6), g.mul(g.noise(pos, 8.0, 4), .4), lean); lo = (.95 if where == 'up' else .9 if where == 'low' else .7) - cover * .4
            f = g.math('MINIMUM', g.math('MAXIMUM', g.mul(g.math('SUBTRACT', mask, lo), 9.0), 0.0), 1.0); t = g.switch(f, t, shade(MEANS[f2][0] * 2.2, r2, .9))
            if high is not None: high = g.switch(f, high, g.add(h2, .35))
        if grime: t = g.mul(t, g.math('SUBTRACT', 1.0, g.mul(g.math('MAXIMUM', g.math('SUBTRACT', 1.0, g.mul(wz, 2.2)), 0.0), g.mul(g.add(g.noise(pos, 5.0, 4), .25), grime))))
        if high is not None and bump:
            bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = min(1.0, bump); bp.inputs['Distance'].default_value = .03 / max(scale, .35); g.put(bp.inputs['Height'], high); l.new(bp.outputs[0], b.inputs['Normal'])
        t = g.math('MINIMUM', g.math('MAXIMUM', t, .004), .95); l.new(g.vec(t, t, t), b.inputs['Base Color'])
        if glow: b.inputs['Emission Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = glow * .55
        # which part, how deep, and what kind: .25 painted without lines, .5 to 1 glows
        part = g.math('FRACT', g.add(rnd, g.mul(var.outputs['Fac'], 7.31))); cam = n.new('ShaderNodeCameraData').outputs['View Z Depth']
        e = n.new('ShaderNodeEmission'); e.name = 'data'; l.new(g.vec(part, g.math('DIVIDE', g.math('SUBTRACT', cam, self.near), self.deep), .5 + .5 * glow if glow else .25 if soft else 0.0), e.inputs['Color'])
        nr = n.new('ShaderNodeEmission'); nr.name = 'nrm_'; l.new(g.vmath('MULTIPLY_ADD', geo.outputs['Normal'], (.5, .5, .5), (.5, .5, .5)), nr.inputs['Color'])
        e.name = 'data_'; z = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], z.inputs[0]); under = g.math('LESS_THAN', z.outputs[2], -.004 if self.flat else -99); clear = n.new('ShaderNodeBsdfTransparent')  # what is below the ground is not drawn
        for q, nm in ((e, 'data'), (nr, 'nrm')): mx = n.new('ShaderNodeMixShader'); mx.name = nm; l.new(under, mx.inputs[0]); l.new(q.outputs[0], mx.inputs[1]); l.new(clear.outputs[0], mx.inputs[2])
        self.mats[name] = m; return m
    near, deep, flat = 60.0, 80.0, True

    def mark(self, name, at): self.marks = getattr(self, 'marks', []) + [(name, Vector(at))]

    def use(self, which):
        for m in self.mats.values(): t = m.node_tree; t.links.new(t.nodes[which].outputs[0], t.nodes['OUT'].inputs['Surface'])


def corners(root):
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and not o.get('ground') and not o.hide_render:
            for c in o.bound_box: yield o.matrix_world @ Vector(c)


def gpu(cy, say):
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP'):
            try: p.compute_device_type = kind; p.get_devices()
            except TypeError: continue
            if any(d.type == kind for d in p.devices):
                for d in p.devices: d.use = d.type == kind
                cy.device = 'GPU'; return
    except Exception as e: say(f'no GPU: {e}')


def render(spec, out, res, spp, say):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render
    r.engine = 'CYCLES'; cy = sc.cycles; cy.use_denoising = True; cy.max_bounces = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; gpu(cy, say)
    s = r.image_settings
    if hasattr(s, 'media_type'): s.media_type = 'IMAGE'
    r.use_compositing = r.use_sequencer = False; r.dither_intensity = 0; r.use_persistent_data = True; sc.view_settings.look = 'None'; r.resolution_percentage = 100
    k = Ink(48, seed=sum(ord(c) * (i + 1) for i, c in enumerate(spec['name']))); k.root = bpy.data.objects.new('root', None); sc.collection.objects.link(k.root)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; c = cam.data; pers = spec['persp']
    if pers: k.near, k.deep, k.flat = 0.0, 60.0, False
    pose = spec['build'](k); white = k.mat('ground', tone=.93); ground = k.box((0, 0, -.05), (90, 90, .1), white); ground['ground'] = True; ground.hide_render = not spec['shadow']
    elev, turn = (math.radians(a) for a in spec['view']) if spec['view'] else (ELEV, TURN); D, F = spec['dirs'], spec['frames']
    def setpose(d, f):
        k.root.rotation_euler[2] = TAU * d / D
        if callable(pose): pose(f)
    if pers:
        at, to, lens, W, H = pers; W, H = int(W * res), int(H * res); c.lens, c.clip_end, c.clip_start = lens, 400, .05; cam.location = at; cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); x0 = y1 = 0; ppu = 1
        right = up = Vector((0, 0, 0))
    else:
        eul = Euler((math.pi / 2 - elev, 0, turn)); right, up, look = (eul.to_matrix() @ Vector(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, -1))); pts = []
        for d in range(D):
            for f in range(F): setpose(d, f); pts += list(corners(k.root))
        if spec['shadow']: pts += [Vector((p.x + dx * p.z * .93, p.y + dy * p.z * .93, 0)) for p in pts for dx, dy in ((.6, .8), (-.8, -.6))]
        xs, ys = [p.dot(right) for p in pts], [p.dot(up) for p in pts]; pad = .05; x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
        ppu = PX * res * spec['res']; W, H = math.ceil((x1 - x0) * ppu / 2) * 2, math.ceil((y1 - y0) * ppu / 2) * 2
        c.type, c.sensor_fit, c.ortho_scale, c.clip_end = 'ORTHO', 'HORIZONTAL', W / ppu, 400; cam.rotation_euler = eul; cam.location = right * (x0 + W / ppu / 2) + up * (y1 - H / ppu / 2) - look * 100
    r.resolution_x, r.resolution_y = W, H
    world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True; bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.angle = math.radians(1.6)
    def light(way, power, sky):
        sun.hide_render = power == 0; sun.data.energy = power * spec['gain']
        if way: sun.rotation_euler = Vector(way).to_track_quat('-Z', 'Y').to_euler()
        bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = sky * spec['gain']
    for d in range(D):
        for f in range(F):
            setpose(d, f); tag = f"{spec['name']}_{d * F + f}"
            def shoot(p): r.filepath = os.path.join(out, f'{tag}_{p}.png'); bpy.ops.render.render(write_still=True)
            s.file_format, s.color_mode, s.color_depth, s.compression = 'PNG', 'RGB', '8', 15; r.film_transparent = False; r.filter_size = 1.0; cy.use_denoising = True; cy.samples = spp
            k.use('lit'); sc.view_settings.view_transform = 'Standard'
            light((.6, .8, -1.1), 2.75, .3); shoot('sunl'); light((-.8, -.6, -1.1), 2.75, .3); shoot('sunr')
            was = ground.hide_render; ground.hide_render = True; cy.use_denoising = False; cy.samples = 1; r.filter_size = .01; sc.view_settings.view_transform = 'Raw'; r.film_transparent = True
            s.color_mode, s.color_depth = 'RGBA', '16'; r.resolution_x, r.resolution_y = W * 2, H * 2
            light(None, 0, 0); k.use('data'); shoot('data'); s.color_depth = '8'; k.use('nrm'); shoot('nrm'); ground.hide_render = was; r.resolution_x, r.resolution_y = W, H
    json.dump(dict(name=spec['name'], sheet=spec['sheet'], w=W, h=H, px=-x0 * ppu, py=y1 * ppu, scale=res * spec['res'], frames=F, dirs=D, foot=spec['foot'], shadow=spec['shadow'], scene=bool(pers), marks=[[n, (v.dot(right) - x0) * ppu, (y1 - v.dot(up)) * ppu] for n, v in getattr(k, 'marks', [])]), open(os.path.join(out, spec['name'] + '.json'), 'w'))
    say(f"{spec['name']}: {W}x{H} x{D * F} in {time.time() - t0:.1f}s, {sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH')} faces")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); ap.add_argument('--res', type=float, default=2); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--files', default='town,nature,people,machines,monuments,scenes')
    ap.add_argument('--part', default=''); ap.add_argument('--new', action='store_true', help='skip what is already rendered')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); os.makedirs(a.out, exist_ok=True); lines = []; tag = (a.only[:40] or a.files[:40]).replace(',', '-') + a.part.replace('/', 'of')
    def say(s): lines.append(s); print(s, flush=True); open(os.path.join(a.out, f'render-{tag}.log'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    try:
        sys.modules['ink'] = sys.modules[__name__]
        for f in a.files.split(','):
            if os.path.exists(os.path.join(HERE, f + '.py')): __import__(f)
        only = [s for s in a.only.split(',') if s]; todo = [MODELS[n] for n in only] if only else list(MODELS.values())
        if a.part: i, n = map(int, a.part.split('/')); todo = todo[i - 1::n]
        for s in todo:
            if a.new and os.path.exists(os.path.join(a.out, s['name'] + '.json')): continue
            try: render(s, a.out, a.res, a.spp, say)
            except Exception: say(f"FAILED {s['name']}\n" + traceback.format_exc())
        say('DONE')
    except BaseException: say('FAILED\n' + traceback.format_exc()); sys.exit(1)


if __name__ == '__main__': main()
