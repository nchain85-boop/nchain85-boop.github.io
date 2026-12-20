import { $, onView, setMsg } from './ui.js';
import { mapDbError } from '../lib/errors.js';

const FIELDS = ['display_name', 'headline', 'intro', 'bio', 'contact_email'];

export function initSettings(sb) {
  const form = $('#settings-form');
  const msg = $('#settings-form .form-msg');

  onView('settings', async (arg) => {
    if (arg?.resume) return;
    setMsg(msg, 'Loading…');
    const { data, error } = await sb.from('site_settings').select('*').eq('id', 1).single();
    if (error) return setMsg(msg, mapDbError(error), 'bad');
    for (const f of FIELDS) form[f].value = data[f] ?? '';
    form.skills.value = (data.skills ?? []).join('\n');
    setMsg(msg, '');
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const values = Object.fromEntries(FIELDS.map((f) => [f, form[f].value.trim()]));
    values.skills = form.skills.value.split('\n').map((s) => s.trim()).filter(Boolean);
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    setMsg(msg, 'Saving…');
    const { error } = await sb.from('site_settings').update(values).eq('id', 1).select().single();
    button.disabled = false;
    setMsg(msg, error ? mapDbError(error) : 'Site text saved', error ? 'bad' : '');
  });
}
