"""Tileable surface textures: slope across, slope along, height. One strip of 512 px squares, plus the light through water."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates
N = 512; r = np.random.default_rng(3); fx = np.fft.fftfreq(N)[None] * N; fy = np.fft.fftfreq(N)[:, None] * N
def noise(sx=1, sy=1, p=1.6, lo=1, hi=200):
    k = np.hypot(fx * sx, fy * sy); a = np.where((k >= lo) & (k <= hi), 1 / np.maximum(k, 1) ** p, 0); q = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * a).real; q -= q.mean(); return q / q.std()
Y, X = np.mgrid[:N, :N] / N; g = lambda a, s: G(a, s, mode='wrap'); lay = []
def put(h, k): h = h - h.mean(); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; hh = np.clip(.5 + h / (6 * h.std() + 1e-9), 0, 1); lay.append(np.stack([np.clip(.5 + dx, 0, 1), np.clip(.5 + dy, 0, 1), hh], -1))
w = noise(1, 14, 1.0, 1, 400); w2 = np.sin(2 * np.pi * (X * 9 + .5 * noise(1, 5, 2.0, 1, 12))); put(w * .7 + w2 * .55 + (noise(.4, 18, .5, 4, 500) > 1.6) * -1.2, .10)          # wood, grain along x
s = noise(p=1.5, hi=250); put(s + -1.6 * g((noise(p=.6, lo=12, hi=90) > 1.7).astype(float), 1.0), .22)                                                                            # stone
rip = np.sin(2 * np.pi * (Y * 7 + .22 * noise(1.6, 1, 2.2, 1, 9))); rip = np.sign(rip) * abs(rip) ** .8; put(g(rip, 3) * 1.0 + .07 * noise(p=.2, lo=30, hi=256), .55)             # sand
v = np.full((N, N), 9.); 
for _ in range(900): cx, cy, q = r.random(), r.random(), r.uniform(.006, .02); dx = np.abs(X - cx); dy = np.abs(Y - cy); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)) / q; v = np.minimum(v, d)
put(-np.clip(1 - v, 0, 1) ** .6 * 2.2 + .3 * noise(p=.8, lo=6), .22)                                                                                                              # sponge
put(noise(1, 9, 1.1, 2, 200) * .8 + .25 * noise(p=1.8, hi=20), .06)                                                                                                               # brushed paint
u = (X * 16 + Y * 8) % 1; put(np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) + .06 * noise(p=.3, lo=20), .16)                                                                       # rope
wv = sum(a * np.sin(2 * np.pi * (kx * X + ky * Y) + ph) for kx, ky, a, ph in [(int(round(m * np.cos(t))), int(round(m * np.sin(t))), 1 / m ** 1.05, r.uniform(0, 6.3)) for m, t in zip(r.uniform(2, 26, 90), r.normal(1.2, .75, 90))]); put(np.sign(wv) * 0 + wv, .9 / wv.std() * .10) # water
Image.fromarray((np.concatenate(lay) * 255 + .5).astype('u1')).save('../tex/surface.webp', quality=92, method=6)
# light through ripples: bend a grid of rays and count where they land
h = noise(p=2.3, lo=2, hi=14); k = 34.; K = 4; yy, xx = np.mgrid[:N * K, :N * K] / K; hx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); hy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); sx = map_coordinates(hx, [yy, xx], order=1, mode='grid-wrap'); sy = map_coordinates(hy, [yy, xx], order=1, mode='grid-wrap')
c, _, _ = np.histogram2d(((yy + sy * k * 4) % N).ravel(), ((xx + sx * k * 4) % N).ravel(), bins=N, range=((0, N), (0, N))); c = g(c / c.mean(), .9); print('caustic', c.max(), np.percentile(c, [5, 50, 95])); Image.fromarray((np.clip(np.sqrt(c / 6), 0, 1) * 255).astype('u1')).save('../tex/caustic.webp', quality=88)
