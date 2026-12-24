// One day, from first light to a wet night. A place in the page is an hour here. No drawing, so it can be tested.
const c = (h, k = 1) => [1, 3, 5].map((i) => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2 * k);
const n3 = (x, y, z) => { const l = Math.hypot(x, y, z); return [x / l, y / l, z / l]; };
/* sun: where it stands; sunC: its light; amb: how strong and what colour the sky's light is; zen, mid, hor: the sky from top to horizon;
   glow: round the sun; cloud: colour and cover; fog: colour and thickness; far: tint on the hills; lamps, rain, wet, stars: 0 to 1; expo: the camera. */
const KEYS = [
  { at: 0, clock: 5.7, sun: n3(.86, .24, .46), sunC: [2.35, 1.22, .66], amb: [.50, .47, .64], zen: [.16, .26, .52], mid: [.46, .48, .74], hor: [1.25, .74, .55], glow: [1.1, .55, .32], cloud: [1.42, .70, .58], cover: .9, fog: [.90, .66, .64], thick: .009, far: [.98, .74, .90], lamps: .55, rain: 0, wet: .0, stars: .0, expo: 1.16 },
  { at: 1, clock: 7.5, sun: n3(.80, .40, .52), sunC: [1.66, 1.16, .74], amb: [.84, .82, .90], zen: [.13, .33, .72], mid: [.30, .54, .90], hor: [.96, .86, .84], glow: [1, .68, .40], cloud: [1.18, 1.0, .90], cover: .80, fog: [.80, .82, .88], thick: .011, far: [1, .94, .98], lamps: 0, rain: 0, wet: 0, stars: 0, expo: 1.0 },
  { at: 2, clock: 10, sun: n3(.42, .74, .56), sunC: [1.62, 1.34, .98], amb: [1, 1, 1], zen: [.13, .36, .80], mid: [.22, .52, .95], hor: [.72, .88, .98], glow: [1, .72, .42], cloud: [1.10, 1.03, .96], cover: .85, fog: [.66, .83, .93], thick: .0075, far: [1, 1, 1], lamps: 0, rain: 0, wet: 0, stars: 0, expo: 1 },
  { at: 3, clock: 12.5, sun: n3(-.12, .86, .50), sunC: [1.66, 1.42, 1.08], amb: [1.02, 1.02, 1.02], zen: [.12, .36, .82], mid: [.21, .53, .96], hor: [.72, .89, .98], glow: [1, .80, .55], cloud: [1.12, 1.08, 1.02], cover: .80, fog: [.66, .84, .94], thick: .007, far: [1, 1, 1], lamps: 0, rain: 0, wet: 0, stars: 0, expo: .98 },
  { at: 4, clock: 15.5, sun: n3(-.60, .62, .56), sunC: [1.62, 1.30, .91], amb: [1, 1, 1], zen: [.13, .36, .80], mid: [.22, .52, .95], hor: [.76, .88, .95], glow: [1, .72, .42], cloud: [1.10, 1.03, .96], cover: .88, fog: [.68, .82, .91], thick: .0075, far: [1, 1, 1], lamps: 0, rain: 0, wet: 0, stars: 0, expo: 1 },
  { at: 5, clock: 18.6, sun: n3(-.84, .30, .50), sunC: [1.95, .92, .38], amb: [.70, .60, .66], zen: [.12, .22, .52], mid: [.46, .42, .62], hor: [1.30, .68, .34], glow: [1.3, .55, .20], cloud: [1.35, .66, .42], cover: 1, fog: [.98, .62, .46], thick: .012, far: [1.05, .72, .66], lamps: .25, rain: 0, wet: 0, stars: 0, expo: 1.02 },
  { at: 6, clock: 20.6, sun: n3(-.90, .16, .42), sunC: [.0, .0, .0], amb: [.34, .34, .52], zen: [.018, .035, .13], mid: [.16, .19, .44], hor: [.95, .46, .40], glow: [0, 0, 0], cloud: [.26, .17, .27], cover: .9, fog: [.18, .17, .28], thick: .014, far: [.24, .24, .42], lamps: 1, rain: 0, wet: .25, stars: .7, expo: 1.35 },
  { at: 7, clock: 26, sun: n3(.35, .80, .45), sunC: [.050, .070, .115], amb: [.075, .105, .175], zen: [.010, .016, .036], mid: [.020, .030, .060], hor: [.062, .072, .105], glow: [0, 0, 0], cloud: [.050, .055, .080], cover: 1, fog: [.050, .062, .095], thick: .030, far: [.10, .12, .19], lamps: 1, rain: 1, wet: 1, stars: 0, expo: 1.55 },
  { at: 8, clock: 27.5, sun: n3(.35, .80, .45), sunC: [.050, .070, .115], amb: [.075, .105, .175], zen: [.010, .016, .036], mid: [.020, .030, .060], hor: [.062, .072, .105], glow: [0, 0, 0], cloud: [.050, .055, .080], cover: 1, fog: [.050, .062, .095], thick: .030, far: [.10, .12, .19], lamps: 1, rain: .85, wet: 1, stars: 0, expo: 1.55 },
  { at: 9, clock: 28.6, sun: n3(.35, .80, .45), sunC: [.12, .16, .25], amb: [.12, .16, .26], zen: [.010, .020, .060], mid: [.030, .050, .110], hor: [.10, .13, .20], glow: [0, 0, 0], cloud: [.07, .08, .12], cover: .7, fog: [.07, .09, .14], thick: .018, far: [.14, .17, .27], lamps: 1, rain: .12, wet: 1, stars: .5, expo: 1.5 },
  { at: 10, clock: 29.7, like: 0, wet: .8 },
];
KEYS.forEach((k) => { if (k.like != null) { const { at, clock, wet } = k; Object.assign(k, KEYS[k.like], { at, clock, wet }); } });
const mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * k) : a + (b - a) * k;
/** The light at a place in the page: 0 arriving at dawn, 9 the slipway late at night, 10 the next morning. */
export function light(s) {
  s = Math.min(10, Math.max(0, Number.isFinite(s) ? s : 0)); const i = Math.min(KEYS.length - 2, Math.floor(s)), a = KEYS[i], b = KEYS[i + 1], k = s - i, o = {};
  for (const n of Object.keys(a)) if (n !== 'like') o[n] = mix(a[n], b[n], k);
  o.sun = n3(...o.sun); if (i === 6) { o.sun = k < .5 ? a.sun : b.sun; } // the sun has gone before the moon is up
  return o;
}
export const clock = (s) => { const h = light(s).clock % 24, m = Math.floor((h % 1) * 60); return `${String(Math.floor(h)).padStart(2, '0')}:${String(m).padStart(2, '0')}`; };
