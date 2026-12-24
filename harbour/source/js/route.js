// Where the tide and the camera are for a place in the page. No drawing here, so it can be tested.
export const GAP = 10.4;                 // metres of quay for each berth
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)); const ease = (k) => k * k * (3 - 2 * k);
/** Sections: 0 arriving, 1 high water, 2 to n+1 the boats, n+2 the slipway. Between two sections the camera glides, resting a little at each. */
export function place(s, n) {
  s = clamp(Number.isFinite(s) ? s : 0, 0, n + 2); const i = Math.min(Math.floor(s), n + 1), k = ease(clamp((s - i - .18) / .64));
  return { tide: ease(clamp(s / .95)), from: i, to: i + 1, k, near: Math.round(i + k) };
}
/** Which section the middle of the window is in, from the tops of the sections (in page pixels). */
export function sectionAt(tops, y) { if (y <= tops[0]) return 0; for (let i = 0; i < tops.length - 1; i++) if (y < tops[i + 1]) return i + (y - tops[i]) / Math.max(1, tops[i + 1] - tops[i]); return tops.length - 1; }
export const berth = (i) => i * GAP;
/** Boats worth having ready when you stand at one: itself first, then its neighbours, next one before the last. */
export function wanted(i, n) { return [i, i + 1, i - 1, i + 2].filter((j) => j >= 0 && j < n); }
