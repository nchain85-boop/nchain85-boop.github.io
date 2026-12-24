// The page: words, scrolling, touching, the enquiry and the project list. world.js draws the harbour behind it.
import { FLEET, listFor, safeUrl } from './fleet.js';
import { place, sectionAt } from './route.js';
import { NEEDS, PAINTS, blank, build, check, message } from './brief.js';
import { WORDS, SUMMARY_ZH } from './words.js';
import { loadContent, fetchSnapshotContent } from './lib/content.js';
import { sendEnquiry } from './lib/contact.js';
import { fetchLiveContent } from './supabase.js';
import { WEB3FORMS_KEY } from './config.js';
import { clock } from './day.js';
import { Sound } from './sound.js';
import { visitPage } from './visit-page.js';
import { roomPage } from './room-page.js';
import { ownerPage } from './owner.js';
import { SEASONS } from './season.js';
import { peelPage } from './peel-page.js';
import { strike } from './keys.js';
const $ = (i) => document.getElementById(i), $$ = (s, e = document) => [...e.querySelectorAll(s)], el = (t, a = {}, ...c) => { const e = document.createElement(t); for (const [k, v] of Object.entries(a)) if (v != null && v !== false) e.setAttribute(k, v === true ? '' : v); e.append(...c); return e; };
const Q = new URLSearchParams(location.search), n = FLEET.length, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, small = Q.has('small') || Math.min(innerWidth, innerHeight) < 600, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const store = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private browsing */ } }, del(k) { try { localStorage.removeItem(k); } catch { /* same */ } } };
let shop = null, desk = null, own = null, peel = null, lang = Q.get('lang') === 'zh' || (!Q.has('lang') && store.get('tw-lang') === 'zh') ? 'zh' : 'en', w = null, projects = listFor(), filter = 'all', din = null, told = '';
const HERE = new URL('../', import.meta.url).href, UP = new URL('../', HERE).href; // everything the harbour needs sits beside dist/, wherever the page itself is; the backup list is one folder up
const touch = matchMedia('(pointer: coarse)').matches; if (touch) document.querySelector('.tide').dataset.t = 'swipe';
const t = (k) => WORDS[k][lang === 'zh' ? 1 : 0];

/** Aboard a boat: Night Shift is a shop to walk into, the other six are things to work on. */
const stepOn = (i) => (FLEET[i].id === 'nightshift' ? shop?.enter() : desk?.enter(i)), inside = () => (own?.open ? own : shop?.open ? shop : desk?.open ? desk : null);

// ---- the seven captions
FLEET.forEach((f, i) => { const go = el('button', { type: 'button', class: 'plain need3d', 'data-boat': `${i}:2` }), open = el('a', { class: 'act', href: f.url, target: '_blank', rel: 'noopener' }); open.append(el('span', { 'data-t': 'open' })); go.addEventListener('click', () => stepOn(i)); $('boats').append(el('section', { class: 'sec', id: f.id, 'aria-labelledby': `h-${f.id}` }, el('div', { class: 'hold' }, el('img', { class: 'shot', 'data-src': `${HERE}stills/${f.id}.jpg`, alt: '', width: 900, height: 600 }), el('div', { class: 'board' }, el('h2', { id: `h-${f.id}`, translate: 'no' }, f.title), el('p', { class: 'say', 'data-boat': `${i}:0` }), el('p', { 'data-boat': `${i}:1` }), el('div', { class: 'row' }, open, go))))); });
NEEDS.forEach((k) => $('needs').append(el('label', {}, el('input', { type: 'checkbox', name: 'needs', value: k }), el('span', { 'data-t': k }))));
PAINTS.forEach((p, i) => $('pots').append(el('label', { style: `background:${p[2]}` }, el('input', { type: 'radio', name: 'paint', value: i, 'data-pot': i }))));

