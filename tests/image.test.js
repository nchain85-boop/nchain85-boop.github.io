import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fitWithin, screenshotPath } from '../js/lib/image.js';

test('fitWithin scales wide images down', () => {
  assert.deepEqual(fitWithin(3200, 1800), { width: 1600, height: 900 });
});

test('fitWithin leaves small images alone', () => {
  assert.deepEqual(fitWithin(800, 600), { width: 800, height: 600 });
});

test('fitWithin scales tall images by their height', () => {
  assert.deepEqual(fitWithin(1000, 4000), { width: 400, height: 1600 });
});

test('screenshotPath format', () => {
  assert.match(screenshotPath('abc'), /^projects\/abc\/\d+-[a-z0-9]{6}\.webp$/);
  assert.equal(screenshotPath('abc', 123, () => 0.5), 'projects/abc/123-iiiiii.webp');
});
