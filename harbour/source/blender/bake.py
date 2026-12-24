"""python bake.py JOB SIZE SAMPLES [only]. A job is one shape seen in several company: a hull with each cargo, a length of quay with each building.
Its light is baked once for each, and whatever keeps it company is baked and packed as well."""
import sys, json, gzip, time, numpy as np, bpy, bmesh, os
from PIL import Image
from kit import *; import kit, models, quay
from mathutils import Vector
import cargo, math
G, SZ, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ONLY = sys.argv[4] if len(sys.argv) > 4 else None; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); RAW = OUT + '/raw'; os.makedirs(RAW, exist_ok=True); t0 = time.time(); clear()
IDS = ['hull', 'hullb', 'gloss', 'varnish', 'wood', 'rope', 'rubber', 'iron', 'letter', 'brass', 'steel', 'coat', 'pipe', 'icing', 'sponge', 'jam', 'cherry', 'leaf', 'stone', 'tar', 'slate', 'pane', 'bulb', 'sand', 'pebble', 'star', 'weed', 'gull', 'cloth', 'tint', 'board', 'brick', 'shade', 'glow', 'neon', 'pixel', 'dot', 'fur', 'skin', 'oil', 'knit', 'screen']
TINY = {'weed', 'pebble', 'pipe', 'rope', 'cherry', 'leaf', 'star', 'bulb', 'rubber', 'gull', 'dot', 'neon', 'glow', 'brass', 'shade'}
SIGN = 'fonts/sign.ttf'; up = lambda ps, y: [q.move(0, y, 0) for q in ps]; EXTRA = {}; AT = {}; LAMP = {}
def hull(kind, cargos):
    H, y, b = models.boat(kind); ex = {}
    for n, (f, sz) in cargos.items(): ex[n] = (up(f(), y) if f else models.cake(y)[0] if n == 'freshcoat' else cargo.gear(y)); EXTRA[n] = sz
    return b, ex, y
if G in ('tub', 'barge'):
    base, ex, DY = hull(G, {'freshcoat': (None, 512), 'nightshift': (cargo.store, 1024), 'wideshade': (cargo.lamp, 512), 'mine': (0, 512)} if G == 'tub' else {'cover': (cargo.cover, 768), 'halfwall': (cargo.flat, 1024), 'thecore': (cargo.core, 512), 'keycraft': (cargo.keyboard, 768)}); AT = {'thecore': {'n1': (0, .15, 0), 'n2': (0, .3, 0), 'n3': (0, .45, 0), 'n4': (0, .95, 0)}, 'mine': {'orb': (2.0, DY + .98, 0)}}; LAMP = {'nightshift': ((-.1, DY + 2.18, .1), 85, (.85, .93, 1)), 'halfwall': ((.34, DY + 1.85, -.98), 34, (1, .7, .4))}
elif G == 'bay': base = quay.wall() + quay.weed() + quay.shore(); DY = 0; ex = {'shed': quay.ironwork(SIGN) + quay.shed(SIGN) + quay.anchor(), 'loft': quay.loft(), 'smokehouse': quay.smokehouse()}; EXTRA = {'shed': 1024, 'loft': 768, 'smokehouse': 768}; LAMP = {'shed': ((-.55, quay.TOP + 2.12, quay.SHED['z'] - 1.2), 230, (1, .66, .34))}
elif G == 'small': import small, people, seasons; base = []; DY = 0; ms = small.MAKE[ONLY](); own = {'', 'jumper'} if ONLY == 'person' else {''} if ONLY in small.LOOSE else {q.node for q in ms}; ex = {ONLY: [q for q in ms if q.node in own], **{n: [q for q in ms if q.node == n] for n in sorted({q.node for q in ms} - own)}}; EXTRA = {}
elif G == 'sand': base = quay.sand(); DY = 0; ex = {'clear': [], 'tub': [], 'barge': [], 'slip': []}
elif G == 'slip': base = quay.slip(); DY = 0; H = models.boat('tub')[0]; ex = {'ribs': [q.tag('ribs') for q in cargo.ribs(H)] + cargo.cradle(H)}; EXTRA = {'ribs': 64}; [setattr(q, 'v', q.rot(y=math.pi / 2).rot(x=.30).move(0, 2.35, -4.2).v) for q in ex['ribs']]
ctx = {'wall': quay.wall() if G not in ('slip', 'small') else [], 'floor': quay.sand() if G not in ('sand', 'small') else []}
if G == 'sand': ctx['tub'] = models.boat('tub')[2]; ctx['barge'] = models.boat('barge')[2]; ctx['slip'] = quay.slip()
if G == 'bay': ctx['wall'] = []
for v, at in AT.items():
    for q in ex.get(v, []):
        if q.node in at: q.move(*at[q.node])
