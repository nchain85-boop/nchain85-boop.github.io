"""What each boat carries. Every piece stands on y = 0, the hatch or deck; `node` names a part that can move by itself."""
import math, numpy as np
from kit import M, join, srgb, lathe, curve, tube, sheet, solid
from models import box, ring, text, bar, R, blob
F = 'fonts/'
def put(o, q, x=0, y=0, z=0, node=''): q.move(x, y, z); q.node = node; o.append(q); return q
def hatch(w, d, h=.24, c='#f1ebdd'):
    o = [box(w, h, d, .02, 1, c, 'gloss')]; o += [box(w + .14, .07, .10, .015, 1, '#a8642f', 'varnish').move(0, h - .03, s * d / 2) for s in (-1, 1)] + [box(.10, .07, d + .1, .015, 1, '#a8642f', 'varnish').move(s * w / 2, h - .03, 0) for s in (-1, 1)]
    n = round((d - .1) / .165)
    for k in range(n): q = box(w - .1, .03, (d - .1) / n - .008, .006, 1, '#ffffff', 'wood'); q.c[:] = np.clip(srgb('#c79a62') * R.uniform(.86, 1.12), 0, 1); o.append(q.move(0, h - .005, -(d - .1) / 2 + (k + .5) * (d - .1) / n))
    return o, h + .025
def word(s, size, c, font, depth=.012, m='gloss', x=0, y=0, z=0, left=False, gap=1.):
    q = text(s, size, depth, c, m, F + font, 0, 2, gap)
    if left: q.v[:, 0] -= q.v[:, 0].min()
    return q.move(x, y, z)
def cover():
    o, h = hatch(4.7, 2.3); W, H = 3.5, 2.15; B = []; x0, x1 = -1.12, 1.62; hx = lambda t: x0 + (x1 - x0) * (t - 7) / 11
    B += [box(W, H, .09, .03, 2, '#fbfbf8', 'gloss'), box(W + .1, .10, .16, .02, 1, '#20242c', 'gloss').move(0, -.06, 0), box(W + .1, .10, .16, .02, 1, '#20242c', 'gloss').move(0, H - .04, 0)] + [box(.10, H + .1, .16, .02, 1, '#20242c', 'gloss').move(s * W / 2, -.05, 0) for s in (-1, 1)]
    B.append(word('Today', .22, '#15171c', 'cover.ttf', x=-1.62, y=1.82, z=.05, left=True))
    for t in range(7, 19, 2): B.append(word(str(t), .10, '#545963', 'cover.ttf', x=hx(t), y=1.66, z=.05)); B.append(box(.008, 1.52, .004, 0, 0, '#d5d9da', 'gloss').move(hx(t), .08, .048))
    rows = [('Theo', 7, 13, '#fff04d'), ('Mina', 9, 17, '#8ce6ff'), ('Oscar', 10, 16, ''), ('Priya', 12, 18, '#ff9fd0'), ('Hugo', 7, 11.5, '#a8f05f')]
    for i, (n, a, b, c) in enumerate(rows):
        y = 1.36 - i * .30; B.append(word(n, .13, '#15171c', 'cover.ttf', x=-1.66, y=y + .06, z=.05, left=True)); w = hx(b) - hx(a); m = (hx(a) + hx(b)) / 2
        if c: B.append(box(w, .21, .05, .02, 2, c, 'gloss').move(m, y, .06))
        else:
            B += [box(w, .018, .02, 0, 0, '#d8262f', 'gloss').move(m, y + e, .055) for e in (0, .195)] + [box(.018, .21, .02, 0, 0, '#d8262f', 'gloss').move(m + s * w / 2, y, .055) for s in (-1, 1)]
            q = box(w - .03, .20, .06, .02, 2, '#fff04d', 'gloss').move(m, y, .062); q.node = 'fill'; B.append(q); 
            for who in ('Elsie', 'Dev'): q = word(who, .12, '#15171c', 'cover.ttf', x=m, y=y + .055, z=.128); q.node = 'fill' + who[0]; B.append(q)
    for q in B: k = q.node; q.rot(x=-.05).rot(y=.10); put(o, q, -.75, h + .34, -.35, k)
    for s in (-1, 1): o += [box(.12, .42, .12, .015, 1, '#20242c', 'gloss').move(-.75 + s * 1.45 * math.cos(.1), h - .02, -.35 - s * 1.45 * math.sin(.1)), box(.12, .09, .95, .015, 1, '#20242c', 'gloss').move(-.75 + s * 1.45, h - .02, -.30 - s * .14)]
    P = [box(.98, 1.92, .10, .045, 3, '#15171c', 'gloss'), box(.88, 1.80, .012, .004, 1, '#fbfbf8', 'gloss').move(0, .06, .05), box(.28, .05, .012, .004, 1, '#15171c', 'gloss').move(0, 1.76, .058), box(.78, .62, .02, .01, 1, '#fff04d', 'gloss').move(0, .82, .058), box(.78, .24, .03, .012, 1, '#15171c', 'gloss').move(0, .48, .058).tag('yes'), word('Yes, I can', .095, '#fff04d', 'cover.ttf', x=0, y=.565, z=.092).tag('yes'), box(.78, .20, .02, .012, 1, '#e8ebeb', 'gloss').move(0, .22, .058), word('Not today', .08, '#15171c', 'cover.ttf', x=0, y=.29, z=.082)]
    P += [word('Hello, ' + n, .125, '#15171c', 'cover.ttf', x=-.37, y=1.54, z=.058, left=True).tag('hi' + n[0]) for n in ('Elsie', 'Dev')]
    P += [word(t, z_, '#15171c', 'cover.ttf', x=-.33, y=y_, z=.082, left=True).tag(n) for n, t, z_, y_ in (('ask', 'Oscar is off sick.', .078, 1.29), ('ask', 'Can you cover', .092, 1.10), ('ask', '10 to 4?', .092, .96), ('ta', 'Thank you.', .092, 1.27), ('ta', 'See you', .092, 1.10), ('ta', 'at 10.', .092, .96))]
    for q in P: put(o, q.rot(x=-.16).rot(y=-.30), 1.72, h + .02, .18, q.node)
    o.append(box(.5, .30, .30, .02, 1, '#a4713f', 'wood').rot(y=-.3).move(1.80, h, -.12))
    c = [lathe([(0, 0), (.20, 0), (.23, .02), (.36, .30), (.40, .46), (.385, .46), (.34, .30), (.21, .05), (0, .05)], 40, '#fbfbf8', 'icing', 50), lathe([(0, .38), (.365, .38), (.365, .392), (0, .392)], 32, '#6b3f22', 'jam'), lathe([(0, .39), (.23, .39), (.22, .40), (0, .402)], 24, '#e2b98a', 'icing'), lathe([(0, -.03), (.3, -.03), (.50, .02), (.51, .04), (.3, .0), (0, .0)], 40, '#fbfbf8', 'icing', 50), tube([(.36 + .17 * math.sin(a), .25 + .13 * math.cos(a), 0) for a in np.linspace(.2, 2.9, 14)], .035, 8, '#fbfbf8', 'icing')]
    for q in c: put(o, q.scale(.9).rot(y=.5), .72, h + .03, .72)
    return o
