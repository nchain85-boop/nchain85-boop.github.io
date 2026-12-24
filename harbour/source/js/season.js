// The time of year on the quay. Which season it is, what it does to the light, and what comes out of the store room for it.
import { Group } from 'three';
import { TOP, QZ } from './shaders.js';
import { berth } from './route.js';
export const SEASONS = ['winter', 'spring', 'summer', 'autumn'];
/** The season on a date, by the calendar months used in the UK. */
export const seasonOf = (d) => SEASONS[Math.floor(((d.getMonth() + 1) % 12) / 3)];
/* sun, amb: what the season does to the light. sky: what it does to the top, middle and foot of the sky. hill: the colour of the far hills and how much of it. thick: the mist. */
export const LOOK = {
  winter: { sun: [.84, .93, 1.10], amb: [.98, 1.03, 1.12], sky: [[1.7, 1.35, 1.02], [1.75, 1.22, .96], [1.10, 1.05, 1.02]], hill: [.84, .89, .96, .86], thick: 1.35 },
  spring: { sun: [1, 1, 1], amb: [1, 1.01, 1], sky: [[1, 1, 1], [1.04, 1.02, 1], [1, 1, 1]], hill: [.34, .52, .20, .45], thick: 1 },
  summer: { sun: [1, 1, 1], amb: [1, 1, 1], sky: [[1, 1, 1], [1, 1, 1], [1, 1, 1]], hill: [.2, .33, .2, 0], thick: 1 },
  autumn: { sun: [1.06, .97, .82], amb: [1.02, .99, .94], sky: [[1.2, 1.05, .94], [1.35, 1.08, .92], [1.08, 1, .92]], hill: [.56, .32, .14, .62], thick: 1.6 },
};
/** Several seasons at once, while one gives way to the next. w: how much of each. */
export function blend(w) { const sum = SEASONS.reduce((s, k) => s + w[k], 0) || 1, mix = (get) => SEASONS.reduce((s, k) => s + w[k] / sum * get(LOOK[k]), 0), v = (n, m) => Array.from({ length: m }, (_, i) => mix((l) => l[n][i])); return { sun: v('sun', 3), amb: v('amb', 3), sky: [0, 1, 2].map((j) => [0, 1, 2].map((i) => mix((l) => l.sky[j][i]))), hill: v('hill', 4), thick: mix((l) => l.thick) }; }
// what stands where: [berth, sideways, back from the edge, turn]
const TREES = [[-1, 5.05], [0, 5.25], [1, 5.15], [2, 5.15], [3, 5.15], [4, 5.15], [5, 5.15]], TREE_Z = -6.0, LAMP = [-5.95, 2.60, QZ - 1.12];
const OUT = { winter: [['snowman', 0, 4.55, -4.3, -.35], ['snowman', 4, 3.6, -4.4, -.35]], spring: [['tulips', 0, 4.6, -4.45, 0], ['tulips', 2, -3.9, -4.55, 0], ['tulips', 3, 3.5, -4.55, 0], ['tulips', 5, -3.8, -4.55, 0]], summer: [['chair', 0, 4.7, -4.35, .55], ['chair', 3, 3.6, -4.35, .5], ['chair', 6, -3.8, -4.3, 2.5]], autumn: [['pumpkins', 0, 4.7, -4.4, -.15], ['pumpkins', 2, -3.9, -4.5, .2], ['pumpkins', 5, -3.8, -4.5, .1]] };
const LINES = { winter: 'bulbs', summer: 'bunting' }, CROWN = { winter: 'snow', spring: 'bloom', summer: 'green', autumn: 'gold' }, GROUND = { spring: 'petals', autumn: 'fallen' };
/** Puts all of it on the quay, each season's things hidden until their time. Returns the pieces by season. */
export function dress(w, tree, kit) {
  const fade = Object.fromEntries(SEASONS.map((s) => [s, { value: 0 }])), sets = Object.fromEntries(SEASONS.map((s) => [s, []])), all = [];
  const put = (K, node, season, x, y, z, turn = 0, size = 1, more = {}) => { const g = new Group(); for (const p of K.parts) if (p.node === node) w.mesh(p, g, { uBoat: { value: 0 }, ...(season ? { uFade: fade[season] } : { uSnowy: { value: 1 } }), ...more }); g.position.set(x, y, z); g.rotation.y = turn; g.scale.setScalar(size); w.sc.add(g); if (season) sets[season].push(g); all.push(g); return g; };
  TREES.forEach(([b, dx], j) => { const x = berth(b) + dx, turn = j * 2.3, size = .96 + .1 * ((j * 7) % 3 - 1); put(tree, '', null, x, TOP, TREE_Z, 0, size); for (const s of SEASONS) put(tree, CROWN[s], s, x, TOP, TREE_Z, 0, size); for (const s in GROUND) put(kit, GROUND[s], s, x - .3, TOP + .03, TREE_Z + 1.35, turn > 7 ? Math.PI : 0, 1.05); });
  for (const s in LINES) for (let b = -1; b < 7; b++) put(kit, LINES[s], s, berth(b) + LAMP[0], TOP + LAMP[1], LAMP[2], 0, 1, { uLit: { value: .3 } }).userData.line = berth(b) + LAMP[0] + 5.2;
  for (const s in OUT) for (const [n, b, x, z, turn] of OUT[s]) put(kit, n, s, berth(b) + x, TOP, z, turn, n === 'snowman' ? 1.15 : 1.1); return { fade, sets, all };
}
