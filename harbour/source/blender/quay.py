"""The harbour wall, the shed on top of it, the sand and what lies on it."""
import math, numpy as np
from kit import M, join, srgb, lathe, curve, tube, sheet, solid
from models import box, ring, text, bar, R
QZ, TOP, HIGH = -2.75, 3.35, 1.85          # face of the wall, its top, high water
SHED = dict(x=-1.2, z=QZ - 2.3, w=9.6, h=3.0)
GAP = 10.4
def bed(x, z):
    """The harbour floor. It repeats exactly every GAP metres, so one tile of it can be laid again and again."""
    w = 2 * np.pi / GAP; d = lambda c: (x - c + GAP / 2) % GAP - GAP / 2
    return -.02 + .10 * np.sin(x * w + z * .35 + .6) * np.cos(z * .5 - .4) + .05 * np.sin(2 * x * w - z * .9) - .055 * np.maximum(0, z - 1.5) - .03 * np.exp(-(d(4.6) ** 2 / 2.2 + (z - 1.6) ** 2 / .8)) - .03 * np.exp(-(d(-5.2) ** 2 / 3 + (z - 1.0) ** 2 / .9)) + .16 * np.exp(-((z - QZ) / .6) ** 2)
def wall(W=GAP):
    """One berth's length of wall. Both ends finish flush, behind a timber fender, so lengths can stand side by side."""
    o = []; y = -.35; j = 0; A = -W / 2
    def row(lo, hi):
        w = []
        while sum(w) < W: w.append(R.uniform(lo, hi))
        return np.array(w) * W / sum(w)
    while y < TOP - .36:
        h = R.uniform(.34, .46); h = min(h, TOP - .34 - y) if TOP - .34 - y - h < .25 else h; x = A
        for w in row(.6, 1.35):
            q = box(w - .022, h - .022, .5, R.uniform(.022, .045), 2, '#ffffff', 'stone', 60); d = R.uniform(-.022, .022); q.v += np.c_[np.sin(q.v[:, 1] * 9 + x * 5) * .006, np.sin(q.v[:, 0] * 7 + y * 9) * .006, np.sin(q.v[:, 0] * 5 + q.v[:, 1] * 8 + x) * .010]
            q.c[:] = np.clip(srgb('#a9aca4') * (1 + R.uniform(-.2, .2)) * (1 + R.uniform(-.05, .05, 3)), 0, 1); o.append(q.move(x + w / 2, y, QZ - .25 + d)); x += w
        y += h; j += 1
    o.append(box(W, TOP + .2, .3, 0, 0, '#4b4c48', 'stone').move(0, -.4, QZ - .42)); x = A
    for w in row(1.3, 2.1): q = box(w - .016, .36, 1.0, .05, 3, '#ffffff', 'stone', 60); q.c[:] = srgb('#bdbdb3') * R.uniform(.9, 1.1); o.append(q.move(x + w / 2, TOP - .36, QZ - .42 + R.uniform(-.012, .012))); x += w
    z = QZ - 1.02
    while z > QZ - 2.4:
        x = A
        for w in row(.24, .36): q = box(w - .02, .1, .17, .022, 1, '#ffffff', 'stone', 70); q.c[:] = srgb('#8f938f') * R.uniform(.75, 1.15); q.f = [f for f in q.f if q.v[list(f)][:, 1].mean() > .02]; o.append(q.move(x + w / 2, TOP - .11 + R.uniform(-.006, .006), z)); x += w
        z -= .19
    o.append(box(W, .2, 11, 0, 0, '#5d605c', 'stone').move(0, TOP - .245, QZ - 5.9))
    p = box(.30, 4.1, .26, .03, 2, '#2b2621', 'tar').move(A, -.5, QZ + .13); o.append(p); o += [box(.34, .07, .30, .01, 1, '#2f3639', 'iron').move(A, y, QZ + .13) for y in (3.35, .9)]
    for x in (-4.4, 2.75): o.append(lathe([(0, 0), (.25, 0), (.25, .03), (.14, .07), (.12, .30), (.17, .37), (.20, .43), (.19, .50), (.12, .55), (0, .56)], 28, '#1f2a2e', 'iron', 50).move(x, TOP, QZ - .45))
    for x in (-2.6, 1.4): o.append(ring(.12, .02, 24, 8, '#4b3a31', 'iron').rot(x=.12).move(x, 2.45, QZ + .06)); o.append(lathe([(0, 0), (.07, 0), (.06, .03), (0, .035)], 12, '#4b3a31', 'iron').rot(x=math.pi / 2).move(x, 2.58, QZ))
    return o
