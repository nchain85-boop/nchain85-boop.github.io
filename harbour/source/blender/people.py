"""The people who work on the quay. One body, dressed several ways; the page picks the clothes, their colours and what they carry. Facing +x."""
import math, numpy as np
from kit import M, srgb, lathe, tube, curve, solid
from models import box, ring, bar
import small
from small import seg, egg, melt, flesh, MAKE, SKIN, MORE, weights, flip
J = dict(pelvis=(0, .94, 0), spine=(-.005, 1.08, 0), chest=(0, 1.24, 0), neck=(.0, 1.45, 0), head=(.012, 1.515, 0), top=(.02, 1.72, 0), hip=(0, .90, .095), kn=(.012, .50, .105), an=(-.012, .10, .110), toe=(.12, .03, .118), sh=(-.005, 1.385, .175), el=(-.018, 1.170, .335), wr=(.006, .960, .470), hd=(.014, .892, .514))
J = {k: np.array(v) for k, v in J.items()}
def body():
    j = J; o = []; NZ = lambda P, k, a: a * (np.sin(P[..., 0] * k + P[..., 1] * k * .6) * np.sin(P[..., 1] * k * 1.1 + 1) * np.sin(P[..., 2] * k + 2))
    fold = lambda P, a: a * np.sin(P[..., 1] * 62 + 5 * np.sin(P[..., 2] * 13) + 4 * np.sin(P[..., 0] * 17))
    def put(f, lo, hi, step, keep, m, c, node='', var=.05):
        v, t = flesh(f, lo, hi, step, keep); q = M(v, t, None, '#ffffff', m, smooth=180); q.c[:] = np.clip(srgb(c) * (1 + var * np.sin(v[:, 0] * 40 + v[:, 1] * 31) * np.sin(v[:, 2] * 37))[:, None], 0, 1); q.node = node; o.append(q); return q
    def legs(P):
        d = egg(P, j['pelvis'] + [-.005, -.01, 0], (.125, .13, .165))
        for s in (1, -1): g = lambda n: flip(j[n], s); d = melt(d, seg(P, g('hip'), g('kn'), .090, .070), .04); d = melt(d, seg(P, g('kn'), g('an') + [0, .16, 0], .070, .074), .03)
        return d + fold(P, .0035) * (P[..., 1] < .85)
    put(legs, (-.2, .18, -.24), (.2, 1.1, .24), .011, 2600, 'cloth', '#33445a')
    def boots(P):
        d = np.full(P.shape[:-1], 9.)
        for s in (1, -1): g = lambda n: flip(j[n], s); a = g('an'); b = seg(P, a + [.004, .24, 0], a + [0, .02, 0], .082, .062); b = melt(b, egg(P, a + [.052, -.045, .004 * s], (.135, .060, .060)), .05); b = np.maximum(b, -(P[..., 1] - .003)); b = np.maximum(b, P[..., 1] - .345); d = np.minimum(d, b)
        return d
    put(boots, (-.14, -.01, -.24), (.24, .37, .24), .009, 1900, 'gloss', '#2c3a33')
    def tors(P, k=0):
        d = melt(egg(P, j['spine'] + [.0, -.05, 0], (.140 + k, .22, .180 + k)), egg(P, j['chest'] + [-.004, .03, 0], (.138 + k, .21, .205 + k)), .06); d = melt(d, seg(P, flip(j['sh'], 1), flip(j['sh'], -1), .082 + k * .6, .082 + k * .6), .05)
        for s in (1, -1): g = lambda n: flip(j[n], s); d = melt(d, seg(P, g('sh'), g('el'), .072 + k * .7, .058 + k * .8), .03); d = melt(d, seg(P, g('el'), g('wr'), .058 + k * .8, .046 + k * 1.1), .02)
        return d
    def jumper(P): d = tors(P); d = melt(d, seg(P, j['neck'] - [0, .03, 0], j['neck'] + [.004, .035, 0], .070, .064), .02); d = np.maximum(d, .87 - P[..., 1]); return d + fold(P, .0028)
    put(jumper, (-.26, .80, -.56), (.26, 1.53, .56), .0105, 4200, 'knit', '#ffffff', 'jumper')
    def coat(P):
        y = P[..., 1]; fl = np.clip((1.10 - y) / .45, 0, 1); d = tors(P, .022); sk = np.sqrt((P[..., 0] / (.150 + .065 * fl)) ** 2 + (P[..., 2] / (.200 + .060 * fl)) ** 2) - 1; sk = np.maximum(sk * .15, y - 1.2); sk = np.maximum(sk, .60 + .012 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 5) - y); d = melt(d, sk, .03); d = melt(d, seg(P, j['neck'] + [0, -.03, 0], j['neck'] + [.004, .055, 0], .098, .088), .02); d = np.maximum(d, -(seg(P, j['neck'] + [0, -.0, 0], j['neck'] + [.01, .16, 0], .074, .085)))
        hollow = np.maximum(np.sqrt((P[..., 0] / (.130 + .065 * fl)) ** 2 + (P[..., 2] / (.180 + .060 * fl)) ** 2) * .15 - .15, y - .80); return np.maximum(d, -hollow) + fold(P, .003)
    put(coat, (-.30, .56, -.58), (.30, 1.55, .58), .0105, 5200, 'oil', '#ffffff', 'coat', .02)
    for i in range(4): q = lathe([(0, 0), (.016, 0), (.016, .008), (0, .011)], 12, '#2c3a33', 'gloss').rot(z=-math.pi / 2).move(.174 + (.018 if i > 2 else 0) + .004 * i, 1.33 - i * .155, .0); q.node = 'coat'; o.append(q)
    def hands(P):
        d = np.full(P.shape[:-1], 9.)
        for s in (1, -1): g = lambda n: flip(j[n], s); d = np.minimum(d, melt(melt(egg(P, g('hd') + [0, .006, 0], (.038, .056, .026)), seg(P, g('wr') - [0, .0, 0], g('hd'), .030, .028), .02), seg(P, g('hd') + [.02, .03, -.012 * s], g('hd') + [.048, -.01, -.022 * s], .014, .012), .012))
        return d
    put(hands, (-.07, .80, -.60), (.12, 1.02, .60), .0075, 900, 'skin', '#ffffff')
    h = j['head'] + [.006, .085, 0]
    def head(P):
        d = melt(egg(P, h + [-.008, .02, 0], (.098, .108, .086)), egg(P, h + [.022, -.040, 0], (.074, .072, .064)), .04); d = melt(d, seg(P, j['neck'] - [0, .04, 0], h + [-.02, -.05, 0], .056, .054), .03); d = melt(d, seg(P, h + [.088, .012, 0], h + [.112, -.018, 0], .010, .019), .016); d = melt(d, seg(P, h + [.080, .034, .03], h + [.080, .034, -.03], .017, .017), .02)
        for s in (1, -1): d = melt(d, egg(P, h + [-.010, -.002, s * .088], (.022, .030, .012)), .008)
        return d
    put(head, (-.13, 1.39, -.13), (.17, 1.75, .13), .0075, 2200, 'skin', '#ffffff', var=.02)
    for s in (1, -1): e = lathe([(0, -.0085), (.0075, -.004), (.0085, 0), (.0075, .004), (0, .0085)], 12, '#1b1a18', 'cherry', 80); o.append(e.move(*(h + [.0835, .010, s * .031])))
    o.append(tube([h + [.083, -.050, a] for a in np.linspace(-.024, .024, 7)], .0048, 6, '#8d4a3c', 'cloth'))
    def hair(P): d = egg(P, h + [-.010, .024, 0], (.108, .114, .097)); return np.maximum(d, np.maximum(P[..., 0] - h[0] - .012 - 1.15 * (P[..., 1] - h[1] - .012), (P[..., 0] > h[0] - .035) * 1. * (h[1] - .035 - P[..., 1]))) + NZ(P, 120, .003)
    put(hair, (-.16, 1.46, -.13), (.14, 1.77, .13), .0085, 1100, 'cloth', '#4a3223', 'hair', .15)
    def bun(P): return egg(P, h + [-.118, .038, 0], (.040, .042, .042)) + NZ(P, 130, .003)
    put(bun, (-.19, 1.58, -.07), (-.05, 1.72, .07), .008, 260, 'cloth', '#4a3223', 'bun', .15)
    def beard(P): d = egg(P, h + [.026, -.070, 0], (.082, .068, .078)); d = np.maximum(d, P[..., 1] - h[1] + .026 - 1.1 * np.abs(P[..., 2]) * (np.abs(P[..., 2]) > .03)); return np.maximum(d, -(egg(P, h + [.092, -.046, 0], (.020, .010, .026)))) + NZ(P, 110, .004)
    put(beard, (-.08, 1.42, -.11), (.14, 1.63, .11), .0078, 900, 'cloth', '#d8d2c6', 'beard', .1)
    def beanie(P): d = egg(P, h + [-.014, .046, 0], (.112, .098, .103)); c = P[..., 1] - (h[1] + .052 + .25 * (P[..., 0] - h[0])); d = np.maximum(d, -c); r = np.sqrt(((P[..., 0] - h[0] + .014) / .112) ** 2 + (P[..., 2] / .103) ** 2) * .107; return melt(d, np.sqrt((r - .104) ** 2 * 1.4 + np.maximum(np.abs(c - .018) - .016, 0) ** 2) - .012, .006) + .0014 * np.sin(np.arctan2(P[..., 2], P[..., 0] - h[0]) * 40)
    put(beanie, (-.17, 1.56, -.15), (.15, 1.79, .15), .0075, 1700, 'cloth', '#c8452a', 'beanie')
    br = []; n = 40 # sou'wester: a crown and a brim that is long behind
    for k, (r, y) in enumerate(((.0, .150), (.05, .146), (.088, .118), (.106, .060), (.112, .045), (.165, .026), (.168, .020), (.112, .036), (.104, .044), (.0, .10))):
        for i in range(n): a = i / n * 2 * math.pi; b = 1 + (.42 * max(0, -math.cos(a)) if r > .15 else 0); br.append((h[0] - .012 + r * b * math.cos(a) * 1.04, h[1] + y - (.035 * max(0, -math.cos(a)) + .012 * abs(math.sin(a)) if r > .15 else 0) + .02, r * math.sin(a)))
    q = M(br, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(9) for i in range(n)], None, '#ffffff', 'oil', smooth=60); q.node = 'souwester'; o.append(q); return o
