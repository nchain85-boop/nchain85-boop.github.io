// The page's side of a visit: the way in and out, the basket, paying, and the receipt.
import { GOODS, SHELF, MOST, money, total } from './aboard.js';
import { INK, PIX } from './sprites.js';
const drawn = {};
export function picture(kind) { if (drawn[kind]) return drawn[kind]; const rows = PIX[kind].split('/'), W = Math.max(...rows.map((r) => r.length)), c = document.createElement('canvas'); c.width = W; c.height = rows.length; const g = c.getContext('2d'); rows.forEach((r, y) => [...r].forEach((p, x) => { if (INK[p]) { g.fillStyle = INK[p]; g.fillRect(x, y, 1, 1); } })); return (drawn[kind] = c.toDataURL()); }
const made = {}, pics = () => { for (const k in GOODS) made[k] ??= Object.assign(new Image(), { src: picture(k) }); return made; };
/** el, t and lang come from the page; sound(name) plays something if sound is on. */
export function visitPage({ w, el, t, lang, sound, boat, url, from, clock, owner }) {
  const $ = (i) => document.getElementById(i), box = $('aboard'), html = document.documentElement; let got = [], paid = false, open = false, off = 0;
  const say = (s) => { $('ab-say').textContent = s; }, name = (k) => GOODS[k][lang() === 'zh' ? 2 : 1];
  function draw() {
    $('ab-slots').replaceChildren(...Array.from({ length: MOST }, (_, i) => { const k = got[i]; return el('li', k ? { class: 'has' } : {}, ...(k ? [el('img', { src: picture(k), alt: name(k) })] : [])); }));
    $('ab-pay').textContent = got.length ? `${t('pay')} ${money(total(got))}` : t('pay'); $('ab-pay').disabled = !got.length; $('ab-bar').hidden = paid; $('ab-slip').hidden = !paid;
    $('ab-goods').replaceChildren(...(paid || got.length >= MOST ? [] : w.visit.items.filter((q, i, a) => !q.gone && a.findIndex((r) => r.kind === q.kind && !r.gone) === i).map((q) => { const b = el('button', { type: 'button' }, `${t('take')}: ${name(q.kind)}, ${money(GOODS[q.kind][0])}`); b.addEventListener('click', () => { take(q); setTimeout(() => ($('ab-goods').querySelector('button') || $('ab-pay')).focus(), 30); }); return el('li', {}, b); })));
    if (paid) { $('ab-lines').replaceChildren(...got.map((k) => el('li', {}, el('span', {}, name(k)), el('span', {}, money(GOODS[k][0]))))); $('ab-total').replaceChildren(el('span', {}, t('sum')), el('span', {}, money(total(got)))); $('ab-paid').textContent = `${t('paid')} ${clock()}`; }
  }
  function take(q) { if (paid || q.gone) return; if (got.length + off >= MOST) { say(t('full')); return; } off++; sound('pick'); w.visit.take(q, () => { off--; if (!open) return; got.push(q.kind); sound('drop'); say(q.kind === 'catfood' && !w.visit.lure ? t('tin') : `${name(q.kind)}, ${money(GOODS[q.kind][0])}`); if (q.kind === 'catfood' && !w.visit.lure) { w.visit.lure = true; sound('meow'); w.onfind?.('tin'); } draw(); }); }
  function pay() { if (!got.length || off) return; paid = true; sound('bell'); draw(); say(''); $('ab-slip').focus({ preventScroll: true }); }
  function tap(x, y) { w.ray.setFromCamera({ x: x / w.w * 2 - 1, y: 1 - y / w.h * 2 }, w.cam); const h = w.visit.pick(w.ray.ray); if (w.pick(x, y)?.who === 'cat' && !h?.item) { w.life.pet(); return; } if (h?.item) take(h.item); else if (h?.bell) { if (got.length) pay(); else { sound('bell'); say(t('empty')); } } else if (h?.lantern) w.visit.b.lv = (w.visit.b.lv || 0) + 2.2; }
  function enter() {
    if (open || !w.aboard(boat)) return false; open = true; got = []; paid = false; off = 0; w.visit.restock(); html.classList.add('aboard'); box.hidden = false; $('ab-open').href = $('ab-open2').href = url; draw(); say(t('aboardHint')); history.pushState({ aboard: boat }, ''); $('ab-back').focus({ preventScroll: true }); return true;
  }
  function leave(fromHistory) { if (!open) return; open = false; owner.drop(); w.visit.leave(); html.classList.remove('aboard'); box.hidden = true; if (!fromHistory && history.state?.aboard != null) history.back(); from()?.focus({ preventScroll: true }); }
  $('ab-back').addEventListener('click', () => leave()); $('ab-pay').addEventListener('click', pay); $('ab-own').addEventListener('click', () => owner.enter(boat, Object.assign(w.visit, { got, pics: pics() }), () => $('ab-own'))); addEventListener('popstate', (e) => { if (e.state?.aboard == null && e.state?.owner == null) leave(true); });
  addEventListener('keydown', (e) => { if (!open) return; if (e.key === 'Escape') leave(); else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') w.visit.turn(e.key === 'ArrowLeft' ? -.35 : .35, 0); });
  return { enter, leave, tap, words: () => { if (open) draw(); }, get open() { return open; }, take: (k) => { const q = w.visit.items.find((i) => i.kind === k && !i.gone); if (q) take(q); }, SHELF };
}
