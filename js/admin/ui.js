// Small shared helpers for the admin views.
export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const listeners = new Map();
/** Register a function to run whenever a view is shown. */
export function onView(name, fn) { listeners.set(name, fn); }

let current = null;
export const currentView = () => current;

export function showView(name, arg) {
  current = name;
  for (const v of $$('.view')) v.hidden = v.id !== `view-${name}`;
  for (const b of $$('.admin-nav [data-view]')) {
    if (b.dataset.view === name || (name === 'edit' && b.dataset.view === 'projects')) b.setAttribute('aria-current', 'page');
    else b.removeAttribute('aria-current');
  }
  scrollTo(0, 0);
  listeners.get(name)?.(arg);
  $(`#view-${name} h1`)?.focus?.({ preventScroll: true });
}

/** Show a message under a form. kind: 'good' | 'bad' | '' */
export function setMsg(el, text, kind = '') {
  el.textContent = text;
  el.classList.toggle('bad', kind === 'bad');
}

/** In-page confirmation dialog. Resolves true if the person pressed Delete. */
export function confirmDelete(text, yesLabel = 'Delete') {
  const dialog = $('#confirm');
  $('#confirm-text').textContent = text;
  dialog.querySelector('button[value="yes"]').textContent = yesLabel;
  return new Promise((resolve) => {
    const done = (answer) => {
      dialog.close();
      dialog.removeEventListener('click', onClick);
      dialog.removeEventListener('cancel', onCancel);
      resolve(answer);
    };
    const onClick = (e) => {
      const v = e.target.closest('button')?.value;
      if (v) done(v === 'yes');
    };
    const onCancel = (e) => { e.preventDefault(); done(false); };
    dialog.addEventListener('click', onClick);
    dialog.addEventListener('cancel', onCancel);
    dialog.showModal();
    dialog.querySelector('button[value="no"]').focus();
  });
}

export const ICON_UP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7"/></svg>';
export const ICON_DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg>';