function speak() {
  document.documentElement.lang = lang === 'zh' ? 'zh-Hans' : 'en'; document.title = t('title'); $$('[data-t]').forEach((e) => { e.textContent = t(e.dataset.t); }); $$('[data-t-label]').forEach((e) => e.setAttribute('aria-label', t(e.dataset.tLabel))); $$('[data-boat]').forEach((e) => { const [i, j] = e.dataset.boat.split(':'); e.textContent = FLEET[i][lang][j]; }); $$('[data-pot]').forEach((e) => e.setAttribute('aria-label', PAINTS[e.dataset.pot][lang === 'zh' ? 1 : 0])); $$('#boats .act').forEach((a, i) => a.setAttribute('aria-label', `${t('open')}: ${FLEET[i].title} (${t('newtab')})`)); $('lang').textContent = lang === 'zh' ? 'English' : '中文'; hearing(); $('lang').lang = lang === 'zh' ? 'en' : 'zh-Hans'; list(); step(); shop?.words(); desk?.words(); own?.words(); peel?.words(); if (Object.keys(shown).length) errors(shown); measure();
}
$('lang').addEventListener('click', () => { lang = lang === 'zh' ? 'en' : 'zh'; store.set('tw-lang', lang); speak(); });

// ---- everything, as a plain list
const KIND = { shops: 'shops', bookings: 'bookingsC', apps: 'apps', learning: 'learning' };
function list() {
  const kinds = Object.keys(KIND).filter((k) => projects.some((p) => p.category === k)); $('filters').setAttribute('aria-label', t('listH')); $('filters').replaceChildren(...['all', ...kinds].map((k) => { const b = el('button', { type: 'button', 'aria-pressed': String(filter === k) }, t(KIND[k] || 'all')); b.addEventListener('click', () => { filter = k; list(); $('filters').children[['all', ...kinds].indexOf(k)].focus({ preventScroll: true }); measure(); }); return b; }));
  $('list').replaceChildren(...projects.filter((p) => filter === 'all' || p.category === filter).map((p) => { const url = safeUrl(p.live_url); if (!url) return ''; const f = FLEET.find((q) => q.id === p.boat), pic = p.screenshots?.[0]?.url?.replace(/^(?!https?:|\/)/, UP) || (f ? `${HERE}stills/site-${f.slug}.jpg` : p.pic && HERE + p.pic), im = pic ? el('img', { src: pic, alt: '', loading: 'lazy', width: 148, height: 92 }) : el('i', { 'aria-hidden': 'true' }); im.addEventListener('error', () => im.replaceWith(el('i', { 'aria-hidden': 'true' })), { once: true }); return el('li', {}, el('a', { href: url, target: '_blank', rel: 'noopener' }, im, el('b', { translate: 'no' }, p.title), el('span', {}, (lang === 'zh' && SUMMARY_ZH[p.slug]) || p.summary || ''), el('em', {}, KIND[p.category] ? t(KIND[p.category]) : ''))); }));
}

