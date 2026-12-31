"""Renders ARCHEUM the way the mark is made: a flat gold face under one light
from the upper right, a chamfer round every edge, and a thin bright ridge where
the two meet. Every colour is measured from the mark's 4096 px master.

  python tool/archeum_words.py apps/archeum/logo_master_4096.png \
      ../app/assets/fonts/Outfit-Variable.ttf apps/archeum/words.png

The font is Outfit, which the Archeum app ships. Needs numpy, scipy, and Pillow.
The word stands over a faint shadow, which reaches into the margin round it. Drawn
with the word itself 264 dp wide, it is the size of the word set in Outfit at 42.
"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

master, font_path, out = sys.argv[1:4]
WEIGHT = 600

# ---- the mark's light, read off its ring ------------------------------------
M = np.asarray(Image.open(master).convert('RGBA')).astype(np.float32)
C = 2048
def at(deg, r):
    x, y = int(C + r * math.cos(math.radians(deg))), int(C - r * math.sin(math.radians(deg)))
    p = M[y-4:y+5, x-4:x+5].reshape(-1, 4)
    return p[:, :3].mean(0) if p[:, 3].min() > 250 else None
lum = lambda c: c @ np.array([.299, .587, .114])

face, bevel = [], []           # (deg, colour), (facing deg, face lum, colour)
for deg in range(0, 360, 3):
    f = at(deg, 1790)
    if f is None or at(deg, 1700) is None or np.abs(f - at(deg, 1880)).max() > 14: continue
    face.append((deg, f))
    for r, facing in ((1950, deg), (1632, deg + 180)):
        b = at(deg, r)
        if b is not None: bevel.append((facing % 360, lum(f), b))

fl = np.array([lum(f) for _, f in face]); fd = np.radians([d for d, _ in face])
k = np.linalg.lstsq(np.c_[np.ones_like(fd), np.cos(fd), np.sin(fd)], fl, rcond=None)[0]
light = math.atan2(k[2], k[1])                       # where the face is brightest
bl = np.array([lum(b) for *_, b in bevel]); bf = np.radians([a for a, *_ in bevel]); bb = np.array([l for _, l, _ in bevel])
def terms(a, l):
    c = np.cos(a - light)
    return np.stack([np.ones_like(c), c, c * c, c ** 3, l, l * c], -1)
kb = np.linalg.lstsq(terms(bf, bb), bl, rcond=None)[0]
# Luminance to the mark's own gold.
cols = np.array([f for _, f in face] + [b for *_, b in bevel]); L = lum(cols)
order = np.argsort(L); knots = np.linspace(L.min(), L.max(), 24)
ramp = np.array([[np.average(cols[:, i], weights=np.exp(-((L - q) / 5) ** 2)) for i in range(3)] for q in knots])
gold = lambda l: np.stack([np.interp(l, knots, ramp[:, i]) for i in range(3)], -1)
print(f'light from {math.degrees(light):.0f} deg, face {fl.min():.0f}..{fl.max():.0f}, bevel {bl.min():.0f}..{bl.max():.0f}, fit err {np.abs(terms(bf,bb)@kb-bl).mean():.1f}')

# ---- the letters ------------------------------------------------------------
SS, PX = 4, 1400 / 264        # supersampling, and output px per dp: over 4 at large text too
u = SS * PX                   # working px per dp
size, pad = 42 * u, int(4 * SS)
font = ImageFont.truetype(font_path, int(size)); font.set_variation_by_axes([WEIGHT])
gap = 10 * u
x, spots = 0.0, []
for ch in 'ARCHEUM':
    spots.append((ch, x)); x += font.getlength(ch) + gap
im = Image.new('L', (int(x) + 2 * pad, int(size * 1.4)), 0); d = ImageDraw.Draw(im)
for ch, px in spots: d.text((pad + px, 0), ch, 255, font=font)
box = im.getbbox(); im = im.crop((box[0]-pad, box[1]-pad, box[2]+pad, box[3]+pad))
m = np.asarray(im).astype(np.float32) / 255; H, W = m.shape

dist = nd.distance_transform_edt(m > .5).astype(np.float32)
g = nd.gaussian_filter(dist, .175 * u); gy, gx = np.gradient(g)
facing = np.arctan2(gy, -gx)                 # outward, y up
BEVEL, RIDGE = .80 * u, .22 * u              # dp: thinner than the mark's 1.5, as the strokes are

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# One light over the whole word, as over the whole mark, held off the ramp's two ends.
t = ((xx / W - .5) * math.cos(light) * 1.55 - (yy / H - .5) * math.sin(light) * .62)
lo, hi = np.percentile(fl, 20), np.percentile(fl, 96)
F = (lo + hi) / 2 + (hi - lo) * np.clip(t, -.5, .5)
B = np.clip(terms(facing, F) @ kb, bl.min(), bl.max())
s = lambda e: np.clip(e + .5, 0, 1)
on_bevel = s(BEVEL - dist)
ridge = np.clip(1 - np.abs(dist - BEVEL - RIDGE / 2) / (RIDGE * .7), 0, 1)
R = np.clip(np.maximum(F, B) + 26, 0, L.max())
l = F * (1 - on_bevel) + B * on_bevel
l = l * (1 - .75 * ridge) + R * .75 * ridge
rng = np.random.default_rng(7)
l = l + nd.gaussian_filter(rng.standard_normal((H, W)), .12 * u).astype(np.float32) * 4
rgb = gold(np.clip(l, knots[0], knots[-1]))
a = m[..., None]
pre = np.dstack([rgb * a, m * 255])
P = [Image.fromarray(pre[..., i].astype(np.float32), 'F').resize((W // SS, H // SS), Image.LANCZOS) for i in range(4)]
P = np.stack([np.asarray(p) for p in P], -1); A = np.clip(P[..., 3:], 0, 255)

# ---- the shadow, straight down ----------------------------------------------
SHADE, BLUR, DROP, MARGIN = .2, 5 * PX, round(4 * PX), round(20 * PX)
word = P.shape[1], P.shape[0]
P = np.pad(np.dstack([np.minimum(P[..., :3], A), A]), ((MARGIN, MARGIN), (MARGIN, MARGIN), (0, 0)))
P = np.maximum(P, 0); A = P[..., 3:]
shadow = nd.gaussian_filter(np.roll(A[..., 0], DROP, 0), BLUR)[..., None] * SHADE
over = A + shadow * (1 - A / 255)
res = np.dstack([np.clip(P[..., :3] / np.maximum(over / 255, 1e-3), 0, 255), over]).round().astype(np.uint8)
Image.fromarray(res, 'RGBA').save(out, optimize=True)
print(out, res.shape[1::-1], 'word', word, 'margin', MARGIN)
