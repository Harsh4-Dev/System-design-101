"""Turns raw passes into ink and packs them into the pictures the game downloads.

  python art/pack.py <raw folder> --out web/art [--preview preview.png] [--only a,b]

The scans stay readable, but light settles the way ink does: a few soft glazes, darker where they pool at an edge, and pen
lines drawn where one part ends and another begins, with changing pressure. Every sheet is one grey WebP in four
quarters: ink under light from the left | from the right / pen line and glow | cover. Grey keeps it small and exact.
  line and glow share a quarter: 128 is neither, darker is pen, lighter is lamp
"""
import argparse, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd

step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
G = nd.gaussian_filter


def fbm(shape, size, seed, octaves=3):
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); a = 1.0; tot = 0
    for o in range(octaves):
        s = max(1.5, size / 2 ** o); h, w = int(shape[0] / s) + 4, int(shape[1] / s) + 4; g = Image.fromarray(rng.standard_normal((h, w)).astype(np.float32))
        out += a * np.asarray(g.resize((shape[1], shape[0]), Image.BICUBIC, box=(1, 1, 1 + shape[1] / s, 1 + shape[0] / s)), np.float32); tot += a; a *= .5
    return out / tot


def half(a): return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4


def glaze(light, cover, sc, seed):
    """Light to ink. The grain of the scan is kept and sharpened; the broad tones settle into glazes with pooled edges."""
    d = np.clip(1 - light, 0, 1); w = np.where(cover > .5, 1, 0).astype(np.float32); sm = lambda a, r: G(a * w, r) / np.maximum(G(w, r), .02)
    soft = np.where(w > 0, sm(d, 1.6 * sc), d); fine = np.where(w > 0, d - sm(d, 1.1 * sc), 0); n = fbm(d.shape, 26 * sc, seed) * .035
    q = np.zeros_like(d); lv = (.10, .24, .40, .57, .74, .88); add = (.17, .15, .16, .17, .16, .13)
    for a, b in zip(lv, add): q += b * step(a - .055, a + .055, soft + n)
    pool = np.where(w > 0, np.clip(sm(q, .8 * sc) - sm(q, 3.2 * sc), -.06, .09), 0); bloom = fbm(d.shape, 60 * sc, seed + 5) * .05 * step(.1, .5, q)
    return np.clip(np.where(w > 0, soft * .56 + q * .44 + fine * 1.45 + pool * .9 + bloom, d), 0, 1)


def pen(data, nrm, cov, sc, seed):
    """Lines where the part, the depth or the facing changes. Two times the final size, then shrunk."""
    part, deep, kind = data[..., 0], data[..., 1] * 80, data[..., 2]; H, W = part.shape; line = np.zeros((H, W), np.float32); soft = (kind > .15) & (kind < .4)
    for ax in (0, 1):
        a = np.moveaxis(np.stack([part, deep, cov, soft.astype(np.float32)]), 1 + ax, 1); n = np.moveaxis(nrm, ax, 0); z = lambda q: q[:, 1:] - q[:, :-1]
        dp, dd, dc = np.abs(z(a[0:1])[0]), z(a[1:2])[0], np.abs(z(a[2:3])[0]); both = np.minimum(a[2][1:], a[2][:-1]) > .5; dn = 1 - (n[1:] * n[:-1]).sum(-1); s2 = np.maximum(a[3][1:], a[3][:-1])
        e = np.maximum(np.where(both & (dp > .004), .34, 0), np.where(both, np.clip(np.abs(dd) * 5, 0, .85), 0)); e = np.maximum(e, np.where(both, np.clip(dn * .5 - .12, 0, .5), 0)) * (1 - s2); e = np.maximum(e, np.where(dc > .5, .95 * (1 - .7 * s2), 0))
        full = np.zeros((e.shape[0] + 1, e.shape[1]), np.float32); full[1:] = e; full[:-1] = np.maximum(full[:-1], e); line = np.maximum(line, np.moveaxis(full, 0, ax))
    press = np.clip(.78 + fbm((H, W), 46 * sc, seed + 9, 2) * .42, .15, 1.15); return np.clip(half(line * press) * 1.05, 0, 1)