// ---- the enquiry
const KEY = 'tw-boat'; let b = { ...blank(), ...(store.get(KEY) || {}) }, at = 0, shown = {}, sent = false; if (!Array.isArray(b.needs)) b.needs = [];
const F = $('form'), field = (k) => F.elements[k];
function fill() { for (const k of ['name', 'stage', 'about', 'person', 'email']) field(k).value = b[k] || ''; $$('[name=needs]', F).forEach((e) => { e.checked = b.needs.includes(e.value); }); $$('[name=paint]', F).forEach((e) => { e.checked = !!b.painted && +e.value === b.paint; }); }
function errors(e) { shown = e; for (const k of ['needs', 'about', 'person', 'email']) { const p = $(`e-${k}`); p.hidden = !e[k]; p.textContent = e[k] ? t(`e${k[0].toUpperCase()}${k.slice(1)}`) : ''; if (k !== 'needs') field(k).setAttribute('aria-invalid', String(!!e[k])); } }
function step() { $$('[data-step]').forEach((f) => { f.hidden = +f.dataset.step !== at; }); $('back').hidden = at === 0; $('next').dataset.t = at === 2 ? 'send' : 'next'; if (!$('next').disabled) $('next').textContent = t($('next').dataset.t); F.classList.toggle('later', at > 0); F.classList.toggle('done', sent); $('sent').hidden = !sent; }
function read() { b = { ...b, needs: $$('[name=needs]:checked', F).map((e) => e.value) }; for (const k of ['name', 'stage', 'about', 'person', 'email']) b[k] = field(k).value; const p = F.querySelector('[name=paint]:checked'); if (p) { b.paint = +p.value; b.painted = true; } store.set(KEY, b); w?.setMine(build(b)); if (Object.keys(shown).length) { const e = check(b); errors(Object.fromEntries(Object.keys(shown).filter((k) => e[k]).map((k) => [k, 1]))); } }
// With a finger, a new step shows itself first: focusing a box would throw the keyboard over it.
function begin(box) { F.scrollTop = 0; (touch ? box.closest('fieldset').querySelector('legend') : box).focus({ preventScroll: true }); }
// While the keyboard is up, the form sits on top of it.
if (window.visualViewport) {
  const V = visualViewport, fitKeys = () => {
    const a = document.activeElement, box = a && F.contains(a) && a.matches('textarea,input:not([type=checkbox]):not([type=radio])') ? a : null, kb = box && V.scale < 1.05 ? Math.max(0, innerHeight - V.height - V.offsetTop) : 0, up = kb > 120;
    document.body.classList.toggle('typing', up); document.body.style.setProperty('--kb', `${up ? Math.round(kb) : 0}px`); if (up) { const r = box.getBoundingClientRect(), f = F.getBoundingClientRect(); if (r.bottom > f.bottom - 12) F.scrollTop += r.bottom - f.bottom + 12; else if (r.top < f.top + 34) F.scrollTop -= f.top + 34 - r.top; }
  };
  V.addEventListener('resize', fitKeys); V.addEventListener('scroll', fitKeys); F.addEventListener('focusin', fitKeys);
}
F.addEventListener('input', read); F.addEventListener('change', read);
$('back').addEventListener('click', () => { at--; step(); begin($$('[data-step]')[at].querySelector('input')); });
F.addEventListener('submit', async (ev) => {
  ev.preventDefault(); read(); const e = check(b); $('e-send').hidden = true;
  if (at === 0) { if (e.needs) { errors({ needs: 1 }); return; } errors({}); at = 1; if (!b.painted) { b.painted = true; b.paint = 0; fill(); read(); } step(); begin(field('name')); return; }
  if (at === 1) { at = 2; step(); begin(field('about')); return; }
  if (Object.keys(e).length) { if (e.needs) { at = 0; step(); } errors(e); (e.needs ? $$('[name=needs]', F)[0] : field(['about', 'person', 'email'].find((k) => e[k]))).focus({ preventScroll: true }); return; }
  const N = $('next'); if (N.disabled) return; N.disabled = true; $('back').disabled = true; N.textContent = t('sending'); const r = await sendEnquiry({ name: b.person, email: b.email, message: message(b, lang), botcheck: field('botcheck').value }, WEB3FORMS_KEY); N.disabled = $('back').disabled = false;
  if (!r.ok) { step(); $('e-send').textContent = t('failed'); $('e-send').hidden = false; $('e-send').scrollIntoView({ block: 'nearest' }); return; }
  sent = true; store.del(KEY); step(); $('sent').focus({ preventScroll: true }); w?.launch(); if (din?.on) din.horn(); if (w && !calm) { sailAt = scrollY; document.body.classList.add('sailing'); }
});
$('again').addEventListener('click', () => { b = blank(); at = 0; sent = false; shown = {}; document.body.classList.remove('sailing'); w?.relay(); fill(); read(); errors({}); step(); $$('[name=needs]', F)[0].focus({ preventScroll: true }); });

// ---- where we are, what time it is there and what it sounds like
function hearing() { const on = !!din?.on; $('sound').setAttribute('aria-pressed', String(on)); $('sound').querySelector('span').textContent = t(on ? 'hush' : 'hear'); }
$('sound').addEventListener('click', () => { try { din ??= new Sound(); din.set(!din.on); } catch { $('hear').hidden = true; } hearing(); }); document.addEventListener('visibilitychange', () => { if (din?.on) { if (document.hidden) din.c.suspend(); else din.c.resume(); } });
function ambient(dt) { const c = clock(w.hour); if (c !== told) { told = c; $('clock').textContent = c; } din?.step(dt, w.mood); }
let sailAt = 0, tops = [], ashore = 1e9; function measure() { const y = scrollY; tops = $$('.sec').map((s) => s.getBoundingClientRect().top + y); ashore = document.querySelector('.ashore').getBoundingClientRect().top + y; }
function follow() { if (peel?.open && scrollY > ashore - innerHeight * .5) peel.leave('away'); if (document.body.classList.contains('sailing') && Math.abs(scrollY - sailAt) > 60) { w?.homeward(); document.body.classList.remove('sailing'); } document.body.classList.toggle('inland', scrollY > ashore - innerHeight * .6); document.body.classList.toggle('building', tops.length > 0 && Math.round(sectionAt(tops, scrollY)) === n + 2 && scrollY <= ashore - innerHeight * .5); if (!w) return; const p = place(sectionAt(tops, scrollY), n); if (calm) p.k = Math.round(p.k); w.at = p; w.want = -.3 + (1.85 + .3) * p.tide; }
function tick(c) { const k = w?.visit?.on && w.visit.s; strike(c, k?.sw ? k : {}); }

