import { getClient, isConfigured } from '../supabase.js';
import { $, $$, showView, setMsg, currentView } from './ui.js';
import { initProjects } from './projects.js';
import { initSettings } from './settings.js';

$$('h1').forEach((h) => h.setAttribute('tabindex', '-1'));

if (!isConfigured) {
  $('#not-configured').hidden = false;
} else {
  start();
}

async function start() {
  const sb = await getClient();
  let signedIn = false;
  let resume = null; // the view to return to after signing in again

  const enter = () => {
    if (signedIn) return;
    signedIn = true;
    $('.admin-nav').hidden = false;
    if (resume) showView(resume, { resume: true });
    else showView('projects');
    resume = null;
  };
  const leave = () => {
    const was = currentView();
    if (signedIn && (was === 'edit' || was === 'settings')) resume = was;
    signedIn = false;
    $('.admin-nav').hidden = true;
    showView('login');
  };

  initProjects(sb);
  initSettings(sb);

  $$('[data-view]').forEach((b) => b.addEventListener('click', () => showView(b.dataset.view)));

  $('.pw-toggle').addEventListener('click', (e) => {
    const input = $('#login-password');
    const show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    e.currentTarget.textContent = show ? 'Hide' : 'Show';
    e.currentTarget.setAttribute('aria-pressed', String(show));
  });

  $('#login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const msg = $('#login-form .form-msg');
    const button = $('#login-form button');
    button.disabled = true;
    setMsg(msg, 'Signing in…');
    const { error } = await sb.auth.signInWithPassword({
      email: $('#login-email').value.trim(),
      password: $('#login-password').value,
    });
    button.disabled = false;
    if (error) {
      setMsg(msg, /invalid/i.test(error.message) ? "That email and password don't match." : `Sign-in failed: ${error.message}`, 'bad');
      return;
    }
    setMsg(msg, '');
    $('#login-password').value = '';
    $('#login-password').type = 'password';
    $('.pw-toggle').textContent = 'Show';
    $('.pw-toggle').setAttribute('aria-pressed', 'false');
  });

  $('#sign-out').addEventListener('click', async () => {
    signedIn = false; // a deliberate sign-out doesn't resume the open form
    await sb.auth.signOut();
    leave();
  });

  sb.auth.onAuthStateChange((event, session) => {
    // Supabase calls back inside its own lock: defer our work.
    setTimeout(() => (session ? enter() : leave()), 0);
  });
  const { data } = await sb.auth.getSession();
  if (data.session) enter(); else leave();
}