def weed():
    """Bladder wrack, thickest just under high water."""
    o = []
    for i in range(300):
        x = R.uniform(-GAP / 2 + .1, GAP / 2 - .1); y = HIGH - .05 - abs(R.normal(0, .22)); L = R.uniform(.12, .42) * (1.1 if y > HIGH - .3 else .75); k = 5; sw = R.normal(0, .05); c = srgb(['#6c7431', '#4e5a24', '#7f7a35', '#8a7a3c'][i % 4]) * R.uniform(.7, 1.1); w = R.uniform(.012, .026); v = []; z0 = QZ + .012
        for u in np.linspace(0, 1, k): ww = w * (1.0 - .75 * u ** 2) * (1 + .35 * math.sin(u * 14 + i)); cx = x + sw * u + .02 * math.sin(u * 6 + i); cy = y - L * u; cz = z0 + .035 * math.sin(min(1, u * 1.6) * math.pi * .6) + .012 * (i % 3); v += [(cx - ww, cy, cz), (cx, cy, cz + .013), (cx + ww, cy, cz), (cx, cy, cz - .006)]
        f = [(a * 4 + b, a * 4 + 4 + b, a * 4 + 4 + (b + 1) % 4, a * 4 + (b + 1) % 4) for a in range(k - 1) for b in range(4)] + [(0, 1, 2, 3), ((k - 1) * 4 + 3, (k - 1) * 4 + 2, (k - 1) * 4 + 1, (k - 1) * 4)]; q = M(v, f, None, '#ffffff', 'weed', smooth=80); q.c[:] = np.clip(c, 0, 1); o.append(q)
    return o
def ironwork(font):
    o = []; x = 4.45
    for s in (-.23, .23): o.append(tube([(x + s, .15, QZ + .16), (x + s, TOP - .05, QZ + .16), (x + s, TOP + .32, QZ + .12), (x + s, TOP + .44, QZ - .05), (x + s, TOP + .30, QZ - .22), (x + s, TOP, QZ - .24)], .024, 10, '#4b3a31', 'iron'))
    for i in range(12): o.append(bar((x - .23, .35 + i * .265, QZ + .16), (x + .23, .35 + i * .265, QZ + .16), .015, '#4b3a31', 'iron'))
    for i in range(3): [o.append(bar((x + s, .7 + i * 1.05, QZ - .05), (x + s, .7 + i * 1.05, QZ + .16), .018, '#4b3a31', 'iron')) for s in (-.23, .23)]
    # tide board
    g = 3.55; o.append(box(.34, 3.2, .06, .008, 2, '#f1eee4', 'gloss').move(g, .1, QZ + .09))
    for i in range(1, 31):
        y = .1 + i * .1; big = i % 5 == 0; o.append(box(.16 if big else .09, .022, .008, .002, 1, '#16211f', 'gloss').move(g + (.09 if big else .125), y - .011, QZ + .119))
        if big: t = text(f'{i / 10:.1f}'.rstrip('0').rstrip('.') , .15, .008, '#16211f' if i != 15 else '#d6401f', 'gloss', font, .001); o.append(t.move(g - .07, y - .05, QZ + .122))
    for y in (.4, 1.7, 3.0): [o.append(lathe([(0, 0), (.022, 0), (.018, .012), (0, .014)], 12, '#4b3a31', 'iron').rot(x=math.pi / 2).move(g + s, y, QZ + .12)) for s in (-.14, .14)]
    return o
