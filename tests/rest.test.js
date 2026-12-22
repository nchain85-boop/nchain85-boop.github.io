import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fetchPublishedContent, restHeaders } from '../js/lib/rest.js';

const URL = 'https://abc.supabase.co';

test('restHeaders sends a JWT key as bearer too, a publishable key only as apikey', () => {
  assert.deepEqual(restHeaders('sb_publishable_x'), { apikey: 'sb_publishable_x' });
  assert.deepEqual(restHeaders('eyJabc'), { apikey: 'eyJabc', Authorization: 'Bearer eyJabc' });
});

test('fetchPublishedContent asks for published rows and builds content', async () => {
  const asked = [];
  const fake = async (url, init) => {
    asked.push(url);
    assert.equal(init.headers.apikey, 'sb_publishable_x');
    const body = url.includes('site_settings') ? [{ display_name: 'N', skills: ['A'] }]
      : url.includes('projects?') ? [{ id: 'p1', slug: 'one', title: 'One', live_url: 'https://o.test', embed_enabled: true, sort_order: 1 }]
      : [{ project_id: 'p1', path: 'projects/p1/a b.webp', alt: 'A', sort_order: 0 }];
    return { ok: true, json: async () => body };
  };
  const c = await fetchPublishedContent({ url: URL, key: 'sb_publishable_x', fetchImpl: fake });
  assert.ok(asked.some((u) => u.includes('/rest/v1/projects?') && u.includes('published=eq.true')));
  assert.equal(c.source, 'live');
  assert.equal(c.settings.display_name, 'N');
  assert.equal(c.projects[0].screenshots[0].url, `${URL}/storage/v1/object/public/screenshots/projects/p1/a%20b.webp`);
});

test('fetchPublishedContent rejects on an HTTP error', async () => {
  const fake = async () => ({ ok: false, status: 503, text: async () => 'down' });
  await assert.rejects(fetchPublishedContent({ url: URL, key: 'k', fetchImpl: fake }), /503/);
});
