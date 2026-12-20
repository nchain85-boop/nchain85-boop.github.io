import { test } from 'node:test';
import assert from 'node:assert/strict';
import { slugify } from '../js/lib/slug.js';

test('slugify basic title', () => {
  assert.equal(slugify('Harbour Coffee'), 'harbour-coffee');
});

test('slugify strips accents and punctuation', () => {
  assert.equal(slugify('  Café — Menu!! '), 'cafe-menu');
});

test('slugify caps length at 60 with no trailing dash', () => {
  const s = slugify('word '.repeat(20));
  assert.ok(s.length <= 60, `length ${s.length}`);
  assert.ok(!s.endsWith('-'));
  assert.match(s, /^[a-z0-9]+(-[a-z0-9]+)*$/);
});

test('slugify of only symbols is empty', () => {
  assert.equal(slugify('!!!'), '');
});