def shed(font):
    s = SHED; o = []; x0, z0, w, h = s['x'], s['z'], s['w'], s['h']; dw, dh = 3.3, 2.5; dx = x0
    def boards(xa, xb, ya, yb):
        x = xa
        while x < xb - .02:
            b = min(R.uniform(.17, .24), xb - x); q = box(b - .006, yb - ya, .05, .007, 1, '#ffffff', 'tar', 40); q.c[:] = srgb('#1f2b30') * R.uniform(.8, 1.25); o.append(q.move(x + b / 2, ya, z0 + R.uniform(-.004, .004))); x += b
    L, Rr = x0 - w / 2, x0 + w / 2; boards(L, dx - dw / 2, TOP, TOP + h + .85); boards(dx + dw / 2, Rr, TOP, TOP + h + .85); boards(dx - dw / 2, dx + dw / 2, TOP + dh, TOP + h + .85)
    fr = '#e9e4d6'
    for a in (dx - dw / 2, dx + dw / 2): o.append(box(.11, dh + .05, .1, .012, 2, fr, 'gloss').move(a, TOP, z0 + .04))
    o.append(box(dw + .33, .13, .13, .012, 2, fr, 'gloss').move(dx, TOP + dh, z0 + .05))
    o.append(tube([(L, TOP + dh + .19, z0 + .13), (dx + dw / 2 + 1.7, TOP + dh + .19, z0 + .13)], .026, 10, '#2a3136', 'iron') if False else bar((dx - dw / 2 - 1.75, TOP + dh + .22, z0 + .14), (dx + dw / 2 + 1.75, TOP + dh + .22, z0 + .14), .026, '#2a3136', 'iron'))
    for sd in (-1, 1): # sliding doors, pushed open
        c = dx + sd * (dw / 2 + .86)
        for i in range(8): q = box(.2, dh + .02, .045, .008, 1, '#ffffff', 'gloss', 40); q.c[:] = srgb('#e2532b') * R.uniform(.92, 1.06); o.append(q.move(c - .735 + i * .21, TOP + .04, z0 + .11))
        for y in (.3, 1.25, 2.15): o.append(box(1.62, .15, .04, .008, 1, '#d64a24', 'gloss').move(c, TOP + y, z0 + .15))
        for e in (-.5, .5): o.append(box(.06, .3, .03, .008, 1, '#2a3136', 'iron').move(c + e, TOP + dh - .06, z0 + .165))
    # the name over the doors
    o.append(box(5.6, 1.02, .07, .012, 2, '#182327', 'gloss').move(dx, TOP + h - .22, z0 + .10)); o.append(text('TIDEWRIGHT', 1.18, .05, '#f4efe2', 'gloss', font, .005).move(dx, TOP + h - .11, z0 + .17))
    # gable-side roof, seen from below: eaves, tiles, gutter
    o.append(box(w + .7, .1, .5, .01, 1, '#e9e4d6', 'gloss').move(x0, TOP + h + .82, z0 + .12)); n = 11
    for i in range(n):
        x = L - .3
        while x < Rr + .3: b = .30; q = box(b - .008, .03, .42, .006, 1, '#ffffff', 'slate', 40); q.c[:] = srgb('#a8452c') * R.uniform(.72, 1.15); o.append(q.rot(x=.62).move(x + b / 2 + (.15 if i % 2 else 0), TOP + h + .90 + i * .19, z0 + .26 - i * .265)); x += b
    gp = [(.085 * math.cos(a), .085 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 9)]; gi = [(p * .86, q * .86) for p, q in gp[::-1]]; v = [(xx, TOP + h + .90 + q, z0 + .46 + p) for xx in (L - .4, Rr + .4) for p, q in gp + gi]; k = 18; o.append(M(v, [(j, j + k, (j + 1) % k + k, (j + 1) % k) for j in range(k)] + [tuple(range(k))[::-1], tuple(range(k, 2 * k))], None, '#26343a', 'iron', smooth=40)); o.append(bar((Rr - .12, TOP, z0 + .12), (Rr - .12, TOP + h + .8, z0 + .12), .045, '#26343a', 'iron', 14))
    for e in (L - .32, Rr + .36): o.append(box(.07, .2, 3.6, .01, 1, fr, 'gloss').rot(x=.62).move(e, TOP + h + 1.78, z0 - 1.05))
    # windows
    for wx in (Rr - .70, L + .70):
        o += [box(1.0, 1.05, .09, .012, 2, fr, 'gloss').move(wx, TOP + 1.05, z0 + .02), box(.86, .9, .02, 0, 0, '#6e8f95', 'pane').move(wx, TOP + 1.125, z0 + .068)]
        o += [box(.035, .92, .03, .006, 1, fr, 'gloss').move(wx + e, TOP + 1.12, z0 + .078) for e in (-.145, .145)] + [box(.9, .035, .03, .006, 1, fr, 'gloss').move(wx, TOP + 1.12 + e, z0 + .078) for e in (.3, .6)]
        o.append(box(1.15, .06, .16, .012, 2, fr, 'gloss').move(wx, TOP + .99, z0 + .06))
    # inside: floor, walls, a hanging lamp, and a new boat in frame
    D = 5.2; o += [box(w - .2, .04, D, 0, 0, '#a98458', 'wood').move(x0, TOP - .03, z0 - D / 2), box(w - .1, h + .8, .1, 0, 0, '#c9a878', 'wood').move(x0, TOP, z0 - D), box(w, .1, D, 0, 0, '#a07b50', 'wood').move(x0, TOP + h + .75, z0 - D / 2)] + [box(.1, h + .8, D, 0, 0, '#c9a878', 'wood').move(e, TOP, z0 - D / 2) for e in (L + .05, Rr - .05)]
    from models import Hull
    H = Hull(3.7, 1.75, 1.05); c = np.array([dx + .1, TOP + .36, z0 - 1.9])
    for t in np.linspace(-.86, .86, 15):
        for sd in (1, -1): p = [H.pt(t, f, -.02) * [1, 1, sd] + c for f in np.linspace(.02, 1.04, 12)]; o.append(tube(p, .03, 8, '#dfb577', 'wood'))
    for sd in (1, -1):
        for f0 in (.30, .42, .54): p = [H.pt(t, f0, .02) * [1, 1, sd] + c for t in np.linspace(-.985, .985, 40)]; q = tube(p, .045, 6, '#d2a05f', 'wood'); q.v = q.v; o.append(q)
        o.append(tube([H.pt(t, 1.0, .01) * [1, 1, sd] + c for t in np.linspace(-.99, .99, 40)], .035, 8, '#d2a05f', 'wood'))
    o.append(tube([H.pt(.99, f) * [1, 1, 0] + c + [.05, 0, 0] for f in np.linspace(0, 1.12, 10)], .05, 8, '#b98142', 'wood')); o.append(tube([H.pt(-.99, f) * [1, 1, 0] + c for f in np.linspace(0, 1.08, 10)], .05, 8, '#b98142', 'wood')); o.append(box(2.6, .1, .1, .01, 1, '#b98142', 'wood').move(c[0], c[1] - .08, c[2]))
    for e in (-1, 0, 1): o.append(box(.16, .3, .8, .012, 1, '#7d5c39', 'wood').move(c[0] + e, TOP, c[2]))
    lx = dx + .1; o.append(bar((lx, TOP + h + .75, z0 - 1.2), (lx, TOP + 2.32, z0 - 1.2), .009, '#1a1a1a', 'rubber', 6)); o.append(solid(lathe([(.03, .16), (.06, .15), (.16, .08), (.24, 0)], 36, '#e2532b', 'gloss'), .008).move(lx, TOP + 2.18, z0 - 1.2)); o.append(lathe([(0, -.05), (.045, -.03), (.055, .01), (.035, .06), (0, .07)], 20, '#ffd9a0', 'bulb').move(lx, TOP + 2.2, z0 - 1.2))
    for i in range(9): o.append(box(R.uniform(2, 3), .035, .15, .005, 1, '#dcb980', 'wood').move(L + 1.6, TOP + .02 + i * .037, z0 - 2.4 + (i % 3) * .17))
    # by the doors: barrel, crate, oars
    b = lathe([(0, 0), (.22, 0), (.26, .18), (.275, .36), (.26, .54), (.22, .72), (.20, .72), (.20, .69), (0, .69)], 28, '#a4713f', 'wood', 30).move(Rr - .75, TOP, z0 + .75); o.append(b)
    for y, r in ((.10, .247), (.24, .272), (.48, .272), (.62, .246)): o.append(lathe([(r - .02, 0), (r + .006, 0), (r + .006, .045), (r - .02, .045), (r - .02, 0)], 32, '#2f3639', 'iron').move(Rr - .75, TOP + y, z0 + .75))
    for i, cx in enumerate((-4.9, -4.3)): # crab pots
        for a in np.linspace(0, math.pi, 5): o.append(bar((cx - .26, TOP + .02 + .26 * math.sin(a), QZ - 1.3 + .26 * math.cos(a)), (cx + .26, TOP + .02 + .26 * math.sin(a), QZ - 1.3 + .26 * math.cos(a)), .012, '#8a5d33', 'wood', 6))
        for e in np.linspace(-.26, .26, 4): o.append(tube([(cx + e, TOP + .02 + .26 * math.sin(a), QZ - 1.3 + .26 * math.cos(a)) for a in np.linspace(0, math.pi, 14)], .013, 7, '#e2532b' if i else '#2f6f8f', 'rope'))
        o.append(box(.56, .03, .56, .006, 1, '#8a5d33', 'wood').move(cx, TOP, QZ - 1.3))
    return o