def one(job):
    """A sprite, inked and cropped to what shows. Returns its frames. Kept beside the raw passes, so packing again is quick."""
    raw, name = job; keep = f'{raw}/{name}.npz'; newest = max(os.path.getmtime(f'{raw}/{name}.json'), os.path.getmtime(f'{raw}/{name}_0_data.png'))
    if os.path.exists(keep) and os.path.getmtime(keep) > newest: z = np.load(keep); return json.loads(str(z['i'])), z['a']
    I, A = ink(raw, name); np.savez_compressed(keep, i=json.dumps(I, default=float), a=A); return I, A


def ink(raw, name):
    I = json.load(open(f'{raw}/{name}.json')); out = []; sc = I['scale'] / 2; N = I['frames'] * I['dirs']; seed = sum(map(ord, name))
    im = lambda f, p, k: np.asarray(Image.open(f'{raw}/{name}_{f}_{p}.png'), np.float32) / k
    for f in range(N):
        L, R = (im(f, p, 255)[..., 0] for p in ('sunl', 'sunr')); D = im16(f'{raw}/{name}_{f}_data.png'); Q = im(f, 'nrm', 255); c2 = D[..., 3]; D = D[..., :3] / np.maximum(c2[..., None], 1e-4); n = Q[..., :3] / np.maximum(Q[..., 3:4], 1e-4) * 2 - 1
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4); cover = half(c2); bare = cover < .01; ground = float(np.median(np.maximum(L, R)[bare])) * .975 if I['shadow'] and bare.any() else .965
        a, b = (glaze(x, cover, sc, seed) for x in (L, R)); shade = lambda x: np.clip((1 - x / ground) * 1.02, 0, 1) if I['shadow'] else np.zeros_like(x)
        a, b = (np.where(cover > .5, q, shade(np.clip(x, 0, ground))) for q, x in ((a, L), (b, R)))
        ln = pen(D, n, c2, sc, seed); glow = half(np.where(D[..., 2] > .45, (D[..., 2] - .5) * 2, 0) * (c2 > .5)); mix = np.clip(.5 - ln * .5 + glow * .5 * (1 - ln), 0, 1)
        out.append(np.stack([a, b, mix, cover]))
    A = np.stack(out); vis = (A[:, 3].max(0) > .02) | (A[:, 0].max(0) > .03) & (A[:, 3].max(0) <= .02) | (A[:, 1].max(0) > .03); ys, xs = np.where(vis.any(1))[0], np.where(vis.any(0))[0]; y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    I['px'] -= x0; I['py'] -= y0; I['marks'] = [[m, round(x - x0, 1), round(y - y0, 1)] for m, x, y in I['marks']]; A = A[:, :, y0:y1, x0:x1]; I['w'], I['h'] = int(x1 - x0), int(y1 - y0); return I, (A * 255 + .5).astype(np.uint8)


def im16(p):
    """16-bit RGBA PNG, which Pillow cannot read whole."""
    import struct, zlib
    b = open(p, 'rb').read(); i = 8; dat = b''
    while i < len(b):
        n, t = struct.unpack('>I4s', b[i:i + 8]); d = b[i + 8:i + 8 + n]; i += 12 + n
        if t == b'IHDR': W, H, bits, ctype = struct.unpack('>IIBB', d[:10])
        elif t == b'IDAT': dat += d
    ch = {2: 3, 6: 4}[ctype]; bp = ch * bits // 8; raw = np.frombuffer(zlib.decompress(dat), np.uint8).reshape(H, 1 + W * bp); out = np.zeros((H, W * bp), np.uint8); prev = np.zeros(W * bp, np.uint8)
    fast = os.path.join(os.path.dirname(__file__), '../build/py/unfilter.dll')
    if os.path.exists(fast):
        import ctypes; raw = np.ascontiguousarray(raw); P = ctypes.c_void_p; ctypes.CDLL(os.path.abspath(fast)).unfilter(raw.ctypes.data_as(P), out.ctypes.data_as(P), ctypes.c_size_t(H), ctypes.c_size_t(W * bp), ctypes.c_size_t(bp)); H0 = H; H = 0
    for y in range(H):
        f, row = raw[y, 0], raw[y, 1:].copy()
        if f == 1: row = np.cumsum(row.reshape(W, bp), 0, dtype=np.uint8).reshape(-1)
        elif f == 2: row = row + prev
        elif f in (3, 4): row = np.frombuffer(unfilter(int(f), row.tobytes(), prev.tobytes(), bp), np.uint8)
        out[y] = row; prev = row
    if os.path.exists(fast): H = H0
    q = out.reshape(H, W, bp); return (q.reshape(H, W, ch, 2)[..., 0] * 256.0 + q.reshape(H, W, ch, 2)[..., 1]).astype(np.float32) / 65535 if bits == 16 else q.astype(np.float32) / 255