def mk(n, em=0):
    m = bpy.data.materials.new(n); nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0]); return m
MAT = mk('bake')
def build(ms, name, alltiny=False):
    by = {}; obs = []; nodes = sorted({q.node for q in ms} | {''})
    for q in ms: q.uv = None; by.setdefault((q.m, q.smooth), []).append(q)
    for (m, sm), qs in by.items():
        nf = np.repeat([nodes.index(q.node) for q in qs], [len(q.f) for q in qs]); kf = np.repeat([getattr(q, 'key', None) if getattr(q, 'key', None) is not None else 255 for q in qs], [len(q.f) for q in qs])
        j = join(qs); j.uv = None; o = give(j, name); o.data.materials.clear(); o.data.materials.append(MAT); assert len(o.data.polygons) == len(nf), (name, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if m == 'sand' and sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=np.radians(min(sm, 180)))
        for n, a in (('mid', np.full(len(nf), IDS.index(m))), ('node', nf), ('key', kf)): o.data.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', a.astype('i4'))
        o['tiny'] = alltiny or m in TINY or name == 'thecore' and m == 'cloth'; obs.append(o)
    out = {}; sets = [[o for o in obs if bool(o['tiny']) == t] for t in (False, True)]
    for t, g in zip((False, True), sets):
        if not g: continue
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active = g[0]
        if len(g) > 1: bpy.ops.object.join()
        out['tiny' if t else 'map'] = bpy.context.view_layer.objects.active
    out['nodes'] = nodes; return out
things = lambda d: [o for k, o in d.items() if k != 'nodes']
B = build(base, G); X = {n: build(ms, n, n == 'ribs' or G == 'small') for n, ms in ex.items() if ms}; C = {n: build(ms, 'c' + n) for n, ms in ctx.items() if ms}
if G in ('tub', 'barge'):
    for d in [B, *X.values()]:
        for o in things(d): o.location = (0, 0, .55)
def copies(d): # the same length of quay again on either side
    for o in things(d):
        for s_ in (-1, 1): c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location.x += s_ * quay.GAP
