"""The harbour, piece by piece. Page axes (x right, y up, z towards you), metres. Every piece is a closed shape."""
import math, numpy as np, bpy, bmesh
from kit import M, join, srgb, lathe, curve, tube, sheet, solid
import kit
R = np.random.default_rng(11)
def box(w, h, d, r=.012, n=2, c='#ffffff', m='paint', smooth=50):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(w, h, d), verts=b.verts)
    if r: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(r, w / 2.05, h / 2.05, d / 2.05), segments=n, profile=.5, affect='EDGES')
    b.verts.index_update(); q = M([p.co[:] for p in b.verts], [[p.index for p in f.verts] for f in b.faces], None, c, m, smooth=smooth); b.free(); return q.move(0, h / 2)
def at(q, x, y, z): return q.move(x, y, z)
def ring(rad, r, n=48, k=12, c='#22262a', m='rubber'):
    v = []; f = []
    for i in range(n):
        a = i / n * 2 * math.pi
        for j in range(k):
            b = j / k * 2 * math.pi; rr = rad + r * math.cos(b); v.append((rr * math.cos(a), rr * math.sin(a), r * math.sin(b)))
    for i in range(n):
        for j in range(k): p, q = i * k, ((i + 1) % n) * k; f.append((p + j, q + j, q + (j + 1) % k, p + (j + 1) % k))
    return M(v, f, None, c, m, smooth=80)
def text(s, size, depth, c, m='paint', font=None, bevel=.004, res=5, gap=1.):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 1; cu.align_x = 'CENTER'; cu.resolution_u = res; cu.space_character = gap
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    q = M([v.co[:] for v in me.vertices], [list(p.vertices) for p in me.polygons], None, c, m, smooth=30); bpy.data.objects.remove(o); return q
def cut(q, step):
    """Split long triangles so flat lettering can follow a curve."""
    b = bmesh.new(); vs = [b.verts.new(p) for p in q.v]; [b.faces.new([vs[i] for i in f]) for f in q.f if len(set(f)) > 2]
    for x in np.arange(q.v[:, 0].min(), q.v[:, 0].max(), step): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    for y in np.arange(q.v[:, 1].min(), q.v[:, 1].max(), step): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0))
    b.verts.index_update(); o = M([v.co[:] for v in b.verts], [[v.index for v in f.verts] for f in b.faces], None, '#ffffff', q.m, smooth=q.smooth); o.c[:] = q.c[0]; b.free(); return o
def bar(a, b, r=.03, c='#c8963e', m='brass', k=10): return tube([a, b], r, k, c, m)

# ------------------------------------------------------------------ the boat
class Hull:
    """A round, clinker-built harbour tub. t runs from -1 (stern) to 1 (bow)."""
    def __init__(s, L=6.6, B=3.3, D=1.42, bow=(2.7, .62), stern=(4.2, .60), sheer=(.46, .22)): s.L, s.B, s.D, s.bow, s.stern, s.sh = L, B, D, bow, stern, sheer
    def half(s, t): a = abs(t); p, q = s.bow if t > 0 else s.stern; return s.B / 2 * max(0., 1 - a ** p) ** q
    def sheer(s, t): return s.D + (s.sh[0] if t > 0 else s.sh[1]) * abs(t) ** 2.3
    def rise(s, t): a = max(0, (abs(t) - .5) / .5); return (.62 if t > 0 else .5) * a ** 2.4
    def rake(s, t, y): # the ends lean out as they climb
        return t * s.L / 2 + np.sign(t) * abs(t) ** 6 * (.30 if t > 0 else .12) * (y / s.D - .6)
    def pt(s, t, f, out=0.):
        """f 0 at the keel, 1 at the rail."""
        e = 2 / 3.0; a = f * math.pi / 2; w = s.half(t); r = s.rise(t); h = s.sheer(t) - r
        z = w * max(0, math.sin(a)) ** e * (1 + .05 * f); y = r + h * (1 - max(0, math.cos(a)) ** e)
        nz, ny = abs(math.sin(a)) ** 1.2 + 1e-3, -abs(math.cos(a)) ** 1.2 - 1e-3; k = math.hypot(nz, ny); y += out * ny / k; return np.array([s.rake(t, y), y, z + out * nz / k])
    def side(s, x, y):
        """How far out the planking is at this place along and up."""
        t = np.clip(2 * x / s.L, -.99, .99); lo, hi = 0., 1.
        for _ in range(24):
            f = (lo + hi) / 2; lo, hi = (f, hi) if s.pt(t, f)[1] < y else (lo, f)
        return s.pt(t, (lo + hi) / 2)[2]