def sand():
    nx, nz = 52, 76; v = [(x, float(bed(x, z)), z) for z in QZ - .1 + 15 * np.linspace(0, 1, nz + 1) ** 1.15 for x in np.linspace(-GAP / 2, GAP / 2, nx + 1)]
    return [M(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], None, '#d6bc90', 'sand', smooth=180)]
def shore():
    o = []
    for i in range(110):
        x, z = R.uniform(-GAP / 2, GAP / 2), QZ + .2 + abs(R.normal(0, 1)) * (.7 if i % 2 else 3.2); s = R.uniform(.018, .06) * (1.9 if i % 11 == 0 else 1)
        if abs(x) < 3 and abs(z) < 1.5: continue
        q = lathe([(0, -.7), (.7, -.5), (1, 0), (.8, .5), (0, .8)], 9, '#ffffff', 'pebble', 80); q.v[:, 0] *= R.uniform(1, 1.7); q.v += .10 * np.sin(q.v[:, [1, 2, 0]] * 3 + i); q.c[:] = srgb(['#84888a', '#b9ab95', '#5f6669', '#d8d2c4', '#99705c'][i % 5]) * R.uniform(.8, 1.1); o.append(q.scale(s, s * .6, s).rot(y=R.uniform(0, 6)).move(x, float(bed(x, z)) + s * .18, z))
    return o
