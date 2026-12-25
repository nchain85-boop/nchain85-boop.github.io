// The stand on the quay where a boat's owner works, and the walk round to it from the visitor's side of the boat.
import { CanvasTexture, Group, LinearFilter, LinearMipmapLinearFilter, NoColorSpace, Plane, Quaternion, Vector3, Vector4 } from 'three';
import { QZ, TOP } from './shaders.js';
const V3 = (x, y, z) => new Vector3(x, y, z), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (v, a, b) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); }, mix = (a, b, k) => a + (b - a) * k, rad = Math.PI / 180;
const TILT = .50, AT = V3(1.35, TOP, QZ - .50), BLIND = ['cover', 'halfwall', 'nightshift'] /* boats with a plain back: stand further along, and look past them */, LIFT = V3(0, 1.22, .02), HALF = [.34, .255], SEC = 2.7;
export class Stand {
  /** kit: the model. cv: the canvas its screen shows. */
  constructor(w, kit, cv) {
    this.w = w; this.k = 0; this.on = false; this.yaw = this.wyaw = this.pitch = this.wpitch = 0; this.low = .3; this.side = 0; this.b = null; const g = this.g = new Group(), s = this.s = new Group(), fade = this.fade = { value: 0 };
    this.tex = Object.assign(new CanvasTexture(cv), { flipY: false, colorSpace: NoColorSpace, generateMipmaps: true, minFilter: LinearMipmapLinearFilter, magFilter: LinearFilter, anisotropy: 8 }); this.gain = { value: 1 };
    const un = { uBoat: { value: 0 }, uFade: fade, uName: { value: this.tex }, uNameAt: { value: new Vector4(0, 0, HALF[0] * 2, HALF[1] * 2) }, uLit: this.gain }; for (const p of kit.parts) w.mesh(p, p.node === 'scr' ? s : g, un); s.position.copy(LIFT); s.rotation.x = -TILT; g.add(s); g.rotation.y = Math.PI; g.visible = false; w.sc.add(g);
  }
  write() { this.tex.needsUpdate = true; }
  /** Stand by boat b, or leave it. */
  go(b, on) { if (on) { this.b = b; this.blind = BLIND.includes(b.f.id); this.g.position.set(b.x + (this.blind ? 2.1 : AT.x), AT.y, AT.z); this.g.updateMatrixWorld(true); this.yaw = this.wyaw = this.pitch = this.wpitch = 0; } this.on = on; }
  turn(dx, dy) { this.wyaw = clamp(this.wyaw + dx * .6, -.5, .5); this.wpitch = clamp(this.wpitch + dy * .6, -.16, .3); }
  hit(ray) { const n = V3(0, 0, 1).applyQuaternion(this.s.getWorldQuaternion(new Quaternion())), c = this.s.getWorldPosition(V3()), p = ray.intersectPlane(new Plane().setFromNormalAndCoplanarPoint(n, c), V3()); if (!p) return false; const q = this.s.worldToLocal(p); return Math.abs(q.x) < HALF[0] + .06 && Math.abs(q.y) < HALF[1] + .06; }
  /** Carries the camera from where the visitor stands, round the boat's side and onto the quay. pos and tg are changed in place. wait: seconds to get out of the boat first. */
  cam(dt, pos, tg, fov, wait = 0) {
    const calm = this.w.calm; if (this.on) this.held = (this.held || 0) + dt; else this.held = 0; this.k = calm ? +this.on : clamp(this.k + (this.on ? (this.held > wait ? dt / SEC : 0) : -dt / 2.2)); this.fade.value = calm ? +this.on : ss(this.k, .25, .6); this.g.visible = this.fade.value > 0; if (!this.k) return fov; this.gain.value = 2.7 / this.w.end.uniforms.expo.value; // the same brightness at noon and at night
    const q = calm ? 1 : 1 - Math.exp(-dt * 8); this.yaw += (this.wyaw - this.yaw) * q; this.pitch += (this.wpitch - this.pitch) * q; const asp = this.w.cam.aspect, lens = 40, tan = Math.tan(lens * rad / 2), top = .10, wide = asp > 1.1 && !this.side, free = Math.max(.3, 1 - this.low - top), rh = .33 / (this.side ? .94 : wide ? .86 : .76), d = Math.max(rh / (tan * free), .362 / (tan * asp * (1 - this.side)));
    // beside the stand rather than behind it, but on a squarer screen no further than keeps all of it in view
    const c = LIFT.clone().applyAxisAngle(V3(0, 1, 0), Math.PI).add(this.g.position), el = TILT + this.pitch, a = Math.PI + this.yaw, dir = V3(Math.sin(a) * Math.cos(el), Math.sin(el), Math.cos(a) * Math.cos(el)), up = V3(-Math.sin(a) * Math.sin(el), Math.cos(el), -Math.cos(a) * Math.sin(el)), right = V3(Math.cos(a), 0, -Math.sin(a));
    const over = wide ? 0 : free * .30, at = c.clone().addScaledVector(up, (-(this.low - top) + over) * tan * d); if (wide) { const off = clamp(tan * d * asp - .385, 0, .42); at.addScaledVector(right, this.blind ? -off : off); } at.addScaledVector(right, this.side * tan * d * asp); const eye = at.clone().addScaledVector(dir, d);
    // round the boat, not through it: angle, distance and height each go their own way
    const e = ss(this.k, 0, 1), px = this.b.x, pz = -.4, r0 = Math.hypot(pos.x - px, pos.z - pz), a0 = Math.atan2(pos.x - px, pos.z - pz), r1 = Math.hypot(eye.x - px, eye.z - pz), a1 = Math.atan2(eye.x - px, eye.z - pz), A = mix(a0, a1 < a0 ? a1 + 6.2832 : a1, e), R = mix(r0, r1, ss(this.k, .1, .95)) + 1.2 * Math.sin(Math.PI * e); pos.set(px + R * Math.sin(A), mix(pos.y, eye.y, e) + 1.5 * Math.sin(Math.PI * e), pz + R * Math.cos(A)); tg.lerp(at, ss(this.k, .25, 1)); return mix(fov, lens, e);
  }
}
