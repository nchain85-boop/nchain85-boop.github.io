// The lines of a model, as they were drawn: every edge once, without the slanting line across each four-sided face.
/** P: positions, w numbers a point, squashed into a box of size sp. X: three corners a triangle. */
export function edges(P, w, sp, X) {
  const n = P.length / w, m = X.length, K = new Float64Array(m), len = (a, b) => ((P[a * w] - P[b * w]) * sp[0]) ** 2 + ((P[a * w + 1] - P[b * w + 1]) * sp[1]) ** 2 + ((P[a * w + 2] - P[b * w + 2]) * sp[2]) ** 2;
  for (let i = 0; i < m; i += 3) { const L = [0, 1, 2].map((j) => len(X[i + j], X[i + (j + 1) % 3])), long = L[0] > L[1] ? (L[0] > L[2] ? 0 : 2) : L[1] > L[2] ? 1 : 2; for (let j = 0; j < 3; j++) { const a = X[i + j], b = X[i + (j + 1) % 3]; K[i + j] = (Math.min(a, b) * n + Math.max(a, b)) * 2 + (j === long ? 1 : 0); } }
  K.sort(); const out = new Uint32Array(m * 2); let c = 0; for (let i = 0; i < m;) { const e = Math.floor(K[i] / 2); let j = i, slant = true; while (j < m && Math.floor(K[j] / 2) === e) { if (!(K[j] % 2)) slant = false; j++; } if (!(slant && j - i > 1)) { out[c++] = Math.floor(e / n); out[c++] = e % n; } i = j; } return out.slice(0, c);
}
