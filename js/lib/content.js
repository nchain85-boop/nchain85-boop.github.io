// Content shape shared by live data, the snapshot and every renderer:
// { source, generatedAt, settings: { display_name, headline, intro, bio, skills, contact_email },
//   projects: [{ slug, title, summary, description, category, live_url, embed_enabled, screenshots: [{ url, alt }] }] }

export const LIVE_TIMEOUT_MS = 4000;

const bySortOrder = (a, b) => (a.sort_order ?? 0) - (b.sort_order ?? 0);

/** Reject with Error('timeout') if the promise has not settled within ms. */
export function withTimeout(promise, ms) {
  let timer;
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error('timeout')), ms);
  });
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
}

function normalizeSettings(row) {
  const s = row ?? {};
  return {
    display_name: s.display_name ?? '',
    headline: s.headline ?? '',
    intro: s.intro ?? '',
    bio: s.bio ?? '',
    skills: Array.isArray(s.skills) ? s.skills : [],
    contact_email: s.contact_email ?? '',
  };
}

/** Turn raw Supabase rows into the shared content shape. */
export function normalizeLive({ settings, projects, shots }, publicUrlFor) {
  const shotsByProject = new Map();
  for (const shot of [...(shots ?? [])].sort(bySortOrder)) {
    if (!shotsByProject.has(shot.project_id)) shotsByProject.set(shot.project_id, []);
    shotsByProject.get(shot.project_id).push({ url: publicUrlFor(shot.path), alt: shot.alt ?? '' });
  }
  return {
    source: 'live',
    generatedAt: null,
    settings: normalizeSettings(settings),
    projects: [...(projects ?? [])].sort(bySortOrder).map((p) => ({
      slug: p.slug,
      title: p.title,
      summary: p.summary ?? '',
      description: p.description ?? '',
      category: p.category ?? '',
      live_url: p.live_url,
      embed_enabled: Boolean(p.embed_enabled),
      screenshots: shotsByProject.get(p.id) ?? [],
    })),
  };
}

/** Read the committed backup copy. */
export async function fetchSnapshotContent(fetchImpl = fetch) {
  const res = await fetchImpl('snapshot/data.json');
  if (!res.ok) throw new Error(`snapshot unavailable (${res.status})`);
  const data = await res.json();
  return {
    source: 'snapshot',
    generatedAt: data.generatedAt ?? null,
    settings: normalizeSettings(data.settings),
    projects: Array.isArray(data.projects) ? data.projects : [],
  };
}

/** Live content if it arrives within the timeout, otherwise the backup copy. */
export async function loadContent({ fetchLive, fetchSnapshot, timeoutMs = LIVE_TIMEOUT_MS }) {
  try {
    return await withTimeout(fetchLive(), timeoutMs);
  } catch (err) {
    console.warn('Live content unavailable, using backup copy:', err?.message ?? err);
    return fetchSnapshot();
  }
}
