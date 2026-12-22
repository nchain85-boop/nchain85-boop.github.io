// Backup copy job: saves published content and screenshots into snapshot/ so the
// site still works if Supabase is paused. Uses only the public key from js/config.js.
// Run: node scripts/snapshot.mjs
import { mkdir, readdir, rm, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { SUPABASE_URL, SUPABASE_ANON_KEY } from '../js/config.js';
import { fetchPublishedContent } from '../js/lib/rest.js';
import { buildSnapshot, buildSitemap, imageName } from './snapshot-lib.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const outDir = join(root, 'snapshot');
const imgDir = join(outDir, 'img');

if (SUPABASE_URL.includes('YOUR-PROJECT-REF')) {
  console.error('Fill in SUPABASE_URL and SUPABASE_ANON_KEY in js/config.js first.');
  process.exit(2);
}

const live = await fetchPublishedContent({ url: SUPABASE_URL, key: SUPABASE_ANON_KEY });
const { downloads, ...snapshot } = buildSnapshot(live, imageName, new Date());

await mkdir(imgDir, { recursive: true });
for (const d of downloads) {
  const res = await fetch(d.from);
  if (!res.ok) throw new Error(`Download failed (${res.status}): ${d.from}`);
  await writeFile(join(imgDir, d.to), Buffer.from(await res.arrayBuffer()));
}
const keep = new Set([...downloads.map((d) => d.to), '.gitkeep']);
for (const name of await readdir(imgDir)) if (!keep.has(name)) await rm(join(imgDir, name));

await writeFile(join(outDir, 'data.json'), `${JSON.stringify(snapshot, null, 2)}\n`);
await writeFile(join(root, 'sitemap.xml'), buildSitemap(snapshot.projects));
console.log(`Backup copy saved: ${snapshot.projects.length} projects, ${downloads.length} screenshots, at ${snapshot.generatedAt}`);
