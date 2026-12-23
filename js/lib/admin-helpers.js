import { slugify } from './slug.js';
import { isCategory } from './categories.js';

/** Rows to update when moving projects[index] one place up (-1) or down (+1). */
export function swapOrder(projects, index, dir) {
  const other = index + dir;
  if (other < 0 || other >= projects.length) return [];
  const a = projects[index];
  const b = projects[other];
  let aOrder = b.sort_order;
  let bOrder = a.sort_order;
  if (aOrder === bOrder) {
    // Ties: give the moved project the earlier/later slot explicitly.
    aOrder = dir < 0 ? b.sort_order : b.sort_order + 1;
    bOrder = dir < 0 ? b.sort_order + 1 : b.sort_order;
  }
  return [{ id: a.id, sort_order: aOrder }, { id: b.id, sort_order: bOrder }];
}

export function nextSortOrder(projects) {
  return projects.reduce((max, p) => Math.max(max, p.sort_order ?? 0), 0) + 1;
}

/** Validate and tidy the project form's values. */
export function projectFromForm(values) {
  const title = String(values.title ?? '').trim();
  const live_url = String(values.live_url ?? '').trim();
  const errors = {};
  if (!title) errors.title = 'Give the project a title';
  if (!/^https:\/\/[^\s/$.?#].[^\s]*$/i.test(live_url)) errors.live_url = 'Enter the full web address, starting with https://';
  const slug = slugify(String(values.slug ?? '').trim() || title);
  if (title && !slug) errors.slug = 'The web address name needs at least one letter or number';
  return {
    ok: Object.keys(errors).length === 0,
    errors,
    value: {
      title,
      slug,
      summary: String(values.summary ?? '').trim(),
      description: String(values.description ?? '').trim(),
      category: isCategory(values.category) ? values.category : '',
      live_url,
      embed_enabled: Boolean(values.embed_enabled),
      published: Boolean(values.published),
    },
  };
}
