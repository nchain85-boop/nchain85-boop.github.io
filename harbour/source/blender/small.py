"""Small things that stand on the quay: the lamp posts and the harbour cat (and who works there, in people.py). Metres, x right, y up, z towards you."""
import math, numpy as np
from kit import M, srgb, lathe, tube, curve, solid, sheet, join
from models import box, ring, bar
MAKE, SKIN, MORE = {}, {}, {}
def post():
    g = '#1d3634'; o = [lathe([(0, 0), (.19, 0), (.19, .10), (.15, .13), (.14, .34), (.10, .40), (.115, .44), (.075, .50), (.055, .9), (.045, 2.35), (.075, 2.38), (.075, 2.43), (.045, 2.46), (.04, 2.62), (.10, 2.70), (.10, 2.73), (0, 2.73)], 28, g, 'iron', 40)]
    for a in np.arange(8) * math.pi / 4: o.append(bar((.052 * math.cos(a), .95, .052 * math.sin(a)), (.043 * math.cos(a), 2.33, .043 * math.sin(a)), .010, g, 'iron', 6))
    o.append(bar((-.30, 2.52, 0), (.30, 2.52, 0), .017, g, 'iron')); o += [lathe([(0, -.028), (.028, 0), (0, .028)], 12, g, 'iron').move(s * .31, 2.52, 0) for s in (-1, 1)]
    n = 4; a = np.arange(n) * math.pi / 2 + math.pi / 4; lo, hi, y0, y1 = .135, .215, 2.75, 3.17
    ringp = lambda r, y: [(r * math.cos(t), y, r * math.sin(t)) for t in a]
    o.append(M(ringp(lo - .012, y0) + ringp(hi - .014, y1), [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], None, '#ffe3b0', 'bulb', smooth=10))
    for i in range(4): p, q = np.array(ringp(lo, y0)[i]), np.array(ringp(hi, y1)[i]); o.append(bar(p, q, .013, g, 'iron', 6)); o.append(bar(ringp(lo, y0)[i], ringp(lo, y0)[(i + 1) % 4], .013, g, 'iron', 6)); o.append(bar(ringp(hi, y1)[i], ringp(hi, y1)[(i + 1) % 4], .017, g, 'iron', 6))
    top = lathe([(0, 0), (.27, 0), (.27, .02), (.15, .13), (.10, .15), (.10, .20), (.06, .24), (.03, .25), (.025, .30), (0, .33)], 4, g, 'iron', 20).rot(y=math.pi / 4).move(0, y1 + .01, 0); return o + [top]
MAKE['post'] = post

