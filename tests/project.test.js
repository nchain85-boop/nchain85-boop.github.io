import { test } from 'node:test';
import assert from 'node:assert/strict';
import { embedHtml, paragraphsHtml } from '../js/lib/render.js';
import { neighbours } from '../js/lib/neighbours.js';

const p = { slug: 'a', title: 'Alpha & Co', live_url: 'https://alpha.test', embed_enabled: true, screenshots: [] };

test('embedHtml is empty when the embed is switched off', () => {
  assert.equal(embedHtml({ ...p, embed_enabled: false }), '');
});

test('embedFallbackLinkPresent', () => {
  assert.match(embedHtml(p), /Not loading\? View screenshots/);
});

test('embed iframe has no src until activated, keeps url in data-src, and is sandboxed', () => {
  const html = embedHtml(p);
  assert.doesNotMatch(html, /<iframe[^>]*\ssrc=/);
  assert.match(html, /data-src="https:\/\/alpha\.test"/);
  assert.match(html, /sandbox="allow-scripts allow-same-origin allow-forms allow-popups"/);
  assert.match(html, /title="Live preview of Alpha &amp; Co"/);
  assert.match(html, /Tap to interact/);
});

test('embedHtml refuses non-https urls', () => {
  assert.equal(embedHtml({ ...p, live_url: 'javascript:alert(1)' }), '');
});

test('paragraphsHtml splits on blank lines and escapes', () => {
  assert.equal(paragraphsHtml('One <b>\n\nTwo\nlines'), '<p>One &lt;b&gt;</p><p>Two<br>lines</p>');
  assert.equal(paragraphsHtml(''), '');
});

const list = [{ slug: 'a' }, { slug: 'b' }, { slug: 'c' }];

test('neighbours finds prev and next and wraps around', () => {
  assert.deepEqual(neighbours(list, 'b'), { prev: list[0], current: list[1], next: list[2] });
  assert.deepEqual(neighbours(list, 'a'), { prev: list[2], current: list[0], next: list[1] });
  assert.deepEqual(neighbours(list, 'c'), { prev: list[1], current: list[2], next: list[0] });
});

test('neighbours with an unknown slug gives no current project', () => {
  assert.equal(neighbours(list, 'zzz').current, null);
});

test('neighbours with a single project has no prev or next', () => {
  assert.deepEqual(neighbours([{ slug: 'a' }], 'a'), { prev: null, current: { slug: 'a' }, next: null });
});

test('paragraphsHtml turns a short title above a sentence into a heading', () => {
  assert.equal(paragraphsHtml('Pulse <Rest>\nA steady sleep schedule.'), '<h2>Pulse &lt;Rest&gt;</h2><p>A steady sleep schedule.</p>');
});

test('paragraphsHtml leaves ordinary line breaks alone', () => {
  assert.equal(paragraphsHtml('It is fast.\nIt is also free to use.'), '<p>It is fast.<br>It is also free to use.</p>');
  assert.equal(paragraphsHtml('Built with:\nHTML and a little JavaScript.'), '<p>Built with:<br>HTML and a little JavaScript.</p>');
});
