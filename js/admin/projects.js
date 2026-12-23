import { $, onView, showView, setMsg, confirmDelete, ICON_UP, ICON_DOWN } from './ui.js';
import { esc } from '../lib/esc.js';
import { slugify } from '../lib/slug.js';
import { CATEGORIES } from '../lib/categories.js';
import { SUPABASE_URL } from '../config.js';
import { publicFileUrl } from '../lib/rest.js';
import { placeholderHtml } from '../lib/render.js';
import { mapDbError } from '../lib/errors.js';
import { swapOrder, nextSortOrder, projectFromForm } from '../lib/admin-helpers.js';
import { initScreenshots, loadScreenshots, removeAllFiles } from './screenshots.js';

let sb;
let projects = [];      // current list, in display order
let editing = null;     // project being edited (null = new)
let slugTouched = false;
let dirty = false;       // unsaved changes in the project form

const form = () => $('#project-form');
const publicUrl = (path) => publicFileUrl(SUPABASE_URL, path);

export function initProjects(client) {
  sb = client;
  form().category.append(...CATEGORIES.map((c) => new Option(c.label, c.id)));
  initScreenshots(client);
  onView('projects', loadList);
  onView('edit', (arg) => { if (!arg?.resume) openEditor(arg); });

  $('#new-project').addEventListener('click', () => showView('edit', null));
  $('#project-list').addEventListener('click', onListClick);

  const f = form();
  f.addEventListener('input', () => { dirty = true; });
  f.addEventListener('change', () => { dirty = true; });
  addEventListener('beforeunload', (e) => { if (dirty && !$('#view-edit').hidden) e.preventDefault(); });
  // Leaving the editor with unsaved changes asks first.
  document.addEventListener('click', async (e) => {
    const nav = e.target.closest('[data-view]');
    if (!nav || $('#view-edit').hidden || !dirty || nav.dataset.view === 'edit') return;
    e.stopImmediatePropagation();
    if (await confirmDelete('Leave without saving? Your changes to this project will be lost.', 'Leave')) {
      dirty = false;
      showView(nav.dataset.view);
    }
  }, true);
  f.title.addEventListener('input', () => {
    if (!slugTouched) f.slug.value = slugify(f.title.value);
    updateSlugPreview();
  });
  f.slug.addEventListener('input', () => { slugTouched = true; updateSlugPreview(); });
  f.addEventListener('submit', onSave);
  $('#delete-project').addEventListener('click', () => editing && deleteProject(editing));
  $('#refresh-preview').addEventListener('click', loadPreview);
}

async function loadList() {
  const list = $('#project-list');
  list.innerHTML = '<li class="muted">Loading…</li>';
  const [{ data, error }, shots] = await Promise.all([
    sb.from('projects').select('*').order('sort_order').order('created_at'),
    sb.from('project_screenshots').select('project_id,path,sort_order').order('sort_order'),
  ]);
  if (error) {
    list.innerHTML = `<li class="form-msg bad">${esc(mapDbError(error))}</li>`;
    return;
  }
  projects = data;
  const firstShot = new Map();
  for (const s of shots.data ?? []) if (!firstShot.has(s.project_id)) firstShot.set(s.project_id, s.path);
  $('.empty-list').hidden = projects.length > 0;
  list.innerHTML = projects.map((p, i) => {
    const thumb = firstShot.get(p.id);
    return `<li class="prow" data-id="${esc(p.id)}">
      ${thumb ? `<img src="${esc(publicUrl(thumb))}" alt="">` : placeholderHtml(p.title)}
      <div>
        <span class="prow-title">${esc(p.title)}</span>
        <span class="badge ${p.published ? 'live' : ''}">${p.published ? 'Published' : 'Draft'}</span>
        <div class="help">${esc(p.summary)}</div>
      </div>
      <div class="prow-actions">
        <button type="button" class="icon-btn" data-act="up" aria-label="Move ${esc(p.title)} up" ${i === 0 ? 'disabled' : ''}>${ICON_UP}</button>
        <button type="button" class="icon-btn" data-act="down" aria-label="Move ${esc(p.title)} down" ${i === projects.length - 1 ? 'disabled' : ''}>${ICON_DOWN}</button>
        <button type="button" class="text-btn" data-act="edit">Edit</button>
        <button type="button" class="text-btn" data-act="delete">Delete</button>
      </div>
    </li>`;
  }).join('');
}