def flat():
    o = []; W, D, H = 5.1, 2.75, 2.45; fy = .16; put(o, box(W + .1, .16, D + .1, .012, 1, '#efe9dc', 'gloss'))
    nx, nz = 16, 9; cx, cz = W / nx, D / nz # parquet in small basket squares
    for i in range(nx):
        for j in range(nz):
            for k in range(3):
                t = (i + j) % 2; q = box(cx - .006, .02, cz / 3 - .005, .003, 1, '#ffffff', 'wood') if t else box(cx / 3 - .005, .02, cz - .006, .003, 1, '#ffffff', 'wood'); q.f = [f for f in q.f if q.v[list(f)][:, 1].mean() > .012]; q.c[:] = np.clip(srgb('#b9793f') * R.uniform(.76, 1.16), 0, 1); e = (k - 1) / 3; o.append(q.move(-W / 2 + (i + .5) * cx + (0 if t else e * cx), .15, -D / 2 + (j + .5) * cz + (e * cz if t else 0)))
    o.append(box(W, .02, D, 0, 0, '#7a4d28', 'wood').move(0, .143, 0))
    wx, wy, ww, wh = 1.25, 1.0, 1.25, 1.15 # back wall with a real opening
    for w, h, x, y in ((wx - ww / 2 + W / 2, H, (-W / 2 + wx - ww / 2) / 2, 0), (W / 2 - wx - ww / 2, H, (W / 2 + wx + ww / 2) / 2, 0), (ww, wy, wx, 0), (ww, H - wy - wh, wx, wy + wh)): o.append(box(w, h, .10, .004, 1, '#ffffff', 'tint', 30).move(x, fy, -D / 2 + .02) if y == 0 else box(w, h, .10, .004, 1, '#ffffff', 'tint', 30).move(x, fy + y, -D / 2 + .02))
    o.append(box(.10, H, D, .004, 1, '#ffffff', 'tint', 30).move(-W / 2 + .02, fy, 0)); o += [box(W + .06, .06, .16, .01, 1, '#f4f0e6', 'gloss').move(0, fy + H, -D / 2 + .02), box(.16, .06, D + .06, .01, 1, '#f4f0e6', 'gloss').move(-W / 2 + .02, fy + H, 0), box(W - .1, .13, .03, .006, 1, '#f4f0e6', 'gloss').move(.05, fy, -D / 2 + .085), box(.03, .13, D - .1, .006, 1, '#f4f0e6', 'gloss').move(-W / 2 + .085, fy, 0)]
    o += [box(ww + .16, .08, .16, .01, 1, '#f4f0e6', 'gloss').move(wx, fy + wy - .04, -D / 2 + .04), box(ww + .16, .08, .14, .01, 1, '#f4f0e6', 'gloss').move(wx, fy + wy + wh - .04, -D / 2 + .03)] + [box(.07, wh, .13, .01, 1, '#f4f0e6', 'gloss').move(wx + s * ww / 2, fy + wy, -D / 2 + .03) for s in (-1, 0, 1)] + [box(ww, .04, .05, .006, 1, '#f4f0e6', 'gloss').move(wx, fy + wy + .6, -D / 2 + .03)]
    for s in (-1, 1): # curtains
        fn = lambda u, v, s=s: (wx + s * (ww / 2 - .06 + u * .32), fy + wy + wh + .1 - v * 1.62, -D / 2 + .16 + .028 * math.sin(u * 30) * (1 + .3 * v)); q = solid(sheet(fn, 40, 5, '#e9b44c', 'cloth'), .012); q.smooth = 80; o.append(q)
    o.append(bar((wx - 1.08, fy + wy + wh + .13, -D / 2 + .16), (wx + 1.08, fy + wy + wh + .13, -D / 2 + .16), .018))
    g = '#8c2f39'; S = [box(1.95, .22, .82, .06, 3, g, 'cloth').move(0, .16, 0), box(1.95, .58, .22, .08, 3, g, 'cloth').move(0, .30, -.34)] + [box(.22, .46, .84, .08, 3, g, 'cloth').move(s * .93, .16, 0) for s in (-1, 1)] + [box(.80, .17, .62, .06, 3, '#9d3641', 'cloth').move(s * .41, .36, .06) for s in (-1, 1)] + [box(.42, .40, .15, .07, 3, c, 'cloth').rot(x=-.3).rot(y=a).move(x, .50, -.10) for x, c, a in ((-.62, '#e9b44c', .25), (.60, '#2f6f73', -.2))] + [lathe([(0, 0), (.02, 0), (.032, .17), (0, .17)], 10, '#5a3a20', 'wood').move(a, 0, b) for a in (-.85, .85) for b in (-.32, .32)]
    for q in S: put(o, q, -1.05, fy, -.72, 'sofa')
    put(o, lathe([(0, 0), (.92, 0), (.92, .022), (0, .024)], 48, '#e8dcc6', 'cloth'), -.95, fy, .42, 'rug'); [put(o, lathe([(a, .022), (a, .028), (b, .028), (b, .022)], 64, c, 'cloth'), -.95, fy, .42, 'rug') for a, b, c in ((.80, .70, '#2f6f73'), (.60, .50, '#d8432a'), (.40, .30, '#e9b44c'))]
    o += [lathe([(0, .30), (.40, .30), (.43, .32), (.42, .345), (0, .345)], 40, '#a4713f', 'varnish').move(-.95, fy, .42)] + [bar((-.95 + .30 * math.cos(a), fy + .02, .42 + .30 * math.sin(a)), (-.95 + .22 * math.cos(a), fy + .31, .42 + .22 * math.sin(a)), .02, '#7a4d28', 'wood', 8) for a in (.5, 2.6, 4.7)]
    o += [box(.26, .03, .19, .006, 1, '#2f6f8f', 'gloss').rot(y=.4).move(-1.08, fy + .345, .46), box(.24, .03, .17, .006, 1, '#f4f0e6', 'gloss').rot(y=.1).move(-1.07, fy + .375, .46), lathe([(0, 0), (.04, 0), (.055, .08), (.045, .08), (.035, .012), (0, .012)], 20, '#e9b44c', 'gloss').move(-.74, fy + .345, .34)]
    bx = 2.05 # bookcase
    o += [box(.05, 1.65, .34, .006, 1, '#7a4d28', 'wood').move(bx + s * .42, fy, -1.06) for s in (-1, 1)] + [box(.84, .04, .34, .006, 1, '#7a4d28', 'wood').move(bx, fy + y, -1.06) for y in (.06, .46, .86, 1.24, 1.61)]
    for y in (.10, .50, .90, 1.28):
        x = bx - .36
        while x < bx + .30:
            w = R.uniform(.03, .065)
            if R.random() > .14: o.append(box(w, R.uniform(.2, .30), .22, .004, 1, ['#d8432a', '#2f6f73', '#f0e6d2', '#1f4a86', '#e9b44c', '#33383c'][R.integers(6)], 'gloss').move(x + w / 2, fy + y, -1.05))
            x += w + .004
    for y in (0,): # armchair and its lamp
        ch = [bar((sx * .33, .02, .30), (sx * .33, .02, -.30), .016, '#c9d0d2', 'steel', 8) for sx in (-1, 1)] + [bar((sx * .33, .02, .30), (sx * .33, .56, .26), .016, '#c9d0d2', 'steel', 8) for sx in (-1, 1)] + [bar((sx * .33, .56, .26), (sx * .33, .50, -.34), .016, '#c9d0d2', 'steel', 8) for sx in (-1, 1)] + [bar((sx * .33, .50, -.34), (sx * .30, .84, -.44), .016, '#c9d0d2', 'steel', 8) for sx in (-1, 1)] + [bar((-.33, .02, z_), (.33, .02, z_), .016, '#c9d0d2', 'steel', 8) for z_ in (-.30,)]
        for q in [box(.62, .15, .60, .06, 3, '#dba12b', 'cloth').move(0, .30, 0), box(.62, .50, .15, .06, 3, '#dba12b', 'cloth').rot(x=-.20).move(0, .42, -.26)] + ch: put(o, q.rot(y=-.75), 1.55, fy, .42, 'chair')
    lx, lz = .34, -.98; gl = [(max(.0, .235 * math.sin(a)), 1.36 - .235 * math.cos(a)) for a in np.linspace(.10, math.pi - .10, 24)]; L = [bar((.17 * math.sin(a), 0, .17 * math.cos(a)), (.05 * math.sin(a), 1.13, .05 * math.cos(a)), .012, '#a4713f', 'wood', 8) for a in (.4, 2.5, 4.6)] + [lathe(gl, 32, '#f7e3b8', 'shade', 80)] + [ring(.236 * math.sin(a), .003, 32, 4, '#d9bd84', 'cloth').rot(x=1.5708).move(0, 1.36 - .236 * math.cos(a), 0) for a in np.linspace(.35, 2.8, 9)]
    for q in L: put(o, q, lx, fy, lz, 'lamp')
    px, pz = -2.12, -1.0; o.append(lathe([(0, 0), (.13, 0), (.17, .26), (.15, .26), (.14, .22), (0, .22)], 24, '#e8dcc6', 'icing').move(px, fy, pz))
    for i in range(13):
        a = i * 2.4; L = R.uniform(.45, .85); lean = R.uniform(.25, .75); st = curve([(px, fy + .22, pz), (px + .3 * lean * L * math.cos(a), fy + .22 + L * .7, pz + .3 * lean * L * math.sin(a)), (px + lean * L * .7 * math.cos(a), fy + .22 + L, pz + lean * L * .7 * math.sin(a))], 8); st[:, 0] = np.maximum(st[:, 0], -W / 2 + .1); st[:, 2] = np.maximum(st[:, 2], -D / 2 + .1); o.append(tube(st, .007, 5, '#4f6b2f', 'leaf')); d = st[-1] - st[-3]; d /= np.linalg.norm(d); sd = np.cross(d, [0, 1, 0]); sd /= np.linalg.norm(sd) + 1e-9
        v = [st[-1] + d * (.30 * t) + sd * w * .085 * math.sin(math.pi * min(1, t * .92 + .08)) + np.array([0, -.10 * t * t + .02 * abs(w), 0]) for t in np.linspace(0, 1, 7) for w in (-1, 0, 1)]; f = [(k * 3 + j, k * 3 + 3 + j, k * 3 + 4 + j, k * 3 + 1 + j) for k in range(6) for j in range(2)]; q = solid(M(v, f, None, '#3f7a3a', 'leaf', smooth=60), .006); q.v[:, 0] = np.maximum(q.v[:, 0], -W / 2 + .09); q.v[:, 2] = np.maximum(q.v[:, 2], -D / 2 + .09); o.append(q)
    for x, y, w, h, c in ((-1.45, 1.42, .62, .46, '#2f6f73'), (-.72, 1.36, .40, .56, '#d8432a')): o += [box(w, h, .035, .006, 1, '#2b2621', 'gloss').move(x, fy + y, -D / 2 + .09), box(w - .08, h - .08, .01, 0, 0, '#f4f0e6', 'gloss').move(x, fy + y + .04, -D / 2 + .107), lathe([(0, 0), (.11, 0), (.11, .006), (0, .006)], 24, c, 'gloss').rot(x=1.571).move(x - .05, fy + y + h * .52, -D / 2 + .112), box(w * .5, .07, .008, 0, 0, '#e9b44c', 'gloss').move(x, fy + y + .11, -D / 2 + .112)]
    return o
