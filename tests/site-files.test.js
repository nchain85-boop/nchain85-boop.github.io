import test from 'node:test';
import assert from 'node:assert/strict';
import { publicFileUrl } from '../js/lib/rest.js';

test('screenshots kept in the repository use the site address', () => {
  assert.equal(publicFileUrl('https://x.supabase.co', 'site/shots/bozhan-1.webp'), 'https://nchain85-boop.github.io/shots/bozhan-1.webp');
});
test('uploaded screenshots still use Supabase storage', () => {
  assert.equal(publicFileUrl('https://x.supabase.co', 'projects/a/b.webp'), 'https://x.supabase.co/storage/v1/object/public/screenshots/projects/a/b.webp');
});