def bones():
    j = J; b = [('pelvis', j['pelvis'], j['spine'], .12, 0), ('spine', j['spine'], j['chest'], .13, 0), ('chest', j['chest'], j['neck'], .13, 0), ('neck', j['neck'], j['head'], .055, 0), ('head', j['head'] + [0, .03, 0], j['top'], .085, 0)]
    for s, t in ((1, 'L'), (-1, 'R')): g = lambda n: flip(j[n], s); b += [('hip' + t, g('hip'), g('kn'), .085, s), ('kn' + t, g('kn'), g('an'), .07, s), ('an' + t, g('an'), g('toe'), .06, s), ('sh' + t, g('sh') + [0, -.03, .02 * s], g('el'), .065, s), ('el' + t, g('el'), g('wr'), .05, s), ('wr' + t, g('wr') - [0, .015, 0], g('hd'), .035, s)]
    return b
def skin():
    B = bones(); f = weights(B, .035); names = [x[0] for x in B]
    def fn(P):
        ix, q = f(P); W = np.zeros((len(P), len(B))); np.put_along_axis(W, ix, q.astype('f8'), 1); y = P[:, 1]
        W[y > 1.575] = 0; W[y > 1.575, names.index('head')] = 1                      # hats and hair go with the head
        for i, n in enumerate(names): # the skirt of a coat hangs from the hips but gives with the thighs; hands do not pull on it
            if n[:2] in ('sh', 'el', 'wr'): W[:, i] *= np.abs(P[:, 2]) > (.150 if n[:2] == 'sh' else .250)
        sk = (y < .92) & (y > .56) & (np.hypot(P[:, 0] / .15, P[:, 2] / .20) > .98) & (np.abs(P[:, 2]) < .29) & (W[:, [names.index(a + t) for a in ('el', 'wr') for t in 'LR']].sum(1) < 60); W[sk] = 0; k = np.clip((.90 - y[sk]) / .3, 0, 1) * .55; s_ = np.clip(P[sk, 2] / .1 + .5, 0, 1); W[sk, names.index('pelvis')] = 1 - k; W[np.where(sk)[0], names.index('hipL')] = k * s_; W[np.where(sk)[0], names.index('hipR')] = k * (1 - s_)
        W = np.maximum(W, 0); W[W.sum(1) == 0, 0] = 1; ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= w.sum(1, keepdims=True); q = np.round(w * 255); q[:, 0] += 255 - q.sum(1); return ix, q
    return fn