async function onListClick(e) {
  const button = e.target.closest('button[data-act]');
  if (!button) return;
  const id = button.closest('.prow').dataset.id;
  const index = projects.findIndex((p) => p.id === id);
  const project = projects[index];
  const act = button.dataset.act;
  if (act === 'edit') return showView('edit', project);
  if (act === 'delete') return deleteProject(project);
  const updates = swapOrder(projects, index, act === 'up' ? -1 : 1);
  button.disabled = true;
  for (const u of updates) {
    const { error } = await sb.from('projects').update({ sort_order: u.sort_order }).eq('id', u.id);
    if (error) { alertList(mapDbError(error)); break; }
  }
  await loadList();
  $(`.prow[data-id="${CSS.escape(id)}"] [data-act="${act}"]`)?.focus();
}

function alertList(text) {
  const li = document.createElement('li');
  li.className = 'form-msg bad';
  li.textContent = text;
  $('#project-list').prepend(li);
}

function updateSlugPreview() {
  $('.slug-preview').textContent = `project.html?p=${slugify(form().slug.value) || '…'}`;
}

function showErrors(errors) {
  for (const name of ['title', 'slug', 'live_url']) {
    const input = form()[name];
    const msg = errors[name] ?? '';
    $(`#p-${name}-err`).textContent = msg;
    input.setAttribute('aria-invalid', msg ? 'true' : 'false');
  }
}

function openEditor(project) {
  editing = project ?? null;
  const f = form();
  f.reset();
  showErrors({});
  setMsg($('#project-form .form-msg'), '');
  $('#edit-title').textContent = editing ? `Edit ${editing.title}` : 'New project';
  if (editing) {
    f.title.value = editing.title;
    f.slug.value = editing.slug;
    f.summary.value = editing.summary;
    f.description.value = editing.description;
    f.category.value = editing.category ?? '';
    f.live_url.value = editing.live_url;
    f.embed_enabled.checked = editing.embed_enabled;
    f.published.checked = editing.published;
  } else {
    f.embed_enabled.checked = true;
  }
  slugTouched = Boolean(editing);
  dirty = false;
  updateSlugPreview();
  $('#delete-project').hidden = !editing;
  $('#preview-iframe').removeAttribute('src');
  loadScreenshots(editing);
}

function loadPreview() {
  const url = form().live_url.value.trim();
  if (/^https:\/\//i.test(url)) $('#preview-iframe').src = url;
  else setMsg($('#project-form .form-msg'), 'Enter the live site URL first, starting with https://', 'bad');
}

async function onSave(e) {
  e.preventDefault();
  const f = form();
  const msg = $('#project-form .form-msg');
  const check = projectFromForm({
    title: f.title.value, slug: f.slug.value, summary: f.summary.value, description: f.description.value,
    category: f.category.value,
    live_url: f.live_url.value, embed_enabled: f.embed_enabled.checked, published: f.published.checked,
  });
  showErrors(check.errors);
  if (!check.ok) {
    setMsg(msg, 'Fix the highlighted fields, then save again.', 'bad');
    f.querySelector('[aria-invalid="true"]')?.focus();
    return;
  }
  f.slug.value = check.value.slug;
  const button = f.querySelector('button[type="submit"]');
  button.disabled = true;
  setMsg(msg, 'Saving…');
  const query = editing
    ? sb.from('projects').update(check.value).eq('id', editing.id)
    : sb.from('projects').insert({ ...check.value, sort_order: nextSortOrder(projects) });
  const { data, error } = await query.select().single();
  button.disabled = false;
  if (error) return setMsg(msg, mapDbError(error), 'bad');
  const isNew = !editing;
  dirty = false;
  editing = data;
  slugTouched = true;
  $('#edit-title').textContent = `Edit ${data.title}`;
  $('#delete-project').hidden = false;
  setMsg(msg, isNew ? 'Project saved. You can add screenshots now.' : 'Project saved');
  if (isNew) loadScreenshots(editing);
}

async function deleteProject(project) {
  const yes = await confirmDelete(`Delete ${project.title}? This also deletes its screenshots.`);
  if (!yes) return;
  try {
    await removeAllFiles(project.id);
  } catch (err) {
    return alertOrMsg(mapDbError(err));
  }
  const { error } = await sb.from('projects').delete().eq('id', project.id);
  if (error) return alertOrMsg(mapDbError(error));
  showView('projects');
}

function alertOrMsg(text) {
  if (!$('#view-edit').hidden) setMsg($('#project-form .form-msg'), text, 'bad');
  else alertList(text);
}

