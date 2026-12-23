import test from 'node:test';
import assert from 'node:assert/strict';
import { filtersFor, visibleProjects } from '../js/lib/categories.js';

const make = (n, category) => Array.from({ length: n }, (_, i) => ({ slug: `${category}${i}`, category }));

test('filters list only types in use, with counts', () => {
  assert.deepEqual(filtersFor([...make(2, 'apps'), ...make(1, 'shops'), ...make(1, '')]).map((f) => [f.id, f.count]), [['all', 4], ['shops', 1], ['apps', 2]]);
});
test('no filters when there is nothing to choose between', () => {
  assert.deepEqual(filtersFor(make(3, 'apps')), []);
});
test('All holds back the rest until expanded', () => {
  const many = make(12, 'apps');
  assert.deepEqual([visibleProjects(many, 'all', false).shown.length, visibleProjects(many, 'all', false).hidden], [9, 3]);
  assert.equal(visibleProjects(many, 'all', true).shown.length, 12);
});
test('a chosen type always shows all of its projects', () => {
  assert.equal(visibleProjects([...make(12, 'apps'), ...make(2, 'shops')], 'apps', false).shown.length, 12);
});
