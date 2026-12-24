// node pack.mjs [names]: squeezes what bake.py wrote into raw/ down to data/.
import { readFileSync, writeFileSync, readdirSync, mkdirSync } from 'node:fs'; import { gzipSync } from 'node:zlib'; import { MeshoptEncoder as E } from 'meshoptimizer';
await E.ready; mkdirSync('data', { recursive: true }); const only = process.argv.slice(2); let all = 0;
for (const f of readdirSync('raw').filter((f) => f.endsWith('.json'))) {
  const n = f.slice(0, -5); if (only.length && !only.includes(n)) continue; const m = JSON.parse(readFileSync(`raw/${f}`)), b = readFileSync(`raw/${n}.bin`), out = []; let at = 0; const put = (a) => { const r = [at, a.length]; out.push(a); at += a.length; return r; };
  for (const p of m.parts) {
    const X = new Uint32Array(b.buffer.slice(b.byteOffset + p.x, b.byteOffset + p.x + p.i * 4)), [map, count] = E.reorderMesh(X, true, true); // also renumbers X
    const stream = (o, size) => { const s = b.subarray(o, o + p.n * size), d = new Uint8Array(count * size); for (let i = 0; i < p.n; i++) if (map[i] !== 0xffffffff) d.set(s.subarray(i * size, i * size + size), map[i] * size); return put(E.encodeVertexBuffer(d, count, size)); };
    p.p = stream(p.p, 8); p.q = stream(p.q, 4); p.c = stream(p.c, 4); if (p.tiny) p.l = stream(p.l, 4); else p.u = stream(p.u, 4); if (p.bi) { p.bi = stream(p.bi, 4); p.bw = stream(p.bw, 4); } p.n = count; const w = p.w = count < 65536 ? 2 : 4; p.x = put(E.encodeIndexBuffer(new Uint8Array((w === 2 ? Uint16Array.from(X) : X).buffer), p.i, w));
  }
  const z = gzipSync(Buffer.concat(out), { level: 9 }); writeFileSync(`data/${n}.bin.gz`, z); writeFileSync(`data/${n}.json`, JSON.stringify(m)); all += z.length; console.log(n.padEnd(12), (b.length >> 10) + ' KB', '->', (z.length >> 10) + ' KB');
}
console.log('total', all >> 10, 'KB');