def core():
    o, h = hatch(4.3, 2.9, .2); E = 1.30; S = lambda q: q.scale(E, 1, 1)
    def tier(r0, r1, y0, y1, rows, col, node, n0, aisle, wall):
        prof = [(r0, y0 - .10), (r1 + .10, y0 - .10), (r1 + .10, y1 + .12), (r1 + .04, y1 + .12)]
        for i in range(rows, 0, -1): a = r0 + (r1 - r0) * i / rows; b = r0 + (r1 - r0) * (i - 1) / rows; y = y0 + (y1 - y0) * i / rows; prof += [(a, y), (b, y)]
        prof += [(r0, y0 - .10)]; put(o, S(lathe(prof, 72, wall, 'gloss', 25)), 0, h, 0, node)
        for i in range(rows):
            r = r0 + (r1 - r0) * (i + .5) / rows; y = y0 + (y1 - y0) * (i + 1) / rows; n = int(n0 * r); qs = []
            for k in range(n):
                a = (k + .5) / n * 2 * math.pi
                if (k * 16 / n) % 1 < aisle: continue
                q = box(.068, .075, .055, 0, 0, '#ffffff', 'cloth'); q.f = [f for f in q.f if q.v[list(f)][:, 1].mean() > .005]; c = col[(int(k * 16 / n) + i) % len(col)] if len(col) > 1 else col[0]; q.c[:] = srgb(c) * R.uniform(.88, 1.08); qs.append(q.rot(y=a).move(r * E * math.sin(a), y, r * math.cos(a)))
            q = join(qs); put(o, q, 0, h, 0, node)
    put(o, S(lathe([(0, 0), (.98, 0), (.98, .10), (0, .10)], 72, '#2f59d9', 'gloss', 25)), 0, h, 0, 'n0'); put(o, box(1.35, .02, .72, .004, 1, '#e8a35a', 'wood'), 0, h + .10, 0, 'n0'); put(o, box(.62, .16, .50, .01, 1, '#231f4d', 'gloss'), -.72, h + .10, 0, 'n0')
    for (x_, z_, c_) in ((-.60, 0, '#ffffff'), (-.68, -.13, '#ffc24a'), (-.68, .13, '#4fd6e8'), (-.80, .0, '#ff6fb0')): put(o, lathe([(0, 0), (.010, 0), (.013, .030), (.014, .046), (.006, .050), (.009, .056), (.008, .066), (0, .070)], 10, c_, 'gloss'), x_, h + .26, z_, 'n0')
    for z_ in (-.21, .21): put(o, box(.06, .20, .05, .004, 1, '#14122e', 'gloss'), -.47, h + .26, z_, 'n0')
    qs = []
    for i in range(300):
        x_, z_ = R.uniform(-.30, 1.02), R.uniform(-.62, .62)
        if (x_ / 1.10) ** 2 + (z_ / .72) ** 2 > 1: continue
        q = box(.020, R.uniform(.044, .056), .016, 0, 0, '#ffffff', 'gloss'); q.c[:] = srgb(['#ffd9b0', '#ff6fb0', '#ffc24a', '#4fd6e8', '#f4f4fb', '#8c78ff'][R.integers(6)]); qs.append(q.move(x_, .12, z_))
    put(o, join(qs), 0, h, 0, 'n0')
    for i, c in enumerate(('#ff6fb0', '#ffc24a', '#4fd6e8')): put(o, box(.05, .34, .13, .008, 1, c, 'glow'), -.95, h + .30, -.16 + i * .16, 'n0')
    put(o, S(ring(.99, .035, 72, 8, '#19a594', 'gloss').rot(x=1.5708)), 0, h + .12, 0, 'n0')
    tier(.72, 1.02, .22, .44, 4, ['#d6318b'], 'n1', 58, .12, '#8f2a78')
    put(o, S(lathe([(1.02, .60), (1.20, .60), (1.20, .80), (1.02, .80), (1.02, .60)], 72, '#f2a53a', 'gloss', 25)), 0, h, 0, 'n2'); qs = [box(.12, .12, .02, 0, 0, '#ffe2a8', 'glow').rot(y=a + math.pi).move(1.012 * E * math.sin(a), .64, 1.012 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]]; put(o, join(qs), 0, h, 0, 'n2')
    tier(1.02, 1.42, .96, 1.36, 5, ['#ff5a4a', '#ff5a4a', '#ff8a3c'], 'n3', 46, .12, '#e4e6f8')
    top = 1.62; put(o, S(lathe([(.78, .26), (1.52, .0), (1.56, .02), (1.56, .08), (.80, .33), (.76, .31), (.78, .26)], 72, '#f4f4fb', 'gloss', 30)), 0, h + top, 0, 'n4')
    qs = []
    for i in range(18): a = i / 18 * 2 * math.pi; p = [(r * E * math.sin(a), y, r * math.cos(a)) for r, y in ((1.58, -.02), (1.5, .16), (1.15, .30), (.77, .40))]; qs.append(tube(p, .022, 6, '#6a70cf', 'gloss'))
    put(o, join(qs), 0, h + top, 0, 'n4'); put(o, S(ring(.77, .03, 72, 6, '#6a70cf', 'gloss').rot(x=1.5708)), 0, h + top + .40, 0, 'n4')
    for a in np.linspace(0, 2 * math.pi, 5)[:-1] + .6: put(o, bar((.77 * E * math.sin(a), .38, .77 * math.cos(a)), (.16 * math.sin(a), .22, .16 * math.cos(a)), .008, '#3a3f86', 'gloss', 6), 0, h + top, 0, 'n4')
    put(o, box(.42, .26, .42, .02, 1, '#231f4d', 'gloss'), 0, h + top - .02, 0, 'n4'); [put(o, box(.36, .19, .01, 0, 0, c, 'glow').move(0, .015, .213).rot(y=k * math.pi / 2), 0, h + top, 0, 'n4') for k, c in enumerate(('#4fd6e8', '#ff6fb0', '#4fd6e8', '#ff6fb0'))]
    return o
