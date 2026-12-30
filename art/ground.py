"""Turns eight ground scans into one grey picture of seamless tiles for the terrain shader.

  python art/ground.py --out web/art/ground.webp [--preview preview.png]

Left half: tone, with the broad light taken out so that a repeat does not show. Right half: height, for relief.
"""
import argparse, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); N = 512
TILES = [('leafy_grass', .95), ('grass_path_2', .9), ('coast_sand_01', .7), ('rock_face_03', 1.0), ('snow_02', .55), ('cobblestone_floor_04', 1.0), ('gravel_floor_02', .85), ('forest_ground_04', .95)]
def load(n, k):
    p = os.path.join(T, f'{n}_{k}.jpg')
    if not os.path.exists(p): raise SystemExit(f'no scan {p}')
    im = Image.open(p); a = np.asarray(im, np.float32); a = a / (65535 if a.max() > 255 else 255); a = a if a.ndim == 2 else a[..., :3] @ np.array([.3, .59, .11], np.float32)
    h, w = a.shape; s = min(h, w) // N; a = a[:N * s, :N * s].reshape(N, s, N, s).mean((1, 3)); return a
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--preview'); a = ap.parse_args(); out = np.zeros((N * 2, N * 8), np.uint8)
    for i, (n, k) in enumerate(TILES):
        d, h = load(n, 'diff'), load(n, 'disp'); g = lambda x, r: nd.gaussian_filter(x, r, mode='wrap'); d = d - g(d, 60); d = d / (d.std() * 3.2) * k; d = np.clip(.5 + d * .5 + (d - g(d, 2)) * .25, 0, 1); h = h - g(h, 80); h = np.clip(.5 + h / (h.std() * 6) , 0, 1)
        x, y = (i % 4) * N, (i // 4) * N; out[y:y + N, x:x + N] = d * 255; out[y:y + N, x + N * 4:x + N * 5] = h * 255
    Image.fromarray(out).save(a.out, quality=82, method=6); print(a.out, out.shape, os.path.getsize(a.out) // 1000, 'KB')
    if a.preview: Image.fromarray(out).resize((2048, 512)).save(a.preview)
main()
