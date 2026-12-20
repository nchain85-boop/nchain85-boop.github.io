/** The project with this slug plus the ones before and after it (wrapping round). */
export function neighbours(projects, slug) {
  const i = projects.findIndex((p) => p.slug === slug);
  if (i === -1) return { prev: null, current: null, next: null };
  if (projects.length === 1) return { prev: null, current: projects[0], next: null };
  const n = projects.length;
  return { prev: projects[(i - 1 + n) % n], current: projects[i], next: projects[(i + 1) % n] };
}