def keyboard():
    o, h = hatch(5.0, 2.45, .2); T = .13; C = []; C.append(box(4.75, .40, 2.05, .13, 4, '#d9cfb6', 'tint').tag('kb')); C.append(box(4.52, .03, 1.80, .02, 1, '#a49a82', 'gloss').move(0, .39, 0)); g = 4.36 / 16; X = -2.18; k = 0
    rows = [('esc 1 2 3 4 5 6 7 8 9 0 - = back:2 home', 0), ('tab:1.5 Q W E R T Y U I O P [ ] \\\\:1.5 del', 1), ('caps:1.75 A S D F G H J K L ; \' enter:2.25 up', 2), ('shift:2.25 Z X C V B N M , . / shift:1.75 ^ end', 3), ('ctrl:1.25 alt:1.25 cmd:1.25 space:6.25 fn ctrl < v >', 4)]
    for line, j in rows:
        x = X
        for w in line.split():
            n, _, u = w.partition(':'); u = float(u or 1); mod = len(n) > 1 and n != '\\\\'; c = '#a8322c' if n in ('esc', 'enter') else '#a59b84' if mod or n in '^<>v' and j > 2 else '#efe6cf'; W, D = u * g - .022, g * 1.13 - .022
            v = []; nd = {'#a8322c': 'kx', '#a59b84': 'km'}.get(c, 'ka'); q = box(W, .23, D, .035, 2, c, 'tint', 45).tag(nd); y = np.clip(q.v[:, 1] / .23, 0, 1); q.v[:, 0] -= np.sign(q.v[:, 0]) * .035 * y; q.v[:, 2] = q.v[:, 2] * (1 - .20 * y) - .012 * y; cx, cz = x + u * g / 2, -.70 + j * g * 1.17; q.v[:, 1] -= np.where(y > .85, .018 * (1 - np.clip(abs(q.v[:, 0]) / (W / 2 - .03), 0, 1) ** 2), 0); q.key = k; q.move(cx, .42, cz); C.append(q)
            if n not in ('space',) and len(n) < 6:
                s = {'\\\\': '\\'}.get(n, n); t = text(s, .125 if len(s) == 1 else .078, .004, '#f4ecd8' if c == '#a8322c' else '#2f2b24', 'tint', F + 'keys.ttf', 0, 3).tag('ky' if nd == 'kx' else 'ki'); t.v[:, 0] -= t.v[:, 0].min(); t.rot(x=-1.5708).move(cx - W / 2 + .062, .42 + (.2185 if u == 1 else .2275), cz + .01); t.key = k; C.append(t)
            x += u * g; k += 1
    C += [lathe([(0, 0), (.115, 0), (.115, .17), (.105, .185), (0, .185)], 32, '#a8322c', 'gloss', 30).move(2.0, .40, -.70 - .0)] if False else []
    for q in C: kk = getattr(q, 'key', None); q.rot(x=T); put(o, q, 0, h + .15, 0, q.node); q.key = kk
    o += [box(4.2, .14, .16, .02, 1, '#3c3a34', 'rubber').move(0, h, -.82), box(4.2, .05, .16, .02, 1, '#3c3a34', 'rubber').move(0, h, .86)]
    p = [(1.6, h + .42, -1.0), (1.62, h + .46, -1.2), (1.9, h + .2, -1.32)]; p = list(curve(p, 14)); n = 260; p += [(2.0 + i / n * .02 + .0, h + .11 + .085 * math.cos(i * .62), -1.25 + i / n * 2.1) if False else (1.95 + .62 * i / n + .06 * math.sin(i * .62), h + .16 + .07 * math.cos(i * .62), -1.32 + .02 * i / n) for i in range(0)]; o.append(tube(p, .035, 8, '#a8322c', 'cloth')); co = [(2.46 + .085 * math.cos(i * .55), h + .105 + .085 * math.sin(i * .55), -.95 + 1.75 * i / 250) for i in range(250)] if False else []; 
    return o
