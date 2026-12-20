import { SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_JS_URL } from './config.js';
import { normalizeLive } from './lib/content.js';

export const isConfigured = !SUPABASE_URL.includes('YOUR-PROJECT-REF') && !SUPABASE_ANON_KEY.startsWith('YOUR-');

let clientPromise;
/** The shared Supabase client, loaded on first use. */
export function getClient() {
  if (!isConfigured) return Promise.reject(new Error('Supabase is not configured yet (js/config.js)'));
  clientPromise ??= import(SUPABASE_JS_URL).then(({ createClient }) =>
    createClient(SUPABASE_URL, SUPABASE_ANON_KEY, { auth: { persistSession: true } }));
  return clientPromise;
}

const check = ({ data, error }) => {
  if (error) throw error;
  return data;
};

/** Published content straight from Supabase, in the shared content shape. */
export async function fetchLiveContent() {
  const sb = await getClient();
  const [settings, projects, shots] = await Promise.all([
    sb.from('site_settings').select('*').eq('id', 1).maybeSingle().then(check),
    sb.from('projects').select('id,slug,title,summary,description,live_url,embed_enabled,sort_order').eq('published', true).then(check),
    sb.from('project_screenshots').select('project_id,path,alt,sort_order').then(check),
  ]);
  const publicUrlFor = (path) => sb.storage.from('screenshots').getPublicUrl(path).data.publicUrl;
  return normalizeLive({ settings, projects, shots }, publicUrlFor);
}
