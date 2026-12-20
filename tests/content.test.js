import { test } from 'node:test';
import assert from 'node:assert/strict';
import { normalizeLive, loadContent, withTimeout, fetchSnapshotContent } from '../js/lib/content.js';

const settingsRow = { id: 1, display_name: 'Nigel', headline: 'H', intro: 'I', bio: 'B', skills: null, contact_email: 'a@b.c' };
const projects = [
  { id: 'p2', slug: 'two', title: 'Two', summary: 's2', description: 'd2', live_url: 'https://two.test', embed_enabled: false, sort_order: 2 },
  { id: 'p1', slug: 'one', title: 'One', summary: 's1', description: 'd1', live_url: 'https://one.test', embed_enabled: true, sort_order: 1 },
];
const shots = [
  { project_id: 'p1', path: 'projects/p1/b.webp', alt: 'B', sort_order: 2 },
  { project_id: 'p1', path: 'projects/p1/a.webp', alt: 'A', sort_order: 1 },
];

test('normalizeLive sorts, maps urls and defaults skills', () => {
  const c = normalizeLive({ settings: settingsRow, projects, shots }, (p) => `https://cdn/${p}`);
  assert.equal(c.source, 'live');
  assert.equal(c.generatedAt, null);
  assert.deepEqual(c.settings.skills, []);
  assert.equal(c.settings.display_name, 'Nigel');
  assert.deepEqual(c.projects.map((p) => p.slug), ['one', 'two']);
  assert.deepEqual(c.projects[0].screenshots, [
    { url: 'https://cdn/projects/p1/a.webp', alt: 'A' },
    { url: 'https://cdn/projects/p1/b.webp', alt: 'B' },
  ]);
  assert.deepEqual(c.projects[1].screenshots, []);
  assert.equal(c.projects[1].embed_enabled, false);
  assert.equal('id' in c.projects[0], false);
});

const live = { source: 'live', generatedAt: null, settings: {}, projects: [{ slug: 'x' }] };
const snap = { source: 'snapshot', generatedAt: '2026-12-20T00:00:00Z', settings: {}, projects: [{ slug: 'y' }] };

test('loadContent returns live when live resolves', async () => {
  const c = await loadContent({ fetchLive: async () => live, fetchSnapshot: async () => snap });
  assert.equal(c.source, 'live');
});

test('loadContent falls back to snapshot when live rejects', async () => {
  const c = await loadContent({ fetchLive: async () => { throw new Error('down'); }, fetchSnapshot: async () => snap });
  assert.equal(c.source, 'snapshot');
});

test('loadContent falls back to snapshot when live hangs past the timeout', async () => {
  const c = await loadContent({ fetchLive: () => new Promise(() => {}), fetchSnapshot: async () => snap, timeoutMs: 20 });
  assert.equal(c.source, 'snapshot');
});

test('liveEmptyIsNotAFailure', async () => {
  const empty = { ...live, projects: [] };
  const c = await loadContent({ fetchLive: async () => empty, fetchSnapshot: async () => snap });
  assert.equal(c.source, 'live');
  assert.deepEqual(c.projects, []);
});

test('withTimeout rejects with timeout', async () => {
  await assert.rejects(withTimeout(new Promise(() => {}), 10), /timeout/);
});

test('fetchSnapshotContent reads snapshot/data.json and marks source', async () => {
  let asked;
  const fake = async (url) => { asked = url; return { ok: true, json: async () => ({ generatedAt: 'g', settings: {}, projects: [] }) }; };
  const c = await fetchSnapshotContent(fake);
  assert.equal(asked, 'snapshot/data.json');
  assert.equal(c.source, 'snapshot');
});

test('fetchSnapshotContent rejects on a non-ok response', async () => {
  await assert.rejects(fetchSnapshotContent(async () => ({ ok: false, status: 404 })));
});