/** The four buttons that change the time of year. */
function seasons() { const all = $$('[data-season]'), mark = () => all.forEach((q) => q.setAttribute('aria-pressed', String(q.dataset.season === w.season))); mark(); all.forEach((e) => e.addEventListener('click', () => { w.setSeason(e.dataset.season); mark(); if (din?.on) din.pick(); })); }

async function harbour() {
  const flat = (why) => { if (why) console.warn('Showing pictures instead of 3D:', why); document.body.classList.add('flat'); $$('.shot').forEach((i) => { i.src = i.dataset.src; }); $$('.need3d').forEach((e) => { e.hidden = true; }); document.querySelector('.arrive .lead').after(el('img', { class: 'shot', src: `${HERE}stills/harbour.jpg`, alt: t('harbour'), width: 900, height: 600 }), el('p', { class: 'note', 'data-t': 'flat' }, t('flat'))); w = null; measure(); };
  if (Q.has('flat')) return flat(); if (typeof DecompressionStream === 'undefined') return flat('this browser is too old to unpack the models'); if (!document.createElement('canvas').getContext('webgl2')) return flat('3D graphics (WebGL 2) are switched off or missing in this browser');
  const canvas = $('c'); let W; try { const { World } = await import('./world.js'); W = new World(canvas, { small, base: HERE }); W.calm = calm; if (SEASONS.includes(Q.get('season'))) { W.sw = null; W.setSeason(Q.get('season')); } follow(); await W.first(); } catch (e) { console.warn(e); return flat(String(e?.message || e).slice(0, 200)); } w = window.harbour = W; w.onkey = tick; w.onknock = () => { const m = w.life.people.find((q) => q.o.does === 'hammer'); if (din?.on && m?.g.visible) din.knock(); }; w.setMine(build(b));
  const say = (k, ...a) => din?.on && din[k](...a); w.onmeow = (k) => say('meow', k); w.onsplash = () => say('slap'); w.onhail = (i) => say('toot', [1, .84, 1.12, .75, 1.26, .94, 1.06][i]); w.onhome = () => document.body.classList.remove('sailing');
  const seen = new Set(store.get('tw-found') || []); let gone; w.onfind = (k) => { const fresh = !seen.has(k); seen.add(k); store.set('tw-found', [...seen]); if (!fresh && k === 'fish') return; const p = $('found'); p.textContent = `${t(k === 'tin' ? 'tinF' : k)} ${t('secret')} ${Math.min(3, seen.size)}/3`; p.hidden = false; clearTimeout(gone); gone = setTimeout(() => { p.hidden = true; }, 5200); };
  const bay = FLEET.findIndex((f) => f.id === 'nightshift'); seasons(); own = ownerPage({ w, t, lang: () => lang, sound: say, tick }); peel = peelPage({ w, t, lang: () => lang, gone: follow }); $('made').addEventListener('click', () => peel.enter($('made'))); $('made2').addEventListener('click', () => { document.querySelector('.fleet').scrollIntoView({ behavior: 'instant' }); measure(); follow(); w.jump = true; peel.enter($('made')); }); shop = visitPage({ owner: own, w, el, t, lang: () => lang, sound: say, boat: bay, url: FLEET[bay].url, from: () => document.querySelector('#nightshift .plain'), clock: () => clock(w.hour) }); desk = roomPage({ owner: own, w, el, t, lang: () => lang, sound: say });
  const fit = () => w.size(canvas.clientWidth, canvas.clientHeight, Math.min(devicePixelRatio, small ? 1.75 : 1.5)); fit(); follow(); w.tide = w.want; w.jump = true; let cw = innerWidth; addEventListener('resize', () => { if (small && innerWidth === cw) return; cw = innerWidth; fit(); });
  canvas.addEventListener('webglcontextlost', (e) => e.preventDefault()); canvas.addEventListener('webglcontextrestored', () => location.reload());
  let d = null; canvas.addEventListener('pointerdown', (e) => { d = { x: e.clientX, y: e.clientY, l: w.wlook[0], far: 0 }; if (e.pointerType === 'mouse') canvas.setPointerCapture(e.pointerId); if (peel.open) peel.drag.down(e.clientX); });
  canvas.addEventListener('pointermove', (e) => { if (peel.open) { if (d) peel.drag.move(e.clientX); else canvas.style.cursor = 'ew-resize'; return; } if (!d) { if (e.pointerType === 'mouse') canvas.style.cursor = w.pick(e.clientX, e.clientY) ? 'pointer' : ''; return; } if (inside()) { const x = e.clientX - d.x, y = e.clientY - d.y; d.far += Math.abs(x) + Math.abs(y); d.x = e.clientX; d.y = e.clientY; (own.open ? w.stand : w.visit).turn(-x / innerWidth * (innerWidth < 760 ? 1.9 : 2.6), y / innerHeight * 1.1); return; } const x = e.clientX - d.x; d.far = Math.max(d.far, Math.abs(x)); if (d.far > 6) w.wlook[0] = clamp(d.l - x / innerWidth * 1.7, -1, 1); });
  canvas.addEventListener('pointerup', (e) => { const was = d; d = null; if (peel.open) { peel.drag.up(); return; } if (!was || was.far > (inside() ? 10 : 6)) return; if (inside()) { inside().tap(e.clientX, e.clientY); return; } if (w.sailK > .1) return; const h = w.pick(e.clientX, e.clientY); if (!h) { if (!calm && w.ripple(e.clientX, e.clientY) && din?.on) din.slap(); return; } if (h.who === 'cat') { w.life.pet(); return; } if (h.who === 'mine') { $('yours').scrollIntoView(); return; } const here = Math.round(w.at.from + w.at.k) - 2; if (here === h.who || (h.who === 0 && here < 0 && h.cargo)) { if (FLEET[h.who].id !== 'nightshift' || !(h.p?.y > 3.75)) stepOn(h.who); else w.nudge(h.who); } else $(FLEET[h.who].id).scrollIntoView(); }); canvas.addEventListener('pointercancel', () => { d = null; peel.drag.up(); });
  if (Q.has('hold')) { w.hold = true; await w.rest(); w.step(.016); ambient(0); w.draw(); document.body.classList.add('on'); w.set = 1; return; }
  if (scrollY < innerHeight * .5 && !calm) w.intro = 0; w.step(.016); w.draw(); document.body.classList.add('on'); w.rest(); let p = 0, slow = 0, k = 0, on = 0; const f = (now) => { requestAnimationFrame(f); if (document.hidden || scrollY > ashore + 4) { p = 0; return; } const dt = p ? (now - p) / 1000 : .016; p = now; on += Math.min(dt, .05); if (calm) { w.step(0); } else w.step(Math.min(dt, .05)); ambient(Math.min(dt, .05)); w.draw(); if (on > 1.5 && dt < .4) { slow += dt; if (++k === 40) { if (slow / k > .030 && w.scale > .5) { w.scale *= .82; fit(); } slow = k = 0; } } }; requestAnimationFrame(f);
}
addEventListener('scroll', () => { follow(); }, { passive: true }); addEventListener('resize', () => { measure(); follow(); }); addEventListener('pageshow', (e) => { if (e.persisted) { measure(); follow(); if (w) w.jump = true; } });
const MOVED = { '#work': 'projects', '#contact': 'yours' }; if (MOVED[location.hash]) location.replace(`#${MOVED[location.hash]}`); // links to the earlier portfolio
fill(); speak(); errors({}); document.fonts?.ready.then(measure); harbour();
loadContent({ fetchLive: fetchLiveContent, fetchSnapshot: () => fetchSnapshotContent((u) => fetch(UP + u)) }).then((c) => { if (c.projects?.length) { projects = listFor(c.projects); list(); measure(); } }).catch((e) => console.warn('Project list from the built-in copy', e?.message));
