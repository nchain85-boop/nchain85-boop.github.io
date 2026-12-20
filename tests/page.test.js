import { test } from 'node:test';
import assert from 'node:assert/strict';
import { headlineParts } from '../js/lib/page.js';

test('headlineParts splits on the first line break', () => {
  assert.deepEqual(headlineParts('Websites\nthat move.'), ['Websites', 'that move.']);
});

test('headlineParts keeps a one-line headline whole', () => {
  assert.deepEqual(headlineParts('I build websites'), ['I build websites', '']);
});

test('headlineParts trims and handles empty input', () => {
  assert.deepEqual(headlineParts('  A \r\n B  \n C'), ['A', 'B C']);
  assert.deepEqual(headlineParts(''), ['', '']);
});
