import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateEnquiry, sendEnquiry, SEND_FAILED } from '../js/lib/contact.js';

const good = { name: 'Ada', email: 'ada@example.com', message: 'A shop for my bakery please' };

test('validateEnquiry accepts a complete enquiry', () => {
  assert.deepEqual(validateEnquiry(good), { ok: true, errors: {} });
});

test('validateEnquiry explains each missing field', () => {
  const r = validateEnquiry({ name: ' ', email: 'nope', message: 'short' });
  assert.equal(r.ok, false);
  assert.equal(r.errors.name, 'Enter your name');
  assert.equal(r.errors.email, 'Enter an email address like name@example.com');
  assert.equal(r.errors.message, 'Tell me a little about what you need built');
});

test('sendEnquiry posts the right fields to Web3Forms', async () => {
  let call;
  const fake = async (url, init) => { call = { url, init }; return { ok: true, json: async () => ({ success: true }) }; };
  const r = await sendEnquiry({ ...good, botcheck: '' }, 'KEY', fake);
  assert.equal(r.ok, true);
  assert.equal(call.url, 'https://api.web3forms.com/submit');
  assert.equal(call.init.method, 'POST');
  const body = JSON.parse(call.init.body);
  assert.equal(body.access_key, 'KEY');
  assert.equal(body.subject, 'New portfolio enquiry from Ada');
  assert.equal(body.from_name, 'Ada');
  assert.equal(body.email, 'ada@example.com');
  assert.equal(body.message, good.message);
  assert.equal(body.botcheck, '');
});

test('sendEnquiry reports a server error', async () => {
  const r = await sendEnquiry(good, 'KEY', async () => ({ ok: false, status: 500, json: async () => ({ success: false }) }));
  assert.deepEqual(r, { ok: false, message: SEND_FAILED });
});

test('sendEnquiry reports a network error', async () => {
  const r = await sendEnquiry(good, 'KEY', async () => { throw new TypeError('Failed to fetch'); });
  assert.deepEqual(r, { ok: false, message: SEND_FAILED });
});

test('sendEnquiry silently drops bot submissions', async () => {
  let called = false;
  const r = await sendEnquiry({ ...good, botcheck: 'spam' }, 'KEY', async () => { called = true; });
  assert.equal(r.ok, true);
  assert.equal(called, false);
});

test('sendEnquiry refuses when no key is configured', async () => {
  const r = await sendEnquiry(good, '', async () => { throw new Error('should not call'); });
  assert.equal(r.ok, false);
});

test('sendEnquiry gives up when the service never answers', async () => {
  const hang = (url, init) => new Promise((_, reject) => init.signal?.addEventListener('abort', () => reject(new Error('aborted'))));
  const r = await sendEnquiry(good, 'KEY', hang, 20);
  assert.deepEqual(r, { ok: false, message: SEND_FAILED });
});