def anchor():
    o = []
    for x, z, a, s in ((2.9, 2.35, .4, .17),):
        v = []; n = 40
        for k, (rr, y) in enumerate(((1, -.05), (1.02, .05), (.6, .17), (.0, .26))):
            for i in range(n): t = i / n * 2 * math.pi; r = (.30 + .70 * (.5 + .5 * math.cos(5 * t)) ** 1.6) * rr; v.append((r * math.sin(t), y, r * math.cos(t)))
        f = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(3) for i in range(n)] + [tuple(range(n))[::-1]]; o.append(M(v, f, None, '#e0703a', 'star', smooth=60).scale(s).rot(y=a).move(x, float(bed(x, z)) + .01, z))
    for q in [tube(curve([(-.42, .20, 0), (-.30, .02, 0), (0, -.08, 0), (.30, .02, 0), (.42, .20, 0)], 24), .035, 10, '#5a4336', 'iron'), bar((0, -.08, 0), (0, .95, 0), .035, '#5a4336', 'iron'), bar((-.3, .76, 0), (.3, .76, 0), .024, '#5a4336', 'iron'), ring(.075, .018, 24, 8, '#5a4336', 'iron').move(0, 1.03, 0)]: o.append(q.rot(x=1.18).rot(y=-.7).move(4.7, .08, .4))
    return o
