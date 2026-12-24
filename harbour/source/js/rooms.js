// What happens aboard the six boats that aren't a shop you walk into: where the camera stands, what can be touched, and how a choice shows on the boat.
// The words, chips and slips are in room-page.js; the prices are in rooms-data.js. What a visitor makes stays on the boat after they step off.
import { Box3, Color, Group, Quaternion, Vector3 } from 'three';
import { CREAMS, TOPMAX, WALLS, THEMES, FINISH, TEMPS, SHAPES, KEYCODES, canCover, seat, between } from './rooms-data.js';
const V3 = (x, y, z) => new Vector3(x, y, z), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (v, a, b) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); }, mix = (a, b, k) => a + (b - a) * k, rad = Math.PI / 180;
const lin = (h, k = 1) => { const c = new Color(h); return V3(c.r * k, c.g * k, c.b * k); };
/** Extra models a boat needs once somebody is aboard. */
export const EXTRA = { freshcoat: 'tops', halfwall: 'fit', wideshade: 'shades' };

class Room {
  /** w: the harbour. i: which boat. kit: its extra models, if it has any. */
  constructor(w, i, kit) { this.w = w; this.i = i; this.b = w.boats[i]; this.un = this.b.un; this.kit = kit; this.Y = w.kits[this.b.f.id].y; this.k = 0; this.on = false; this.yaw = this.wyaw = this.pitch = this.wpitch = 0; this.near = .3; this.low = .3; this.side = 0; this.s = {}; this.init?.(); }
  enter() { this.on = true; this.out = false; this.yaw = this.wyaw = this.pitch = this.wpitch = 0; this.eye = null; }
  leave() { this.on = false; this.wyaw = this.wpitch = 0; }
  restock() {}
  turn(dx, dy) { const [a, b] = this.pose().turn; this.wyaw = clamp(this.wyaw + dx * 1.1, -a, a); this.wpitch = clamp(this.wpitch + dy, -b, b); }
  /** A camera that shows a box rw by rh (half sizes) round c, clear of the panel: low is how much of the height it covers, side how much of the width. */
  frame({ c, rw, rh, deep = 0, az = 0, el = .2, fov = 36, pan = 0 }) {
    const asp = this.w.cam.aspect, tan = Math.tan(fov * rad / 2), top = .11, free = Math.max(.3, 1 - this.low - top), d = Math.max(rh / (tan * free), rw / (tan * asp * (1 - this.side))) + deep, a = az + (pan ? 0 : this.yaw), e = el + this.pitch, dir = V3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)), up = V3(-Math.sin(a) * Math.sin(e), Math.cos(e), -Math.cos(a) * Math.sin(e));
    const at = V3(...c).addScaledVector(up, -(this.low - top) * tan * d); at.x += pan * this.yaw; at.add(V3(Math.cos(a), 0, -Math.sin(a)).multiplyScalar(this.side * tan * d * asp)); return { eye: at.clone().addScaledVector(dir, d), at, fov };
  }
  /** Bends the page's camera towards this boat. pos and tg are changed in place; returns the lens. */
  cam(dt, pos, tg, fov) {
    const calm = this.w.calm; this.k = calm ? +this.on : clamp(this.k + (this.on ? dt / 1.8 : -dt / 1.5)); if (!this.k) return fov; const q = calm ? 1 : 1 - Math.exp(-dt * 9), r = calm ? 1 : 1 - Math.exp(-dt * (this.pace || 3.4)); this.yaw += (this.wyaw - this.yaw) * q; this.pitch += (this.wpitch - this.pitch) * q;
    const P = this.pose(), F = P.eye ? P : this.frame(P); if (!this.eye) { this.eye = F.eye.clone(); this.at = F.at.clone(); this.fov = F.fov; } else { this.eye.lerp(F.eye, r); this.at.lerp(F.at, r); this.fov += (F.fov - this.fov) * r; }
    this.b.g.updateMatrixWorld(true); const M = this.b.g.matrixWorld, e = ss(this.k, 0, 1), E = this.eye.clone().applyMatrix4(M); E.y = Math.max(E.y, this.w.wl + .25); pos.lerp(E, e); tg.lerp(this.at.clone().applyMatrix4(M), e); return mix(fov, this.fov, e);
  }
  local(ray) { return ray.clone().applyMatrix4(this.b.g.matrixWorld.clone().invert()); }
  /** Which of some named boxes a finger lands on. */
  boxes(R, list) { let best = null; const p = V3(); for (const [name, lo, hi] of list) if (R.intersectBox(new Box3(V3(...lo), V3(...hi)), p)) { const d = p.distanceTo(R.origin); if (!best || d < best.d) best = { d, name }; } return best?.name; }
  step() {}
  show(name, on) { const n = this.b.show[name]; if (n) n.to = on ? 1 : 0; }
  /** A set of extra models, standing at x, y, z and hidden until wanted. */
  stand(node, x, y, z, turn = 0, bright = 1) { const g = new Group(), f = { value: 0 }; g.position.set(x, y, z); g.rotation.y = turn; g.userData.un = { ...this.un, uFade: f }; for (const p of this.kit.parts) if (p.node === node) { const m = this.w.mesh(p, g); m.userData.U.uK.value.x *= bright; } this.b.g.add(g); this.b.show[node] = { g, f, v: 0, to: 0 }; return g; }
  /** Paint that wipes across: from what it was to what it is now. */
  tint(un, c) { un.uTint0.value.copy(un.uTint1.value); un.uTint1.value.copy(c); }
}

