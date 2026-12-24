"""Quick look: python look.py OUT [which] [px py pz tx ty tz]"""
import sys, numpy as np, bpy
from kit import *; import kit, models, quay
from mathutils import Vector
OUT = sys.argv[1]; which = sys.argv[2] if len(sys.argv) > 2 else 'all'; c = [float(a) for a in sys.argv[3:9]] or [-2.6, 3.6, 9.5, 0, 1.75, -.6]
clear(); F = sys.argv[9] if len(sys.argv) > 9 else None
import cargo
K = {"cake": ("tub", None), "cover": ("barge", cargo.cover), "flat": ("barge", cargo.flat), "core": ("barge", cargo.core), "keys": ("barge", cargo.keyboard), "store": ("tub", cargo.store), "lamp": ("tub", cargo.lamp)}
P = []
if which in K:
    H, y, P = models.boat(K[which][0]); P += models.cake(y)[0] if which == "cake" else [q.move(0, y, 0) for q in K[which][1]()]
elif which == "slip":
    H, y, b = models.boat("tub"); P = quay.slip() + [q.rot(y=1.5708).rot(x=.30).move(0, 2.35, -4.2) for q in cargo.ribs(H) + cargo.cradle(H)]
elif which == "gear":
    H, y, P = models.boat("tub"); g = cargo.gear(y); [q.move(1.95, y + .98, 0) for q in g if q.node == "orb"]; P += g
elif which in ("loft", "smokehouse"): P = getattr(quay, which)() + quay.wall() + quay.weed() + quay.shore()
if which == "core": [q.move(0, {"n1": .15, "n2": .3, "n3": .45, "n4": .95}.get(q.node, 0), 0) for q in P]
by = {}
for q in P: q.uv = None; by.setdefault((q.m, q.smooth), []).append(q)
def mat(n):
    m = bpy.data.materials.new(n); nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = {'gloss': .3, 'brass': .25, 'coat': .4, 'steel': .25, 'cherry': .1}.get(n, .65); b.inputs['Metallic'].default_value = 1 if n in ('brass', 'steel') else 0
    if n == 'bulb': b.inputs['Emission Strength'].default_value = 20; b.inputs['Emission Color'].default_value = (1, .7, .35, 1)
    return m
nt = 0
for (m, s), qs in by.items():
    o = give(join(qs), m); o.data.materials.clear(); o.data.materials.append(mat(m)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=np.radians(s)); nt += sum(len(p.vertices) - 2 for p in o.data.polygons); print(m, s, len(qs), sum(len(p.vertices) - 2 for p in o.data.polygons))
print('tris', nt)
sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .68, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
s = bpy.data.lights.new('s', 'SUN'); s.energy = 4; s.color = (1, .88, .72); s.angle = .02; so = bpy.data.objects.new('s', s); sc.collection.objects.link(so); so.rotation_euler = Vector((.62, .55, -.62)).to_track_quat('-Z', 'Y').to_euler()
l = bpy.data.lights.new('l', 'POINT'); l.energy = 220; l.color = (1, .7, .4); lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = (-.55, 6.2, 5.3)
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; cd.lens = 38; p = Vector((c[0], -c[2], c[1])); t = Vector((c[3], -c[5], c[4])); co.location = p; co.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.resolution_x = 900; sc.render.resolution_y = 620; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
