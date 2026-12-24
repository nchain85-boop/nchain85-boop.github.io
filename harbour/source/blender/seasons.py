"""What changes on the quay with the time of year: one tree with four sets of leaves, and something for each season to stand beside the boats."""
import math, numpy as np
from kit import M, srgb, lathe, tube, curve, solid, sheet, join
from models import box, bar, ring
import small
def leaves(P, N, size, cols, m, node, R, long=1.6, bend=.25):
    """Loose leaves at P, each facing roughly along N: two folded halves, so they catch the light."""
    v, f, c = [], [], []; pal = [srgb(h) for h in cols]
    for p, n in zip(P, N):
        n = n / np.linalg.norm(n); a = np.cross(n, R.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(n, a); s = size * R.uniform(.7, 1.25); k = len(v); q = [-a * long / 2, b * .5 + n * bend * .3, a * long / 2, -b * .5 + n * bend * .3]
        v += [p + s * x for x in q]; f += [(k, k + 2, k + 1), (k, k + 3, k + 2)]; c += [pal[R.integers(len(pal))] * R.uniform(.85, 1.1)] * 4
    return M(v, f, None, np.array(c), m, node, 180)
def tree():
    """A small quayside tree in a square of kerbstones."""
    R = np.random.default_rng(5); bark = '#6d5a48'; o = [box(1.10, .16, .16, .03, 2, '#9b9a92', 'stone').move(0, 0, s * .47) for s in (-1, 1)] + [box(.16, .16, .80, .03, 2, '#a5a39a', 'stone').move(s * .47, 0, 0) for s in (-1, 1)] + [box(.84, .09, .84, .02, 1, '#4a3a2c', 'dot')]
    tips, limbs = [], []
    def grow(p, d, r, l, deep):
        d = d / np.linalg.norm(d); mid = p + d * l * .5 + R.normal(size=3) * l * .05; e = p + d * l + np.array([0, .05 * l, 0]); path = curve([p, mid, e], 7); limbs.append((path, r)); o.append(tube(path, np.linspace(r, r * .66, 7), 9 if deep < 2 else 6, bark, 'wood'))
        if deep >= 2: tips.append((e, d))
        if deep == 3: return
        for i in range(3 if deep else 5):
            a = (i + R.uniform(-.2, .2)) / (3 if deep else 5) * 6.283 + deep; t = np.array([math.cos(a), 0, math.sin(a)]); s = R.uniform(.62, .85) if deep else R.uniform(.7, .95); grow(path[-1] if i or deep else path[-1], d * (.9 if deep else .75) + t * s + [0, .18, 0], r * .60, l * (R.uniform(.60, .74) if deep else .62), deep + 1)
    grow(np.array([0, .05, 0]), np.array([.05, 1, .03]), .095, 1.5, 0)
    def crown(node, n, size, cols, m, spread, share=1., **k):
        P, N = [], []; pick = [t for t in tips if R.uniform() < share]
        for e, d in pick:
            for _ in range(n): u = R.normal(size=3); u /= np.linalg.norm(u); u[1] = abs(u[1]) * .8 - .25; q = e + u * spread * R.uniform(.55, 1.05); P.append(q); N.append(u + (q - np.array([0, 2.3, 0])) * .5 + [0, .4, 0] + R.normal(size=3) * .25)
        return leaves(np.array(P), np.array(N), size, cols, m, node, R, **k)
    o.append(crown('green', 26, .135, ['#4c7a32', '#5d8c3a', '#3f6b2e', '#739a45'], 'leaf', .30)); o.append(crown('bloom', 30, .105, ['#f7c3d2', '#fbdde4', '#f2a5bd', '#fff1f3'], 'cloth', .28, long=1.15)); o.append(crown('gold', 15, .14, ['#d9822b', '#c9571f', '#e6a63a', '#a93f1c'], 'leaf', .32, .82))
    for path, r in limbs: # a line of snow along the top of every branch that lies flat enough to hold one
        d = path[-1] - path[0]; flat = math.hypot(d[0], d[2]) / np.linalg.norm(d)
        if flat > .35: o.append(tube(path[1:] + [0, r * .62, 0], np.linspace(r * .85, r * .55, 6) + .010, 6, '#f2f6fa', 'cloth').tag('snow'))
    o.append(lathe([(.40, .08), (.36, .15), (.18, .20), (0, .21)], 14, '#f2f6fa', 'cloth').tag('snow')); return o
small.MAKE['tree'] = tree
SPAN, SAG = 10.4, .62
def line(k): return np.array([SPAN * k, -SAG * 4 * k * (1 - k), 0])
def season():
    R = np.random.default_rng(9); o = []; t = lambda n, *a: o.extend(q.tag(n) for q in a); cl = 'cloth'
    # winter: a snowman in a sou'wester, and bulbs strung from lamp to lamp
    def ball(r, y, x=0): return lathe([(r * math.sin(a) * (1 + .025 * math.sin(5 * a)), y - r * math.cos(a) * .94) for a in np.linspace(0, math.pi, 16)], 26, '#f3f6fa', cl, 180).move(x)
    t('snowman', ball(.34, .29), ball(.245, .73, .015), ball(.175, 1.06, .005), lathe([(.40, 0), (.44, .012), (.36, .05), (.2, .06)], 22, '#f3f6fa', cl, 180)); coal = '#17191b'
    for p in [(-.055, 1.10, .158), (.065, 1.10, .158)] + [(.02, y, z) for y, z in ((.84, .226), (.73, .245), (.62, .222))]: t('snowman', lathe([(0, -.018), (.018, 0), (0, .018)], 8, coal, 'rubber', 60).move(*p))
    t('snowman', tube(curve([(.005, 1.05, .16), (.01, 1.045, .25), (.02, 1.03, .34)], 5), np.array([.028, .024, .018, .011, .003]), 9, '#e8742c', 'gloss'), tube([(.185 * math.cos(a) + .008, .915 + .015 * math.sin(2 * a), .185 * math.sin(a)) for a in np.linspace(0, 6.283, 28)], .042, 9, '#c8331f', cl), box(.085, .34, .035, .012, 2, '#c8331f', cl).rot(z=.10, x=-.12).move(.10, .58, .235), box(.085, .06, .037, .012, 2, '#f1ede0', cl).rot(z=.10, x=-.12).move(.095, .63, .235))
    t('snowman', lathe([(.0, .20), (.09, .19), (.15, .13), (.178, .04), (.185, 0), (.27, -.05), (.262, -.062), (.175, -.022)], 26, '#e0a92c', 'oil', 60).rot(x=-.16).move(.005, 1.14, -.02))
    for s in (-1, 1): h = np.array([s * .60, 1.02 + .06 * s, .06]); t('snowman', tube(curve([(s * .20, .80, .02), (s * .42, .88, .05), h], 6), np.linspace(.017, .010, 6), 6, '#6a4d33', 'wood'), *[bar(h, h + np.array([s * math.cos(a) * .10, math.sin(a) * .10, .02]), .007, '#6a4d33', 'wood', 5) for a in (-.3, .5, 1.2)])
    wire = lambda n, c: tube([line(k) for k in np.linspace(0, 1, 40)], .007, 5, c, 'rubber').tag(n)
    o.append(wire('bulbs', '#1c2422'))
    for k in np.linspace(.03, .97, 21): p = line(k); t('bulbs', lathe([(0, -.115), (.022, -.105), (.036, -.075), (.030, -.040), (.014, -.022)], 9, '#ffd89a', 'bulb', 70).move(*p), lathe([(.016, -.028), (.016, .008), (0, .010)], 7, '#1c2422', 'rubber').move(*p))
    # summer: bunting, and a deckchair to watch it from
    o.append(wire('bunting', '#e9e2cf')); cols = ['#d8402a', '#f4efe2', '#1f6f70', '#e8b33a']
    for i, k in enumerate(np.linspace(.03, .97, 25)):
        p = line(k); d = line(k + .012) - line(k - .012); d /= np.linalg.norm(d); w, h = .125, .30; q = sheet(lambda u, v: p + d * (u - .5) * 2 * w * (1 - v) + np.array([.02 * math.sin(i), -h * v - .004, .035 * math.sin(v * 3 + i) * v]), 2, 5, cols[i % 4], cl); t('bunting', solid(q, .004))
    wd = '#c08a50'; A, B_, C, D = (-.50, .02), (.42, 1.02), (.52, .02), (-.36, .50) # the two crossed frames, seen from the side
    for z in (-.29, .29): t('chair', bar((*A, z), (*B_, z), .018, wd, 'varnish', 8), bar((*C, z * .88), (*D, z * .88), .018, wd, 'varnish', 8))
    t('chair', bar((*A, -.29), (*A, .29), .016, wd, 'varnish', 8), bar((*B_, -.30), (*B_, .30), .019, wd, 'varnish', 8), bar((*C, -.27), (*C, .27), .016, wd, 'varnish', 8), bar((*D, -.27), (*D, .27), .019, wd, 'varnish', 8)); sl = curve([(B_[0], B_[1] + .02, 0), (.27, .66, 0), (.02, .30, 0), (-.18, .30, 0), (D[0], D[1] + .02, 0)], 19)
    for i in range(9): z0 = -.235 + i * .0522; t('chair', solid(sheet(lambda u, v: sl[min(18, int(round(u * 18)))] + np.array([0, 0, z0 + v * .0522]), 18, 1, '#f3ecdb' if i % 2 else '#1f7a86', cl), .007))
    # spring: a trough of tulips
    oak = '#a9713f'; t('tulips', *[box(1.15, .105, .035, .008, 2, oak, 'varnish').move(0, .05 + j * .11, s * .20) for j in range(3) for s in (-1, 1)], *[box(.035, .105, .37, .008, 2, oak, 'varnish').move(s * .555, .05 + j * .11, 0) for j in range(3) for s in (-1, 1)], *[box(.06, .40, .06, .01, 2, '#8a5930', 'varnish').move(x * .57, 0, z * .21) for x in (-1, 1) for z in (-1, 1)], box(1.08, .03, .36, 0, 1, '#3c2c20', 'dot').move(0, .32, 0)); red = ['#d8301f', '#f0b429', '#f6efe4', '#e8587a', '#d8301f']
    for i in range(30):
        x, z = -.48 + (i % 10) * .107 + R.uniform(-.03, .03), (-.11, 0, .11)[i // 10] + R.uniform(-.025, .025); h = R.uniform(.26, .40); a, b = R.uniform(-.06, .06), R.uniform(-.04, .06); top = np.array([x + a, .34 + h, z + b]); t('tulips', tube(curve([(x, .33, z), (x + a * .3, .34 + h * .5, z + b * .3), top], 5), .007, 5, '#5c8f3c', 'leaf'))
        q = lathe([(.008, 0), (.034, .012), (.044, .040), (.038, .078), (.030, .098), (.020, .090), (.010, .03), (0, .02)], 9, red[R.integers(5)], cl, 60); q.v[:, 1] += np.where(q.v[:, 1] > .07, .012 * np.cos(np.arctan2(q.v[:, 2], q.v[:, 0]) * 3), 0); t('tulips', q.rot(z=-a * 1.5, x=b * 1.5).move(*top))
        for s in (0, 2.6): g = s + R.uniform(0, 6); dx, dz = math.cos(g), math.sin(g); t('tulips', sheet(lambda u, v: np.array([x, .33, z]) + np.array([dx * (.02 + .10 * u * u), .27 * u * (1 - .18 * u), dz * (.02 + .10 * u * u)]) + np.array([-dz, 0, dx]) * (v - .5) * .05 * math.sin(math.pi * (.12 + .88 * u)), 4, 2, '#6b9a48', 'leaf'))
    # autumn: pumpkins in a crate and fallen leaves
    def pumpkin(r, c):
        q = lathe([(0, .10 * r), (.45 * r, 0), (.85 * r, .22 * r), (r, .62 * r), (.86 * r, 1.08 * r), (.50 * r, 1.30 * r), (.16 * r, 1.24 * r), (0, 1.16 * r)], 60, c, 'gloss', 180); a = np.arctan2(q.v[:, 2], q.v[:, 0]); k = 1 - .13 * np.abs(np.cos(a * 5)) ** 6; q.v[:, 0] *= k; q.v[:, 2] *= k; return [q, tube(curve([(0, 1.12 * r, 0), (.02, 1.4 * r, .01), (.10 * r + .03, 1.62 * r, .02)], 5), np.linspace(.055, .035, 5) * r * 4, 6, '#7a7a3a', 'wood')]
    w2 = '#b98a55'; t('pumpkins', *[box(.90, .10, .022, .005, 1, w2, 'wood').move(0, .04 + j * .125, s * .30) for j in range(3) for s in (-1, 1)], *[box(.022, .10, .58, .005, 1, w2, 'wood').move(s * .44, .04 + j * .125, 0) for j in range(3) for s in (-1, 1)], *[box(.045, .39, .045, .005, 1, '#a27643', 'wood').move(x * .41, 0, z * .27) for x in (-1, 1) for z in (-1, 1)], box(.88, .03, .58, 0, 1, '#8f6a3e', 'wood').move(0, .03, 0))
    for x, y, z, r, c in ((-.22, .20, .02, .20, '#dd6f1e'), (.20, .22, .06, .19, '#e2852c'), (.0, .36, -.12, .15, '#cf5c1a'), (.74, 0, .10, .235, '#e07a22'), (-.62, 0, .16, .13, '#ecd9a8')): t('pumpkins', *[q.rot(y=R.uniform(0, 6)).move(x, y, z) for q in pumpkin(r, c)])
    P = np.stack([R.normal(0, 1.25, 230), R.uniform(.012, .035, 230), R.normal(0, .55, 230)], 1); N = np.array([0, 1., 0]) + R.normal(0, .16, (230, 3)); o.append(leaves(P, N, .105, ['#d9822b', '#c9571f', '#e6a63a', '#a93f1c', '#8a5a2a'], 'leaf', 'fallen', R))
    P = np.stack([R.normal(0, 1.35, 260), R.uniform(.008, .02, 260), R.normal(0, .6, 260)], 1); N = np.array([0, 1., 0]) + R.normal(0, .10, (260, 3)); o.append(leaves(P, N, .058, ['#f7c3d2', '#fbdde4', '#f2a5bd'], cl, 'petals', R, 1.1)); return o
small.MAKE['season'] = season
