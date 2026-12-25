import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { HELD, shown } from '../js/lib/held.js';
import { buildSnapshot } from '../scripts/snapshot-lib.mjs';

const root = new URL('../', import.meta.url);
const p = (slug) => ({ slug, title: slug, screenshots: [{ url: `https://x.test/${slug}.webp`, alt: '' }] });

test('held projects are left out and the order is kept', () => {
  assert.deepEqual(shown([p('cover'), p('ravenous'), p('keycraft'), p('dcs')]).map((q) => q.slug), ['cover', 'keycraft']);
  assert.deepEqual(shown(undefined), []);
});

test('the backup copy leaves held projects and their pictures out', () => {
  const s = buildSnapshot({ settings: {}, projects: [p('hamlets'), p('cover')] }, (slug, i) => `${slug}-${i}.webp`, new Date(0));
  assert.deepEqual(s.projects.map((q) => q.slug), ['cover']);
  assert.equal(s.downloads.length, 1);
});

test('no held project is in the committed backup copy or sitemap', async () => {
  const slugs = JSON.parse(await readFile(new URL('snapshot/data.json', root), 'utf8')).projects.map((q) => q.slug);
  const map = await readFile(new URL('sitemap.xml', root), 'utf8');
  for (const h of HELD) { assert.ok(!slugs.includes(h), h); assert.ok(!map.includes(`p=${h}<`), h); }
});