# ------------------------------------------------------------------ soft bodies: capsules melted together
def seg(P, a, b, ra, rb, sq=(1, 1, 1)):
    sq = np.array(sq, 'f8'); a, b, Q = np.array(a) * sq, np.array(b) * sq, P * sq; d = b - a; h = np.clip(((Q - a) @ d) / (d @ d + 1e-12), 0, 1); return np.linalg.norm(Q - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def egg(P, c, r): r = np.array(r); k = np.linalg.norm((P - c) / r, axis=-1); return (k - 1) * r.min()
def melt(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def flesh(f, lo, hi, step, keep):
    """The surface where f is nought, as a tidy closed mesh."""
    from skimage.measure import marching_cubes; import bpy
    ax = [np.arange(l, h + step, step) for l, h in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype('f4'); D = f(G); v, t, _, _ = marching_cubes(D, 0, spacing=(step,) * 3); v += np.array(lo)
    me = bpy.data.meshes.new('f'); me.from_pydata(v.tolist(), [], t[:, ::-1].tolist()); o = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 2; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, keep / len(t)); q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r = np.array([p.co[:] for p in q.vertices]), [tuple(p.vertices) for p in q.polygons]; bpy.data.objects.remove(o); return r
def weights(bones, soft):
    """Each corner follows the bones nearest to it. bones: name, from, to, thickness, which side it may touch."""
    def fn(P):
        W = np.stack([np.exp(-np.maximum(0, seg(P, a, b, r, r)) / soft) * (1 if s == 0 else np.clip(P[:, 2] * s / .012 + .5, 0, 1)) for _, a, b, r, s in bones], 1) ** 2; W[W < 1e-4 * W.max(1, keepdims=True)] = 0
        ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= w.sum(1, keepdims=True); q = np.round(w * 255); q[:, 0] += 255 - q.sum(1); return ix, q
    return fn

# ------------------------------------------------------------------ the cat, standing, nose towards +x
J = dict(pelvis=(-.118, .163, 0), loin=(-.030, .172, 0), chest=(.066, .162, 0), neck=(.108, .186, 0), head=(.158, .226, 0), nose=(.215, .218, 0), sh=(.082, .136, .034), el=(.062, .084, .038), wr=(.078, .034, .037), ft=(.100, .013, .037), hip=(-.104, .146, .038), kn=(-.068, .094, .046), hk=(-.128, .050, .042), ht=(-.098, .013, .042))
J = {k: np.array(v) for k, v in J.items()}; TAIL = [np.array([-.160 - .046 * i, .182 + .002 * i, 0]) for i in range(8)]; flip = lambda p, s: p * [1, 1, s]
def cat():
    """A stout ship's cat: a big round head set close to the shoulders, a short face, wide cheeks, short legs and a thick coat."""
    j = J; h = j['head']; tuft = lambda P, a: a * np.sin(P[..., 0] * 210 + 4 * np.sin(P[..., 1] * 90)) * np.sin(P[..., 1] * 170 + 3 * np.sin(P[..., 2] * 120)) * np.sin(P[..., 2] * 190 + 1)
    def f(P):
        d = egg(P, j['pelvis'] + [.004, -.010, 0], (.080, .073, .073)); d = melt(d, seg(P, j['pelvis'] + [.02, -.012, 0], j['loin'] + [0, -.016, 0], .066, .067, (1, 1, .96)), .04); d = melt(d, seg(P, j['loin'] + [0, -.016, 0], j['chest'] + [.008, -.014, 0], .067, .067, (1, 1, 1)), .04); d = melt(d, seg(P, j['chest'] + [.018, .006, 0], h + [-.020, -.020, 0], .060, .053), .045); d = melt(d, egg(P, j['chest'] + [.046, -.010, 0], (.040, .052, .046)), .035)
        for s in (1, -1):
            g = lambda n: flip(j[n], s); d = melt(d, seg(P, g('sh'), g('el'), .036, .027, (1, 1, 1.15)), .028); d = melt(d, seg(P, g('el'), g('wr'), .025, .0195), .012); d = melt(d, seg(P, g('wr'), g('ft') + [-.006, .005, 0], .0195, .019), .010); d = melt(d, egg(P, g('ft') + [.003, .003, 0], (.026, .0165, .0225)), .008)
            d = melt(d, egg(P, (g('hip') + g('kn')) / 2 + [-.010, .000, 0], (.056, .060, .036)), .028); d = melt(d, seg(P, g('kn'), g('hk'), .030, .0190), .014); d = melt(d, seg(P, g('hk'), g('ht') + [-.006, .005, 0], .0190, .0185), .010); d = melt(d, egg(P, g('ht') + [.002, .003, 0], (.028, .0165, .0225)), .008)
        for i in range(7): d = melt(d, seg(P, TAIL[i], TAIL[i + 1], .0205 + .0010 * min(i, 4), .0205 + .0010 * min(i + 1, 4) - .004 * (i == 6)), .024 if i == 0 else .004)
        d = d + tuft(P, .0022)
        e = egg(P, h + [.0, .004, 0], (.054, .049, .057)); e = melt(e, egg(P, h + [.036, -.017, 0], (.022, .0150, .0225)), .016)
        for s in (1, -1): e = melt(e, egg(P, h + [.014, -.018, s * .031], (.030, .027, .026)), .018); e = melt(e, egg(P, h + [.0500, -.0185, s * .0095], (.0100, .0088, .0105)), .006); e = np.maximum(e, -egg(P, h + [.0475, .0085, s * .0245], (.0115, .0098, .0112)) - .0002)
        e = melt(e, egg(P, h + [.043, -.0300, 0], (.011, .0070, .012)), .006); d = melt(d, e, .016)
        for s in (1, -1): # ears: broad at the base, short, set wide and turned a little outwards
            a, b = h + [.000, .030, s * .030], h + [-.002, .080, s * .044]; q = seg(P, a, b, .0275, .0030, (1.9, 1, 1.0)); q = np.maximum(q, -seg(P, a + [.0195, .006, s * .001], b + [.0125, -.008, 0], .0195, .0008, (1.7, 1, 1.02))); d = melt(d, q, .008)
        return d
    v, t = flesh(f, (-.53, -.012, -.105), (.25, .335, .105), .0038, 17000); v[:, 1] = np.maximum(v[:, 1], 0); q = M(v, t, None, '#ffffff', 'fur', smooth=180)
    x, y, z = v.T; w = lambda a, lo, hi: np.clip((a - lo) / (hi - lo), 0, 1); n = lambda k: np.sin(x * k + 1.3) * np.sin(z * k * 1.1 + y * k * .7); gin, dk, wh = srgb('#dc9048'), srgb('#a5531f'), srgb('#f6efe4'); hy, hx = y - h[1], x - h[0]; hd = w(hx + .5 * hy, -.052, -.040) * w(hy, -.050, -.042) * (x > .09)
    body = np.sin(x * 142 + 5 * np.sin(y * 26 + np.sign(z) * .4) + n(70)); s = w(body, .15, .6) * w(y, .095, .13) * (x > -.17) * (x < .11); s = np.maximum(s, w(np.sin(y * 185 + n(90)), .3, .7) * (y < .11) * (y > .045) * .8); s = np.maximum(s, w(np.sin(x * 125), .0, .5) * (x < -.175)); s = np.maximum(s, 1. * (x < -.455)); s = np.maximum(s, .85 * w(1 - abs(z) / .010, 0, .5) * w(y, .20, .215) * (x < .08) * (x > -.16))
    s = s * (1 - hd) + hd * np.maximum(w(np.sin(np.abs(z) * 340 + 1.57), .2, .7) * w(hy, .022, .030) * (hx > -.03), w(np.sin(hy * 330 + hx * 120), .35, .8) * w(np.abs(z), .040, .046) * (hx < .03) * (hy < .02))
    c = gin * (1 + .07 * n(150))[:, None]; c = c + (dk - c) * (s * .85)[:, None]; W = np.maximum.reduce([hd * w(hx - .7 * np.maximum(0, hy + .012) * 1.6 - .25 * np.abs(z), .024, .032), w(hx - 2.6 * np.abs(z), .030, .040) * hd * (hy < .035), w(.176 - y + (x - .09) * .9, 0, .02) * (x > .085) * (abs(z) < .045) * (y > .07) * (1 - hd * (hy > -.02)), w(.112 - y, .0, .03) * (abs(z) < .030) * (abs(x) < .12) * (y > .07), w(.036 - y, 0, .006)]); c = c + (wh - c) * np.clip(W, 0, 1)[:, None]
    ear = (hy > .046 + .9 * np.abs(np.abs(z) - .037)) & (hx > .006); c[ear] = c[ear] * .35 + srgb('#e0a295') * .65; q.c[:] = np.clip(c, 0, 1); o = [q]
    rnd = lambda r, sq=1.: [(r * math.sin(a), -r * sq * math.cos(a)) for a in np.linspace(0, math.pi, 11)]
    for s in (1, -1):
        o.append(lathe(rnd(.0116), 18, '#8d8f33', 'cherry', 80).move(*(h + [.0410, .0080, s * .0238]))); p = lathe(rnd(.0060, 1.3), 14, '#0b0b0a', 'cherry', 80); o.append(p.move(*(h + [.0477, .0076, s * .0256])))
        cap = lathe([(.0128 * math.sin(a), .0128 * math.cos(a)) for a in np.linspace(0, .90, 9)] + [(.0112 * math.sin(.90), .0112 * math.cos(.90))], 24, '#c97c38', 'fur', 80).rot(z=-.30).rot(x=s * .22); o.append(cap.move(*(h + [.0410, .0080, s * .0238]))); low = lathe([(.0126 * math.sin(a), -.0126 * math.cos(a)) for a in np.linspace(0, .58, 7)] + [(.0108 * math.sin(.58), -.0108 * math.cos(.58))], 24, '#f0e0cb', 'fur', 80).rot(z=.25); o.append(low.move(*(h + [.0410, .0080, s * .0238])))
        for a in (-.10, .05, .20): b = h + [.054, -.018, s * .013]; o.append(tube([b, b + [.008, .003 + a * .03, s * .026], b + [.000, a * .10, s * .058]], .0006, 5, '#fbf7ee', 'gull'))
    o.append(sheet_nose(h)); o.append(tube([h + [.0605, -.0125, 0], h + [.0605, -.0195, 0]], .0009, 5, '#7a3c33', 'fur')); [o.append(tube([h + [.0600, -.0195, 0], h + [.0596, -.0236, s * .0058], h + [.0568, -.0196, s * .0132]], .0009, 5, '#7a3c33', 'fur')) for s in (1, -1)]; return o
def sheet_nose(h): return lathe([(0, -.0025), (.0050, -.0010), (.0056, .0015), (0, .0032)], 14, '#d9827a', 'cherry', 60).rot(z=-1.35).move(*(h + [.0600, -.0100, 0]))
def bones():
    j = J; b = [('pelvis', j['pelvis'], (j['pelvis'] + j['loin']) / 2, .05, 0), ('loin', (j['pelvis'] + j['loin']) / 2, (j['loin'] + j['chest']) / 2, .05, 0), ('chest', (j['loin'] + j['chest']) / 2, j['chest'] + [.02, 0, 0], .055, 0), ('neck', j['neck'] - [.006, .006, 0], j['head'] - [.03, .022, 0], .045, 0), ('head', j['head'] + [-.004, 0, 0], j['nose'], .052, 0)]
    b += [(f'tail{i}', TAIL[i], TAIL[i + 1], .017, 0) for i in range(7)]
    for s, t in ((1, 'L'), (-1, 'R')): g = lambda n: flip(j[n], s); b += [('sh' + t, g('sh'), g('el'), .022, s), ('el' + t, g('el'), g('wr'), .014, s), ('wr' + t, g('wr'), g('ft'), .013, s), ('hip' + t, g('hip'), g('kn'), .030, s), ('kn' + t, g('kn'), g('hk'), .014, s), ('hk' + t, g('hk'), g('ht'), .013, s)]
    return b
MAKE['cat'] = cat; SKIN['cat'] = weights(bones(), .011); MORE['cat'] = dict(toes=[float(J['ft'][0]), float(J['ht'][0]), float(J['ft'][1])], bones=[dict(n=n, at=np.round(a, 4).tolist()) for n, a, *_ in bones()])

def fish():
    """A mackerel, for the visitor who taps the water often enough. Nose along x."""
    n, k = 26, 14; V, F, C = [], [], []; back, belly = srgb('#1f6f78'), srgb('#e8eef0')
    for i in range(n):
        t = i / (n - 1); r = .115 * math.sin(math.pi * min(1, t ** .62 * .97 + .015)) ** .8 + .004; x = .42 - .84 * t
        for j in range(k):
            a = 2 * math.pi * j / k; y = math.sin(a); V.append((x, r * y * 1.05, r * .62 * math.cos(a))); w = np.clip(.5 + 1.6 * (y - .12), 0, 1); c = belly * (1 - w) + back * w; C.append(c * (.35 if w > .8 and math.sin(t * 58 + 2 * math.sin(a * 2)) > .25 else 1))
    for i in range(n - 1):
        for j in range(k): a, b = i * k + j, i * k + (j + 1) % k; F.append((a, b, b + k, a + k))
    F += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]; o = [M(V, F, None, np.array(C), 'pane' if False else 'gloss', '', 60)]
    fin = lambda P, c='#2f7f86': solid(M([(x, y, 0) for x, y in P], [tuple(range(len(P)))], None, c, 'gloss', '', 30), .010)
    o += [fin([(-.39, .012), (-.60, .17), (-.545, .0), (-.60, -.17), (-.39, -.012)]), fin([(.06, .10), (-.02, .19), (-.10, .095)]), fin([(-.16, .08), (-.24, .125), (-.26, .05)]), fin([(-.14, -.07), (-.22, -.12), (-.24, -.045)])]
    for s in (1, -1): o.append(fin([(.17, .0), (.04, -.05), (.05, .02)]).rot(x=s * .5).move(0, -.01, s * .066)); o.append(lathe([(0, 0), (.017, 0), (.014, .008), (0, .010)], 14, '#0c1012', 'cherry', 80).rot(x=s * math.pi / 2).move(.325, .022, s * .040))
    return o
MAKE['fish'] = fish

# ---- things that can be swapped or added when somebody steps aboard. Each is lit by itself, and stands on y = 0.
LOOSE = {'tops', 'fit', 'shades', 'desk', 'tree', 'season'}
def tops():
    """What goes on the cake. Up is out of the cream."""
    o = []; t = lambda n, *q: [o.append(k.tag(n)) for k in q]; R_ = np.random.default_rng(4)
    s = lathe([(0, 0), (.055, .004), (.098, .040), (.105, .085), (.080, .150), (.040, .200), (0, .216)], 28, '#d8202c', 'cherry', 80); s.v[:, 0] *= 1.04; t('strawberry', s)
    for i in range(46): a = i * 2.4; y = .030 + .165 * i / 46; r = np.interp(y, [.03, .04, .085, .15, .20], [.088, .098, .105, .080, .040]) + .001; t('strawberry', lathe([(0, 0), (.0042, .001), (0, .0026)], 6, '#f2c14e', 'gloss').scale(1, 1, 1.5).rot(x=1.571).rot(y=a).move(r * 1.03 * math.sin(a), y, r * math.cos(a)))
    for i in range(6): a = i * 1.047; t('strawberry', solid(M([(0, .012, -.012), (.020, .010, .045), (0, -.002, .090), (-.020, .010, .045)], [(0, 1, 2, 3)], None, '#3f8a3a', 'leaf', '', 60), .004).rot(y=a))
    for k, (y, r, n) in enumerate(((.020, .050, 9), (.046, .058, 10), (.074, .054, 9), (.100, .042, 7), (.121, .022, 4))):
        for i in range(n): a = (i + k * .5) / n * 6.283; t('raspberry', lathe([(.0165 * math.sin(b), -.0165 * math.cos(b)) for b in np.linspace(0, math.pi, 7)], 10, ['#b3123c', '#c21c48', '#a50f35'][int(R_.integers(3))], 'cherry', 80).move(r * math.sin(a), y, r * math.cos(a)))
    t('raspberry', lathe([(0, .0), (.045, .01), (.05, .08), (.02, .13), (0, .132)], 14, '#8a0c2c', 'cherry', 80))
    c = lathe([(.0, .02), (.05, .0), (.085, .030), (.098, .08), (.088, .135), (.055, .165), (.02, .158), (.0, .145)], 28, '#8f0d1f', 'cherry', 80); t('cherry', c, tube(curve([(0, .15, 0), (.012, .25, .008), (.05, .34, .01)], 9), .0055, 6, '#6b7a2f', 'leaf'))
    for i in range(14): a = i / 14 * 6.283; t('daisy', solid(M([(-.010, .028, .02), (.010, .028, .02), (.024, .042, .085), (.013, .036, .122), (-.013, .036, .122), (-.024, .042, .085)], [(0, 1, 2, 3, 4, 5)], None, '#fdfcf6', 'icing', '', 60), .006).rot(y=a))
    t('daisy', lathe([(0, .0), (.034, .010), (.040, .032), (.026, .052), (0, .058)], 18, '#f2b01e', 'icing', 80), lathe([(0, -.03), (.012, -.03), (.012, .02), (0, .02)], 8, '#5d8a3a', 'leaf'))
    for i in range(10): t('candle', lathe([(.026, 0), (.026, .034)], 16, '#ffffff' if i % 2 else '#e2532b', 'icing', 60).move(0, i * .034 - .02, 0))
    t('candle', lathe([(0, .32), (.026, .318)], 16, '#ffffff', 'icing'), bar_((0, .318, 0), (0, .352, 0), .004, '#2b2320')); t('candle', lathe([(0, .336), (.013, .350), (.018, .372), (.010, .405), (0, .432)], 14, '#ffd27a', 'bulb', 80))
    return o
MAKE['tops'] = tops
from models import bar, ring
def bar_(a, b, r, c): return bar(a, b, r, c, 'rubber', 6)
def fit():
    """Furniture for the flat: three more of each piece, to match the ones it is moored with."""
    o = []; t = lambda n, *q: [o.append(k.tag(n)) for k in q]; cl = 'cloth'; f = lambda r, h, c, m, x=0, z=0, y=0: lathe([(0, y), (r, y), (r, y + h), (0, y + h)], 14, c, m, 40).move(x, 0, z)
    c = '#efe5d2' # Cloud: fat cream cushions
    t('sofa0', box(2.10, .26, .90, .12, 4, c, cl).move(0, .06, 0), *[box(.70, .24, .72, .11, 4, '#f4ecdc', cl).move(x, .26, .08) for x in (-.62, .06, .68)], *[box(.74, .46, .30, .14, 4, c, cl).rot(x=-.12).move(x, .34, -.30) for x in (-.66, .02, .70)], *[box(.30, .48, .86, .14, 4, c, cl).move(s * .98, .10, 0) for s in (-1, 1)], box(.44, .40, .16, .075, 3, '#b9c7b0', cl).rot(x=-.35).rot(y=.3).move(-.60, .46, .0))
    c = '#3a2a22' # Low leather
    t('sofa2', box(2.15, .10, .84, .02, 2, '#15120f', 'gloss').move(0, .08, 0), *[box(.70, .20, .78, .035, 3, c, 'varnish').move(x, .19, .03) for x in (-.71, 0, .71)], *[box(.70, .30, .17, .035, 3, c, 'varnish').rot(x=-.10).move(x, .36, -.32) for x in (-.71, 0, .71)], *[box(.10, .34, .84, .03, 3, c, 'varnish').move(s * 1.09, .14, 0) for s in (-1, 1)], *[f(.02, .08, '#c9d0d2', 'steel', s * .98, z) for s in (-1, 1) for z in (-.34, .34)])
    w = '#c89a62' # Cedar slat
    t('sofa3', *[box(2.10, .05, .06, .01, 1, w, 'wood').move(0, .20, z) for z in np.linspace(-.38, .38, 7)], *[box(.05, .44, .05, .008, 1, w, 'wood').move(s * 1.03, 0, z) for s in (-1, 1) for z in (-.40, .40)], *[box(.05, .05, .86, .008, 1, w, 'wood').move(s * 1.03, .44, 0) for s in (-1, 1)], *[box(.035, .44, .03, .006, 1, w, 'wood').move(x, .24, -.40) for x in np.linspace(-.98, .98, 19)], box(2.12, .05, .05, .008, 1, w, 'wood').move(0, .66, -.40), *[box(.98, .13, .72, .045, 3, '#e9e4d6', cl).move(s * .50, .25, .02) for s in (-1, 1)], *[box(.92, .34, .12, .05, 3, '#e9e4d6', cl).rot(x=-.14).move(s * .50, .37, -.28) for s in (-1, 1)])
    n = 40; ar = lambda r, a0, a1: [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(a0, a1, n)] # Teddy tub
    back = solid(sheet(lambda u, v: ((.37 + .02 * v) * math.sin(1.25 + u * 3.78), .10 + .58 * v * (1 - .32 * abs(2 * u - 1) ** 3), (.37 + .02 * v) * math.cos(1.25 + u * 3.78)), 36, 8, '#efe6d6', cl), .13); back.smooth = 80
    t('chair0', back, lathe([(0, .10), (.34, .10), (.37, .16), (.37, .34), (.33, .40), (0, .41)], 32, '#f5eee1', cl, 80), lathe([(0, 0), (.20, 0), (.20, .10), (0, .10)], 24, '#7a4d28', 'wood'))
    c = '#8a4a22' # Leather sling
    sl = solid(sheet(lambda u, v: ((u - .5) * .58, np.interp(v, [0, .12, .5, .62, 1], [.40, .37, .27, .33, .88]), np.interp(v, [0, .12, .5, .62, 1], [.36, .28, -.12, -.22, -.42])), 8, 22, c, 'varnish'), .022); sl.smooth = 80
    t('chair2', sl, *[bar((s * .31, .0, .34), (s * .31, .90, -.44), .015, '#1c1c1e', 'gloss', 8) for s in (-1, 1)], *[bar((s * .31, .0, -.36), (s * .31, .46, .38), .015, '#1c1c1e', 'gloss', 8) for s in (-1, 1)], *[bar((-.31, y, z), (.31, y, z), .013, '#1c1c1e', 'gloss', 8) for y, z in ((.40, .36), (.89, -.43), (.02, .33), (.02, -.34))])
    t('chair3', box(.60, .10, .60, .04, 3, '#7f8f6a', cl).move(0, .05, .06), box(.52, .04, .54, .01, 1, '#a4713f', 'wood').move(0, .01, .02), *[box(.045, .58, .03, .008, 1, '#a4713f', 'wood').rot(x=-.22).move(x, .04, -.25) for x in np.linspace(-.20, .20, 5)], box(.52, .08, .035, .012, 2, '#a4713f', 'wood').rot(x=-.22).move(0, .58, -.375)) # Zaisu
    t('lamp0', lathe([(0, 0), (.17, 0), (.17, .02), (.03, .05), (.022, .10), (.022, 1.30), (0, 1.30)], 28, '#f2ead9', 'gloss', 40), lathe([(.02, 1.33), (.30, 1.27), (.335, 1.29), (.30, 1.42), (.20, 1.52), (.08, 1.565), (0, 1.57)], 40, '#fbeccb', 'shade', 80)) # Mushroom
    arc_ = curve([(-.42, .06, 0), (-.44, 1.0, 0), (-.30, 1.65, 0), (.12, 1.92, 0), (.46, 1.72, 0), (.52, 1.56, 0)], 40)
    t('lamp1', box(.30, .07, .30, .02, 2, '#f0eee8', 'gloss').move(-.42, 0, 0), tube(arc_, .014, 10, '#d5dadc', 'steel'), lathe([(.17, 1.38), (.165, 1.45), (.12, 1.53), (.04, 1.57), (0, 1.572)], 36, '#d5dadc', 'steel', 80).move(.52, 0, 0), lathe([(0, 1.36), (.05, 1.375), (.06, 1.42), (.03, 1.47), (0, 1.475)], 18, '#ffd9a0', 'bulb', 80).move(.52, 0, 0)) # Chrome arc
    t('lamp2', box(.34, .025, .20, .006, 1, '#18181a', 'gloss'), bar((0, .02, 0), (0, 1.84, 0), .011, '#18181a', 'gloss', 8), box(.045, 1.30, .045, .006, 1, '#18181a', 'gloss').move(.03, .50, 0), box(.030, 1.24, .012, .003, 1, '#ffe0aa', 'bulb').move(.03, .53, .024)) # Light bar
    bl = [(1.12 * (1 + .10 * math.sin(2 * a + .6) + .06 * math.sin(3 * a)) * math.sin(a), .72 * (1 + .12 * math.sin(2 * a + 2) + .05 * math.cos(5 * a)) * math.cos(a)) for a in np.linspace(0, 6.2832, 73)[:-1]]
    k = len(bl); v = [(0, .036, 0)] + [(x * s, y, z * s) for s, y in ((.5, .035), (.96, .034), (1, .018), (.99, .0)) for x, z in bl]; F_ = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [(1 + j * k + i, 1 + (j + 1) * k + i, 1 + (j + 1) * k + (i + 1) % k, 1 + j * k + (i + 1) % k) for j in range(3) for i in range(k)]; t('rug0', M(v, F_, None, '#f1e8d8', cl, '', 60)) # Pebble
    t('rug2', box(2.36, .022, 1.62, .006, 1, '#33363a', cl), *[box(.012, .005, 1.50, 0, 0, '#d9d4c8', cl).move(x, .020, 0) for x in np.linspace(-1.05, 1.05, 8)], *[box(2.24, .005, .012, 0, 0, '#d9d4c8', cl).move(0, .020, z) for z in np.linspace(-.70, .70, 6)]) # Grid
    t('rug3', box(2.30, .018, 1.58, .004, 1, '#c3bd84', cl), *[box(.006, .003, 1.56, 0, 0, '#a7a268', cl).move(x, .0170, 0) for x in np.linspace(-1.10, 1.10, 45)], *[box(2.32, .024, .08, .004, 1, '#2f4a3f', cl).move(0, 0, s * .77) for s in (-1, 1)]) # Igusa
    return o
MAKE['fit'] = fit
def shades():
    """The other three Wideshade shapes, from the same curves as the real site."""
    o = []; R0 = 1.02; ar = {'sh1': [(.1, .86), (.15, .85), (.985, .03), (1, 0)], 'sh2': [(.1, 1.02), (.17, 1), (.22, .93)] + [(.22 + .78 * (i / 16) ** 2.3, .93 - .93 * (i / 16) ** .95) for i in range(1, 17, 2)], 'sh3': [(.1, .5), (.24, .48), (.27, .44)] + [(.27 + .73 * i / 12, .44 - .44 * (i / 12) ** 1.7) for i in range(1, 13)]}
    for n, p in ar.items():
        p = [(r * R0, y * R0) for r, y in p][::-1]; N = 3 if n == 'sh1' else 1; q = []; [q.extend([(a[0] + (b[0] - a[0]) * k / N, a[1] + (b[1] - a[1]) * k / N) for k in range(N)]) for a, b in zip(p, p[1:])]; p = q + [p[-1]]; y = p[-1][1]
        for k in (solid(lathe(p, 56, '#ffffff', 'tint', 60), .03), solid(lathe([(r * .972 - .004, t_ * .965 - .006) for r, t_ in p], 56, '#f6efdc', 'shade', 60), .008), lathe([(0, y - .02), (.12, y - .02), (.12, y + .06), (.06, y + .12), (.05, y + .18), (0, y + .18)], 28, '#c8963e', 'brass'), solid(lathe([(R0 + .004, -.012), (R0 + .004, .02)], 56, '#c8963e', 'brass', 60), .012), bar((0, y + .1, 0), (0, 1.0, 0), .014, '#1d1d1d', 'rubber', 8) if y < .8 else lathe([(0, y), (.04, y)], 8, '#c8963e', 'brass')): o.append(k.tag(n))
    return o
MAKE['shades'] = shades

TILT = .50
def desk():
    """Where the owner works: an oak stand on the quay with a tablet on it, facing z. The glass is its own piece, flat at the origin, so the page can write on it."""
    oak, dk, br = '#b98550', '#23282b', '#c8963e'; o = [box(.40, .035, .34, .012, 2, dk, 'iron'), box(.46, .02, .40, .006, 1, dk, 'iron').move(0, -.004, 0), box(.095, 1.02, .075, .012, 2, oak, 'varnish').move(0, .03, 0), box(.15, .06, .13, .014, 2, br, 'brass').move(0, .035, 0), *[lathe([(.0, 0), (.012, 0), (.010, .008), (0, .010)], 10, br, 'brass').move(x, .035, z) for x in (-.16, .16) for z in (-.13, .13)]]
    top = [box(.92, .70, .030, .014, 3, oak, 'varnish').move(0, -.35, -.052), box(.76, .59, .030, .020, 4, dk, 'gloss').move(0, -.295, -.022), box(.92, .036, .085, .010, 2, oak, 'varnish').move(0, -.375, -.005), *[box(.050, .040, .022, .006, 2, br, 'brass').move(x, y, .0) for x in (-.25, .25) for y in (-.312, .274)]]
    top += [bar((-.30, -.330, .012), (-.12, -.330, .012), .0055, '#e0a02c', 'gloss', 6), bar((-.12, -.330, .012), (-.098, -.330, .012), .004, '#efd9b0', 'wood', 6), bar((-.098, -.330, .012), (-.090, -.330, .012), .002, '#1c1c1c', 'gloss', 5), bar((-.32, -.330, .012), (-.30, -.330, .012), .0058, '#d8716a', 'rubber', 6)]
    bell = [lathe([(0, 0), (.058, 0), (.060, .010), (.0, .012)], 28, dk, 'gloss'), lathe([(.050, .014), (.052, .018), (.046, .038), (.026, .052), (0, .055)], 28, br, 'brass', 80), lathe([(0, .054), (.006, .056), (.009, .066), (0, .070)], 14, br, 'brass', 80)]
    shelf = [box(.20, .022, .20, .008, 2, oak, 'varnish').move(.52, .93, 0), bar((.05, .80, 0), (.46, .925, 0), .012, br, 'brass', 8)] + [q.move(.53, .952, 0) for q in bell]
    o += [q.rot(x=-TILT).move(0, 1.22, .02) for q in top] + shelf + [box(.16, .16, .05, .012, 2, br, 'brass').rot(x=-TILT).move(0, 1.03, -.075)]
    n, m = 8, 6; g = M([((i / n - .5) * .68, (j / m - .5) * .51, 0) for i in range(n + 1) for j in range(m + 1)], [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)], None, '#ffffff', 'screen', 'scr', 180); return o + [g]
MAKE['desk'] = desk