if G == 'bay': copies(B)
if 'wall' in C: copies(C['wall'])
if 'floor' in C: copies(C['floor'])
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.max_bounces = 6; cy.diffuse_bounces = 6; cy.sample_clamp_indirect = 8; cy.use_adaptive_sampling = False
w = bpy.data.worlds.new('w'); sc.world = w; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); e = cr.color_ramp.elements; e[0].color = (.86, .90, .93, 1); e[1].position = .7; e[1].color = (.27, .50, .84, 1); m = e.new(.18); m.color = (.62, .78, .93, 1)
SUN = np.array([-.60, .62, .56]); SUN /= np.linalg.norm(SUN)
s = bpy.data.lights.new('s', 'SUN'); s.color = (1, .85, .66); s.angle = .02; so = bpy.data.objects.new('s', s); sc.collection.objects.link(so); so.rotation_euler = (-Vector((SUN[0], -SUN[2], SUN[1]))).to_track_quat('-Z', 'Y').to_euler()
l = bpy.data.lights.new('l', 'POINT'); l.color = (1, .66, .34); l.shadow_soft_size = .06; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo)
LP = 0
def setup(k): bg.inputs[1].default_value = .95 if k == 'sky' else 0; s.energy = 4.2 if k == 'sun' else 0; l.energy = LP if k == 'sky' else 0
def clean(a):
    import oidn
    k = max(1e-5, float(np.percentile(a, 99.9)) * 1.5); q = np.ascontiguousarray(np.sqrt(np.clip(a / k, 0, 1)), 'f4'); out = np.zeros_like(q); h, w = q.shape[:2]; d = oidn.NewDevice(); oidn.CommitDevice(d); f = oidn.NewFilter(d, 'RT'); oidn.SetSharedFilterImage(f, 'color', q, oidn.FORMAT_FLOAT3, w, h); oidn.SetSharedFilterImage(f, 'output', out, oidn.FORMAT_FLOAT3, w, h); oidn.CommitFilter(f); oidn.ExecuteFilter(f); assert out.any(), oidn.GetDeviceError(d); return out ** 2 * k
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def bake(o, tiny, SZ):
    sel(o); tot = 0; cy.samples = SPP * 2 if tiny else SPP
    if not tiny:
        im = bpy.data.images.new('b', SZ, SZ, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; n = MAT.node_tree.nodes.get('T') or MAT.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'T'; n.image = im; MAT.node_tree.nodes.active = n
    else:
        c = o.data.color_attributes.get('lit') or o.data.color_attributes.new('lit', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = c; o.data.attributes.active_color_name = 'lit'
    for k, p in (('sky', {'DIRECT', 'INDIRECT'}), ('sun', {'INDIRECT'})):
        setup(k); sc.render.bake.margin = 4; bpy.ops.object.bake(type='DIFFUSE', pass_filter=p, target='VERTEX_COLORS' if tiny else 'IMAGE_TEXTURES')
        if tiny: a = np.empty(len(o.data.vertices) * 4, 'f4'); o.data.color_attributes['lit'].data.foreach_get('color', a); tot = tot + a.reshape(-1, 4)[:, :3].copy()
        else: a = np.empty(SZ * SZ * 4, 'f4'); im.pixels.foreach_get(a); tot = tot + a.reshape(SZ, SZ, 4)[::-1, :, :3].copy()
    return tot
def save(a, name):
    k = float(np.percentile(a.max(-1), 99.7)); Image.fromarray((np.sqrt(np.clip(a / k, 0, 1)) * 255 + .5).astype('u1')).save(f'{OUT}/light/{name}.webp', quality=86, method=6); return round(k, 4)
srgbw = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
blob = bytearray()
def add(a):
    while len(blob) % 4: blob.append(0)
    i = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return i
def unwrap(o, SZ, far):
    me = o.data; sel(o); me.uv_layers.new(name='light')
    if G == 'sand' and far == 'sand': li = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li); co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); me.uv_layers['light'].data.foreach_set('uv', np.c_[.01 + .98 * (co[:, 0] / quay.GAP + .5), .01 + .98 * (-co[:, 1] - quay.QZ + .1) / 15.][li].astype('f4').ravel()); return
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(66), island_margin=0, area_weight=.3); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    N = len(me.polygons); mid = np.empty(N, 'i4'); me.attributes['mid'].data.foreach_get('value', mid); ls = np.empty(N, 'i4'); lt = ls.copy(); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); cen = np.empty(N * 3, 'f4'); me.polygons.foreach_get('center', cen); cen = cen.reshape(-1, 3); W = np.ones(N)
    if far == 'quay': f = -cen[:, 1]; W[f < quay.QZ - 1.3] = .6 if G == 'bay' else 1; W[f < quay.SHED['z'] - .5] = .4; W[cen[:, 2] < -.2] *= .3
    for n, k in (('slate', .6), ('iron', .7), ('coat', 1.3)): W[mid == IDS.index(n)] *= k
    u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['light'].data.foreach_get('uv', u); u = u.reshape(-1, 2); q = np.empty(len(u)); q[np.concatenate([np.arange(a, a + n) for a, n in zip(ls, lt)])] = np.repeat(W, lt); me.uv_layers['light'].data.foreach_set('uv', (u * q[:, None]).astype('f4').ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='FRACTION', margin=1.3 / SZ, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
def pack(o, tiny, nodes, at, lit, k, skin=None):
    me = o.data; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('loops', T); pi = np.empty(len(me.loop_triangles), 'i4'); me.loop_triangles.foreach_get('polygon_index', pi); nl = len(me.loops); li = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', li); co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = UNB(co.reshape(-1, 3)); no = np.empty(nl * 3, 'f4'); me.corner_normals.foreach_get('vector', no); no = UNB(no.reshape(-1, 3)); at_ = {}
    for n in ('mid', 'node', 'key'): a = np.empty(len(me.polygons), 'i4'); me.attributes[n].data.foreach_get('value', a); z = np.zeros(nl, 'i4'); z[T] = np.repeat(a[pi], 3); at_[n] = z
    col = np.empty(len(me.vertices) * 4, 'f4'); me.color_attributes['Col'].data.foreach_get('color', col); col = srgbw(col.reshape(-1, 4)[:, :3]); uv = np.zeros((nl, 2), 'f4')
    if not tiny: u = np.empty(nl * 2, 'f4'); me.uv_layers['light'].data.foreach_get('uv', u); uv = u.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]
    T = T.reshape(-1, 3); tn = at_['node'][T[:, 0]]; out = []
    for ni, name in enumerate(nodes):
        t = T[tn == ni].ravel()
        if not len(t): continue
        L = np.unique(t); key = np.c_[li[L], np.round(no[L] * 40), np.round(uv[L] * 16384), at_['mid'][L]].astype('i4'); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); full = np.zeros(nl, 'i8'); full[L] = inv.ravel(); X_ = full[t]; ix = L[ix]
        P = co[li[ix]] - np.array(at.get(name, (0, 0, 0))); lo_, hi = P.min(0), P.max(0); sp_ = np.maximum(hi - lo_, 1e-5); e = dict(node=name, tiny=tiny, n=len(ix), i=len(X_), lo=lo_.round(5).tolist(), sp=sp_.round(5).tolist(), k=round(k, 4))
        e['p'] = add(np.c_[(P - lo_) / sp_ * 65535 + .5, at_['key'][ix]].astype('u2')); e['q'] = add(np.c_[np.round(no[ix] * 127), np.zeros(len(P))].astype('i1')); e['c'] = add(np.c_[np.clip(col[li[ix]] * 255 + .5, 0, 255), at_['mid'][ix]].astype('u1'))
        if tiny: e['l'] = add(np.c_[np.sqrt(np.clip(lit[li[ix]] / k, 0, 1)) * 255 + .5, np.zeros(len(P))].astype('u1'))
        else: e['u'] = add((np.clip(uv[ix], 0, 1) * 65535 + .5).astype('u2'))
        if skin: bi, bw = skin(co[li[ix]]); e['bi'] = add(bi.astype('u1')); e['bw'] = add(bw.astype('u1'))
        e['x'] = add(X_.astype('u4')); out.append(e); print('  ', name, kindname(tiny), len(ix), 'verts', len(X_) // 3, 'tris', flush=True)
    return out
kindname = lambda t: 'tiny' if t else 'map'
def write(name, parts, **kw):
    global blob
    open(f'{RAW}/{name}.bin', 'wb').write(bytes(blob)); json.dump(dict(parts=parts, y=round(float(DY), 4), **kw), open(f'{RAW}/{name}.json', 'w')); print('DONE', name, len(blob) >> 10, 'KB raw', round(time.time() - t0), 's', flush=True); blob = bytearray()
def hide(d, h):
    for o in things(d): o.hide_render = h
if G == 'small': # things small enough to carry their light in their corners: a lamp post, the cat, the people
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); g_ = bpy.context.active_object; g_.data.materials.append(MAT); parts = []
    for n in X: # clothes are lit on the bare figure, and the figure without them, since not everybody wears everything
        d = X[n]['tiny']; [hide(X[m], m not in (n, ONLY)) for m in X]; q = bake(d, True, 0); k = float(np.percentile(q.max(-1), 99.7)); parts += pack(d, True, X[n]['nodes'], {}, q, k, small.SKIN.get(ONLY))
    write(ONLY, parts, **small.MORE.get(ONLY, {})); sys.exit()
