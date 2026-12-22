import { loadContent, fetchSnapshotContent } from './lib/content.js';
import { fetchLiveContent } from './supabase.js';
import { cardHtml, skeletonCards } from './lib/render.js';
import { applySettings } from './lib/page.js';
import { initContactForm } from './contact-form.js';

const rail = document.getElementById('rail');
const empty = document.querySelector('.empty');
const buttons = [...document.querySelectorAll('.rail-ctl button')];
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');

document.querySelector('.year').textContent = new Date().getFullYear();
rail.innerHTML = skeletonCards(3);
// Wire the form first, so it works even while projects are still loading.
initContactForm(document.getElementById('enquiry'));

function updateButtons() {
  const max = rail.scrollWidth - rail.clientWidth - 2;
  buttons[0].disabled = rail.scrollLeft <= 2;
  buttons[1].disabled = rail.scrollLeft >= max;
}

function scrollByCard(dir) {
  const card = rail.querySelector('.card');
  const step = card ? card.getBoundingClientRect().width + parseFloat(getComputedStyle(rail).columnGap || 0) : rail.clientWidth * 0.8;
  rail.scrollBy({ left: dir * step, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
}

buttons.forEach((b) => b.addEventListener('click', () => scrollByCard(Number(b.dataset.dir))));
rail.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') { e.preventDefault(); scrollByCard(1); }
  if (e.key === 'ArrowLeft') { e.preventDefault(); scrollByCard(-1); }
});
rail.addEventListener('scroll', updateButtons, { passive: true });
addEventListener('resize', updateButtons);

const content = await loadContent({ fetchLive: fetchLiveContent, fetchSnapshot: fetchSnapshotContent })
  .catch((err) => {
    console.error('No content available', err);
    return { settings: {}, projects: [] };
  });

applySettings(content.settings);

rail.removeAttribute('aria-busy');
if (content.projects.length) {
  rail.innerHTML = content.projects.map(cardHtml).join('');
} else {
  rail.innerHTML = '';
  rail.hidden = true;
  document.querySelector('.rail-ctl').hidden = true;
  empty.hidden = false;
}
updateButtons();

