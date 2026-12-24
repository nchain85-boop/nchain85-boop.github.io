// Who is about: the cat, which keeps you company along the quay, and the people working on it.
import { Vector3 } from 'three';
import { Cat, Person, STRIDE } from './rig.js';
import { GAP, berth } from './route.js';
import { QZ, TOP } from './shaders.js';
const mix = (a, b, k) => a + (b - a) * k, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (v, a, b) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); }, turnTo = (a, b, m) => { const d = Math.atan2(Math.sin(b - a), Math.cos(b - a)); return a + clamp(d, -m, m); };
const near = (x, at, w) => { const d = Math.abs((((x - at) % GAP) + GAP * 1.5) % GAP - GAP / 2); return 1 - ss(d, w * .45, w); };
/** How far out from the wall to walk: behind the bollards, in front of the lamp posts. */
export const lane = (x, z = -3.66) => z + (-3.24 - z) * near(x, 4.45, 1.0);
const OUT = -Math.PI / 2, SIZE = 2.2;
/** Where the cat likes to be at each stop (tall: where that is on a phone, which sees a different piece of quay). on is a boat, counted from nought; those places are out of the rain. */
export const SPOTS = [{ x: -2.7, z: -3.05, r: OUT + .25 }, { x: 3.9, z: -3.02, r: OUT - .7 }, { x: berth(0) - 2.5, tall: 3.65, z: -3.05, r: OUT + .2 }, { x: berth(1) - 3.1, tall: 3.65, z: -3.05, r: OUT + .3 }, { x: berth(2) - 2.9, tall: 3.65, z: -3.05, r: OUT + .3 }, { x: berth(3) - 2.55, tall: -1.7, z: -3.02, r: OUT - .5 }, { x: berth(4) - 1.6, tall: 1.5, z: -3.05, r: OUT + .1 }, { on: 5, x: -1.0, y: 1.31, z: 1.18, r: OUT + .25 }, { on: 6, x: -.08, y: 1.27, z: .22, r: OUT + .12 }, { x: berth(6) + 4.9, z: -3.1, r: -.55 }];
export const CREW = [
  { does: 'sweep', wears: ['jumper', 'beanie', 'beard'], knit: '#35557a', skin: '#c98f6b', prop: 'broom', x: -.2, z: -4.25, turn: OUT + .95 },
  { does: 'carry', wears: ['jumper', 'hair', 'bun'], knit: '#e0a02c', skin: '#8d5a3c', prop: 'crate', x: 12, from: 6.2, to: 24.6, pace: 1.05 },
  { does: 'sit', wears: ['coat', 'souwester', 'beard'], oil: '#e9b02e', skin: '#d9a07c', prop: 'rod', x: berth(3) - 3.75, tall: berth(3) + 3.7, z: QZ - .17, turn: OUT - .16 },
  { does: 'umbrella', wears: ['coat', 'hair', 'bun'], oil: '#e9b02e', skin: '#e0ac8a', brolly: '#c8402a', prop: 'umbrella', x: 49, from: 43.5, to: 64.5, pace: .95 },
  { does: 'hammer', wears: ['jumper', 'beanie'], knit: '#ece4d2', skin: '#b9805c', prop: 'mallet', x: berth(7) + 2.12, y: TOP - 3.9 * (4.25 / 12.4) - .02, z: -4.9, turn: Math.PI },
];
export class Life {
  constructor(w) { this.w = w; this.people = []; this.p = new Vector3(SPOTS[0].x, TOP, SPOTS[0].z); this.h = SPOTS[0].r; this.on = null; this.v = 0; this.look = 0; this.petted = 0; this.pets = 0; this.trail = []; }
  add(cat) { this.cat = cat; }
  /** The kitten: hides behind a bollard until the cat shows you, then goes wherever the cat goes, a little behind. */
  addKitten(k) { this.kit = k; k.g.visible = false; }
  stepKitten(dt) {
    const c = this.cat, k = this.kit; if (!c || !k || !(this.lead || this.found)) return; k.t += dt * 1.25;
    if (!this.found) { const L = this.lead, out = c.sit > .9 && Math.abs(this.p.x - L.x) < .3 ? 1 : 0; L.out = clamp((L.out || 0) + (out ? dt / 1.9 : 0)); const e = ss(L.out, .15, 1); k.g.visible = this.seen(L.b, TOP, -3.8, 1); k.g.position.set(mix(L.b + .02, L.x + .46, e), TOP, mix(-3.98, -3.0, e)); k.g.rotation.y = mix(OUT, OUT - .25, e) + Math.sin(e * Math.PI) * -.7; k.go = L.out > .15 && L.out < 1 ? 1 : 0; k.sit = L.out < .15 ? 1 : ss(L.out, .92, 1); k.ph += k.go * dt * 1.5; k.pose(); if (L.out === 1) { L.hold = (L.hold || 0) + dt; if (!L.told) { L.told = true; this.w.onfind?.('kitten'); this.w.onmeow?.(1.7); } if (L.hold > 2.6) { this.found = true; this.lead = null; this.trail = []; } } return; }
    if (this.w.calm) this.trail = []; this.trail.push({ t: c.t, x: this.p.x, y: this.p.y, z: this.p.z, h: this.h, sit: c.sit, go: c.go, ph: c.ph, rz: c.g.rotation.z }); while (this.trail.length > 2 && this.trail[1].t < c.t - .55) this.trail.shift(); const q = this.trail[0], s = ss(q.sit, .1, 1), side = this.on != null ? .44 : .50; k.go = q.go; k.sit = q.sit; k.ph = q.ph * 1.7 + .3; k.yaw = -.5 * s + .3 * Math.sin(k.t * .5) * s; k.nod = .1 * s; this.kx = this.kx === undefined || Math.abs(this.kx - q.x) > 3 ? q.x : this.kx; k.g.position.set(q.x + side * s, q.y, q.z + .03 * s); k.g.rotation.set(0, q.h - .15 * s, q.rz); k.g.visible = c.g.visible; if (k.g.visible) k.pose();
  }
  /** A spot in the world, following its boat if it has one. */
  spot(s, out = new Vector3()) { out.set(s.x, s.y ?? TOP, s.z); if (s.on != null) { const b = this.w.boats[s.on]; if (b) out.applyMatrix4(b.g.matrixWorld); else return null; } return out; }
  pet() {
    this.petted = 1.6; this.w.onmeow?.(); if (this.lead || this.found || !this.kit || this.w.calm && !this.kit) return; this.pets = this.cat.t - (this.petAt ?? -99) < 9 ? this.pets + 1 : 1; this.petAt = this.cat.t; if (this.pets < 3) return;
    const x = this.w.tgx, b = Math.round((clamp(x, 0, berth(6)) - .4 - 4.45 + .5) / GAP) * GAP + 4.45; this.lead = { b, x: b - .95 }; // the bollard on the right of whatever you are looking at
  }
  stepCat(dt) {
    const c = this.cat; if (!c) return; const w = this.w, i = clamp(Math.round(w.at.from + w.at.k), 0, SPOTS.length - 1), S0 = SPOTS[i].tall && w.cam.aspect < 1 ? { ...SPOTS[i], x: berth(i - 2) + SPOTS[i].tall } : SPOTS[i], S = this.lead ? { x: this.lead.x, z: -3.05, r: OUT + .2 } : w.visit?.lure ? { on: w.visit.i, x: -.12, y: w.visit.floor, z: -.30, r: OUT } : S0, G = this.spot(S), wide = w.cam.aspect > 1 ? 7.5 : 4.2, p = this.p; c.t += dt; if (!G) { c.g.visible = false; return; }
    const quayX = S.on != null ? G.x : S.x, hopping = !!this.hop;
    if (w.calm || this.fresh === undefined) { this.fresh = false; p.copy(G); this.h = S.r; this.on = S.on ?? null; this.hop = null; c.sit = 1; c.go = 0; } else if (!hopping) {
      const far = Math.abs(p.x - w.tgx) > wide + 3.5; if (far && (this.on ?? null) !== (S.on ?? null) || far && Math.abs(quayX - p.x) > wide) { const side = p.x < w.tgx ? -1 : 1; this.on = null; p.set(clamp(w.tgx + side * wide, -9, berth(6) + 4.6), TOP, 0); p.z = lane(p.x); this.h = side < 0 ? 0 : Math.PI; c.sit = 0; }
      if (this.on != null && this.on !== S.on) { c.sit = Math.max(0, c.sit - dt * 2.4); if (c.sit === 0) this.hop = { k: 0, a: p.clone(), b: () => new Vector3(p.x, TOP, QZ - .35), then: null, r: this.h }; }
      else if (this.on != null) {
        const L = this.loc ??= { x: S.x, y: S.y, z: S.z }, dx = S.x - L.x, dz = S.z - L.z, d = Math.hypot(dx, dz); this.v = 0;
        if (d > .05) { c.sit = Math.max(0, c.sit - dt * 2.4); if (c.sit < .3) { const want = Math.atan2(-dz, dx); this.h = turnTo(this.h, want, dt * 5); const v = Math.min(.85, .2 + d * 1.6) * clamp(1.2 - Math.abs(Math.atan2(Math.sin(want - this.h), Math.cos(want - this.h)))); L.x += dx / d * v * dt; L.z += dz / d * v * dt; L.y += (S.y - L.y) * (1 - Math.exp(-dt * 3)); c.go = Math.min(1, c.go + dt * 5); c.long = 1; c.ph += v * dt / (STRIDE * SIZE); } }
        else { L.y = S.y; this.h = turnTo(this.h, S.r, dt * 3); c.go = Math.max(0, c.go - dt * 5); c.sit = Math.min(1, c.sit + dt * 1.6); } this.spot({ on: this.on, ...L }, p);
      }
      else {
        const dx = quayX - p.x, close = Math.abs(dx) < .9, tz = close ? (S.on != null ? QZ - .35 : S.z) : lane(p.x + Math.sign(dx) * .5), tx = close ? quayX : p.x + Math.sign(dx) * Math.max(.05, 1.1 - 3 * Math.abs(tz - p.z)), d = Math.hypot(dx, close ? tz - p.z : 0);
        if (d > (this.v > .02 ? .05 : .32)) { c.sit = Math.max(0, c.sit - dt * 2.4); if (c.sit < .25) { const want = Math.atan2(-(tz - p.z), tx - p.x), err = Math.abs(Math.atan2(Math.sin(want - this.h), Math.cos(want - this.h))); this.h = turnTo(this.h, want, dt * (d < .5 ? 6 : 3.4)); const top = d > 5 ? 2.7 : d > 2.4 ? 1.7 : .95, sp = Math.min(top, .25 + d * 1.5) * clamp(1.25 - err); this.v += (sp - this.v) * (1 - Math.exp(-dt * 5)); c.turn = clamp((want - this.h) % 6.283, -.6, .6) * .5; } p.x += Math.cos(this.h) * this.v * dt; p.z -= Math.sin(this.h) * this.v * dt; }
        else { this.v = 0; c.turn = 0; if (S.on != null) { this.h = turnTo(this.h, OUT, dt * 5); if (Math.cos(this.h - OUT) > .995) this.hop = { k: 0, a: p.clone(), b: () => this.spot(S), then: S.on, r: S.r }; } else { const e = Math.abs(Math.atan2(Math.sin(S.r - this.h), Math.cos(S.r - this.h))); this.h = turnTo(this.h, S.r, dt * 3); c.go = e > .1 ? .5 : Math.max(0, c.go - dt * 4); if (e > .1) c.ph += dt * 1.3; else c.sit = Math.min(1, c.sit + dt * 1.6); } }
        if (this.v > .01) { c.long = 1 + .35 * ss(this.v, 1, 2.7); c.go = Math.min(1, c.go + dt * 5); c.ph += this.v * dt / (STRIDE * SIZE * c.long); }
      }
    } else { const H = this.hop; H.k = Math.min(1, H.k + dt / .72); const b = H.b(); if (!b) return; const k = H.k, dy = b.y - H.a.y; p.lerpVectors(H.a, b, k); p.y = H.a.y + dy * k + (.55 + Math.max(0, dy) * .3) * 4 * k * (1 - k); this.h = turnTo(this.h, H.then == null ? -OUT : OUT, dt * 7); c.go = .5; c.ph = .12; c.sit = 0; c.g.rotation.z = .5 * Math.cos(k * Math.PI) * Math.sin(k * Math.PI); if (k === 1) { this.on = H.then; this.loc = null; this.hop = null; c.go = 0; } }
    if (!this.hop) c.g.rotation.z = 0; this.petted = Math.max(0, this.petted - dt); const idle = .5 * Math.sin(c.t * .23) * ss(Math.sin(c.t * .31 + 1), -.2, .4), toYou = Math.atan2(-(w.cam.position.z - p.z), w.cam.position.x - p.x), d = Math.atan2(Math.sin(toYou - this.h), Math.cos(toYou - this.h)), want = this.petted > 0 ? clamp(d, -1.1, 1.1) : c.sit > .8 ? clamp(d * .55 + idle, -1, 1) : 0; this.look += (want - this.look) * (1 - Math.exp(-dt * 4)); c.yaw = this.look; c.nod = this.petted > 0 ? .16 : .05 * Math.sin(c.t * .4);
    c.g.position.copy(p); c.g.rotation.y = this.h; c.g.visible = this.seen(p.x, p.y + .4, p.z, 1); if (c.g.visible) c.pose();
  }
  seen(x, y, z, r) { return !this.w.F || this.w.F.intersectsSphere({ center: this.c ??= new Vector3(), radius: r, ...(this.c.set(x, y, z), {}) }); }
  stepPeople(dt) {
    for (const m of this.people) { const o = m.o, P = m.g.position; m.t += dt; if (o.tall) P.x = this.w.cam.aspect < 1 ? o.tall : o.x; let moving = false; if (o.pace && !this.w.calm) { m.way ??= 1; const goal = m.way > 0 ? o.to : o.from, ang = m.way > 0 ? 0 : Math.PI, nz = lane(P.x + m.way * .4, -4.0 + .42 * near(P.x, .15, 1.9)); m.rest = Math.max(0, (m.rest || 0) - dt); const c = this.p, block = this.on == null && Math.abs(c.z - P.z) < .7 && (c.x - P.x) * m.way > 0 && (c.x - P.x) * m.way < 1.2; if (Math.abs(goal - P.x) < .2) { m.way *= -1; m.rest = 1.5; } else if (!m.rest && !block) { m.h = turnTo(m.h ?? 0, ang + Math.atan2(-(nz - P.z), .8) * m.way, dt * 2.2); const face = Math.max(0, Math.cos(m.h - ang)); P.x += m.way * o.pace * face * dt; P.z += (nz - P.z) * (1 - Math.exp(-dt * 2.2)); m.ph += Math.max(face, .4) * o.pace * dt / 1.2; m.g.rotation.y = m.h; moving = true; } }
      m.go += ((moving ? 1 : 0) - m.go) * (1 - Math.exp(-dt * 6)); m.g.visible = !(this.w.stand?.k && Math.abs(P.x - this.w.stand.b.x) < 4.5) && this.seen(P.x, P.y + .9, P.z, 1.5); if (!m.g.visible) continue;
      if (o.does === 'hammer') { const up = this.w.gone && (this.w.mine?.slide ?? 0) > .06 ? 1 : 0; m.wave = clamp(m.wave + (up ? dt : -dt) * 1.6); m.g.rotation.y = turnTo(m.g.rotation.y, up ? OUT - .5 : o.turn, dt * 2.2); const b = Math.floor(m.t * .95 - .7); if (b !== m.beat) { m.beat = b; if (!up && (m.t * .95) % 5 < 3.5) this.w.onknock?.(); } }
      m.yaw = o.does === 'sit' ? .5 * Math.sin(m.t * .3) : .25 * Math.sin(m.t * .4); m.nod = o.does === 'sweep' ? -.35 : o.does === 'hammer' ? -.2 * (1 - m.wave) : 0; m.pose(); m.h_.matrix.copy(m.hold); }
  }
  step(dt) { this.stepCat(dt); this.stepKitten(dt); this.stepPeople(dt); }
}
export { Cat, Person };
