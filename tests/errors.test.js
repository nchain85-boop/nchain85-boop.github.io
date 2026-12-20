import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mapDbError } from '../js/lib/errors.js';

test('mapDbError duplicate slug', () => {
  assert.equal(
    mapDbError({ code: '23505', message: 'duplicate key value violates unique constraint "projects_slug_key"' }),
    'That web address name is already used by another project.');
});

test('mapDbError expired jwt', () => {
  const msg = 'Your login has expired. Sign in again; your changes are still in the form.';
  assert.equal(mapDbError({ code: 'PGRST301', message: 'JWT expired' }), msg);
  assert.equal(mapDbError({ message: 'JWT expired' }), msg);
  assert.equal(mapDbError({ status: 401, message: 'Unauthorized' }), msg);
});

test('mapDbError permission denied', () => {
  const msg = "Your account isn't allowed to make changes.";
  assert.equal(mapDbError({ code: '42501', message: 'permission denied for table projects' }), msg);
  assert.equal(mapDbError({ message: 'new row violates row-level security policy for table "projects"' }), msg);
  assert.equal(mapDbError({ statusCode: '403', message: 'new row violates row-level security policy' }), msg);
});

test('mapDbError slug format and https checks', () => {
  assert.match(mapDbError({ code: '23514', message: 'violates check constraint "projects_slug_check"' }), /web address name/);
  assert.match(mapDbError({ code: '23514', message: 'violates check constraint "projects_live_url_check"' }), /https:\/\//);
});

test('mapDbError fallback includes the message', () => {
  assert.equal(mapDbError({ message: 'boom' }), 'Something went wrong saving: boom');
  assert.equal(mapDbError(new Error('Failed to fetch')), 'Something went wrong saving: Failed to fetch');
  assert.equal(mapDbError(null), 'Something went wrong saving: unknown error');
});

test('mapDbError when an update touched no rows', () => {
  assert.equal(
    mapDbError({ code: 'PGRST116', message: 'JSON object requested, multiple (or no) rows returned' }),
    "That item no longer exists, or your account isn't allowed to change it. Reload the page and try again.");
});