// ---- a cake to finish
class Cake extends Room {
  init() { this.s = { cream: 'strawberry', top: 'strawberry' }; this.placed = []; this.base = this.Y + .42; this.pace = 3; }
  pose() { return { c: [.05, this.base + .84, 0], rw: 1.42, rh: 1.28, deep: .5, el: .30, az: -.22, fov: 34, turn: [1.2, .28] }; }
  set(k, v) { this.s[k] = v; if (k === 'cream') { this.un.uCr0.value.copy(this.un.uCr1.value); this.un.uCr1.value.copy(lin(CREAMS[v][2])); this.b.wipe = 0; } }
  /** The two tiers, as upright drums: [radius, bottom, top]. */
  get tiers() { const y = this.base; return [[1.018, y, y + .90], [.658, y + .90, y + 1.64]]; }
  hit(R) {
    let best = null; const o = R.origin, d = R.direction, put = (t, n) => { if (t > 0 && (!best || t < best.t)) best = { t, p: R.at(t, V3()), n }; };
    for (const [r, y0, y1] of this.tiers) { const a = d.x * d.x + d.z * d.z, b = o.x * d.x + o.z * d.z, q = b * b - a * (o.x * o.x + o.z * o.z - r * r); if (q > 0) { const t = (-b - Math.sqrt(q)) / a, y = o.y + d.y * t; if (y > y0 && y < y1) { const x = o.x + d.x * t, z = o.z + d.z * t; put(t, V3(x / r, 0, z / r)); } } const t = (y1 - o.y) / d.y, x = o.x + d.x * t, z = o.z + d.z * t; if (d.y < 0 && Math.hypot(x, z) < r) put(t, V3(0, 1, 0)); }
    return best;
  }
  /** Puts the chosen topping at p, facing n. Returns why not, or nothing when it went on. */
  put(p, n, kind = this.s.top) {
    if (this.placed.length >= TOPMAX) return 'most'; if (kind === 'candle' && n.y < .5) return 'flat'; if (this.placed.some((q) => q.p.distanceTo(p) < .15)) return 'taken';
    const g = new Group(), j = this.placed.length, up = n.clone(), a = Math.atan2(p.x, p.z), bare = n.y < .5 && a > .24 && a < 2.5; g.userData.un = this.un; for (const q of this.kit.parts) if (q.node === kind) this.w.mesh(q, g);
    if (n.y < .5) up.y += kind === 'daisy' ? .1 : .55; else if (kind !== 'candle') up.add(V3(Math.sin(j * 5.1) * .16, 0, Math.cos(j * 3.7) * .16)); up.normalize();
    g.quaternion.setFromUnitVectors(V3(0, 1, 0), up).multiply(new Quaternion().setFromAxisAngle(V3(0, 1, 0), j * 2.4)); g.position.copy(p).addScaledVector(n, bare ? -.05 : -.012); this.b.g.add(g); this.placed.push({ kind, p: p.clone(), g, t: 0 }); return null;
  }
  /** For anyone not using a finger: the next good place, round the top first and then round the ledge. */
  next() { const [A, B] = this.tiers, spots = [...Array(9).keys()].map((i) => [.46, B[2], i / 9]).concat([[0, B[2], 0]], [...Array(14).keys()].map((i) => [.83, A[2], ((i * 5) % 14) / 14])); for (const [r, y, a] of spots) { const p = V3(r * Math.sin(a * 6.2832), y, r * Math.cos(a * 6.2832)); if (!this.placed.some((q) => q.p.distanceTo(p) < .15)) return this.put(p, V3(0, 1, 0)); } return 'most'; }
  scrape() { for (const q of this.placed) this.b.g.remove(q.g); this.placed = []; }
  tap(ray) { const h = this.hit(this.local(ray)); return h ? { put: this.put(h.p, h.n) || 'ok' } : null; }
  step(dt) { for (const q of this.placed) if (q.t < 1) { q.t = this.w.calm ? 1 : Math.min(1, q.t + dt / .28); q.g.scale.setScalar(.55 + .45 * ss(q.t, 0, 1)); } }
}