def unfilter(f, row, prev, bp):
    o = bytearray(row)
    for i in range(len(o)):
        a = o[i - bp] if i >= bp else 0; b = prev[i]
        if f == 3: o[i] = (o[i] + ((a + b) >> 1)) & 255
        else: c = prev[i - bp] if i >= bp else 0; p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c); o[i] = (o[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
    return bytes(o)


def show(A, sun=.0, paper=247):
    """How the game will draw it, for looking at."""
    a, b, l, c = (A[i].astype(np.float32) / 255 for i in range(4)); d = a * (1 - sun) + b * sun; line = np.clip(1 - l * 2, 0, 1); ink = 1 - (1 - d) * (1 - line * .85); al = c + (1 - c) * d * .7; col = c * (1 - ink) * paper; return (col + (1 - al) * paper).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('--out'); ap.add_argument('--preview'); ap.add_argument('--only', default=''); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--size', type=int, default=2048); ap.add_argument('--quality', type=int, default=80); a = ap.parse_args()
    names = [f[:-5] for f in sorted(os.listdir(a.raw)) if f.endswith('.json')]; names = [n for n in names if not a.only or n in a.only.split(',')]
    with ProcessPoolExecutor(a.jobs) as ex: S = list(ex.map(one, [(a.raw, n) for n in names]))
    if a.preview:
        W = 1800; x = y = h = 0; at = []
        for I, A in S:
            if x + I['w'] > W: x = 0; y += h + 8; h = 0
            at.append((x, y)); x += I['w'] + 8; h = max(h, I['h'])
        im = Image.new('L', (W, y + h), 247); [im.paste(Image.fromarray(show(A[0], .0)), p) for p, (I, A) in zip(at, S)]; im.save(a.preview)
    if not a.out: return
    os.makedirs(a.out, exist_ok=True); index = {'sheets': [], 'sprites': {}}; old = f'{a.out}/index.json'
    for sheet in sorted({I['sheet'] for I, _ in S}):
        items = [(I, A, f) for I, A in S if I['sheet'] == sheet for f in range(len(A))]; items.sort(key=lambda t: -t[0]['h']); pages = []; Z = a.size
        for I, A, f in items:                                            # shelves, tallest first
            w, h = I['w'] + 2, I['h'] + 2; Wp = max(Z, w); spot = None
            for p in pages:
                for s in p['shelves']:
                    if s['h'] >= h and s['x'] + w <= p['w']: spot = (p, s); break
                if spot: break
                if p['y'] + h <= p['hmax'] and w <= p['w']: s = dict(y=p['y'], h=h, x=0); p['shelves'].append(s); p['y'] += h; spot = (p, s); break
            if not spot: p = dict(w=Wp, hmax=max(Z, h), y=h, shelves=[dict(y=0, h=h, x=0)], put=[]); pages.append(p); spot = (p, p['shelves'][0])
            p, s = spot; p['put'].append((I, A, f, s['x'] + 1, s['y'] + 1)); s['x'] += w
        for pi, p in enumerate(pages):
            W, H = p['w'], (p['y'] + 3) // 4 * 4; q = np.zeros((H * 2, W * 2), np.uint8); q[H:, :W] = 128; pid = len(index['sheets'])
            for I, A, f, x, y in p['put']:
                h, w = I['h'], I['w']; q[y:y + h, x:x + w], q[y:y + h, W + x:W + x + w], q[H + y:H + y + h, x:x + w], q[H + y:H + y + h, W + x:W + x + w] = A[f]
                index['sprites'].setdefault(I['name'], dict(w=w, h=h, px=round(I['px'], 1), py=round(I['py'], 1), s=I['scale'], frames=I['frames'], dirs=I['dirs'], foot=I['foot'], at=[None] * len(A), marks=I['marks']))['at'][f] = [pid, x, y]
            fn = f'{sheet}{pi}.webp'; Image.fromarray(q).save(f'{a.out}/{fn}', quality=a.quality, method=6); index['sheets'].append(dict(file=fn, w=W, h=H)); print(fn, W, H, os.path.getsize(f'{a.out}/{fn}') // 1000, 'KB')
    json.dump(index, open(old, 'w'), separators=(',', ':'), default=lambda v: v.item()); print(len(index['sprites']), 'sprites in', len(index['sheets']), 'sheets')


if __name__ == '__main__': main()