PX = {'k': '#17153a', 'w': '#fbf7ee', 'p': '#ff6fb5', 'P': '#c8367f', 'c': '#5fd8f0', 'C': '#2a8fb8', 'y': '#ffd166', 'Y': '#e08a2c', 'r': '#e23b4e', 'g': '#3fbf7f', 'G': '#1f7f5a', 'n': '#7a4a2c', 'o': '#ff9a4a', 'l': '#b9a5ff', 's': '#c9d3e6', 'b': '#2f6fd0', 'h': '#cfe9f7', 'L': '#7fd46a', 'N': '#5a3222', 'R': '#a8243a', 'e': '#ffe9a8'}
def pix(rows, s, d, node='', m='pixel'):
    """A pixel picture given real thickness, one little block for each dot."""
    H = len(rows); W = max(map(len, rows)); on = lambda i, j: 0 <= j < H and 0 <= i < len(rows[j]) and rows[j][i] != '.'; V, Fc, C = [], [], []
    def face(p, c): n = len(V); V.extend(p); Fc.append((n, n + 1, n + 2, n + 3)); C.extend([srgb(c)] * 4)
    for j in range(H):
        for i in range(W):
            if not on(i, j): continue
            c = PX[rows[j][i]]; x, y = (i - W / 2) * s, (H - 1 - j) * s; e = s * .03; a, b, u, v = x + e, x + s - e, y + e, y + s - e; zf, zb = d / 2, -d / 2
            face([(a, u, zf), (b, u, zf), (b, v, zf), (a, v, zf)], c); face([(b, u, zb), (a, u, zb), (a, v, zb), (b, v, zb)], c); face([(a, v, zf), (b, v, zf), (b, v, zb), (a, v, zb)], c); face([(a, u, zb), (b, u, zb), (b, u, zf), (a, u, zf)], c); face([(b, u, zf), (b, u, zb), (b, v, zb), (b, v, zf)], c); face([(a, u, zb), (a, u, zf), (a, v, zf), (a, v, zb)], c)
    q = M(V, Fc, None, np.array(C), m, node, 10); return q
