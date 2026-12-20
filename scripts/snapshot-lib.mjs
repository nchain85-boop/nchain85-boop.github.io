export const imageName = (slug, index) => `${slug}-${index}.webp`;

/** Turn live content into the committed backup copy, plus the list of images to download. */
export function buildSnapshot(live, nameFor, now) {
  const downloads = [];
  const projects = live.projects.map((p) => ({
    ...p,
    screenshots: p.screenshots.map((s, i) => {
      const to = nameFor(p.slug, i);
      downloads.push({ from: s.url, to });
      return { url: `snapshot/img/${to}`, alt: s.alt };
    }),
  }));
  return { source: 'snapshot', generatedAt: now.toISOString(), settings: live.settings, projects, downloads };
}
