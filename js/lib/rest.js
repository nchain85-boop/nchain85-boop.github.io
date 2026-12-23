// Read published content straight from Supabase's REST API with the public key.
// Used by the public pages (no need to load the full Supabase library) and the backup job.
import { normalizeLive } from './content.js';

/** Legacy anon keys are JWTs and also go in Authorization; publishable keys go in apikey only. */
export function restHeaders(key) {
  return key.startsWith('eyJ') ? { apikey: key, Authorization: `Bearer ${key}` } : { apikey: key };
}

const SITE = 'https://nchain85-boop.github.io/';

/** Paths starting "site/" are pictures kept in this repository; everything else is in Supabase storage. */
export function publicFileUrl(url, path) {
  if (path.startsWith('site/')) return SITE + path.slice(5).split('/').map(encodeURIComponent).join('/');
  return `${url}/storage/v1/object/public/screenshots/${path.split('/').map(encodeURIComponent).join('/')}`;
}

export async function fetchPublishedContent({ url, key, fetchImpl = fetch }) {
  const headers = restHeaders(key);
  const get = async (path) => {
    const res = await fetchImpl(`${url}/rest/v1/${path}`, { headers });
    if (!res.ok) throw new Error(`${path.split('?')[0]}: HTTP ${res.status} ${await res.text().catch(() => '')}`);
    return res.json();
  };
  const [settings, projects, shots] = await Promise.all([
    get('site_settings?id=eq.1&select=*'),
    get('projects?published=eq.true&select=id,slug,title,summary,description,category,live_url,embed_enabled,sort_order'),
    get('project_screenshots?select=project_id,path,alt,sort_order'),
  ]);
  return normalizeLive({ settings: settings[0], projects, shots }, (path) => publicFileUrl(url, path));
}