CAT = ['.k......k...........', '.kk....kk...........', '.kokkkkok........kk.', '.koooooook.......kok', '.kowkoowk.......kok.', '.koooooook.kkkkkkok.', '.kowpwoookkooooook..', '..koooookoooYooook..', '..kwwwoooooYoooook..', '..kwwoooooooooook...', '..kokkokkkkokkok....', '..kwk.kwk.kwkkwk....']
ONI = ['....kkkk....', '...kwwwwk...', '..kwwwwwwk..', '..kwwwwwwk..', '.kwwwwwwwwk.', '.kwwwwwwwwk.', 'kwwkkkkkkwwk', 'kwwkkkkkkwwk', 'kwwkkkkkkwwk', '.kkkkkkkkkk.']
ICE = ['...kkkk...', '..kppppk..', '.kpwppppk.', '.kppppppk.', '.kPpppPPk.', '.kykyyky k'.replace(' ', '.'), '..kykyyk..', '..kyykyk..', '...kyyk...', '...kkkk...', '....kk....']
CUP = ['.kkkkkk.', 'kwwwwwwk', 'krrrrrrk', 'krwrrwrk', 'krrwwrrk', '.krrrrk.', '.kwwwwk.', '..kkkk..']
MILK = ['..kkkk..', '.kwwwwk.', 'kwwwwwwk', 'kccccwwk', 'kcwwccck', 'kcccccck', 'kwwwwwwk', 'kwwwwwwk', 'kkkkkkkk']
BOT = ['...kk...', '..kyyk..', '...kk...', '..kggk..', '.kgwggk.', '.kwwwwk.', '.kwggwk.', '.kwwwwk.', '.kggggk.', '.kkkkkk.']
MOON = ['....yyyy..', '..yyyy....', '.yyyy.....', '.yyy......', 'yyyy......', 'yyyy......', 'yyyyy...y.', '.yyyyyyyy.', '..yyyyyy..', '....yy....']
TEA = ['...kkk...', '...kLk...', '..kkkkk..', '.kLLLLLk.', 'kLgggggLk', 'kwwwwwwwk', 'kwkwwwkwk', 'kwwkkkwwk', 'kLgggggLk', 'kLgggggGk', '.kkkkkkk.']
MLK = ['..kkkkk..', '.khwwwsk.', 'khwwwwwsk', 'kwwwwwwsk', 'kwwbbwwsk', 'kwbbbbwsk', 'kwwbbwwsk', 'kbbbbbbbk', 'kwwwwwwsk', '.kkkkkkk.']
SODA = ['.kkkkkkk.', 'kssssssmk'.replace('m', 'k'), 'kppppppPk', 'kpwpppwPk', 'kppwpwpPk', 'kpppwppPk', 'kppwpwpPk', 'kpwpppwPk', 'kppppppPk', 'ksssssssk', '.kkkkkkk.']
COFF = ['.kkkkkkk.', 'ksssssssk', 'knnnnnnNk', 'kneeeenNk', 'kekeekeNk', 'keeeeeeNk', 'kneeeenNk', 'knnnnnnNk', 'ksssssssk', '.kkkkkkk.']
RICE = ['.....kk.....', '....kwwk....', '...kwwwsk...', '...kwoowk...', '..kwwoowsk..', '..kwwwwwsk..', '.kwwkkkkwsk.', '.kwwkkkkwsk.', 'kwwwkkkkwwsk', '.kkkkkkkkkk.']
NOOD = ['.kkkkkkkkk.', 'kwwwwwwwwwk', '.krrrrrrRk.', '.krwwwwwRk.', '.krwkwkwRk.', '.krwwwwwRk.', '.krrrrrrRk.', '..kwwwwsk..', '..krrrrRk..', '..kkkkkkk..']
CRSP = ['kykykykyk', 'kyyyyyyYk', 'kyrrrrrYk', 'kyyyyyyYk', 'kyyeeeyYk', 'kyeooeeYk', 'kyyeeeyYk', 'kyrrrrrYk', 'kyyyyyyYk', 'kykykykyk']
CATF = ['..kkkkkkk..', '.kssssssskk'[:11], 'kcccccccCCk', 'kcokcccokCk', 'kcooooooCCk', 'kcokookoCCk', 'kcoopoooCCk', 'kccooooccCk', '.kssssssskk'[:11], '..kkkkkkk..']
POST1 = ['oooooooooooo', 'oooowwwwoooo', 'ooowwwwwwooo', 'oowwwwwwwwoo', 'oowwkkkkwwoo', 'ooookkkkoooo', 'oooooooooooo', 'oeeeeeeeeeeo', 'oooooooooooo', 'ooeeeeeeeeoo', 'oooooooooooo']
POST2 = ['llllllllllll', 'llllppppllll', 'lllppwpppll'+'l', 'lllppppPplll', 'llllyyyyllll', 'lllllyyYllll', 'lllllyYlllll', 'llllllllllll', 'lwwwwwwwwwwl', 'llllllllllll']
MAG = ['cccccc', 'cwwwwc', 'cpppwc', 'cppwwc', 'cwwwwc', 'cyyywc', 'cccccc']
GOODS = [CRSP, NOOD, RICE, RICE, CATF, ICE, CRSP, NOOD, COFF, CATF, RICE, NOOD, CRSP, CRSP]
def store():
    """The night shop. Everything a visitor can pick up is its own part, g0 to g19, so it can leave the shelf."""
    o, h = hatch(3.7, 2.35, .2); W, D, H = 3.5, 2.1, 2.15; nv, tl = '#26235a', '#1f7f7a'; b = lambda w, hh, d, x, y, z, c, m='pixel', node='', r=0: put(o, box(w, hh, d, r, 1 if r else 0, c, m, 10 if not r else 40), x, h + y, z, node); B = -D / 2 + .12
    b(W, .10, D, 0, 0, 0, '#e9eef6'); n = 14
    for i in range(n):
        for j in range(8): (b(W / n - .004, .012, D / 8 - .004, -W / 2 + (i + .5) * W / n, .10, -D / 2 + (j + .5) * D / 8, '#cfe0f2' if (i + j) % 2 else '#ffffff'))
    b(W, H, .12, 0, 0, -D / 2 + .06, nv); b(.12, H, D, -W / 2 + .06, 0, 0, nv); b(.12, H, D, W / 2 - .06, 0, 0, nv); b(W + .3, .14, D + .34, 0, H, .02, '#17153a'); b(W + .3, .10, .10, 0, H + .14, D / 2 + .14, tl)
    for z in (-.45, .25): b(2.5, .035, .11, -.1, H - .055, z, '#f4fbff', 'glow'); b(2.6, .03, .19, -.1, H - .03, z, '#c9d3e6')
    st = 14; [b((W + .3) / st - .0, .20, .42, -(W + .3) / 2 + (i + .5) * (W + .3) / st, 1.80, D / 2 + .16, '#ff6fb5' if i % 2 else '#fbf7ee') for i in range(st)]
    # shelves along the back, a teal band over them, a yellow ticket under each thing
    SX, SW = -.52, 2.24; b(SW + .10, 1.62, .05, SX, .10, B + .03, '#38347c'); [b(.05, 1.66, .38, SX + s * (SW / 2 + .03), .10, B + .19, '#c9d3e6') for s in (-1, 1)]; b(SW + .10, .22, .40, SX, 1.76, B + .20, tl); b(SW - .1, .05, .012, SX, 1.845, B + .407, '#ffe9a8', 'glow'); b(SW, .10, .36, SX, .10, B + .18, '#17153a')
    G = []; Y = (.20, .72, 1.24)
    for r, y in enumerate(Y):
        b(SW, .045, .36, SX, y, B + .18, '#dfe6f2'); b(SW, .075, .016, SX, y - .03, B + .366, '#8f86c8')
        for i in range(5): x = SX - SW / 2 + (i + .5) * SW / 5; b(.17, .055, .012, x, y - .02, B + .376, '#ffd166' if (i + r) % 4 else '#ff6fb5'); [b(.022, .022, .006, x - .05 + q * .034, y - .003, B + .383, '#17153a') for q in range(4) if (i * 3 + q + r) % 5]; G.append((x, y + .045, B + .20))
    KIND = [('crisps', CRSP), ('noodles', NOOD), ('rice', RICE), ('catfood', CATF), ('cone', ICE), ('rice', RICE), ('crisps', CRSP), ('noodles', NOOD), ('cone', ICE), ('crisps', CRSP), ('noodles', NOOD), ('cone', ICE), ('rice', RICE), ('crisps', CRSP), ('catfood', CATF)]
    for i, ((x, y, z), (k, a)) in enumerate(zip(G, KIND)): put(o, pix(a, .0325, .12), x, h + y, z + .06, f'g{i}'); put(o, pix(a, .0325, .10), x + .012, h + y, z - .09)
    # the fridge: lit from inside, a door left open against the wall
    FX, FW = 1.16, .92; b(FW, 1.90, .05, FX, .10, B + .03, '#bfe6f7', 'glow'); [b(.06, 1.92, .46, FX + s * (FW / 2), .10, B + .23, '#e9eef6') for s in (-1, 1)]; b(FW + .06, .18, .50, FX, 1.84, B + .25, tl); b(FW - .2, .05, .012, FX, 1.905, B + .507, '#fbf7ee', 'glow'); b(FW, .30, .46, FX, .10, B + .23, '#17153a')
    for r, y in enumerate((.42, .90, 1.38)):
        b(FW - .06, .03, .38, FX, y, B + .22, '#f4fbff')
        for i, (k, a) in enumerate((('tea', TEA), ('milk', MLK)) if r == 0 else (('soda', SODA), ('coffee', COFF)) if r == 1 else (('milk', MLK), ('tea', TEA))): x = FX - .2 + i * .40; g_ = 15 + r * 2 + i; put(o, pix(a, .033, .15), x, h + y + .03, B + .32, f'g{g_}'); put(o, pix(a, .033, .12), x + .01, h + y + .03, B + .12)
    # the till and the counter
    cx, cz = .92, .34; b(1.18, .62, .50, cx, .10, cz, tl, r=.01); b(1.12, .05, .01, cx, .55, cz + .256, '#5fd8f0', 'glow'); b(1.26, .06, .58, cx, .72, cz, '#fbf7ee', r=.012); b(.40, .10, .30, cx + .32, .78, cz - .04, '#17153a', r=.01); b(.06, .16, .05, cx + .32, .86, cz - .10, '#17153a'); b(.36, .26, .05, cx + .32, .98, cz - .12, '#17153a', r=.012); b(.30, .20, .012, cx + .32, 1.01, cz - .09, '#5fd8f0', 'glow'); [b(.045, .02, .04, cx + .20 + i * .06, .88, cz + .02 + j * .055, '#ffd166' if (i, j) == (4, 1) else '#c9d3e6') for i in range(5) for j in range(2)]; b(.22, .012, .15, cx + .02, .78, cz + .17, '#e23b4e', r=.004)
    put(o, lathe([(0, 0), (.065, 0), (.065, .012), (.05, .02), (0, .02)], 24, '#17153a', 'gloss'), cx - .10, h + .78, cz + .16, 'bell'); put(o, lathe([(.058, .022), (.056, .045), (.040, .068), (.012, .078), (0, .078)], 28, '#ffd166', 'brass', 60), cx - .10, h + .78, cz + .16, 'bell'); put(o, lathe([(0, .078), (.012, .078), (.012, .092), (0, .096)], 14, '#ffd166', 'brass', 60), cx - .10, h + .78, cz + .16, 'bell')
    # the chest freezer by the door, and a warm box of buns on it
    fx, fz = -1.05, .42; b(1.0, .52, .50, fx, .10, fz, '#fbf7ee', r=.02); b(.92, .34, .012, fx, .19, fz + .252, '#5fd8f0', 'glow'); [put(o, pix([ICE, MLK, SODA][i], .024, .03), fx - .28 + i * .28, h + .225, fz + .268) for i in range(3)]; b(1.04, .05, .54, fx, .62, fz, '#c9d3e6', r=.012)
    b(.46, .05, .32, fx - .18, .67, fz - .04, '#e23b4e', r=.008); b(.46, .05, .32, fx - .18, 1.00, fz - .04, '#e23b4e', r=.008); [b(.02, .30, .02, fx - .18 + s * .21, .71, fz - .04 + t * .14, '#17153a') for s in (-1, 1) for t in (-1, 1)]; b(.40, .012, .26, fx - .18, .985, fz - .04, '#ffe9a8', 'glow'); b(.42, .012, .28, fx - .18, .84, fz - .04, '#c9d3e6')
    for y in (.72, .852):
        for i in range(3): put(o, solid(lathe([(0, .085), (.028, .078), (.055, .055), (.064, .028), (.056, 0), (0, 0)], 20, '#fbf3e2', 'icing', 60), .004), fx - .31 + i * .13, h + y, fz - .02)
    # posters, magazines, umbrellas, a mat, a lantern that swings
    q = pix(POST1, .040, .012); q.rot(y=math.pi / 2); put(o, q, -W / 2 + .13, h + 1.22, -.18); q = pix(MAG, .034, .012)
    for i in range(3):
        for j in range(2): q = pix([[r_.replace('c', 'cyp'[i]).replace('p', 'prb'[(i + j) % 3]) for r_ in MAG]][0], .034, .012); q.rot(y=math.pi / 2); put(o, q, -W / 2 + .16, h + .78 - j * .0 + (.0 if j else .0), .22 + i * .23) if not j else None
    b(.05, .04, .78, -W / 2 + .15, .74, .45, '#c9d3e6'); q = pix(POST2, .040, .012); q.rot(y=-math.pi / 2); put(o, q, W / 2 - .13, h + 1.30, .20)
    b(.24, .34, .24, W / 2 - .28, .10, .86, '#17153a', r=.02); [put(o, tube([(0, 0, 0), (.02 * s, .52, .02 * t)], .022, 8, c, 'gloss'), W / 2 - .28 + s * .05, h + .16, .86 + t * .05) or put(o, tube([(.02 * s, .52, .02 * t), (.02 * s, .60, .02 * t), (.02 * s + .03, .635, .02 * t), (.02 * s + .065, .60, .02 * t)], .012, 8, '#ffd166', 'gloss'), W / 2 - .28 + s * .05, h + .16, .86 + t * .05) for s, t, c in ((-1, -1, '#2f6fd0'), (1, -1, '#e23b4e'), (0, 1, '#5fd8f0'))]
    LX, LZ = -1.38, .86; b(1.0, .012, .34, -.05, .112, .84, '#e23b4e'); b(.88, .006, .24, -.05, .122, .84, '#a8243a')
    put(o, tube([(0, 0, 0), (0, -.20, 0)], .006, 6, '#17153a', 'gloss'), LX, h + H - .02, LZ, 'lan'); put(o, lathe([(0, -.52), (.07, -.52), (.13, -.47), (.155, -.37), (.13, -.27), (.07, -.22), (0, -.22)], 44, '#ff9a4a', 'glow', 60), LX, h + H - .02, LZ, 'lan'); [put(o, ring(.153 * k_, .006, 44, 5, '#e23b4e', 'gloss').rot(x=math.pi / 2), LX, h + H - .02 + y_, LZ, 'lan') for k_, y_ in ((.86, -.47), (1.02, -.37), (.86, -.27))]; put(o, lathe([(0, -.55), (.055, -.55), (.055, -.52), (0, -.52)], 16, '#17153a', 'gloss'), LX, h + H - .02, LZ, 'lan')
    b(W - .5, .50, .16, 0, H + .20, D / 2 + .02, '#17153a')
    q = word('NIGHT SHIFT', .36, '#ff8ac2', 'night.ttf', .06, 'neon', gap=1.16); put(o, q, 0, h + H + .315, D / 2 + .13); put(o, pix(MOON, .075, .14, m='neon'), -1.25, h + H + .78, .55) ; put(o, pix(CAT, .052, .26), .75, h + H + .24, .1); b(.06, .62, .06, -1.25, H + .14, .55, '#c9d3e6')
    return o
