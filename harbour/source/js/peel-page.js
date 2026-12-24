// How it was made: a line to drag across the harbour. Left of it is the finished picture, then bare clay, then the lines of the models.
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export function peelPage({ w, t, lang, gone }) {
  const $ = (i) => document.getElementById(i), box = $('peel'), html = document.documentElement, bar = $('pl-bar'); let open = false, x = 1, to = 1, last = 0, back = null, told = 0, held = null;
  function show() {
    const x1 = w.peel(x), W = innerWidth, put = (id, a, b) => { const e = $(id), room = (Math.min(1, b) - Math.max(0, a)) * W; e.style.opacity = room > e.offsetWidth + 14 ? 1 : 0; e.style.transform = `translateX(${(clamp(a, 0, 1) + Math.min(1, b)) / 2 * W}px) translateX(-50%)`; };
    bar.style.transform = `translateX(${x * W}px)`; bar.style.setProperty('--in', `${Math.max(0, 30 - x * W) - Math.max(0, 30 - (1 - x) * W)}px`); $('pl-two').style.transform = `translateX(${Math.min(1.1, x1) * W}px)`; put('pl-a', 0, x); put('pl-b', x, x1); put('pl-c', x1, 1); bar.setAttribute('aria-valuenow', String(Math.round(x * 100))); bar.setAttribute('aria-valuetext', x > .97 ? t('peelA') : x < .03 ? t('peelC') : `${Math.round(x * 100)}% ${t('peelA').toLowerCase()}`);
  }
  function run(now) {
    if (!open && x >= .999) { w.peel(1); box.hidden = true; html.classList.remove('peel'); if (back && [box, document.body].some((e) => e === document.activeElement || (e === box && e.contains(document.activeElement)))) back.focus({ preventScroll: true }); back = null; gone(); return; } const dt = Math.min(.05, (now - last) / 1000); last = now; x = w.calm || held != null ? to : x + (to - x) * (1 - Math.exp(-dt * (open ? 5 : 7))); if (Math.abs(x - to) < .0015) x = to; show();
    if (now - told > 700) { told = now; $('pl-n').textContent = t('peelN').replace('#', Math.round(w.tris).toLocaleString(lang() === 'zh' ? 'zh-CN' : 'en-GB')); } requestAnimationFrame(run);
  }
  function enter(from) { if (open) return; const fresh = box.hidden; open = true; back = from; to = .42; html.classList.add('peel'); box.hidden = false; $('pl-say').textContent = t('peelSay'); history.pushState({ peel: 1 }, ''); $('pl-back').focus({ preventScroll: true }); if (fresh) { x = w.calm ? to : 1; last = performance.now(); requestAnimationFrame(run); } }
  function leave(fromHistory) { if (!open) return; open = false; held = null; to = 1; if (!fromHistory && history.state?.peel) history.back(); if (fromHistory === 'away') back = null; }
  /** A finger or a mouse, on the line itself or anywhere on the harbour. */
  const drag = { down: (px) => { held = px / innerWidth - x; }, move: (px) => { if (held != null) to = clamp(px / innerWidth - held, 0, 1); }, up: () => { held = null; } };
  bar.addEventListener('pointerdown', (e) => { bar.setPointerCapture(e.pointerId); drag.down(e.clientX); }); bar.addEventListener('pointermove', (e) => drag.move(e.clientX)); for (const n of ['pointerup', 'pointercancel']) bar.addEventListener(n, drag.up);
  bar.addEventListener('keydown', (e) => { const d = { ArrowLeft: -.05, ArrowDown: -.05, ArrowRight: .05, ArrowUp: .05, PageDown: -.2, PageUp: .2 }[e.key]; if (d) to = clamp(to + d, 0, 1); else if (e.key === 'Home') to = 0; else if (e.key === 'End') to = 1; else return; e.preventDefault(); });
  $('pl-back').addEventListener('click', () => leave()); addEventListener('popstate', () => leave(true)); addEventListener('keydown', (e) => { if (open && e.key === 'Escape') leave(); });
  return { enter, leave, drag, words: () => { if (open) { $('pl-say').textContent = t('peelSay'); told = 0; } }, get open() { return open; } };
}
