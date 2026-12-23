import { test } from 'node:test';
import assert from 'node:assert/strict';
import { swapOrder, projectFromForm, nextSortOrder } from '../js/lib/admin-helpers.js';

const rows = [{ id: 'a', sort_order: 1 }, { id: 'b', sort_order: 2 }, { id: 'c', sort_order: 3 }];

test('swapOrder at the top moving up changes nothing', () => {
  assert.deepEqual(swapOrder(rows, 0, -1), []);
});

test('swapOrder at the bottom moving down changes nothing', () => {
  assert.deepEqual(swapOrder(rows, 2, 1), []);
});

test('swapOrder exchanges sort_order of neighbours', () => {
  assert.deepEqual(swapOrder(rows, 1, -1), [{ id: 'b', sort_order: 1 }, { id: 'a', sort_order: 2 }]);
});

test('swapOrder gives distinct values when sort_order ties', () => {
  const tied = [{ id: 'a', sort_order: 0 }, { id: 'b', sort_order: 0 }];
  const out = swapOrder(tied, 0, 1);
  assert.equal(out.length, 2);
  assert.notEqual(out[0].sort_order, out[1].sort_order);
  assert.ok(out.find((r) => r.id === 'b').sort_order < out.find((r) => r.id === 'a').sort_order);
});

test('nextSortOrder is one more than the highest', () => {
  assert.equal(nextSortOrder(rows), 4);
  assert.equal(nextSortOrder([]), 1);
});

const form = (o) => ({
  title: ' Harbour Coffee ', slug: '', summary: ' s ', description: 'd', live_url: ' https://harbour.test ',
  embed_enabled: true, published: false, ...o,
});

test('projectFromForm trims and fills the slug from the title', () => {
  const r = projectFromForm(form());
  assert.equal(r.ok, true);
  assert.deepEqual(r.value, {
    title: 'Harbour Coffee', slug: 'harbour-coffee', summary: 's', description: 'd', category: '',
    live_url: 'https://harbour.test', embed_enabled: true, published: false,
  });
});

test('projectFromForm cleans a typed slug', () => {
  assert.equal(projectFromForm(form({ slug: 'My Cafe!' })).value.slug, 'my-cafe');
});

test('projectFromForm rejects non-https urls', () => {
  for (const live_url of ['http://x.test', 'javascript:alert(1)', '']) {
    const r = projectFromForm(form({ live_url }));
    assert.equal(r.ok, false);
    assert.equal(r.errors.live_url, 'Enter the full web address, starting with https://');
  }
});

test('projectFromForm requires a title', () => {
  const r = projectFromForm(form({ title: '  ' }));
  assert.equal(r.ok, false);
  assert.equal(r.errors.title, 'Give the project a title');
});

test('projectFromForm keeps a known type and drops an unknown one', () => {
  assert.equal(projectFromForm(form({ category: 'shops' })).value.category, 'shops');
  assert.equal(projectFromForm(form({ category: 'nope' })).value.category, '');
});
