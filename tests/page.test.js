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

import { BRAND, pageTitle } from '../js/lib/page.js';

test('pageTitle puts the Tidewright brand on every page', () => {
  assert.equal(BRAND, 'Tidewright');
  assert.equal(pageTitle('', 'Nigel'), 'Tidewright | Websites by Nigel');
  assert.equal(pageTitle('', ''), 'Tidewright | Websites and web apps');
  assert.equal(pageTitle('Pulse'), 'Pulse | Tidewright');
  assert.equal(pageTitle('', 'tidewright'), 'Tidewright | Websites and web apps');
});