// ---- a gap in the rota
class Rota extends Room {
  init() { this.s = { who: '', stage: 0 }; this.v = 0; this.look(); }
  pose() { const Y = this.Y + .24, tall = this.w.cam.aspect < 1.1; if (this.s.stage === 1) return { c: [1.72, Y + .95, .15], rw: tall ? .75 : 1.5, rh: 1.02, az: -.30, el: .16, fov: 34, turn: [.5, .2] }; return tall ? { c: [-.75, Y + 1.36, -.3], rw: 1.95, rh: 1.2, az: .10, el: .05, fov: 34, turn: [.5, .2] } : { c: [.12, Y + 1.3, 0], rw: 2.7, rh: 1.3, az: -.02, el: .08, fov: 34, turn: [.6, .22] }; }
  look() { const { who, stage } = this.s, w = who === 'D' ? 'D' : 'E'; for (const k of 'ED') { this.show(`hi${k}`, k === w); this.show(`fill${k}`, k === w); } this.show('ask', stage < 2); this.show('ta', stage === 2); }
  set(k, v) { if (this.s.stage && v !== this.s.who) this.s.stage = 0; this.s.who = v; this.look(); }
  ask() { if (!canCover(this.s.who)) return false; this.s.stage = 1; this.look(); return true; }
  yes() { if (this.s.stage !== 1) return false; this.s.stage = 2; this.look(); return true; }
  again() { this.s = { who: '', stage: 0 }; this.look(); }
  tap(ray) { const y = this.Y + .22, what = this.boxes(this.local(ray), [['phone', [1.15, y, -.35], [2.3, y + 1.95, .6]], ['gap', [-1.4, y + 1.2, -.6], [.7, y + 1.8, 0]]]); if (what === 'phone' && this.s.stage === 1) return { yes: this.yes() }; return what ? { what } : null; }
  step(dt) { const to = this.s.stage === 2 ? 1 : 0; this.v = this.w.calm ? to : this.v + (to - this.v) * (1 - Math.exp(-dt * 2.6)); this.b.cut.value = mix(-1.4, 1.9, this.v); }
}

