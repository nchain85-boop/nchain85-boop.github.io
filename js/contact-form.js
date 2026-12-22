import { validateEnquiry, sendEnquiry } from './lib/contact.js';
import { WEB3FORMS_KEY } from './config.js';

/** Wire up the enquiry form: inline errors, sending state, result message. */
export function initContactForm(form) {
  if (!form) return;
  const status = form.querySelector('.form-status');
  const button = form.querySelector('button[type="submit"]');
  const fields = ['name', 'email', 'message'];

  const showErrors = (errors) => {
    for (const f of fields) {
      const input = form.elements[f];
      const msg = errors[f] ?? '';
      document.getElementById(`f-${f}-err`).textContent = msg;
      input.setAttribute('aria-invalid', msg ? 'true' : 'false');
      if (msg) input.setAttribute('aria-describedby', `f-${f}-err`);
      else input.removeAttribute('aria-describedby');
    }
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const values = Object.fromEntries(['name', 'email', 'message', 'botcheck'].map((f) => [f, form.elements[f].value]));
    const check = validateEnquiry(values);
    showErrors(check.errors);
    if (!check.ok) {
      form.elements[fields.find((f) => check.errors[f])].focus();
      return;
    }
    button.disabled = true;
    button.textContent = 'Sending…';
    status.textContent = '';
    delete status.dataset.kind;
    const result = await sendEnquiry(values, WEB3FORMS_KEY);
    button.disabled = false;
    button.textContent = 'Send enquiry';
    status.textContent = result.message;
    status.dataset.kind = result.ok ? 'good' : 'bad';
    status.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    if (result.ok) form.reset();
  });
}
