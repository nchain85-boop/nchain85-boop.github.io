// Stepping aboard: the way in from the quay, looking round inside, and what can be picked up. Also the visitor's own boat sailing out past the fleet.
import { Box3, Euler, Matrix4, Quaternion, Vector3 } from 'three';
import { berth } from './route.js';
const V3 = (x, y, z) => new Vector3(x, y, z), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (v, a, b) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); }, mix = (a, b, k) => a + (b - a) * k;

/** What Night Shift sells on the boat. Names and prices are the real site's own, at the hour the boat stands in. */
export const GOODS = {
  crisps: [9, 'Honey crisps', '蜂蜜薯片'], noodles: [10, 'Spicy cup noodles', '辣味杯面'], rice: [5.6, 'Salmon rice ball', '三文鱼饭团'], catfood: [8, 'Cat food', '猫罐头'], cone: [10, 'Strawberry cone', '草莓甜筒'],
  tea: [6, 'Smiling green tea', '微笑绿茶'], milk: [8, 'Fresh milk', '鲜牛奶'], soda: [5, 'Pink soda', '粉色汽水'], coffee: [9, 'Canned coffee', '罐装咖啡'],
};
/** What stands in each place, in the order cargo.py builds them: three shelves of five, then the fridge. */
export const SHELF = ['crisps', 'noodles', 'rice', 'catfood', 'cone', 'rice', 'crisps', 'noodles', 'cone', 'crisps', 'noodles', 'cone', 'rice', 'crisps', 'catfood', 'tea', 'milk', 'soda', 'coffee', 'milk', 'tea'];
export const MOST = 8;
export const money = (v) => `¥${Number.isInteger(Math.round(v * 10) / 10) ? Math.round(v) : (Math.round(v * 10) / 10).toFixed(1)}`;
export const total = (kinds) => Math.round(kinds.reduce((s, k) => s + (GOODS[k]?.[0] || 0), 0) * 10) / 10;

const DOOR = V3(-.1, 2.95, 4.6), DECK = 1.286;
export class Visit {
  constructor(w, i) {
    this.w = w; this.i = i; this.lit = .30; this.wait = 1; this.b = w.boats[i]; this.k = 0; this.on = false; this.yaw = this.wyaw = 0; this.pitch = this.wpitch = 0; this.flying = [];
    this.items = SHELF.map((kind, j) => { const node = this.b.nodes[`g${j}`]; if (!node) return null; const box = new Box3(); node.children.forEach((m) => { const { lo, sp } = m.userData.U; box.expandByPoint(lo.value); box.expandByPoint(lo.value.clone().add(sp.value)); m.layers.set(1); }); return { j, kind, node, box, c: box.getCenter(V3()), gone: false }; }).filter(Boolean);
    w.cam.layers.enable(1);
  }
  enter() { this.on = true; this.out = false; this.yaw = this.wyaw = 0; this.pitch = this.wpitch = 0; }
  leave() { this.on = false; this.lure = false; const r = Math.round(this.yaw / 6.2832) * 6.2832; this.yaw -= r; this.wyaw = 0; this.wpitch = 0; }
  turn(dx, dy) { this.wyaw += dx; this.wpitch = clamp(this.wpitch + dy, -.55, .45); }
  /** Everything back on its shelf. */
  restock() { this.flying = []; for (const it of this.items) { it.gone = false; it.node.visible = true; it.node.position.set(0, 0, 0); it.node.quaternion.identity(); it.node.scale.setScalar(1); } }
  /** Bends the page's camera towards the inside of the boat. pos and tg are changed in place; returns the lens. */
  cam(dt, pos, tg, fov) {
    const w = this.w, calm = w.calm; this.k = calm ? +(this.on && !this.out) : clamp(this.k + (this.on && !this.out ? dt / 2.3 : -dt / 1.7)); if (!this.k) { if (!this.on && this.items.some((t) => t.gone)) this.restock(); return fov; }
    const q = calm ? 1 : 1 - Math.exp(-dt * 9); this.yaw += (this.wyaw - this.yaw) * q; this.pitch += (this.wpitch - this.pitch) * q;
    this.b.g.updateMatrixWorld(true); const M = this.b.g.matrixWorld, tall = clamp((1.25 - w.cam.aspect) / .7), back = ss(Math.abs(Math.atan2(Math.sin(this.yaw), Math.cos(this.yaw))), .7, 2.4), side = Math.sin(this.yaw) * (1 - back);
    const eye = V3(-.1 + side * mix(.30, .95, tall) + .15 * back, DECK + mix(1.46, 1.52, back), mix(mix(1.55, 2.15, tall), -.15, back)), p = mix(-.17, -.05, back) + this.pitch, yaw = this.yaw * mix(1, .86, tall * (1 - back)), dir = V3(Math.sin(yaw) * Math.cos(p), Math.sin(p), -Math.cos(yaw) * Math.cos(p)), at = eye.clone().addScaledVector(dir, 2);
    this.floor = DECK + .112; eye.applyMatrix4(M); at.applyMatrix4(M); const e = ss(this.k, 0, 1), door = DOOR.clone().applyMatrix4(M), a = pos.clone(); pos.set(0, 0, 0).addScaledVector(a, (1 - e) ** 2).addScaledVector(door, 2 * e * (1 - e)).addScaledVector(eye, e * e); tg.lerp(at, ss(this.k, .05, .92)); return mix(fov, mix(56, 70, tall), e);
  }
  /** What a finger lands on in here: something on a shelf, the bell, or nothing. */
  pick(ray) { const R = ray.clone().applyMatrix4(this.b.g.matrixWorld.clone().invert()), hit = V3(); let best = null; const hits = (box, what) => { if (R.intersectBox(box, hit)) { const d = hit.distanceTo(R.origin); if (!best || d < best.d) best = { d, ...what }; } }; for (const t of this.items) if (!t.gone) hits(t.box.clone().expandByScalar(.045), { item: t }); hits(new Box3(V3(.70, DECK + .74, .38), V3(.94, DECK + .95, .64)), { bell: true }); hits(new Box3(V3(-1.62, DECK + 1.55, .62), V3(-1.14, DECK + 2.2, 1.1)), { lantern: true }); return best; }
  take(t, done) { if (t.gone) return false; t.gone = true; if (this.w.calm) { t.node.visible = false; done?.(); return true; } this.flying.push({ t, s: 0, done }); return true; }
  step(dt) {
    const M = this.b.g.matrixWorld, inv = new Matrix4().copy(M).invert(), c = this.w.cam, fw = V3(), up = V3(0, 1, 0).applyQuaternion(c.quaternion); c.getWorldDirection(fw);
    this.flying = this.flying.filter((f) => {
      const { t } = f; f.s += dt; const near = c.position.clone().addScaledVector(fw, .95).addScaledVector(up, -.06).applyMatrix4(inv), low = c.position.clone().addScaledVector(fw, .85).addScaledVector(up, -.62).applyMatrix4(inv), a = ss(f.s, 0, .55), b = ss(f.s, .80, 1.15), P = t.c.clone().lerp(near, a).lerp(low, b); P.y += .12 * Math.sin(a * Math.PI) * (1 - b);
      const s = mix(mix(1, .82, a), .35, b), R = new Quaternion().setFromEuler(new Euler(0, -this.yaw * a + (ss(f.s, .05, .95) - 0) * 6.2832, .12 * Math.sin(f.s * 6) * a * (1 - b))); t.node.quaternion.copy(R); t.node.scale.setScalar(s); t.node.position.copy(P.sub(t.c.clone().multiplyScalar(s).applyQuaternion(R))); if (f.s < 1.15) return true; t.node.visible = false; f.done?.(); return false;
    });
  }
}