def roof(w, d, y, z, c, pitch=.62, n=11, over=.35):
    """Tiled front slope, its bargeboards and a plain back slope. y is the eaves, z the front face."""
    o = []; L = -w / 2 - over
    for i in range(n):
        k = math.ceil((w + 2 * over) / .34); b = (w + 2 * over) / k
        for j in range(k): q = box(b - .01, .035, .42, 0, 1, '#ffffff', 'slate', 30); q.c[:] = np.clip(srgb(c) * R.uniform(.74, 1.14), 0, 1); o.append(q.rot(x=pitch).move(L + (j + .5 + (.12 if i % 2 else -.12)) * b, y + .08 + i * .36 * math.sin(pitch), z + .26 - i * .36 * math.cos(pitch)))
    H = n * .36 * math.sin(pitch); D = n * .36 * math.cos(pitch); o.append(box(w + 2 * over, .05, n * .36 + .1, 0, 1, c, 'slate').rot(x=-pitch).move(0, y + H / 2, z + .3 - D * 1.5))
    for s in (-1, 1): o.append(box(.07, .22, n * .36 + .1, .01, 1, '#e9e4d6', 'gloss').rot(x=pitch).move(s * (w / 2 + over), y + H / 2 - .06, z + .36 - D / 2)); o.append(box(.07, .22, n * .36 + .1, .01, 1, '#e9e4d6', 'gloss').rot(x=-pitch).move(s * (w / 2 + over), y + H / 2 - .06, z + .24 - D * 1.5)); o.append(M([(s * w / 2, y - .1, z), (s * w / 2, y - .1, z + .3 - 2 * D), (s * w / 2, y + H - .05, z + .3 - D), (s * w / 2 - .1 * s, y - .1, z), (s * w / 2 - .1 * s, y - .1, z + .3 - 2 * D), (s * w / 2 - .1 * s, y + H - .05, z + .3 - D)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], None, '#8a8f8f', 'board', smooth=10))
    o.append(box(w + 2 * over, .09, .16, .02, 1, c, 'slate').move(0, y + H, z + .28 - D)); return o
def window(x, y, z, w=.9, h=1.1, nx=2, ny=3):
    fr = '#ece7da'; o = [box(w + .16, h + .16, .09, .012, 1, fr, 'gloss').move(x, y - .08, z + .02), box(w, h, .02, 0, 0, '#6e8f95', 'pane').move(x, y, z + .07), box(w + .3, .06, .17, .012, 1, fr, 'gloss').move(x, y - .13, z + .06)]
    return o + [box(.035, h, .03, 0, 0, fr, 'gloss').move(x - w / 2 + w * (i + 1) / (nx), y, z + .078) for i in range(nx - 1)] + [box(w, .035, .03, 0, 0, fr, 'gloss').move(x, y + h * (i + 1) / ny, z + .078) for i in range(ny - 1)]