KINDS = {'tub': dict(), 'barge': dict(L=7.6, B=3.7, D=1.22, bow=(4.4, .56), stern=(5.5, .55), sheer=(.40, .24))}
def boat(kind='tub', top='#8a8a8a'):
    H = Hull(**KINDS[kind]); o = []; ts = np.sin(np.linspace(-1, 1, 64) * math.pi / 2) * .995; F = np.array([0, .16, .30, .43, .55, .66, .765, .86, .935, 1.0])
    for side in (1, -1):
        for i in range(len(F) - 1):
            v, f = [], []; k = 4
            for t in ts:
                for q, (g, d) in enumerate(((F[i] - (.022 if i else 0), .034), (F[i + 1], .012), (F[i + 1], -.012), (F[i] - (.022 if i else 0), .006))):
                    p = H.pt(t, max(0, g), d); p[2] *= side; v.append(p)
            n = len(ts)
            for a in range(n - 1):
                for b in range(k): f.append((a * k + b, (a + 1) * k + b, (a + 1) * k + (b + 1) % k, a * k + (b + 1) % k))
            f += [tuple(range(k)), tuple((n - 1) * k + b for b in range(k))]; o.append(M(v, f, None, top, 'hull', smooth=28))
    # inner lining, so the planks close
    dk = lambda t: H.sheer(t) - .36
    # deck: planks laid fore and aft, each cut to the shape of the hull
    w = .165; z = -H.B / 2 + w / 2
    while z < H.B / 2:
        tt = np.linspace(-.97, .97, 260); ok = [t for t in tt if H.half(t) * .985 > abs(z) + w / 2 + .01]
        if ok:
            a, b = ok[0], ok[-1]; cuts = [a, *sorted(R.uniform(a * .8, b * .8, 1 if b - a > 1 else 0)), b]
            for t0, t1 in zip(cuts, cuts[1:]):
                n = 12; v = []; c = srgb('#c79a62') * (1 + R.uniform(-.13, .13)); e = .004
                for t in np.linspace(t0 + .002, t1 - .002, n): y = dk(t); v += [(t * H.L / 2, y - .03, z - w / 2 + e), (t * H.L / 2, y - .004, z - w / 2 + e), (t * H.L / 2, y, z - w / 2 + e + .006), (t * H.L / 2, y, z + w / 2 - e - .006), (t * H.L / 2, y - .004, z + w / 2 - e), (t * H.L / 2, y - .03, z + w / 2 - e)]
                f = [(i * 6 + j, i * 6 + 6 + j, i * 6 + 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for i in range(n - 1) for j in range(6)] + [tuple(range(6)), tuple((n - 1) * 6 + j for j in range(6))]
                q = M(v, f, None, '#ffffff', 'wood', smooth=30); q.c[:] = np.clip(c, 0, 1); o.append(q)
        z += w
    # caulk under the gaps
    v = []; [v.extend([(t * H.L / 2, dk(t) - .02 - g, s * H.half(t) * .97) for s in (-1, 1) for g in (0, .04)]) for t in np.linspace(-.985, .985, 60)]
    o.append(M(v, [q for i in range(59) for q in ((i * 4, i * 4 + 4, i * 4 + 6, i * 4 + 2), (i * 4 + 1, i * 4 + 3, i * 4 + 7, i * 4 + 5), (i * 4, i * 4 + 1, i * 4 + 5, i * 4 + 4), (i * 4 + 2, i * 4 + 6, i * 4 + 7, i * 4 + 3))] + [(0, 2, 3, 1), (236, 237, 239, 238)], None, '#1d1a17', 'rubber', smooth=30))
    # inside of the bulwark, frames, capping rail and rubbing strake
    def swept(prof, col, mat, lo=-.992, hi=.992, y0=None, sides=(1, -1), n=72, sm=40):
        for sd in sides:
            v, f = [], []; k = len(prof); T = np.sin(np.linspace(math.asin(lo), math.asin(hi), n))
            for t in T:
                a = H.pt(min(t + .002, .996), 1); b = H.pt(max(t - .002, -.996), 1); d = a - b; d[1] = 0; d /= np.linalg.norm(d) + 1e-9; nn = np.array([-d[2], 0, d[0]]); p = H.pt(t, 1)
                for u, h in prof: q = p + nn * u + [0, h, 0]; v.append((q[0], q[1], max(q[2], .0) * sd if abs(t) > .97 else q[2] * sd))
            f = [(i * k + j, i * k + k + j, i * k + k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple((n - 1) * k + j for j in range(k))]; o.append(M(v, f, None, col, mat, smooth=sm))
    for sd in (1, -1): # white lining inside, following the planks
        v, f = [], []; T = np.sin(np.linspace(-1.44, 1.44, 90)); hs = (0, -.17, -.34, -.46)
        for t in T:
            p = H.pt(t, 1); zz = [max(.004, H.side(p[0], p[1] + g) - .035) for g in hs]; v += [(p[0], p[1] + g, z * sd) for g, z in zip(hs, zz)] + [(p[0], p[1] + g, max(.001, z - .02) * sd) for g, z in zip(hs[::-1], zz[::-1])]
        n = len(T); f = [(i * 8 + j, i * 8 + 8 + j, i * 8 + 8 + (j + 1) % 8, i * 8 + (j + 1) % 8) for i in range(n - 1) for j in range(8)] + [tuple(range(8)), tuple((n - 1) * 8 + j for j in range(8))]; o.append(M(v, f, None, '#efe9dc', 'gloss', smooth=40))
    swept([(.085, -.012), (.095, .012), (.085, .042), (-.085, .042), (-.095, .012), (-.085, -.012)], '#a8642f', 'varnish')
    rp = [(.075 + .055 * math.cos(a), -.27 + .055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; swept(rp, '#cdb583', 'rope', sm=80, n=90)
    for t in np.linspace(-.8, .8, 13):
        for sd in (1, -1): p = H.pt(t, 1); o.append(box(.075, .36, .05, .01, 2, '#efe9dc', 'gloss').move(p[0], p[1] - .37, (p[2] - .085) * sd))
    # stem, sternpost, keel, rudder and tiller
    def post(sgn, up, col='#a8642f'):
        pts = [H.pt(.995 * sgn, f) for f in np.linspace(0, 1, 14)]; pts = [np.array([p[0], p[1], 0]) for p in pts]; pts.append(pts[-1] + np.array([.05 * sgn, up, 0])); kt = H.rise(.6) ; low = [np.array([H.rake(t * sgn, H.rise(t * sgn)), H.rise(t * sgn) - .03, 0]) for t in np.linspace(.5, .985, 16)]; path = np.array(low + pts[1:]); g = np.gradient(path, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; nn = np.c_[g[:, 1], -g[:, 0], g[:, 2] * 0] * sgn; v = []
        for p, q in zip(path, nn): v += [p + q * .10 + [0, 0, .035], p + q * .12, p + q * .10 - [0, 0, .035], p - q * .08 - [0, 0, .06], p - q * .08 + [0, 0, .06]]
        n = len(path); o.append(M(v, [(i * 5 + j, i * 5 + 5 + j, i * 5 + 5 + (j + 1) % 5, i * 5 + (j + 1) % 5) for i in range(n - 1) for j in range(5)] + [tuple(range(5)), tuple((n - 1) * 5 + j for j in range(5))], None, col, 'varnish', smooth=35))
    post(1, .30); post(-1, .16); o.append(box(H.L * .56, .1, .11, .02, 2, '#5d2a20', 'hullb').move(0, -.07, 0))
    rx = H.pt(-.995, .6)[0] - .13; o.append(box(.44, 1.45, .06, .02, 2, top, 'hull').move(rx - .16, .28, 0)); o.append(tube(curve([(rx - .1, 1.72, 0), (rx + .2, 1.86, 0), (rx + .85, 1.98, .02), (rx + 1.25, 1.97, .03)], 24), np.linspace(.042, .028, 24), 12, '#a8642f', 'varnish')); o.append(box(.2, .3, .1, .02, 2, '#a8642f', 'varnish').move(rx - .1, 1.6, 0))
    # iron and rope on deck
    for t, zz in ((.83, 0), (-.72, .52), (-.72, -.52)):
        y = dk(t); x = t * H.L / 2; o += [lathe([(0, 0), (.13, 0), (.13, .02), (.065, .035), (.06, .22), (.10, .25), (.10, .29), (.06, .315), (0, .32)], 28, '#2a3136', 'iron').move(x, y, zz)]
        if zz == 0: o.append(bar((x, y + .17, -.2), (x, y + .17, .2), .026, '#2a3136', 'iron', 12))
    p = []
    for i in range(200): a = i / 200 * 2 * math.pi * 6.2; k = i / 200; rr = .13 + .024 * a / 1.0 * .42 if False else .12 + .036 * (a / (2 * math.pi)); p.append((H.L * .5 * .62 + rr * math.cos(a), dk(.62) + .02 + .0 * k, .62 + rr * math.sin(a)))
    o.append(tube(p, .021, 6, '#d9c493', 'rope'))
    for sd in (1, -1):
        for t in (-.66, -.17, .69):
            q = H.pt(t, .80, .13); yy = q[1] - .06; zz = H.side(q[0], yy) + .125; a = math.atan2(H.half(t + .03) - H.half(t - .03), .06 * H.L / 2); g = ring(.215, .088, 30, 9); g.rot(y=(-a if sd > 0 else a) * -1 if False else 0); g.v = g.v * [1, 1, .85]; g.rot(x=-.12).rot(y=-a).move(q[0], yy, zz); g.v[:, 2] *= sd; o.append(g)
            for e in (-.07, .07):
                r = tube([(q[0] + e, yy + .2, zz + .02), (q[0] + e * .8, H.sheer(t) - .1, H.half(t) + .11), (q[0] + e * .5, H.sheer(t) + .05, H.half(t) + .05), (q[0] + e * .4, H.sheer(t) + .045, H.half(t) - .1), (q[0] + e * .4, H.sheer(t) - .12, H.half(t) - .12)], .013, 7, '#d9c493', 'rope'); r.v[:, 2] *= sd; o.append(r)
    return H, dk(0), o

# ------------------------------------------------------------------ the cake, still being iced
def cake(y):
    o = []; g = '#1e4f43'; o.append(box(3.1, .30, 2.34, .02, 2, '#f1ebdd', 'gloss').move(.12, y - .03, 0)); o += [box(3.24, .07, .10, .015, 2, '#a8642f', 'varnish').move(.12, y + .24, s * 1.16) for s in (-1, 1)] + [box(.10, .07, 2.42, .015, 2, '#a8642f', 'varnish').move(.12 + s * 1.57, y + .24, 0) for s in (-1, 1)]
    for k in range(14): q = box(3.0, .03, .155, .006, 1, '#ffffff', 'wood'); q.c[:] = np.clip(srgb('#c79a62') * R.uniform(.86, 1.12), 0, 1); o.append(q.move(.12, y + .265, -1.066 + k * .164))
    y += .295
    o.append(lathe([(0, 0), (1.18, 0), (1.22, .02), (1.24, .05), (1.24, .10), (1.21, .125), (0, .125)], 96, g, 'gloss', 35).move(0, y, 0)); y += .125
    n2 = lambda a, s=0: .5 * math.sin(3 * a + s) + .3 * math.sin(7.3 * a + 2.1 * s) + .2 * math.sin(17.7 * a + 1.3 * s)
    for ti, (r, h, y0) in enumerate(((1.0, .86, 0), (.64, .74, .86))):
        # sponge in three layers with cream and jam between
        lay = h / 3; rr = r - .045
        for i in range(3):
            q = lathe([(0, .0), (rr - .02, .0), (rr, .018), (rr + .006, lay * .5), (rr, lay - .045), (rr - .02, lay - .03), (0, lay - .03)], 150, '#d09a4e', 'sponge', 60)
            a = np.arctan2(q.v[:, 0], q.v[:, 2]); rad = np.hypot(q.v[:, 0], q.v[:, 2]); k = np.where(rad > .3, 1 + .010 * np.sin(a * 23 + i * 2 + q.v[:, 1] * 40) * np.sin(a * 41 + i), 1); q.v[:, 0] *= k; q.v[:, 2] *= k; o.append(q.move(0, y + y0 + i * lay, 0))
            if i < 2:
                o.append(lathe([(0, 0), (rr + .004, 0), (rr + .016, .012), (rr + .004, .024), (0, .024)], 120, '#fbf3e4', 'icing', 80).move(0, y + y0 + (i + 1) * lay - .036, 0)); o.append(lathe([(0, 0), (rr - .002, 0), (rr + .008, .006), (rr - .002, .013), (0, .013)], 120, '#b3122e', 'jam', 80).move(0, y + y0 + (i + 1) * lay - .014, 0))
        # the coat: it covers the left and front, and stops in a ragged edge
        A0, A1 = -math.pi * 1.22, math.pi * .09
        prof = [(r + .012, .0), (r + .02, .03)] + [(r + .018, h * k) for k in np.linspace(.08, .93, 22)] + [(r + .008, h + .012), (r - .02, h + .034), (r - .05, h + .040)] + [(k, h + .040) for k in np.linspace(r - .10, .0, 7)]; prof = np.array(prof); nu, nv = 110, len(prof) - 1
        def fn(u, v):
            j = int(round(v * nv)); R0, Y = prof[j]; k = min(1, R0 / r) ; e1 = A1 + (.15 * n2(Y * 2.6, 1 + ti) + .055 * math.sin(Y * 17 + ti) + .02 * math.sin(Y * 41)) + (0 if Y < h else (r - R0) * .5); e0 = A0 + .15 * n2(Y * 6, 5 + ti) - (0 if Y < h else (r - R0) * .4); a = e0 + (e1 - e0) * u
            R0 += .0016 * math.sin(Y * 92 + 2.6 * math.sin(a * 1.3)) + .005 * math.sin(Y * 11 + a * 2.1) if 0 < j < 25 else 0
            return (R0 * math.sin(a), y + y0 + Y + (.004 * math.sin(R0 * 60 + a) if Y > h else 0), R0 * math.cos(a))
        s = sheet(fn, nu, nv, '#ffffff', 'coat'); s.smooth = 50; s = solid(s, .034); s.m = 'coat'; s.smooth = 50; o.append(s)
        # piped shells on the coated part
        def shell(sz):
            v, f = [], []; k = 24; hs = np.linspace(0, 1, 7)
            for i, u in enumerate(hs):
                rad = sz * (.62 * (1 - u) ** .62 * (1 + .55 * u)) + .0015; tw = u * 1.9
                for j in range(k): a = j / k * 2 * math.pi; q = rad * (1 + .17 * math.cos(8 * a)); v.append((q * math.sin(a + tw), sz * 1.12 * u - .01, q * math.cos(a + tw)))
            f = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(6) for j in range(k)] + [tuple(range(k))[::-1], tuple(6 * k + j for j in range(k))]; return M(v, f, None, '#ffffff', 'pipe', smooth=60)
        n = int(2 * math.pi * r / .118)
        for i in range(n):
            a = A0 + .22 + i * 2 * math.pi / n
            if a < A1 - .16: q = shell(.095 * R.uniform(.94, 1.06)); q.rot(y=R.uniform(0, 6), x=.0).rot(x=.10).rot(y=a); o.append(q.move((r - .055) * math.sin(a), y + y0 + h + .045, (r - .055) * math.cos(a)))
        if ti == 1:
            for i in range(9): a = i / 9 * 2 * math.pi; o.append(shell(.085).rot(x=.25).rot(y=a).move(-.12 + .12 * math.sin(a), y + y0 + h + .045, .1 + .12 * math.cos(a)))
            q = lathe([(.0, .02), (.05, .0), (.105, .035), (.125, .10), (.112, .165), (.07, .205), (.03, .20), (.0, .182)], 40, '#8f0d1f', 'cherry', 80); q.v[:, 0] *= 1.06; o.append(q.move(-.12, y + y0 + h + .10, .1)); o.append(tube(curve([(-.12, y + y0 + h + .285, .1), (-.10, y + y0 + h + .42, .09), (-.02, y + y0 + h + .56, .07), (.10, y + y0 + h + .64, .05)], 20), np.r_[np.full(18, .009), .013, .015], 8, '#59662c', 'leaf'))
    # scaffold round the bare side
    Y0 = y; ang = [.40, .90, 1.40, 1.90]; rads = (1.10, 1.52); top = 2.05
    P = lambda a, r, h: (r * math.sin(a), Y0 + h, r * math.cos(a))
    clip = lambda p: o.append(lathe([(0, -.03), (.042, -.03), (.046, 0), (.042, .03), (0, .03)], 14, '#a87428', 'brass').move(*p))
    for a in ang:
        for r in rads:
            tp = top if r > 1.3 else 1.9; o.append(bar(P(a, r, -.125 if r > 1.24 else 0), P(a, r, tp), .021)); o.append(lathe([(0, 0), (.06, 0), (.06, .015), (.024, .025), (0, .025)], 18, '#a87428', 'brass').move(*P(a, r, -.125 if r > 1.24 else 0))); o.append(lathe([(0, -.03), (.02, -.026), (.032, 0), (.02, .026), (0, .03)], 14, '#c8963e', 'brass').move(*P(a, r, tp + .02)))
        for h in (.55, 1.25): o.append(bar(P(a, rads[0], h), P(a, rads[1], h), .016)); [clip(P(a, r, h)) for r in rads]
    for a, b in zip(ang, ang[1:]):
        for r in rads:
            for h in ((.55, 1.25, 1.75) if r > 1.3 else (.55, 1.25)): o.append(bar(P(a, r, h), P(b, r, h), .015))
        o.append(bar(P(a, rads[1], .02 if a < 1.5 else .55), P(b, rads[1], .55 if a < 1.5 else 1.25), .011))
        for h in (.575, 1.275):
            for k in range(4):
                r = rads[0] + .05 + k * .106; A, B2 = np.array(P(a - .05, r, h)), np.array(P(b + .05, r, h)); d = B2 - A; q = box(np.linalg.norm(d), .022, .098, .005, 1, '#ffffff', 'wood'); q.c[:] = np.clip(srgb('#dcb980') * R.uniform(.86, 1.1), 0, 1); q.rot(y=math.atan2(-d[2], d[0])); m = (A + B2) / 2; o.append(q.move(m[0], m[1] + (.002 if ang.index(a) % 2 else 0), m[2]))
    # ladder, tins of colour and a palette knife
    a = .52; b0, b1 = np.array(P(a - .02, 1.78, -.125)), np.array(P(a + .10, 1.46, .74)); d = np.cross(b1 - b0, [0, 1, 0]); d /= np.linalg.norm(d); d *= .11
    for s in (-1, 1): o.append(tube([b0 + d * s, b1 + d * s], .017, 8, '#d7ae72', 'wood'))
    for k in np.linspace(.1, .93, 8): c = b0 + (b1 - b0) * k; o.append(tube([c - d, c + d], .012, 8, '#d7ae72', 'wood'))
    def tin(x, yy, z, s, fill):
        t = [lathe([(0, 0), (.1, 0), (.104, .006), (.1, .012), (.1, .20), (.106, .206), (.106, .216), (.094, .216), (.094, .19), (0, .19)], 40, '#c9ced2', 'steel', 40), lathe([(.1005, .03), (.1025, .03), (.1025, .175), (.1005, .175), (.1005, .03)], 40, '#f6f1e6', 'gloss', 30), lathe([(0, .185), (.095, .185), (.092, .215), (.075, .245), (.05, .25), (.052, .275), (.032, .30), (.012, .325), (0, .335)], 30, fill, 'pipe', 70)]
        for q in t: o.append(q.scale(s).move(x, yy, z))
    d0 = Y0 - .125; tin(-.62, d0, 1.27, 1.35, '#ffffff'); tin(-.98, d0, 1.12, 1.0, '#d9475f'); tin(*P(1.36, 1.38, 1.297), .8, '#ffffff'); 
    return o, Y0

# ------------------------------------------------------------------ a herring gull
def blob(ctrs, rads, c, n=24, k=20):
    """A soft body: rings along a line of centres, each (half width, half height)."""
    C = curve(ctrs, n); Q = curve([(a, b, 0) for a, b in rads], n); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; v = []
    for p, q, t in zip(C, Q, T):
        up = np.cross(t, [0, 0, 1.]); up *= -1 if up[1] < 0 else 1
        for j in range(k): a = j / k * 2 * math.pi; v.append(p + np.array([0, 0, 1.]) * max(q[0], .001) * math.cos(a) + up * max(q[1], .001) * math.sin(a))
    return M(v, [(i * k + j, i * k + k + j, i * k + k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple((n - 1) * k + j for j in range(k))], None, c, 'gull', smooth=80)
def gull():
    b = [blob([(.155, .235, 0), (.13, .20, 0), (.05, .165, 0), (-.06, .16, 0), (-.17, .185, 0), (-.25, .20, 0)], [(.028, .03), (.05, .055), (.078, .082), (.072, .072), (.035, .035), (.012, .008)], '#f5f3ee')]
    for s in (1, -1):
        w = blob([(.09, .205, .058 * s), (.02, .205, .073 * s), (-.09, .20, .066 * s), (-.20, .205, .038 * s), (-.31, .215, .012 * s)], [(.008, .02), (.016, .05), (.016, .046), (.012, .026), (.004, .006)], '#a9b3ba'); d = w.v[:, 0] < -.20; w.c[d] = srgb('#23272a'); b.append(w)
        b.append(tube([(.01, .10, .028 * s), (.0, .055, .03 * s), (.005, .004, .03 * s)], .0055, 8, '#e0a07c', 'gull')); b.append(M([(-.012, .001, .03 * s), (.055, .001, .008 * s), (.06, .001, .03 * s), (.052, .001, .055 * s), (.0, .010, .03 * s)], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (0, 4, 1), (0, 3, 4)], None, '#e0a07c', 'gull', smooth=20))
    h = [blob([(-.03, -.045, 0), (-.012, -.005, 0), (.012, .028, 0), (.042, .03, 0), (.066, .022, 0)], [(.030, .032), (.034, .034), (.038, .037), (.028, .028), (.010, .011)], '#faf8f3'), blob([(.058, .022, 0), (.085, .020, 0), (.108, .015, 0), (.116, .006, 0)], [(.0115, .012), (.009, .011), (.007, .009), (.002, .003)], '#e9b32c', 14, 12)]
    h.append(lathe([(0, -.006), (.004, -.004), (.006, 0), (.004, .004), (0, .006)], 10, '#c8391f', 'gull').move(.104, .006, 0))
    for s in (1, -1): h.append(lathe([(0, -.006), (.0045, -.004), (.0062, 0), (.0045, .004), (0, .006)], 12, '#14110c', 'gull').move(.036, .036, .0275 * s))
    return b, h
