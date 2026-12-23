import { $, setMsg, confirmDelete, ICON_UP, ICON_DOWN } from './ui.js';
import { esc } from '../lib/esc.js';
import { mapDbError } from '../lib/errors.js';
import { SUPABASE_URL } from '../config.js';
import { publicFileUrl } from '../lib/rest.js';
import { compressToWebp, screenshotPath } from '../lib/image.js';
import { swapOrder, nextSortOrder } from '../lib/admin-helpers.js';

let sb;
let project = null;
let shots = [];

const bucket = () => sb.storage.from('screenshots');
const msg = () => $('.upload-msg');

export function initScreenshots(client) {
  sb = client;
  const input = $('#shot-input');
  input.addEventListener('change', () => { upload([...input.files]); input.value = ''; });
  const drop = $('.drop');
  drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', () => drop.classList.remove('over'));
  drop.addEventListener('drop', (e) => {
    e.preventDefault();
    drop.classList.remove('over');
    upload([...e.dataTransfer.files]);
  });
  $('.shot-list').addEventListener('click', onListClick);
  $('.shot-list').addEventListener('change', onAltChange);
}

/** Show the screenshots of a saved project (or the "save first" note for a new one). */
export async function loadScreenshots(p) {
  project = p;
  $('.needs-save').hidden = Boolean(p);
  $('.drop').hidden = !p;
  setMsg(msg(), '');
  shots = [];
  if (!p) { $('.shot-list').innerHTML = ''; return; }
  const { data, error } = await sb.from('project_screenshots').select('*').eq('project_id', p.id).order('sort_order');
  if (error) return setMsg(msg(), mapDbError(error), 'bad');
  shots = data;
  render();
}

/** Delete every stored file for a project (used before deleting the project). */
export async function removeAllFiles(projectId) {
  const folder = `projects/${projectId}`;
  const { data, error } = await bucket().list(folder, { limit: 1000 });
  if (error) throw error;
  if (!data.length) return;
  const { error: rmError } = await bucket().remove(data.map((f) => `${folder}/${f.name}`));
  if (rmError) throw rmError;
}

function render() {
  $('.shot-list').innerHTML = shots.map((s, i) => `<li class="srow" data-id="${esc(s.id)}">
    <img src="${esc(publicFileUrl(SUPABASE_URL, s.path))}" alt="">
    <div class="alt-field">
      <label for="alt-${esc(s.id)}">Description for screen readers</label>
      <input id="alt-${esc(s.id)}" value="${esc(s.alt)}" placeholder="e.g. Menu page on a phone">
    </div>
    <div class="prow-actions">
      ${i === 0 ? '<span class="card-badge">Card image</span>' : ''}
      <button type="button" class="icon-btn" data-act="up" aria-label="Move screenshot ${i + 1} up" ${i === 0 ? 'disabled' : ''}>${ICON_UP}</button>
      <button type="button" class="icon-btn" data-act="down" aria-label="Move screenshot ${i + 1} down" ${i === shots.length - 1 ? 'disabled' : ''}>${ICON_DOWN}</button>
      <button type="button" class="text-btn" data-act="delete">Delete</button>
    </div>
  </li>`).join('');
}

async function upload(files) {
  if (!project || !files.length) return;
  const images = files.filter((f) => f.type.startsWith('image/'));
  const skipped = files.length - images.length;
  let order = nextSortOrder(shots);
  let done = 0;
  for (const file of images) {
    setMsg(msg(), `Uploading ${done + 1} of ${images.length}…`);
    try {
      const blob = await compressToWebp(file);
      const path = screenshotPath(project.id);
      const { error: upError } = await bucket().upload(path, blob, { contentType: blob.type, cacheControl: '31536000' });
      if (upError) throw upError;
      const { data, error } = await sb.from('project_screenshots')
        .insert({ project_id: project.id, path, alt: '', sort_order: order++ }).select().single();
      if (error) {
        await bucket().remove([path]);
        throw error;
      }
      shots.push(data);
      done++;
      render();
    } catch (err) {
      setMsg(msg(), `${file.name}: ${err.message?.startsWith('That') ? err.message : mapDbError(err)}`, 'bad');
      return;
    }
  }
  setMsg(msg(), `Uploaded ${done} screenshot${done === 1 ? '' : 's'}.${skipped ? ` Skipped ${skipped} file${skipped === 1 ? '' : 's'} that ${skipped === 1 ? "isn't an image" : "aren't images"}.` : ''} Add a short description to each.`);
}

async function onAltChange(e) {
  const input = e.target.closest('input');
  if (!input) return;
  const id = input.closest('.srow').dataset.id;
  const { error } = await sb.from('project_screenshots').update({ alt: input.value.trim() }).eq('id', id);
  if (error) return setMsg(msg(), mapDbError(error), 'bad');
  shots.find((s) => s.id === id).alt = input.value.trim();
  setMsg(msg(), 'Description saved');
}

async function onListClick(e) {
  const button = e.target.closest('button[data-act]');
  if (!button) return;
  const id = button.closest('.srow').dataset.id;
  const index = shots.findIndex((s) => s.id === id);
  const shot = shots[index];
  if (button.dataset.act === 'delete') {
    if (!(await confirmDelete('Delete this screenshot?'))) return;
    const { error: rmError } = await bucket().remove([shot.path]);
    if (rmError) return setMsg(msg(), mapDbError(rmError), 'bad');
    const { error } = await sb.from('project_screenshots').delete().eq('id', id);
    if (error) return setMsg(msg(), mapDbError(error), 'bad');
    shots.splice(index, 1);
    render();
    return setMsg(msg(), 'Screenshot deleted');
  }
  const updates = swapOrder(shots, index, button.dataset.act === 'up' ? -1 : 1);
  for (const u of updates) {
    const { error } = await sb.from('project_screenshots').update({ sort_order: u.sort_order }).eq('id', u.id);
    if (error) return setMsg(msg(), mapDbError(error), 'bad');
    shots.find((s) => s.id === u.id).sort_order = u.sort_order;
  }
  shots.sort((a, b) => a.sort_order - b.sort_order);
  render();
  $(`.srow[data-id="${CSS.escape(id)}"] [data-act="${button.dataset.act}"]`)?.focus();
}