os.makedirs(OUT + '/light', exist_ok=True); far = 'sand' if G == 'sand' else 'quay' if G in ('bay', 'slip') else ''
if 'map' in B: unwrap(B['map'], SZ, far)
ks = {}; lit = None
if G != 'sand': [hide(d, True) for d in X.values()]
for n in ex:
    if n in LAMP: p, LP, c = LAMP[n]; LP = LP; lo.location = (p[0], -p[2], p[1] + (.55 if G in ('tub', 'barge') else 0)); l.color = c
    else: LP = 0
    if G == 'sand': [hide(C[c], c != n) for c in ('tub', 'barge', 'slip')]; [setattr(o, 'location', (0, 0, .1)) for c in ('tub', 'barge') for o in things(C[c])]; hide(C['wall'], n == 'slip')
    if n in X and n not in ('mine', 'ribs'): hide(X[n], False)
    if ONLY and n != ONLY: (hide(X[n], True) if n in X else None); continue
    ks[n] = save(clean(bake(B['map'], False, SZ)), f'{G}-{n}'); print(G, n, 'light', round(time.time() - t0), 's', flush=True)
    if 'tiny' in B and lit is None: lit = bake(B['tiny'], True, 0)
    if n in X:
        hide(X[n], False); parts = []; d = X[n]; at = AT.get(n, {})
        if 'map' in d: unwrap(d['map'], EXTRA[n], 'quay' if G == 'bay' else ''); k = save(clean(bake(d['map'], False, EXTRA[n])), n); parts += pack(d['map'], False, d['nodes'], at, None, k)
        if 'tiny' in d: q = bake(d['tiny'], True, 0); k = float(np.percentile(q.max(-1), 99.7)); parts += pack(d['tiny'], True, d['nodes'], at, q, k)
        write(n, parts); hide(d, True)
if not ONLY:
    parts = pack(B['map'], False, B['nodes'], {}, None, 1)
    if 'tiny' in B: k = float(np.percentile(lit.max(-1), 99.7)); parts += pack(B['tiny'], True, B['nodes'], {}, lit, k)
    write(G, parts, ks=ks)
