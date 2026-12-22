import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildSnapshot, imageName } from '../scripts/snapshot-lib.mjs';

const live = {
  source: 'live', generatedAt: null,
  settings: { display_name: 'N', headline: 'H', intro: '', bio: '', skills: [], contact_email: '' },
  projects: [
    { slug: 'a', title: 'A', screenshots: [{ url: 'https://x/1.webp', alt: 'one' }, { url: 'https://x/2.webp', alt: 'two' }] },
    { slug: 'b', title: 'B', screenshots: [] },
  ],
};

test('imageName is slug plus index', () => {
  assert.equal(imageName('a', 0), 'a-0.webp');
});

test('buildSnapshot rewrites urls, keeps order and alt, stamps the time', () => {
  const now = new Date('2026-12-20T06:17:00Z');
  const s = buildSnapshot(live, imageName, now);
  assert.equal(s.source, 'snapshot');
  assert.equal(s.generatedAt, '2026-12-20T06:17:00.000Z');
  assert.deepEqual(s.projects.map((p) => p.slug), ['a', 'b']);
  assert.deepEqual(s.projects[0].screenshots, [
    { url: 'snapshot/img/a-0.webp', alt: 'one' },
    { url: 'snapshot/img/a-1.webp', alt: 'two' },
  ]);
  assert.deepEqual(s.projects[1].screenshots, []);
  assert.equal(live.projects[0].screenshots[0].url, 'https://x/1.webp', 'input not mutated');
});

test('buildSnapshot lists the downloads it needs', () => {
  const s = buildSnapshot(live, imageName, new Date(0));
  assert.deepEqual(s.downloads, [
    { from: 'https://x/1.webp', to: 'a-0.webp' },
    { from: 'https://x/2.webp', to: 'a-1.webp' },
  ]);
});

import { buildSitemap } from '../scripts/snapshot-lib.mjs';

test('buildSitemap lists the home page and each project, escaped', () => {
  const xml = buildSitemap([{ slug: 'a' }, { slug: 'b&c' }], 'https://x.github.io/');
  assert.match(xml, /^<\?xml version="1.0" encoding="UTF-8"\?>/);
  assert.match(xml, /<loc>https:\/\/x\.github\.io\/<\/loc>/);
  assert.match(xml, /<loc>https:\/\/x\.github\.io\/project\.html\?p=a<\/loc>/);
  assert.match(xml, /p=b%26c<\/loc>/);
});
