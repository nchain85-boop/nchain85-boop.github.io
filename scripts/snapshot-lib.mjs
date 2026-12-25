import { shown } from '../js/lib/held.js';

export const imageName = (slug, index) => `${slug}-${index}.webp`;

/** Turn live content into the committed backup copy, plus the list of images to download. */
export function buildSnapshot(live, nameFor, now) {
  const downloads = [];
  const projects = shown(live.projects).map((p) => ({
    ...p,
    screenshots: p.screenshots.map((s, i) => {
      const to = nameFor(p.slug, i);
      downloads.push({ from: s.url, to });
      return { url: `snapshot/img/${to}`, alt: s.alt };
    }),
  }));
  return { source: 'snapshot', generatedAt: now.toISOString(), settings: live.settings, projects, downloads };
}

export const SITE_URL = 'https://nchain85-boop.github.io/';

/** sitemap.xml for the home page and every published project. */
export function buildSitemap(projects, base = SITE_URL) {
  const urls = [base, ...projects.map((p) => `${base}project.html?p=${encodeURIComponent(p.slug)}`)];
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `  <url><loc>${esc(u)}</loc></url>`).join('\n')}\n</urlset>\n`;
}