def lamp():
    o, h = hatch(3.5, 2.3, .2); wd = '#a4713f'; H = 3.05
    for s in (-1, 1):
        for e in (-1, 1): p = np.array([s * 1.45, h, e * .72]); t = np.array([s * 1.28, h + H, 0]); o.append(tube([p, t + [0, .12, e * -.03]], .055, 4, wd, 'wood', True)); 
        o.append(bar((s * 1.40, h + .9, -.52), (s * 1.40, h + .9, .52), .035, wd, 'wood', 8))
    o.append(box(3.0, .16, .14, .015, 1, wd, 'wood').move(0, h + H, 0)); o += [ring(.07, .018, 20, 8, '#2f3639', 'iron').move(0, h + H - .03, .0), lathe([(0, 0), (.06, 0), (.06, .06), (0, .06)], 16, '#2f3639', 'iron').move(0, h + H - .16, 0), bar((0, h + 2.36, 0), (0, h + H - .10, 0), .014, '#1d1d1d', 'rubber', 8)]
    y = h + 1.42; R0 = 1.02; pf = [(R0 * math.cos(a), .82 * math.sin(a)) for a in np.linspace(0, 1.46, 26)]; put(o, solid(lathe(pf, 80, '#ffffff', 'tint', 60), .03), 0, y, 0, 'sh0'); put(o, solid(lathe([(r * .972 - .004, t * .965 - .006) for r, t in pf], 80, '#f6efdc', 'shade', 60), .008), 0, y, 0, 'sh0'); put(o, lathe([(0, .80), (.12, .80), (.12, .88), (.06, .94), (.05, 1.0), (0, 1.0)], 28, '#c8963e', 'brass'), 0, y, 0, 'sh0'); put(o, lathe([(0, .20), (.10, .24), (.13, .34), (.09, .46), (.05, .56), (0, .57)], 24, '#ffd9a0', 'bulb'), 0, y, 0); put(o, solid(lathe([(R0 + .004, -.012), (R0 + .004, .02)], 80, '#c8963e', 'brass', 60), .012), 0, y, 0, 'sh0')
    # the order below: boxed lamps, a drawing and three smaller shades
    for i, (x, z, r, n) in enumerate(((-.95, -.35, .1, 0), (-.40, -.38, -.05, 0), (-.70, -.36, .04, 1))): put(o, box(.50, .42, .50, .012, 1, '#c89d66', 'wood').rot(y=r), x, h + n * .425, z); put(o, box(.06, .425, .505, .004, 1, '#e2532b', 'gloss').rot(y=r), x, h + n * .427, z); 
    put(o, box(1.05, .05, .68, .01, 1, wd, 'wood').rot(x=.28), .72, h + .62, .28); [o.append(bar((.72 + a, h, .28 + b), (.72 + a * .8, h + .64 - b * .25, .28 + b * .7), .025, wd, 'wood', 8)) for a in (-.45, .45) for b in (-.26, .26)]
    dr = [box(.86, .008, .54, 0, 0, '#f4f7f8', 'gloss').move(0, .05, 0)]; arc = [(.24 * math.cos(a), .062, .10 - .19 * math.sin(a)) for a in np.linspace(0, math.pi, 24)]; dr += [tube(arc + [arc[0]], .006, 5, '#1f4a86', 'gloss')] + [bar((-.24, .062, .17), (.24, .062, .17), .004, '#d8432a', 'gloss', 5), bar((0, .062, -.09), (0, .062, -.20), .005, '#1f4a86', 'gloss', 5)] + [bar((s * .24, .062, .13), (s * .24, .062, .21), .004, '#d8432a', 'gloss', 5) for s in (-1, 1)]
    for q in dr: put(o, q.rot(x=.28), .72, h + .62, .28)
    for x, z, pr, c in ((-1.15, .62, [(.30, 0), (.06, .30)], '#46545c'), (-.52, .70, [(.27, 0), (.22, .10), (.10, .22), (.05, .34)], '#6f8a5a'), (.02, .82, [(.32, 0), (.28, .05), (.05, .09)], '#f0ece0')): put(o, solid(lathe(pr, 40, c, 'gloss', 50), .014), x, h + .008, z); put(o, lathe([(0, 0), (.045, 0), (.04, .06), (0, .07)], 14, '#c8963e', 'brass'), x, h + pr[-1][1], z)
    return o