// ---- the send-off
const T = 23, END = 3.5;
/** Where the visitor's boat is, t seconds after it has floated off the slip: astern, round, and away along the whole fleet. x, z, heading, and how far on it is. */
export function voyage(t, n = 7) {
  const X = berth(n), k = clamp(t / T), run = (s) => { // s from 0 to 1 along the way
    if (s < .10) { const e = s / .10; return [X, mix(3.0, 7.6, 1 - (1 - e) ** 2)]; }
    if (s < .84) { const e = (s - .10) / .74; return [X - 86 * e, 7.6 + 1.0 * Math.sin(e * 9)]; }
    const e = (s - .84) / .16; return [X - 86 - 15 * Math.sin(e * 1.3), 7.6 + 1.0 * Math.sin(9) + 26 * (1 - Math.cos(e * 1.3))];
  }, A = .15, D = .20, v = 1 / (1 - (A + D) / 2), s = k < A ? v * k * k / (2 * A) : k < 1 - D ? v * (k - A / 2) : 1 - v * (1 - k) ** 2 / (2 * D), [x, z] = run(s);
  const turn = ss(s, .015, .135), out = ss(s, .84, .99); return { x, z, turn: mix(Math.PI / 2, Math.PI, turn) + out * 1.25, s, done: t > T + END };
}
export const VOYAGE = T + END;
/** The camera that goes with it, from off the bow and to seaward so that the fleet passes behind. */
export function escort(v, tall, t) { const e = ss(v.s, .80, .97), a = [mix(-5.5, -4, e), mix(3.1, 4.2, e), mix(mix(11.5, 19.5, tall), 5, e)], x = v.x; return { pos: V3(mix(x + a[0], 2, e), a[1] + .15 * Math.sin(t * .5), mix(v.z + a[2], 1.5, e)), at: V3(mix(v.x + 1.4, v.x, e), mix(mix(2.3, .2, tall), 1.8, e), mix(v.z - 3, v.z, e)), fov: mix(mix(38, 46, tall), 42, e) }; }
