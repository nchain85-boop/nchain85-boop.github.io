import { loadContent, fetchSnapshotContent } from './lib/content.js';
import { fetchLiveContent } from './supabase.js';
import { embedHtml, paragraphsHtml, placeholderHtml, projectHref, safeUrl } from './lib/render.js';
import { esc } from './lib/esc.js';
import { shown } from './lib/held.js';
import { neighbours } from './lib/neighbours.js';
import { pageTitle, applySettings } from './lib/page.js';

const $ = (sel) => document.querySelector(sel);
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
const coarse = matchMedia('(pointer: coarse)');
$('.year').textContent = new Date().getFullYear();

const slug = new URLSearchParams(location.search).get('p') ?? '';
const content = await loadContent({ fetchLive: fetchLiveContent, fetchSnapshot: fetchSnapshotContent })
  .catch(() => ({ settings: {}, projects: [] }));
applySettings(content.settings);
const { prev, current: project, next } = neighbours(shown(content.projects), slug);
$('.p-loading').remove();

if (!project) {
  $('.p-missing').hidden = false;
  document.title = pageTitle('Project not found');
  document.head.append(Object.assign(document.createElement('meta'), { name: 'robots', content: 'noindex' })); // so search engines drop it
} else {
  render(project);
}

function render(p) {
  document.title = pageTitle(p.title);
  $('.p').hidden = false;
  $('.p-title').textContent = p.title;
  $('.p-summary').textContent = p.summary;
  const live = safeUrl(p.live_url);
  if (live) $('.p-live').href = live; else $('.p-live').remove();
  $('.p-desc').innerHTML = paragraphsHtml(p.description);
  $('.p-media').style.viewTransitionName = `shot-${p.slug}`;

  renderShots(p);
  const embed = embedHtml(p);
  if (embed) {
    $('#panel-live').innerHTML = embed;
    $('.tabs').hidden = false;
    setupTabs();
    setupEmbed($('.embed'));
  } else {
    $('#panel-live').remove();
    $('#screenshots').removeAttribute('role');
    $('#screenshots').removeAttribute('aria-labelledby');
  }

  if (prev && next) {
    for (const [el, target] of [[$('.p-prev'), prev], [$('.p-next'), next]]) {
      el.href = projectHref(target.slug);
      el.querySelector('strong').textContent = target.title;
    }
    $('.p-nav').hidden = false;
  }
}

function renderShots(p) {
  const shots = p.screenshots ?? [];
  const box = $('.shots');
  if (!shots.length) {
    box.innerHTML = `<div class="frame">${placeholderHtml(p.title)}</div><p class="muted">Screenshots coming soon.</p>`;
    return;
  }
  box.innerHTML = shots.map((s, i) =>
    `<button type="button" class="shot" data-i="${i}" aria-label="View screenshot ${i + 1} of ${shots.length} full size">
      <img src="${esc(s.url)}" alt="${esc(s.alt)}" loading="${i ? 'lazy' : 'eager'}" decoding="async">
    </button>`).join('');
  if (shots.length > 1) {
    const ctl = $('.shots-ctl');
    ctl.hidden = false;
    ctl.querySelectorAll('button').forEach((b) => b.addEventListener('click', () =>
      box.scrollBy({ left: Number(b.dataset.dir) * box.clientWidth, behavior: reduceMotion.matches ? 'auto' : 'smooth' })));
  }
  setupViewer(shots);
}

function setupTabs() {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  const select = (tab, focus = false) => {
    for (const t of tabs) {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    }
    if (focus) tab.focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => select(t));
    t.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        select(tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length], true);
      }
    });
  });
  document.querySelectorAll('[data-show="screenshots"]').forEach((a) =>
    a.addEventListener('click', (e) => { e.preventDefault(); select(tabs[1], true); }));
  select(tabs[0]);
}

function setupEmbed(embed) {
  const iframe = embed.querySelector('iframe');
  const shield = embed.querySelector('.embed-shield');
  embed.querySelector('.embed-start').addEventListener('click', () => {
    iframe.src = iframe.dataset.src;
    embed.dataset.state = 'live';
    iframe.focus();
  });
  // On touch screens, cover the live site again once it has scrolled out of view,
  // so swiping the page never gets stuck inside it. One tap removes the cover.
  shield.addEventListener('click', () => { embed.dataset.shield = 'off'; });
  if (coarse.matches && 'IntersectionObserver' in window) {
    const watcher = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting && embed.dataset.state === 'live') embed.dataset.shield = 'on';
    });
    watcher.observe(embed);
  }
}

function setupViewer(shots) {
  const dialog = $('.viewer');
  const img = dialog.querySelector('img');
  const count = dialog.querySelector('.viewer-count');
  let index = 0;
  const show = (i) => {
    index = (i + shots.length) % shots.length;
    img.src = shots[index].url;
    img.alt = shots[index].alt;
    count.textContent = `${index + 1} of ${shots.length}`;
  };
  const multiple = shots.length > 1;
  dialog.querySelector('.viewer-prev').hidden = !multiple;
  dialog.querySelector('.viewer-next').hidden = !multiple;
  document.querySelectorAll('.shot').forEach((b) => b.addEventListener('click', () => {
    show(Number(b.dataset.i));
    dialog.showModal();
  }));
  dialog.querySelector('.viewer-prev').addEventListener('click', () => show(index - 1));
  dialog.querySelector('.viewer-next').addEventListener('click', () => show(index + 1));
  dialog.querySelector('.viewer-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
  dialog.addEventListener('keydown', (e) => {
    if (!multiple) return;
    if (e.key === 'ArrowRight') show(index + 1);
    if (e.key === 'ArrowLeft') show(index - 1);
  });
}
