// What can be chosen aboard the six boats, and what it costs. No drawing and no page code, so the sums can be tested.
// Names, prices and rules are the real sites' own. Every pair is [English, Chinese].
const sum = (a) => a.reduce((x, y) => x + y, 0), pence = (v) => Math.round(v * 100) / 100;
export const gbp = (v) => `£${pence(v).toFixed(pence(v) % 1 ? 2 : 0)}`, yuan = (v) => `¥${Math.round(v).toLocaleString('en-GB')}`, usd = (v, d = 2) => `$${v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d })}`;

// ---- Fresh Coat: an 8 inch cake with a 5 inch one on top
export const CREAMS = { strawberry: ['Strawberry Milk', '草莓牛奶', '#f5bab6'], butter: ['Butter', '黄油', '#f8e2a0'], pistachio: ['Pistachio', '开心果', '#b9cd84'], cornflower: ['Cornflower', '矢车菊', '#8fa8da'], primer: ['Primer White', '底漆白', '#fffdf7'], cherry: ['Cherry Gloss', '樱桃亮漆', '#ab1a35'], currant: ['Blackcurrant', '黑加仑', '#6d3a66'], cocoa: ['Cocoa Stain', '可可木漆', '#6a412f'] };
export const TOPS = { strawberry: ['Strawberry', '草莓', .8], raspberry: ['Raspberry', '树莓', .4], cherry: ['Cherry', '樱桃', .8], daisy: ['Sugar daisy', '糖雏菊', 1.2], candle: ['Candle', '蜡烛', .5] };
export const CAKE = 102, TOPMAX = 24;
export const cakePrice = (tops) => pence(CAKE + sum(tops.map((k) => TOPS[k][2])));
/** Toppings counted up, in the order the shop lists them. */
export const counted = (tops) => Object.keys(TOPS).map((k) => [k, tops.filter((t) => t === k).length]).filter((a) => a[1]);

// ---- Cover: who can take Oscar's shift
export const SHIFT = { from: 10, to: 16, needs: 'floor' };
export const STAFF = { E: { n: ['Elsie', '艾尔西'], full: 'Elsie Marsh', week: 24, rate: 12.6, does: ['floor', 'barista'] }, D: { n: ['Dev', '德夫'], full: 'Dev Shah', week: 32, rate: 12.8, does: ['floor', 'barista'] }, Y: { n: ['Yan', '赵妍'], full: 'Yan Zhao', rate: 12.9, does: ['barista'] } };
export const HOURS = SHIFT.to - SHIFT.from, canCover = (k) => STAFF[k].does.includes(SHIFT.needs), coverCost = (k) => pence(STAFF[k].rate * HOURS);

// ---- Halfwall: four pieces and the paint
export const FURNITURE = {
  sofa: [['Cloud', '云朵', 8680], ['Corduroy', '灯芯绒', 6980], ['Low leather', '低背皮艺', 12800], ['Cedar slat', '杉木格栅', 7480]],
  chair: [['Teddy tub', '泰迪绒圈椅', 3280], ['Mustard tube', '芥黄钢管椅', 1980], ['Leather sling', '真皮单椅', 3680], ['Zaisu', '和室椅', 890]],
  rug: [['Pebble', '鹅卵石绒毯', 1280], ['Arcs', '圆弧几何', 980], ['Grid', '格线羊毛毯', 1580], ['Igusa mat', '蔺草席', 860]],
  lamp: [['Mushroom', '蘑菇灯', 980], ['Chrome arc', '镀铬弧形灯', 1180], ['Light bar', '线性灯', 1480], ['Paper globe', '和纸圆灯', 760]],
};
export const WALLS = [['Terracotta', '陶土红', '#bf6a4c'], ['Sage', '灰绿', '#8fae7c'], ['Straw', '麦秆黄', '#e8c36a'], ['Sea mist', '海雾蓝', '#7fa3bd'], ['Plaster', '灰泥白', '#efe6d6']];
export const flatPrice = (s) => sum(Object.keys(FURNITURE).map((k) => FURNITURE[k][s[k]][2]));

