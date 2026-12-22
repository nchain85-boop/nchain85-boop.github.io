import { SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_JS_URL } from './config.js';
import { fetchPublishedContent } from './lib/rest.js';

export const isConfigured = !SUPABASE_URL.includes('YOUR-PROJECT-REF') && !SUPABASE_ANON_KEY.startsWith('YOUR-');

let clientPromise;
/** The shared Supabase client, loaded on first use. */
export function getClient() {
  if (!isConfigured) return Promise.reject(new Error('Supabase is not configured yet (js/config.js)'));
  clientPromise ??= import(SUPABASE_JS_URL).then(({ createClient }) =>
    createClient(SUPABASE_URL, SUPABASE_ANON_KEY, { auth: { persistSession: true } }));
  return clientPromise;
}

/** Published content straight from Supabase, in the shared content shape. */
export function fetchLiveContent() {
  if (!isConfigured) return Promise.reject(new Error('Supabase is not configured yet (js/config.js)'));
  return fetchPublishedContent({ url: SUPABASE_URL, key: SUPABASE_ANON_KEY });
}
