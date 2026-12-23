// The types shown as filters on the home page and in the admin form, in display order.
// Names are stored against each project, so change a label freely but keep its id.
export const CATEGORIES = [
  { id: 'shops', label: 'Shops' },
  { id: 'bookings', label: 'Bookings' },
  { id: 'local', label: 'Local businesses' },
  { id: 'apps', label: 'Apps' },
  { id: 'learning', label: 'Games and learning' },
];

export const PAGE_SIZE = 9;

export const isCategory = (id) => CATEGORIES.some((c) => c.id === id);

/** Filters worth showing: "All", then each type that has a project. Empty when there is nothing to choose between. */
export function filtersFor(projects) {
  const used = CATEGORIES
    .map((c) => ({ ...c, count: projects.filter((p) => p.category === c.id).length }))
    .filter((c) => c.count);
  return used.length > 1 ? [{ id: 'all', label: 'All', count: projects.length }, ...used] : [];
}

/** The projects to draw for a filter, and how many are held back behind "Show all". */
export function visibleProjects(projects, filter, expanded) {
  const matching = isCategory(filter) ? projects.filter((p) => p.category === filter) : projects;
  const cut = !expanded && !isCategory(filter) && matching.length > PAGE_SIZE;
  return { shown: cut ? matching.slice(0, PAGE_SIZE) : matching, total: matching.length, hidden: cut ? matching.length - PAGE_SIZE : 0 };
}