// ---- The Core: an oval bowl. f is how far round, 0 to 1, clockwise from north; the stage is at the west end
const RX = 36, RZ = 22, POW = .8, TAU = Math.PI * 2, N = 1440, STAGE = [-24, 1.8, 0], clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const raw = (a, d) => { const c = Math.cos(a), s = Math.sin(a); return [(RX + d) * Math.sign(c) * Math.abs(c) ** POW, (RZ + d) * Math.sign(s) * Math.abs(s) ** POW]; };
const ARC = (() => { const out = [0]; let p = raw(-Math.PI / 2, 14); for (let i = 1; i <= N; i++) { const q = raw(-Math.PI / 2 + TAU * i / N, 14); out.push(out[i - 1] + Math.hypot(q[0] - p[0], q[1] - p[1])); p = q; } return out; })();
const angle = (f) => { const t = (((f % 1) + 1) % 1) * ARC[N]; let lo = 0, hi = N; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ARC[m] <= t) lo = m; else hi = m; } return -Math.PI / 2 + TAU * (lo + (t - ARC[lo]) / (ARC[hi] - ARC[lo])) / N; };
const TIER = { lower: { n: 24, first: 101, rows: 16, d0: 2, step: .92, y0: 1.1, rise: .5 }, upper: { n: 32, first: 401, rows: 18, d0: 27.5, step: .9, y0: 14.6, rise: .74 } };
export const GATES = { A: [.5, 'Main square', '主广场'], B: [.36, 'Buses', '公交'], C: [.2, 'Car park', '停车场'], D: [0, 'River pier', '河边码头'], E: [.82, 'Taxis', '出租车'], F: [.64, 'Bikes', '自行车'] };
export const SHOW = { name: ['Paper Lions', '纸狮子'], from: 48 };
export const between = (a, b) => (((b - a) % 1) + 1.5) % 1 - .5;
/** A seat, from how far round it is, which tier it is in and how far up that tier (0 to 1). */
export function seat(tier, f, up) {
  const T = TIER[tier]; f = ((f % 1) + 1) % 1; const i = Math.min(T.n - 1, Math.floor(f * T.n)), mid = (i + .5) / T.n, row = clamp(Math.floor(up * T.rows), 0, T.rows - 1), away = Math.abs(between(mid, .75));
  const far = (r, g) => { const [x, z] = raw(angle(g), T.d0 + r * T.step); return Math.hypot(x - STAGE[0], T.y0 + r * T.rise - STAGE[1], z - STAGE[2]); }, m = Math.round(far(T.rows >> 1, mid)), closed = away < .115, tight = tier === 'lower' && !closed && away < .16;
  return { tier, f, block: T.first + i, row: String.fromCharCode(65 + row), seat: 1 + Math.floor((f * T.n - i) * 14), metres: Math.round(far(row, f)), closed, tight, price: Math.round(SHOW.from * (1 + clamp(1 - (m - 12) / 75, 0, 1) * 1.6) * (tight ? .6 : 1) / 2) * 2, gate: Object.keys(GATES).reduce((a, b) => (Math.abs(between(f, GATES[b][0])) < Math.abs(between(f, GATES[a][0])) ? b : a)) };
}