def ribs(H):
    """The bare frame a new boat starts as."""
    o = []
    for t in np.linspace(-.93, .93, 25):
        for sd in (1, -1): p = [H.pt(t, f, -.05) * [1, 1, sd] for f in np.linspace(.02, .985, 12)]; q = tube(p, .038, 6, '#dfb577', 'wood'); o.append(q)
    for sd in (1, -1): o.append(tube([H.pt(t, .985, -.05) * [1, 1, sd] for t in np.linspace(-.985, .985, 50)], .045, 6, '#cf9c5a', 'wood')); o.append(tube([H.pt(t, .62, -.10) * [1, 1, sd] for t in np.linspace(-.97, .97, 50)], .035, 6, '#cf9c5a', 'wood'))
    return o
def cradle(H):
    o = []
    for x in (-1.7, 0, 1.7):
        o.append(box(.22, .20, 2.5, .02, 1, '#6d5236', 'wood').move(x, -.34, 0))
        for s in (-1, 1): o.append(tube([(x, -.2, s * 1.12), (x, .62, H.side(x, .62) * s + s * .10)], .065, 4, '#7d5c39', 'wood'))
    o += [box(4.6, .16, .2, .02, 1, '#6d5236', 'wood').move(0, -.46, s * .62) for s in (-1, 1)]; return o
def gear(y):
    o = []
    # shop: striped awning over crates
    for x in (-.55, .55):
        for z in (-.75, .75): put(o, bar((x * 1.25 - .62, y, z), (x * 1.25 - .62, y + 1.55 + (.18 if z < 0 else 0), z), .03, '#f0ece0', 'gloss', 8), node='shop')
    for i in range(8):
        fn = lambda u, v, i=i: (-1.47 + (i + u) * .2125, y + 1.78 - v * .26 + .05 * math.sin(v * math.pi), -.88 + v * 1.86); put(o, solid(sheet(fn, 1, 8, '#d8432a' if i % 2 else '#fbf7ee', 'cloth'), .015), node='shop')
    for i, c in enumerate(('#e9b02e', '#5f9a4a', '#d8432a')): put(o, box(.48, .24, .62, .012, 1, '#b98142', 'wood'), -1.12 + i * .52, y, 0, 'shop'); [put(o, lathe([(0, 0), (.055, .02), (.075, .075), (.05, .13), (0, .14)], 9, c, 'gull', 80), -1.28 + i * .52 + (k % 3) * .16, y + .17 + .02 * (k % 2), -.2 + (k // 3) * .16, 'shop') for k in range(9)]
    # bookings: a brass bell on a stand and a day board
    put(o, box(.62, .07, .30, .015, 1, '#a8642f', 'varnish')  , .92, y, -.62, 'bookings'); [put(o, bar((.92 + s * .24, y, -.62), (.92 + s * .24, y + .95, -.62), .03, '#a8642f', 'varnish', 8), node='bookings') for s in (-1, 1)]; put(o, bar((.62, y + .95, -.62), (1.22, y + .95, -.62), .035, '#a8642f', 'varnish', 8), node='bookings'); put(o, lathe([(0, .44), (.05, .44), (.09, .38), (.115, .2), (.17, .06), (.21, 0), (.19, 0), (.15, .08), (.09, .3), (0, .36)], 32, '#d8a13a', 'brass')  , .92, y + .45, -.62, 'bookings'); put(o, lathe([(0, -.03), (.035, 0), (0, .04)], 12, '#8a5a1e', 'brass')  , .92, y + .46, -.62, 'bookings')
    put(o, box(.98, .78, .05, .012, 1, '#fbf7ee', 'gloss').rot(x=-.12)  , .92, y + .02, .42, 'bookings'); [put(o, box(.105, .115, .02, .004, 1, '#d8432a' if (i, j) == (4, 2) else '#17543f' if (i * 3 + j) % 4 == 0 else '#d9d3c3', 'gloss').rot(x=-.12), .92 - .39 + i * .13, y + .08 + j * .145, .47 - j * .0175, 'bookings') for i in range(7) for j in range(4)]
    # app: a little wheelhouse with instruments
    X = 1.0; put(o, box(1.05, 1.05, 1.25, .02, 1, '#f1ebdd', 'gloss'), X + .62, y, 0, 'app') if False else None
    ax = -2.47; 
    for q in [box(.92, .95, 1.3, .02, 1, '#f1ebdd', 'gloss'), box(1.16, .08, 1.56, .03, 2, '#a8642f', 'varnish').move(0, 1.62, 0)] + [box(.08, .68, .08, .01, 1, '#f1ebdd', 'gloss').move(a * .41, .95, b * .60) for a in (-1, 1) for b in (-1, 0, 1)] + [box(.02, .62, .54, 0, 0, '#6e8f95', 'pane').move(.42, .98, b * .30) for b in (-1, 1)] + [box(.76, .62, .02, 0, 0, '#6e8f95', 'pane').move(0, .98, b * .61) for b in (-1, 1)] + [bar((-.2, 1.7, 0), (-.2, 2.35, 0), .018, '#f0ece0', 'gloss', 8), lathe([(0, 0), (.05, .0), (.055, .09), (0, .12)], 14, '#ffd9a0', 'bulb').move(-.2, 2.35, 0), box(.44, .30, .05, .012, 1, '#15171c', 'gloss').move(-.2, .42, .66), box(.38, .24, .01, 0, 0, '#5fd8f0', 'glow').move(-.2, .45, .69)]: put(o, q, ax + .35, y, 0, 'app')
    # showpiece: a turning brass armillary sphere
    sx = 2.0; put(o, lathe([(0, 0), (.24, 0), (.24, .05), (.08, .12), (.05, .42), (.09, .48), (0, .5)], 28, '#a8642f', 'varnish'), sx, y, 0, 'show'); 
    for q in (ring(.44, .02, 48, 8, '#d8a13a', 'brass'), ring(.40, .016, 48, 8, '#d8a13a', 'brass').rot(y=1.57), ring(.42, .024, 48, 8, '#d8a13a', 'brass').rot(x=1.15), lathe([(0, -.13), (.09, -.09), (.13, 0), (.09, .09), (0, .13)], 24, '#d8432a', 'gloss', 80), bar((0, -.52, 0), (0, .52, 0), .012, '#d8a13a', 'brass', 8)): put(o, q, 0, 0, 0, 'orb')
    return o
