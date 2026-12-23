import { loadContent, fetchSnapshotContent } from './lib/content.js';
import { fetchLiveContent } from './supabase.js';
import { cardHtml, skeletonCards } from './lib/render.js';
import { filtersFor, visibleProjects } from './lib/categories.js';
import { applySettings } from './lib/page.js';
import { initContactForm } from './contact-form.js';

const grid = document.getElementById('projects');
const empty = document.querySelector('.empty');
const filters = document.querySelector('.filters');
const count = document.querySelector('.count');
const more = document.querySelector('.more');

document.querySelector('.year').textContent = new Date().getFullYear();
grid.innerHTML = skeletonCards(3);
// Wire the form first, so it works even while projects are still loading.
initContactForm(document.getElementById('enquiry'));

const content = await loadContent({ fetchLive: fetchLiveContent, fetchSnapshot: fetchSnapshotContent })
  .catch((err) => {
    console.error('No content available', err);
    return { settings: {}, projects: [] };
  });

applySettings(content.settings);

grid.removeAttribute('aria-busy');
const projects = content.projects;
const options = filtersFor(projects);
// The chosen type lives in the address, so it can be shared and survives going back from a project.
const params = new URLSearchParams(location.search);
let filter = options.some((o) => o.id === params.get('type')) ? params.get('type') : 'all';
let expanded = params.has('all');

function rememberChoice() {
  const url = new URL(location.href);
  url.search = filter !== 'all' ? `?type=${filter}` : expanded ? '?all' : '';
  history.replaceState(history.state, '', url);
}

function draw() {
  const { shown, total, hidden } = visibleProjects(projects, filter, expanded);
  grid.innerHTML = shown.map(cardHtml).join('');
  for (const b of filters.children) b.setAttribute('aria-pressed', String(b.dataset.type === filter));
  count.textContent = hidden ? `Showing ${shown.length} of ${total}` : `${total} project${total === 1 ? '' : 's'}`;
  more.hidden = !hidden;
  more.textContent = `Show all ${total} projects`;
}

if (projects.length) {
  filters.innerHTML = options.map((o) =>
    `<button type="button" data-type="${o.id}">${o.label} <span aria-hidden="true">${o.count}</span></button>`).join('');
  filters.hidden = !options.length;
  draw();
} else {
  grid.innerHTML = '';
  grid.hidden = true;
  empty.hidden = false;
}

filters.addEventListener('click', (e) => {
  const button = e.target.closest('button');
  if (!button) return;
  filter = button.dataset.type;
  expanded = false;
  rememberChoice();
  draw();
});

more.addEventListener('click', () => {
  const next = grid.children.length;
  expanded = true;
  rememberChoice();
  draw();
  grid.children[next]?.querySelector('h3 a').focus({ preventScroll: true });
});