// ---- a room to furnish
const SPOT = { sofa: [-1.05, -.72, 0, 1.25, .8], chair: [1.55, .42, -.75, .8, .7], rug: [-.95, .42, 0, 1.3, .7], lamp: [.34, -.98, 0, 1, 1.05] }, HOME = { sofa: 1, chair: 1, rug: 1, lamp: 3 };
class Flat extends Room {
  init() { this.s = { ...HOME, wall: 0 }; this.tab = 'sofa'; const y = this.Y + .16; for (const k of Object.keys(HOME)) for (let j = 0; j < 4; j++) if (j !== HOME[k]) this.stand(k + j, SPOT[k][0], y, SPOT[k][1], SPOT[k][2], .72); }
  pose() {
    const tall = clamp((1.25 - this.w.cam.aspect) / .7), P = SPOT[this.tab], all = [0, this.Y + 1.3, -.2, 2.62, 1.38], one = P ? [P[0], this.Y + (this.tab === 'lamp' ? 1.0 : .62), P[1], P[3] + .2, P[4] + .1] : all, q = P ? .72 * tall : 0, m = all.map((v, j) => mix(v, one[j], q)); return { c: m.slice(0, 3), rw: m[3], rh: m[4], deep: mix(1.2, .5, q), el: .26, az: .06, fov: 34, turn: [.62, .26] };
  }
  set(k, v) { if (k === 'wall') { this.s.wall = v; this.tint(this.un, lin(WALLS[v][2])); this.b.wipe = 0; return; } this.s[k] = v; for (let j = 0; j < 4; j++) this.show(j === HOME[k] ? k : k + j, j === v); }
  tap(ray) { const y = this.Y + .16, R = this.local(ray), k = this.boxes(R, [['sofa', [-2.15, y, -1.2], [.05, y + .85, -.25]], ['chair', [1.1, y, -.1], [2.05, y + .9, .95]], ['lamp', [.05, y, -1.25], [.65, y + 1.75, -.7]], ['rug', [-2.05, y, -.3], [.15, y + .1, 1.2]]]) || (this.boxes(R, [['wall', [-2.6, y, -1.4], [2.55, y + 2.45, -1.3]], ['wall', [-2.6, y, -1.4], [-2.5, y + 2.45, 1.4]]])); if (!k) return null; const v = (this.s[k] + 1) % (k === 'wall' ? WALLS.length : 4); this.set(k, v); this.tab = k; return { pick: k }; }
}

// ---- a seat to find
const BOWL = { lower: { r: [.72, 1.02], y: [.22, .44], n: 4 }, upper: { r: [1.02, 1.42], y: [.96, 1.36], n: 5 } }, WIDE = 1.30;
class Arena extends Room {
  init() { this.s = { seat: null, tier: '' }; this.near = .3; this.lift = 0; this.pace = 2.2; this.h = this.Y + .22; this.all = []; for (const [t, T] of Object.entries(BOWL)) for (let i = 0; i < T.n; i++) for (let j = 0; j < 192; j++) { const f = (j + .5) / 192; if (Math.abs(between(f, .75)) > .115) this.all.push({ t, i, f, p: this.at_(t, i, f) }); } }
  at_(t, i, f) { const T = BOWL[t], r = mix(...T.r, (i + .5) / T.n), a = Math.PI - f * 6.2832; return V3(r * WIDE * Math.sin(a), this.h + mix(...T.y, (i + 1) / T.n) + .07, r * Math.cos(a)); }
  pose() {
    if (this.sat && !this.out) { const e = this.sat.clone(); e.y += .085; const to = V3(-.78, this.h + .30, 0).sub(e), a = Math.atan2(to.x, to.z) - this.yaw * .8, d = to.length(), el = Math.asin(to.y / d) + this.pitch * .8; return { eye: e, at: V3(Math.sin(a) * Math.cos(el), Math.sin(el), Math.cos(a) * Math.cos(el)).multiplyScalar(d).add(e).add(V3(0, -(this.low - .11) * d * .42, 0)).add(V3(-to.z, 0, to.x).multiplyScalar(this.side * .47 * this.w.cam.aspect)), fov: 50, turn: [1.6, .5] }; }
    return { c: [0, this.h + .62, 0], rw: 2.0, rh: 1.42, deep: .7, el: .86, az: .12, fov: 32, turn: [1.1, .3] };
  }
  sit(t, f, i) { this.sat = this.at_(t, i, f); this.s.seat = seat(t, f, (i + .5) / BOWL[t].n); this.wyaw = this.wpitch = 0; return this.s.seat; }
  /** A quick way in without aiming: a tier and a side. */
  set(k, v) { this.s.pick = v; const [t, f] = { front: ['lower', .262], side: ['lower', .52], high: ['upper', .245], far: ['upper', .44] }[v]; this.sit(t, f, v === 'front' ? 1 : 2); }
  rise() { this.sat = null; this.s = { seat: null }; this.wyaw = this.wpitch = 0; }
  tap(ray) { if (this.sat) return null; const R = this.local(ray); let best = null; for (const q of this.all) { const v = q.p.clone().sub(R.origin), t = v.dot(R.direction), d = v.addScaledVector(R.direction, -t).length(); if (d < .16) { const m = t + d * 9; if (!best || m < best.m) best = { m, q }; } } if (!best) return null; this.s.pick = ''; this.sit(best.q.t, best.q.f, best.q.i); return { sit: true }; }
  step(dt) { const open = this.on && (!this.sat || this.out) ? 1 : 0; this.lift = this.w.calm ? open : clamp(this.lift + (open ? dt : -dt) / 1.5); const n = this.b.nodes.n4; if (n) n.position.y = 1.5 * ss(this.lift, 0, 1); this.show('n4', this.lift < .55); this.near = this.sat && !this.out ? .02 : .3; }
}

