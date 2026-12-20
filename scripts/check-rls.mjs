// Checks that someone who is not logged in cannot change anything.
// Run: node scripts/check-rls.mjs   (uses only the public anon key from js/config.js)
import { SUPABASE_URL, SUPABASE_ANON_KEY } from '../js/config.js';

if (SUPABASE_URL.includes('YOUR-PROJECT-REF')) {
  console.error('Fill in SUPABASE_URL and SUPABASE_ANON_KEY in js/config.js first.');
  process.exit(2);
}

// Legacy anon keys are JWTs and also go in Authorization; new publishable keys go in apikey only.
const auth = SUPABASE_ANON_KEY.startsWith('eyJ') ? { Authorization: `Bearer ${SUPABASE_ANON_KEY}` } : {};
const headers = {
  apikey: SUPABASE_ANON_KEY,
  ...auth,
  'Content-Type': 'application/json',
  Prefer: 'return=representation',
};
const rest = (path, init = {}) => fetch(`${SUPABASE_URL}/rest/v1/${path}`, { ...init, headers: { ...headers, ...init.headers } });

// A write is refused if the request fails, or succeeds without touching any row.
async function refusedWrite(res) {
  if (!res.ok) return true;
  const body = await res.json().catch(() => []);
  return Array.isArray(body) && body.length === 0;
}

const checks = [
  ['insert a project', async () => refusedWrite(await rest('projects', {
    method: 'POST', body: JSON.stringify({ slug: 'rls-check', title: 'RLS check', live_url: 'https://example.com' }),
  }))],
  ['edit the site text', async () => refusedWrite(await rest('site_settings?id=eq.1', {
    method: 'PATCH', body: JSON.stringify({ headline: 'RLS check' }),
  }))],
  ['delete projects', async () => refusedWrite(await rest('projects?id=not.is.null', { method: 'DELETE' }))],
  ['read draft projects', async () => {
    const res = await rest('projects?published=eq.false&select=id');
    if (!res.ok) return true;
    return (await res.json()).length === 0;
  }],
  ['upload a screenshot', async () => {
    const res = await fetch(`${SUPABASE_URL}/storage/v1/object/screenshots/rls-check.webp`, {
      method: 'POST',
      headers: { apikey: SUPABASE_ANON_KEY, ...auth, 'Content-Type': 'image/webp' },
      body: new Uint8Array([82, 73, 70, 70]),
    });
    return !res.ok;
  }],
  ['list admins', async () => {
    const res = await rest('admins?select=user_id');
    if (!res.ok) return true;
    return (await res.json()).length === 0;
  }],
];

let refused = 0;
for (const [name, run] of checks) {
  let ok;
  try { ok = await run(); } catch (err) { ok = false; console.error(err); }
  console.log(`${ok ? 'refused ' : 'ALLOWED!'}  ${name}`);
  if (ok) refused += 1;
}
console.log(`${refused}/${checks.length} refused`);
console.log('Note: "read draft projects" only proves something if at least one draft exists.');
process.exit(refused === checks.length ? 0 : 1);
