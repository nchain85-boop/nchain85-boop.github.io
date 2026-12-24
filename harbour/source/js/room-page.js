// The page's side of the six boats you work on rather than shop in: what there is to choose, what it comes to, and the slip at the end.
import { FLEET } from './fleet.js';
import { CREAMS, TOPS, CAKE, cakePrice, counted, STAFF, HOURS, canCover, coverCost, FURNITURE, WALLS, flatPrice, SHOW, GATES, THEMES, SWITCHES, CASES, LUBE, board, SHAPES, FINISH, TIERS, TEMPS, quote, gbp, yuan, usd } from './rooms-data.js';
const opts = (o, name = (v) => v.n, swatch, small) => Object.entries(o).map(([k, v]) => [k, name(v), swatch?.(v), small?.(v, k)]);
const list = (a, small, swatch) => a.map((v, j) => [j, v, swatch?.(v), small?.(v)]);
/** Each boat: its colours, its rows of choices, its buttons, and what its slip says. T picks the right half of an [English, Chinese] pair. */
const DESK = {
  freshcoat: {
    skin: ['#17463c', '#2a6153', '#f0a3b2'], hint: ['Tap the cake to put it on.', '点一下蛋糕，就放上去。'],
    tabs: [['cream', ['Cream', '奶油'], () => opts(CREAMS, (v) => v, (v) => v[2])], ['top', ['Topping', '装饰'], () => opts(TOPS, (v) => v, null, (v) => gbp(v[2]))]],
    more: [['add', ['Add one', '加一个'], () => true], ['scrape', ['Scrape it off', '全部刮掉'], (r) => r.placed.length > 0]],
    price: (r) => gbp(cakePrice(r.placed.map((q) => q.kind))), act: ['Place the order', '下单'],
    says: { most: ['That’s as many as it will hold.', '放不下更多了。'], flat: ['Candles only stand on the top or the ledge.', '蜡烛只能插在顶上或台阶上。'], taken: ['There’s one there already.', '那里已经有一个了。'] },
    slip: (r, T) => ({ h: T(['The baker’s order', '给烘焙师的订单']), rows: [[T(['Two tiers, 8 in and 5 in', '两层，8 寸和 5 寸']), gbp(CAKE)], [T(['Cream', '奶油']), T(CREAMS[r.s.cream])], ...counted(r.placed.map((q) => q.kind)).map(([k, n]) => [`${n} × ${T(TOPS[k])}`, gbp(n * TOPS[k][2])])], sum: gbp(cakePrice(r.placed.map((q) => q.kind))), extra: T(['Contains wheat, eggs and milk. Vanilla sponge with strawberry jam.', '含小麦、鸡蛋和牛奶。香草蛋糕配草莓酱。']) }),
  },
  cover: {
    skin: ['#20242c', '#3c434f', '#fff04d'], hint: ['Oscar is off sick. Who can cover 10 to 4?', '奥斯卡请了病假。谁能顶班？'],
    tabs: [['who', ['Ask', '询问'], () => opts(STAFF, (v) => v.n, null, (v, k) => (canCover(k) ? [`${v.week} h this week`, `本周 ${v.week} 小时`] : ['Barista only', '只会咖啡吧台']))]],
    more: [['again', ['Start again', '重新开始'], (r) => r.s.stage > 0]], price: (r) => (r.s.who && canCover(r.s.who) ? gbp(coverCost(r.s.who)) : ''),
    act: (r) => (r.s.stage === 2 ? ['See the shift', '查看班次'] : r.s.stage === 1 ? ['Yes, I can', '可以'] : ['Send the message', '发送消息']), ready: (r) => !!r.s.who && canCover(r.s.who),
    slip: (r, T) => { const p = STAFF[r.s.who]; return { h: T(['Shift covered', '班次已补上']), rows: [[T(['Today', '今天']), '10:00 – 16:00'], [T(['Was', '原来']), 'Oscar Pine'], [T(['Now', '现在']), p.full], [T(['Pay', '工资']), `${HOURS} × ${gbp(p.rate)}`], [T(['Their week', '本周工时']), T([`${p.week} h, now ${p.week + HOURS} h`, `${p.week} 小时，现为 ${p.week + HOURS} 小时`])]], sum: gbp(coverCost(r.s.who)) }; },
  },
  halfwall: {
    skin: ['#1d4a7c', '#31639a', '#f2c14e'], hint: ['Tap the furniture or the walls to change them.', '点一下家具或墙面，就能更换。'],
    tabs: [...Object.entries({ sofa: ['Sofa', '沙发'], chair: ['Armchair', '单椅'], rug: ['Rug', '地毯'], lamp: ['Lamp', '灯'] }).map(([k, n]) => [k, n, () => list(FURNITURE[k], (v) => yuan(v[2]))]), ['wall', ['Walls', '墙面'], () => list(WALLS, null, (v) => v[2])]],
    more: [], price: (r) => yuan(flatPrice(r.s)), act: ['Send to the studio', '发给工作室'],
    slip: (r, T) => ({ h: T(['For the studio', '给工作室']), rows: [...Object.keys(FURNITURE).map((k) => { const v = FURNITURE[k][r.s[k]]; return [T(v), yuan(v[2])]; }), [T(['Walls', '墙面']), T(WALLS[r.s.wall])]], sum: yuan(flatPrice(r.s)) }),
  },
  thecore: {
    skin: ['#343a78', '#4d549c', '#ff9ac6'], hint: ['Tap a seat to sit in it.', '点一个座位，就能坐过去看。'],
    tabs: [['pick', ['Go to', '前往'], () => opts({ front: ['Lower, facing', '下层正面'], side: ['Lower, side', '下层侧面'], high: ['Upper, facing', '上层正面'], far: ['Upper, side', '上层侧面'] }, (v) => v)]],
    more: [['rise', ['See the whole arena', '看整个场馆'], (r) => !!r.sat]], price: (r) => (r.s.seat ? gbp(r.s.seat.price) : ''), act: ['Get the ticket', '取票'], ready: (r) => !!r.s.seat,
    slip: (r, T) => { const s = r.s.seat; return { h: T(SHOW.name), rows: [[T(['Block', '区']), s.block], [T(['Row', '排']), s.row], [T(['Seat', '座']), s.seat], [T(['To the stage', '距离舞台']), T([`${s.metres} m`, `${s.metres} 米`])], [T(['Way in', '入口']), T([`Gate ${s.gate}, ${GATES[s.gate][1].toLowerCase()}`, `${s.gate} 门，${GATES[s.gate][2]}`])]], sum: gbp(s.price), extra: s.tight ? T(['Beside the speakers, so part of the stage is hidden. That’s why it costs less.', '座位在音箱旁边，会挡住一部分舞台，所以便宜一些。']) : '' }; },
  },
  keycraft: {
    skin: ['#2c4742', '#47675f', '#f0e2b4'], hint: ['Tap the keys, or type on your own keyboard.', '点按键，或者直接用你的键盘打字。'], thumb: ['Tap the keys. Drag to slide along.', '点按键，拖动可以左右移动。'],
    tabs: [['theme', ['Colours', '配色'], () => opts(THEMES, (v) => v.n, (v) => v.a, (v) => yuan(v.price))], ['sw', ['Switches', '轴体'], () => opts(SWITCHES)], ['box', ['Case', '外壳'], () => opts(CASES, (v) => v.n, null, (v) => yuan(v.price))], ['lube', ['Lube', '润滑'], () => opts(LUBE, (v) => v.n, null, (v) => (v.price ? yuan(v.price) : ''))]],
    more: [], price: (r) => yuan(board(r.s).price), act: ['Send to the workshop', '发给工坊'],
    slip: (r, T) => { const c = board(r.s), s = r.s; return { h: T(['Build sheet', '装配单']), rows: [[T(THEMES[s.theme].n), yuan(c.lines.theme)], [T(SWITCHES[s.sw].n), yuan(c.lines.sw)], [T(CASES[s.box].n), yuan(c.lines.box)], [`${T(['Lube: ', '润滑：'])}${T(LUBE[s.lube].n)}`, yuan(c.lines.lube)], [T(['Circuit board', '电路板']), yuan(c.lines.board)], [T(['Weight', '重量']), T([`${(c.grams / 1000).toFixed(2)} kg`, `${(c.grams / 1000).toFixed(2)} 公斤`])], [T(['Ready in', '完成时间']), T([`${c.days} working days`, `${c.days} 个工作日`])]], sum: yuan(c.price) }; },
  },
  wideshade: {
    skin: ['#2f4a3a', '#486a55', '#f2c14e'], hint: ['Tap the lamp to switch it off and on.', '点一下灯，可以开关。'],
    tabs: [['shape', ['Shade', '灯罩'], () => opts(SHAPES)], ['fin', ['Finish', '颜色和表面'], () => opts(FINISH, (v) => v.n, (v) => v.c)], ['temp', ['Light', '灯光'], () => opts(TEMPS, (v) => v.n, (v) => v.c, (v, k) => `${k} K`)], ['qty', ['Quantity', '数量'], (r) => Object.keys(TIERS).map((k) => { const c = r ? usd(quote({ ...r.s, qty: +k }).each) : ''; return [+k, [`${(+k).toLocaleString('en-GB')} lamps`, `${k} 盏`], null, c && [`${c} each`, `每盏 ${c}`]]; })]],
    more: [], price: (r) => usd(quote(r.s).total, 0), act: ['Ask for a quote', '询价'], sub: (r, T) => T([`${usd(quote(r.s).each)} each`, `每盏 ${usd(quote(r.s).each)}`]),
    slip: (r, T) => { const s = r.s, q = quote(s); return { h: T(['Quote', '报价单']), rows: [[T(['Shade', '灯罩']), `${T(SHAPES[s.shape].n)}${T([', 300 mm', '，300 毫米'])}`], [T(['Finish', '颜色和表面']), T(FINISH[s.fin].n)], [T(['Light', '灯光']), `${s.temp} K`], [T(['Quantity', '数量']), s.qty.toLocaleString('en-GB')], [T(['Each', '每盏']), usd(q.each)]], sum: usd(q.total), extra: T(['FOB Ningbo, in US dollars, with 1.5 m of cable.', '宁波港离岸价（FOB），以美元计，含 1.5 米电线。']) }; },
  },
};
/** Everything written here, for checking that no line is missing its other language. */
export const PAIRS = () => Object.values(DESK).flatMap((d) => [d.hint, ...(Array.isArray(d.act) ? [d.act] : []), ...Object.values(d.says || {}), ...d.more.map((m) => m[1]), ...d.tabs.flatMap((t) => [t[1], ...t[2]().map((o) => o[1])])]);