MAKE['person'] = body; SKIN['person'] = skin(); MORE['person'] = dict(bones=[dict(n=n, at=np.round({'sh': flip(J['sh'], 1 if n[-1] == 'L' else -1)}.get(n[:2], a), 4).tolist()) for n, a, *_ in bones()])
def props():
    o = []; put = lambda q, n: (setattr(q, 'node', n), o.append(q))[1]
    # a crate, held from below: middle at nought
    for i in range(4):
        for s in (-1, 1): put(box(.50, .075, .016, .004, 1, '#c99a5e', 'wood').move(0, -.17 + i * .085, s * .17), 'crate'); put(box(.016, .075, .33, .004, 1, '#bf8f55', 'wood').move(s * .245, -.17 + i * .085, 0), 'crate')
    put(box(.48, .02, .32, .004, 1, '#a87a45', 'wood').move(0, -.17, 0), 'crate')
    for i in range(30): a = i * 2.4; put(lathe([(0, 0), (.03, .012), (.036, .034), (.028, .058), (0, .066)], 10, ['#e9b02e', '#d8432a', '#7fa53c'][i % 3], 'gloss', 60).move(.19 * math.cos(a) * ((i % 7) / 7) ** .5 * 1.05, .10 + .02 * math.sin(i * 5), .115 * math.sin(a) * ((i % 5) / 5) ** .5 * 1.05), 'crate')
    # a broom, along y, bristles at the bottom
    put(bar((0, .10, 0), (0, 1.45, 0), .0135, '#c99a5e', 'wood'), 'broom'); put(box(.055, .05, .38, .01, 1, '#a4713f', 'wood').move(0, .10, 0), 'broom')
    for i in range(60): z = -.175 + .35 * ((i % 20) / 19); x = -.018 + .018 * (i // 20); put(bar((x, .11, z), (x * 2.2 + .012 * math.sin(i), .0, z * 1.05), .0055, '#8c5b2c', 'rope', 5), 'broom')
    # an umbrella, handle at nought
    put(bar((0, -.05, 0), (0, .98, 0), .010, '#2a2a2c', 'iron'), 'umbrella'); n = 8; v = []; R = .62
    for k in range(9):
        r = k / 8
        for i in range(n * 4): a = i / (n * 4) * 2 * math.pi; sc = 1 - .10 * abs(math.sin(a * n / 2)) ** 1.0 * r; v.append((R * r * sc * math.cos(a), .98 - .27 * r ** 2.1 + .03 * abs(math.sin(a * n / 2)) * r, R * r * sc * math.sin(a)))
    m = n * 4; put(solid(M(v, [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(8) for i in range(m)], None, '#ffffff', 'oil', smooth=40), .004), 'umbrella')
    for i in range(n): a = i / n * 2 * math.pi; put(tube([(R * r * math.cos(a), .97 - .27 * r ** 2.1, R * r * math.sin(a)) for r in np.linspace(.03, 1.0, 9)], .004, 5, '#2a2a2c', 'iron'), 'umbrella')
    # a rod: held at nought, leaning away along +x; and a mug
    put(tube([(-.25, -.10, 0), (.5, .28, 0), (1.3, .62, 0), (2.0, .80, 0), (2.5, .84, 0)], [.014, .012, .008, .005, .003], 8, '#6b3f22', 'varnish'), 'rod'); put(lathe([(0, -.02), (.04, -.02), (.04, .02), (0, .02)], 16, '#2f3639', 'iron').rot(x=math.pi / 2).move(.05, -.03, .02), 'rod'); put(solid(lathe([(0, 0), (.036, 0), (.040, .09)], 20, '#f1eee4', 'gloss'), .004), 'mug'); put(ring(.024, .006, 16, 6, '#f1eee4', 'gloss').move(.055, .045, 0), 'mug')
    # a mallet
    put(bar((0, -.10, 0), (0, .24, 0), .014, '#c99a5e', 'wood'), 'mallet'); put(lathe([(0, -.085), (.045, -.085), (.052, 0), (.045, .085), (0, .085)], 16, '#8a5d33', 'wood').rot(z=math.pi / 2).move(0, .26, 0), 'mallet'); return o
MAKE['props'] = props