// ---- Keycraft Lab
export const THEMES = { beige: { n: ['Retro Beige', '复古米色'], price: 299, grams: 0, case: '#c9bd9f', a: '#eee6d2', m: '#b7ab8f', x: '#9f3427', ink: '#37322a', xink: '#ffffff' }, midnight: { n: ['Midnight OLED', '午夜 OLED'], price: 399, grams: 18, case: '#1c1f25', a: '#2b3038', m: '#1f232a', x: '#8fc4ff', ink: '#e4ebf3', xink: '#0d1a2a' }, matcha: { n: ['Matcha Cream', '抹茶奶油'], price: 329, grams: 0, case: '#efe8d3', a: '#fbf7ea', m: '#a5bd87', x: '#4f7340', ink: '#38472d', xink: '#ffffff' }, cyber: { n: ['Cyber Translucent', '赛博透明'], price: 369, grams: -12, case: '#3fb3c6', a: '#d8f4f8', m: '#8fdbe6', x: '#ff7ab0', ink: '#0d4551', xink: '#3a0a20' } };
export const SWITCHES = { red: { n: ['Linear Red', '线性红'], each: 2.4 }, brown: { n: ['Tactile Brown', '段落茶'], each: 2.9 }, thock: { n: ['Silent Thock', '静音麻将'], each: 4.2 } };
export const CASES = { alu: { n: ['CNC aluminium', 'CNC 铝合金'], price: 780, grams: 1310 }, pc: { n: ['Polycarbonate', 'PC 透光'], price: 420, grams: 460 } };
export const LUBE = { none: { n: ['Dry', '不润'], price: 0 }, light: { n: ['Light', '薄润'], price: 80 }, thick: { n: ['Thick', '厚润'], price: 120 } };
const KEYCOUNT = 82, SPARE = 3;
export function board(c) { const lines = { theme: THEMES[c.theme].price, sw: Math.round(SWITCHES[c.sw].each * (KEYCOUNT + SPARE)), box: CASES[c.box].price, lube: LUBE[c.lube].price, board: 260 }; return { lines, price: sum(Object.values(lines)), grams: CASES[c.box].grams + 214 + 168 + THEMES[c.theme].grams + Math.round(KEYCOUNT * 1.6), days: c.lube === 'none' ? 3 : 5 }; }
/** The keys on the boat's keyboard, in the order cargo.py builds them, by the name a browser gives each one. */
const L = (s) => [...s].map((c) => `Key${c}`);
export const KEYCODES = ['Escape', ...[...'1234567890'].map((d) => `Digit${d}`), 'Minus', 'Equal', 'Backspace', 'Home', 'Tab', ...L('QWERTYUIOP'), 'BracketLeft', 'BracketRight', 'Backslash', 'Delete', 'CapsLock', ...L('ASDFGHJKL'), 'Semicolon', 'Quote', 'Enter', 'PageUp', 'ShiftLeft', ...L('ZXCVBNM'), 'Comma', 'Period', 'Slash', 'ShiftRight', 'ArrowUp', 'End', 'ControlLeft', 'AltLeft', 'MetaLeft', 'Space', 'Fn', 'ControlRight', 'ArrowLeft', 'ArrowDown', 'ArrowRight'];

// ---- Wideshade: 300 mm shades on 1.5 m of cable
export const SHAPES = { dome: { n: ['Dome', '圆顶'], mult: 1.08 }, cone: { n: ['Cone', '锥形'], mult: 1 }, bell: { n: ['Bell', '钟形'], mult: 1.22 }, disc: { n: ['Disc', '平盘'], mult: 1 } };
export const FINISH = { mustard: { n: ['Mustard', '芥末黄'], c: '#d99a1c', add: .04 }, graphite: { n: ['Graphite', '石墨黑'], c: '#33383a', add: 0 }, chalk: { n: ['Chalk', '粉笔白'], c: '#ebe8df', add: 0 }, moss: { n: ['Moss', '苔绿'], c: '#5f8168', add: .04 }, brass: { n: ['Brushed brass', '拉丝黄铜'], c: '#c79a4e', add: .28 } };
export const TIERS = { 50: 0, 200: .08, 500: .15, 1000: .21 };
export const TEMPS = { 2700: { n: ['Warm', '暖黄'], c: '#ffc268' }, 3000: { n: ['Soft white', '暖白'], c: '#ffd79a' }, 4000: { n: ['Neutral', '自然白'], c: '#fff3df' } };
export function quote(s) { const each = Math.round(19 * SHAPES[s.shape].mult * (1 + FINISH[s.fin].add) * (1 - TIERS[s.qty]) * 100) / 100; return { each, total: pence(each * s.qty) }; }