export function roomPage({ w, el, t, lang, sound, owner }) {
  const $ = (i) => document.getElementById(i), box = $('room'), html = document.documentElement, T = (p) => (Array.isArray(p) ? p[lang() === 'zh' ? 1 : 0] : p ?? ''); let i = -1, r = null, D = null, tab = 0, open = false, coming = false, done = false, line = null;
  const say = (p) => { line = p; $('rm-say').textContent = T(p); };
  function button(a, name, f, ...kids) { const b = el('button', { type: 'button', ...a }, ...kids, ...(name ? [name] : [])); b.addEventListener('click', f); return b; }
  /** The words a tap earns: what is now on the boat. */
  function news() { const f = FLEET[i].id, s = r.s; if (f === 'thecore' && s.seat) say([`Block ${s.seat.block}, row ${s.seat.row}, ${s.seat.metres} m from the stage`, `${s.seat.block} 区 ${s.seat.row} 排，距离舞台 ${s.seat.metres} 米`]); else if (f === 'cover') { const p = STAFF[s.who]; if (!p) say(D.hint); else if (!canCover(s.who)) say(['Yan isn’t trained for the floor, so Cover won’t send this.', '赵妍没有受过大堂培训，所以系统不会发送。']); else say([[`${p.n[0]} is free from 10 to 4.`, `This is ${p.n[0]}’s phone. Tap “Yes, I can”.`, `${p.n[0]} said yes, and the gap has gone.`], [`${p.n[1]} 10 点到 4 点有空。`, `这是${p.n[1]}的手机。点一下“Yes, I can”（可以）。`, `${p.n[1]}答应了，空缺补上了。`]].map((a) => a[s.stage])); } else say(D.thumb && w.cam.aspect < 1 ? D.thumb : D.hint); }
  function draw() {
    if (!open) return; const [k, , get] = D.tabs[tab], focus = document.activeElement?.dataset?.at; $('rm-label').textContent = D.tabs.length > 1 ? '' : T(D.tabs[0][1]);
    $('rm-tabs').hidden = D.tabs.length < 2; $('rm-tabs').replaceChildren(...D.tabs.map((q, j) => button({ 'aria-pressed': String(j === tab), 'data-at': `t${j}` }, T(q[1]), () => { tab = j; if (FURNITURE[q[0]] || q[0] === 'wall') r.tab = q[0]; draw(); $('rm-opts').scrollLeft = 0; })));
    const x = $('rm-opts').scrollLeft; $('rm-opts').setAttribute('aria-label', T(D.tabs[tab][1])); $('rm-opts').replaceChildren(...get(r).map(([v, name, c, small]) => button({ 'aria-pressed': String(String(r.s[k]) === String(v)), 'data-at': `o${v}` }, '', () => { r.set(k, v); sound('pick'); news(); draw(); }, ...(c ? [el('i', { style: `background:${c}`, 'aria-hidden': 'true' })] : []), el('span', {}, el('b', {}, T(name)), ...(small ? [el('small', {}, T(small))] : []))))); $('rm-opts').scrollLeft = x;
    const more = D.more.filter((m) => m[2](r)); $('rm-more').hidden = !more.length; $('rm-more').replaceChildren(...more.map((m) => button({ class: 'plain', 'data-at': m[0] }, T(m[1]), () => { const why = r[MORE[m[0]]](); sound(why ? 'pick' : 'drop'); if (D.says?.[why]) say(D.says[why]); else news(); draw(); })));
    const ok = D.ready ? D.ready(r) : true, act = typeof D.act === 'function' ? D.act(r) : D.act; $('rm-price').textContent = D.price(r); $('rm-sub').textContent = D.sub ? D.sub(r, T) : ''; $('rm-act').textContent = T(act); $('rm-act').disabled = !ok; $('rm-bar').hidden = done; $('rm-slip').hidden = !done;
    if (focus && document.activeElement === document.body) (box.querySelector(`[data-at="${focus}"]`) || box.querySelector('#rm-opts [aria-pressed=true]') || $('rm-act')).focus({ preventScroll: true });
    if (done) { const s = D.slip(r, T); $('rm-h').textContent = s.h; $('rm-lines').replaceChildren(...s.rows.map(([a, b]) => el('li', {}, el('span', {}, String(a)), el('span', {}, String(b))))); $('rm-total').replaceChildren(el('span', {}, t('sum')), el('span', {}, s.sum)); $('rm-extra').textContent = s.extra || ''; $('rm-extra').hidden = !s.extra; }
    fit();
  }
  const MORE = { add: 'next', scrape: 'scrape', again: 'again', rise: 'rise' };
  /** How much of the screen the panel covers, so the camera can stand clear of it. */
  function fit() { if (!open || !r) return; const b = box.querySelector('.counter').getBoundingClientRect(), beside = b.left > innerWidth * .4; r.side = beside ? (innerWidth - b.left) / innerWidth : 0; r.low = beside ? .04 : Math.min(.55, (innerHeight - $('rm-say').getBoundingClientRect().top) / innerHeight); }
  function act() { if (FLEET[i].id === 'cover' && r.s.stage < 2) { if (r.s.stage) { r.yes(); sound('bell'); } else { r.ask(); sound('drop'); } news(); draw(); return; } done = true; sound('bell'); say(''); draw(); $('rm-slip').focus({ preventScroll: true }); }
  function tap(x, y) {
    if (done) return; w.ray.setFromCamera({ x: x / w.w * 2 - 1, y: 1 - y / w.h * 2 }, w.cam); const h = r.tap(w.ray.ray); if (!h) { if (w.pick(x, y)?.who === 'cat') w.life.pet(); return; }
    if (h.key != null) return; if (h.pick) { tab = D.tabs.findIndex((q) => q[0] === h.pick); sound('drop'); } else if (h.yes) sound('bell'); else if (h.put) { if (h.put !== 'ok') { say(D.says[h.put]); return; } sound('drop'); } else sound('pick'); news(); draw();
  }
  async function enter(j) {
    if (open || coming) return; coming = true; try { await w.room(j); } catch (e) { console.warn(e); coming = false; return; } coming = false; if (!w.aboard(j)) return;
    i = j; r = w.visit; D = DESK[FLEET[j].id]; tab = Math.max(0, D.tabs.findIndex((q) => q[0] === r.tab)); done = false; open = true; html.classList.add('aboard', 'desk'); box.hidden = false; box.dataset.kind = FLEET[j].id; ['--rm', '--rm2', '--rma'].forEach((n, k) => box.style.setProperty(n, D.skin[k])); $('rm-open').href = $('rm-open2').href = FLEET[j].url; words(); news(); history.pushState({ aboard: j }, ''); $('rm-back').focus({ preventScroll: true });
  }
  function leave(fromHistory) { if (!open) return; open = false; owner.drop(); r.leave(); html.classList.remove('aboard', 'desk'); box.hidden = true; if (!fromHistory && history.state?.aboard != null) history.back(); document.querySelector(`#${FLEET[i].id} .plain`)?.focus({ preventScroll: true }); }
  function words() { if (!open) return; box.setAttribute('aria-label', T([`Aboard ${FLEET[i].title}`, `在 ${FLEET[i].title} 船上`])); say(line); draw(); }
  $('rm-back').addEventListener('click', () => leave()); $('rm-act').addEventListener('click', act); $('rm-on').addEventListener('click', () => { done = false; news(); draw(); $('rm-act').focus({ preventScroll: true }); }); $('rm-own').addEventListener('click', () => owner.enter(i, r, () => $('rm-own'))); addEventListener('popstate', (e) => { if (e.state?.aboard == null && e.state?.owner == null) leave(true); }); addEventListener('resize', fit);
  addEventListener('keydown', (e) => { if (!open) return; if (e.key === 'Escape') { leave(); return; } if (r.code && !done && !e.ctrlKey && !e.metaKey && !e.altKey && e.key !== 'Tab' && !e.repeat && !((e.key === 'Enter' || e.key === ' ') && document.activeElement?.matches('button,a')) && r.code(e.code)) { e.preventDefault(); return; } if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') r.turn(e.key === 'ArrowLeft' ? -.3 : .3, 0); else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') r.turn(0, e.key === 'ArrowUp' ? .12 : -.12); });
  return { enter, leave, tap, words, get open() { return open; } };
}
