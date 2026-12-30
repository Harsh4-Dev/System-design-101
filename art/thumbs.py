"""Small pictures of every machine for the shelf, from the raw passes: web/art/thumbs.webp and thumbs-dark.webp, and
src/thumbs.txt with their order. python art/thumbs.py build/raw"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from pack import one
NAMES = 'home home2 office mobile switch router landing dns server_s server_m server_l server_xl lb cache db replica nosql object cdn docker k8s queue worker gateway vault monitor search lake gpu power dc'.split()
raw = sys.argv[1]; W, H, COL = 168, 120, 8; rows = -(-len(NAMES) // COL)
for dark in (0, 1):
    S = np.zeros((rows * H, COL * W, 4), np.uint8)
    for i, n in enumerate(NAMES):
        I, A = one((raw, n)); a, b, l, c = (A[0][k].astype(np.float32) / 255 for k in range(4)); d = b if dark else a; line = np.clip(1 - l * 2, 0, 1); glow = np.clip(l * 2 - 1, 0, 1); ink = 1 - (1 - d) * (1 - line * .85); v = np.clip(1 - ink, 0, 1); v = .06 + v * .88 if dark else v; v = np.clip(v + glow * (.9 if dark else .3), 0, 1)
        al = np.maximum(c, 0 if dark else d * .55 * (1 - c)); im = Image.merge('LA', [Image.fromarray((np.where(c > .02, v, 0) * 255).astype(np.uint8)), Image.fromarray((al * 255).astype(np.uint8))]); ys, xs = np.where(c > .1); im = im.crop((max(xs.min() - 6, 0), max(ys.min() - 4, 0), xs.max() + 7, ys.max() + 5))
        k = min((W - 8) / im.width, (H - 4) / im.height); im = im.convert('RGBA').convert('RGBa').resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert('RGBA'); x, y = i % COL * W + (W - im.width) // 2, i // COL * H + H - im.height - 2; S[y:y + im.height, x:x + im.width] = np.asarray(im)
    Image.fromarray(S).save(f'web/art/thumbs{"-dark" * dark}.webp', quality=84, method=6)
open('src/thumbs.txt', 'w', newline='\n').write('\n'.join(NAMES) + '\n'); print(len(NAMES), 'thumbs')
bg = Image.new('L', (COL * W, rows * H * 2 + 8), 244); a = Image.open('web/art/thumbs.webp'); bg.paste(a.convert('L'), (0, 0), a.split()[3]); bg.paste(18, (0, rows * H, COL * W, rows * H * 2 + 8)); a = Image.open('web/art/thumbs-dark.webp'); bg.paste(a.convert('L'), (0, rows * H + 8), a.split()[3]); bg.save('build/see/thumbs.png')
