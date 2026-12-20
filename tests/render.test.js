import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cardHtml, placeholderHtml } from '../js/lib/render.js';

const project = {
  slug: 'harbour-coffee', title: 'Harbour Coffee', summary: 'Ordering site', description: '',
  live_url: 'https://harbour.test', embed_enabled: true,
  screenshots: [{ url: 'https://cdn/a.webp', alt: 'Menu page' }],
};

test('cardHtml links to the project page and live site safely', () => {
  const html = cardHtml(project);
  assert.match(html, /href="project\.html\?p=harbour-coffee"/);
  assert.match(html, /Harbour Coffee/);
  assert.match(html, /href="https:\/\/harbour\.test"/);
  assert.match(html, /rel="noopener"/);
  assert.match(html, /<img[^>]+src="https:\/\/cdn\/a\.webp"[^>]+alt="Menu page"/);
});

test('cardWithoutScreenshotsUsesPlaceholder', () => {
  const html = cardHtml({ ...project, screenshots: [] });
  assert.doesNotMatch(html, /<img/);
  assert.match(html, /class="ph"/);
});

test('cardHtml escapes hostile titles', () => {
  const html = cardHtml({ ...project, title: '<script>' });
  assert.doesNotMatch(html, /<script>/);
  assert.match(html, /&lt;script&gt;/);
});

test('cardHtml drops non-https live urls', () => {
  const html = cardHtml({ ...project, live_url: 'javascript:alert(1)' });
  assert.doesNotMatch(html, /javascript:/);
});

test('placeholderHtml shows the first letter and is hidden from screen readers', () => {
  const html = placeholderHtml('fieldnotes');
  assert.match(html, /aria-hidden="true"/);
  assert.match(html, />F</);
});