def loft():
    """A net loft: weatherboard over two floors, outside stair, hoist beam. `board` takes its colour from the page."""
    o = []; w, h, z = 5.6, 4.9, QZ - 2.6; y = 0
    while y < h: b = min(.2, h - y); o.append(box(w, b + .015, .05, .006, 1, '#ffffff', 'board', 30).rot(x=-.07).move(0, TOP + y, z)); y += .2
    o.append(box(w - .1, h, 4.2, 0, 0, '#ffffff', 'board').move(0, TOP, z - 2.15)); o += [box(.14, h, .14, .012, 1, '#ece7da', 'gloss').move(s * w / 2, TOP, z + .02) for s in (-1, 1)]
    o += roof(w, 0, TOP + h, z, '#4a5358', .72, 9)
    for x, yy in ((-1.7, .95), (1.75, 3.2), (-1.7, 3.2)): o += window(x, TOP + yy, z)
    for yy, hh in ((0, 2.15), (2.75, 1.85)): # loading doors
        o.append(box(1.5, hh + .12, .1, .012, 1, '#ece7da', 'gloss').move(.15, TOP + yy, z + .03)); o += [box(.66, hh, .06, .01, 1, '#2f6f73', 'gloss').move(.15 + s * .335, TOP + yy + .02, z + .08) for s in (-1, 1)]; o += [box(.6, .09, .03, .006, 1, '#275e62', 'gloss').move(.15 + s * .335, TOP + yy + g, z + .12) for s in (-1, 1) for g in (.3, hh - .35)]
    o.append(box(.18, .2, 1.9, .015, 1, '#4a3a2c', 'wood').move(.15, TOP + 5.0, z + .5)); o.append(ring(.12, .03, 20, 8, '#2f3639', 'iron').rot(y=1.57).move(.15, TOP + 4.78, z + 1.25)); o.append(bar((.15, TOP + 4.68, z + 1.25), (.15, TOP + 1.95, z + 1.25), .016, '#d9c493', 'rope', 6)); o.append(ring(.07, .016, 16, 6, '#2f3639', 'iron').move(.15, TOP + 1.86, z + 1.25)); o.append(box(.72, .52, .52, .015, 1, '#b98142', 'wood').move(.15, TOP + 1.22, z + 1.25))
    for i in range(5): o.append(box(.07, 1.0, .05, .008, 1, '#4a5f68', 'gloss').rot(z=.02).move(2.0 + i * .13, TOP, z + .30).rot(x=0))
    for i in range(3): o.append(lathe([(0, 0), (.26, 0), (.31, .05), (.31, .3), (.27, .34), (.27, .06), (0, .06)], 22, ['#d8432a', '#2f6f8f', '#e9b02e'][i], 'gloss', 30).move(-1.9 + i * .1, TOP + i * .13, z + .75))
    return o
def smokehouse():
    """Brick, low, with a tall chimney and an arched door."""
    o = []; w, h, z = 6.2, 2.9, QZ - 2.5
    for r in range(int(h / .085)):
        x = -w / 2; k = 0
        while x < w / 2 - .01:
            b = min(.23 if (r + k) % 2 else .23, w / 2 - x) if x > -w / 2 or r % 2 == 0 else .115; y = r * .085
            if not (abs(x + b / 2 + .9) < .62 and y < 2.0) : q = box(b - .012, .073, .07, 0, 0, '#ffffff', 'brick', 30); q.c[:] = np.clip(srgb('#a2543a') * R.uniform(.66, 1.2), 0, 1); q.f = [f for f in q.f if q.v[list(f)][:, 2].mean() > -.02]; o.append(q.move(x + b / 2, TOP + y, z + R.uniform(-.004, .006)))
            x += b; k += 1
    o.append(box(w - .02, h, 4, 0, 0, '#c9bfae', 'stone').move(0, TOP, z - 2.02)); o += [box(1.24, 2.0, .05, 0, 0, '#23302f', 'gloss').move(-.9, TOP, z + .0), box(1.0, 1.9, .06, .01, 1, '#e9b02e', 'gloss').move(-.9, TOP, z + .03), box(1.45, .16, .13, .01, 1, '#c9c4b6', 'stone').move(-.9, TOP + 2.0, z + .03)]; o += [box(.02, 1.9, .02, 0, 0, '#b98a1e', 'gloss').move(-.9 + e, TOP, z + .055) for e in (-.3, -.1, .1, .3)]
    for x in (.9, 2.2): o += window(x, TOP + 1.0, z + .02, .8, 1.0)
    o += roof(w, 0, TOP + h, z, '#59656b', .60, 10)
    o.append(box(.95, 3.3, .95, .02, 1, '#99503a', 'brick').move(1.9, TOP + h + .9, z - 2.4)); o += [box(1.12, .14, 1.12, .02, 1, '#8a4631', 'brick').move(1.9, TOP + h + 4.1, z - 2.4)] + [lathe([(.16, 0), (.19, .02), (.15, .45), (.12, .45), (.13, 0)], 18, '#b5653f', 'brick').move(1.9 + e, TOP + h + 4.22, z - 2.4) for e in (-.25, .25)]
    for i in range(3): o.append(box(.72, .30, .46, .012, 1, ['#d9d3c3', '#2f6f73', '#d9d3c3'][i], 'gloss').move(-2.4, TOP + i * .31, z + .5)); 
    b = lathe([(0, 0), (.22, 0), (.26, .18), (.275, .36), (.26, .54), (.22, .72), (.20, .72), (.20, .69), (0, .69)], 20, '#a4713f', 'wood', 30); o += [b.copy().move(.35, TOP, z + .55), b.copy().move(2.95, TOP, z + .6)]
    return o