// ---- a keyboard to hear
class Keys extends Room {
  init() { this.lit = .5; this.s = { theme: 'beige', sw: 'thock', box: 'alu', lube: 'light' }; }
  pose() { const tall = clamp((1.25 - this.w.cam.aspect) / .7); return { c: [0, this.Y + .82, 0], rw: mix(2.55, 1.6, tall), rh: 1.12, deep: .4, el: .86, fov: 32, pan: 1.25 * tall, turn: [mix(.7, .9, tall), .3] }; }
  set(k, v) { this.s[k] = v; if (k === 'theme' || k === 'box') this.paint(); }
  paint() { const t = THEMES[this.s.theme], C = { kb: lin(t.case), ka: lin(t.a), km: lin(t.m), kx: lin(t.x), ki: lin(t.ink), ky: lin(t.xink) }; if (this.s.box === 'pc') C.kb.lerp(V3(.86, .90, .92), .5); for (const k in C) this.tint(this.b.nodes[k].userData.un, C[k]); this.b.wipe = 0; }
  strike(j) { this.w.strike(this.b, j); return { key: j }; }
  code(c) { const j = KEYCODES.indexOf(c.replace('MetaRight', 'MetaLeft').replace('AltRight', 'AltLeft')); if (j < 0) return false; this.strike(j); return true; }
  tap(ray) { const R = this.local(ray), t = (this.Y + 1.03 - R.origin.dot(V3(0, .9915, .1296))) / R.direction.dot(V3(0, .9915, .1296)), k = t > 0 ? this.w.keyAt(this.b, R.at(t, V3())) : null; return k == null ? null : this.strike(k); }
}

// ---- a lamp to specify
const SH = { dome: 'sh0', cone: 'sh1', bell: 'sh2', disc: 'sh3' };
class Lamp extends Room {
  init() { this.s = { shape: 'dome', fin: 'mustard', temp: 2700, qty: 200, lit: true }; this.g = 1; for (const k of Object.keys(SHAPES)) if (k !== 'dome') this.stand(SH[k], 0, this.Y + .2 + 1.42 + .02, 0); }
  pose() { return { c: [0, this.Y + 2.02, 0], rw: 1.55, rh: 1.2, deep: .8, el: -.02, az: -.12, fov: 34, turn: [.8, .24] }; }
  set(k, v) { this.s[k] = v; if (k === 'shape') for (const q in SH) this.show(SH[q], q === v); if (k === 'fin') { this.tint(this.un, lin(FINISH[v].c)); this.b.wipe = 0; } if (k === 'temp') { this.s.lit = true; const c = lin(TEMPS[v].c); this.b.bulb.value.set(c.x, c.y, c.z, this.b.bulb.value.w); this.b.glow.c.splice(0, 3, 12 * c.x, 12.6 * c.y, 13 * c.z); } }
  flick() { this.s.lit = !this.s.lit; }
  tap(ray) { const y = this.Y + 1.6; if (!this.boxes(this.local(ray), [['lamp', [-1.05, y, -1.05], [1.05, y + 1.3, 1.05]]])) return null; this.flick(); return { flick: true }; }
  step(dt) { const to = this.s.lit ? 1 : 0; this.g = this.w.calm ? to : this.g + (to - this.g) * (1 - Math.exp(-dt * 9)); this.b.bulb.value.w = this.g; this.b.glow.v = this.g; }
}
export const ROOMS = { freshcoat: Cake, cover: Rota, halfwall: Flat, thecore: Arena, keycraft: Keys, wideshade: Lamp };
