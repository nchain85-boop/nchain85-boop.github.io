"""Small things that stand on the quay: the lamp posts and the harbour cat (and who works there, in people.py). Metres, x right, y up, z towards you."""
import math, numpy as np
from kit import M, srgb, lathe, tube, curve, solid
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