def slip():
    """A stone slope from the quay down to the sand, with timber ways and a cradle for a boat."""
    o = []; W = GAP; z0, y0, z1, y1 = QZ - 6.4, TOP, QZ + 6.0, -.55; a = math.atan2(y0 - y1, z1 - z0); L = math.hypot(z1 - z0, y0 - y1); T = lambda q, d, up=0: q.rot(x=a).move(0, y0 - (y0 - y1) * d + up, z0 + (z1 - z0) * d)
    n = 34
    for i in range(n):
        x = -W / 2 + .2; ws = []
        while sum(ws) < W - .4: ws.append(R.uniform(.35, .7))
        ws = np.array(ws) * (W - .4) / sum(ws)
        for w in ws: q = box(w - .02, .16, L / n - .02, .03, 1, '#ffffff', 'stone', 60); q.c[:] = np.clip(srgb('#9a9d96') * R.uniform(.78, 1.12), 0, 1); q.f = [f for f in q.f if q.v[list(f)][:, 1].mean() > .03]; o.append(T(q.move(x + w / 2, -.16, 0), (i + .5) / n)); x += w
    o.append(T(box(W, .3, L, 0, 0, '#4b4c48', 'stone').move(0, -.40, 0), .5))
    for s in (-1, 1): # the quay ends on either side
        y = -.35
        while y < TOP - .36:
            z = QZ + .0
            while z > z0: d = R.uniform(.7, 1.3); q = box(.4, .40, d - .02, .03, 1, '#ffffff', 'stone', 60); q.c[:] = srgb('#a2a59d') * R.uniform(.8, 1.15); (o.append(q.move(s * (W / 2 + .02), y, z - d / 2)) if y0 - (y0 - y1) * (z - d / 2 - z0) / (z1 - z0) < y + .5 else None); z -= d
            y += .42
        o.append(box(.55, .3, QZ - z0, .04, 2, '#bdbdb3', 'stone').move(s * (W / 2 - .05), TOP - .30, (QZ + z0) / 2))
    for s in (-.62, .62): o.append(T(box(.26, .2, L - .6, .02, 1, '#6d5236', 'wood').move(s, 0, 0), .5))
    for i in range(12): o.append(T(box(1.9, .09, .2, .012, 1, '#5d4630', 'wood').move(0, -.02, 0), .06 + i * .08))
    o.append(box(W + .6, .22, 3.4, 0, 0, '#5d605c', 'stone').move(0, TOP - .24, z0 - 1.6))
    # signal mast with flags, saw horses, planks and tins
    mx, mz = -3.9, QZ - 5.6; o.append(tube([(mx, TOP - .5, mz), (mx, TOP + 5.6, mz)], [.075, .045], 12, '#f0ece0', 'gloss')); o.append(tube([(mx - 1.1, TOP + 4.2, mz), (mx + 1.1, TOP + 4.2, mz)], .03, 8, '#f0ece0', 'gloss')); o.append(lathe([(0, 0), (.09, .02), (.11, .08), (.07, .15), (0, .17)], 16, '#d8a13a', 'brass').move(mx, TOP + 5.6, mz))
    for i, c in enumerate(('#d8432a', '#f0ece0', '#1f4a86', '#e9b02e')):
        def fn(u, v, i=i): return (mx + .95 - i * .06 + u * .0 + .62 * u, TOP + 3.9 - i * .72 - v * .52 - .06 * u, mz + .07 * math.sin(u * 7 + i) * u)
        o.append(solid(sheet(fn, 10, 3, c, 'cloth'), .012)); 
    o.append(tube([(mx + .95, TOP + 4.2, mz), (mx + .72, TOP + .9, mz)], .012, 6, '#d9c493', 'rope'))
    return o
