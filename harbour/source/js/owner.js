// The other side of every boat: what the owner sees when the order lands. The screen on the stand is drawn here, and so is the panel under it.
// Each one is a small version of the owner's page on the real site: the same names, the same stages.
import { FLEET } from './fleet.js';
import { CREAMS, TOPS, cakePrice, counted, STAFF, HOURS, canCover, coverCost, FURNITURE, WALLS, flatPrice, SHOW, THEMES, SWITCHES, CASES, LUBE, board, SHAPES, FINISH, quote, gbp, yuan, usd } from './rooms-data.js';
import { GOODS, money, total } from './aboard.js';
export const W = 1280, H = 960;
const FACE = { Familjen: '700', Archivo: '700', Core: '700', Anybody: '700', Pixel: '400', Jost: '500' }, CJK = '"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
/** Minutes at each gate of The Core, as its control room starts the night, and after people are sent on. */
export const QUEUES = [[['A', 11], ['B', 6], ['C', 5], ['D', 8], ['E', 6], ['F', 9]], [['A', 8], ['B', 6], ['C', 7], ['D', 8], ['E', 6], ['F', 9]]];
/** What Night Shift has in the back room. */
export const BACK = { crisps: 16, noodles: 8, rice: 10, catfood: 9, cone: 13, tea: 19, milk: 18, soda: 6, coffee: 11 };
const DAY = [['Theo', 7, 13, '#fff04d'], ['Mina', 9, 17, '#8fe3f7'], ['Oscar', 10, 16, '#fff04d'], ['Priya', 12, 18, '#ff9ad0'], ['Hugo', 7, 11.5, '#a9ec6b']];

/** A pen for one screen. T picks the language; p runs from 0 to 1 after each change. */
function pen(g, S, T, p) {
  const font = (s, w) => { g.font = `${w || FACE[S.font]} ${s}px ${S.font},${CJK}`; };
  const d = {
    g, p, T, said: [],
    text(s, x, y, size, { c = S.ink, a = 'left', w, max } = {}) { d.said.push(String(s)); font(size, w); if (max) while (g.measureText(s).width > max && size > 22) font(size -= 2, w); g.fillStyle = c; g.textAlign = a; g.textBaseline = 'alphabetic'; g.fillText(s, x, y); return g.measureText(s).width; },
    box(x, y, w, h, c, line, lw = 4) { if (c) { g.fillStyle = c; g.fillRect(x, y, w, h); } if (line) { g.strokeStyle = line; g.lineWidth = lw; g.strokeRect(x, y, w, h); } },
    /** The strip along the top: which page this is, and how the order stands. */
    top(title, state, on) { d.box(0, 0, W, 148, S.bar); font(54); const w = state ? g.measureText(state).width + 60 : 0; d.text(title, 48, 98, 72, { c: S.barInk, max: W - 130 - w }); if (state) { d.box(W - 44 - w, 36, w, 78, on ? S.done : S.acc); d.text(state, W - 44 - w / 2, 94, 54, { a: 'center', c: on ? S.doneInk : S.accInk }); } },
    /** Lines of a list: what, and how much. */
    rows(x, y, w, list, size = 54, gap = 84) { const wide = () => { font(size); return Math.max(...list.map(([a, b]) => g.measureText(a).width + g.measureText(b).width)) + 30; }; while (wide() > w && size > 34) size -= 1; list.forEach(([a, b], i) => { const v = y + i * gap; if (i) d.box(x, v - gap + 24, w, 3, S.line); d.text(b, x + w, v, size, { a: 'right' }); d.text(a, x, v, size, { c: S.soft }); }); },
    /** The stages an order goes through, along the bottom. */
    stages(names, at) { const w = (W - 96 - 24 * (names.length - 1)) / names.length; names.forEach((n, i) => { const x = 48 + i * (w + 24), on = i < at; d.box(x, 812, w, 100, on ? S.done : S.paper, on ? null : S.line, 5); const k = i === at - 1 ? p : 1; if (on && k < 1) { d.box(x + w * k, 812, w * (1 - k), 100, S.paper); } d.text(n, x + w / 2, 880, 54, { a: 'center', c: on && k > .5 ? S.doneInk : S.ink, max: w - 28 }); }); },
  };
  d.box(0, 0, W, H, S.bg); return d;
}
const mix = (a, b, k) => a + (b - a) * k;

/** Each owner: who you are now, the screen's colours, what has just happened and the one thing to do next. */
export const OWNER = {
  freshcoat: {
    who: ['You’re the baker now', '现在你是烘焙师'], font: 'Familjen', bg: '#e6ebe0', paper: '#ffffff', ink: '#17301f', line: '#b9c6b6', bar: '#17301f', barInk: '#f3f5ec', acc: '#b1123a', accInk: '#ffffff', done: '#1f6b45', doneInk: '#ffffff',
    steps: [[['Your order has just reached the bakery.', '你的订单刚送到烘焙店。'], ['Accept it', '接单']], [['Accepted. The cake is booked in.', '已接单，蛋糕排上了日程。'], ['Start baking', '开始烘焙']], [['It’s in the oven.', '正在烤。'], ['It’s ready', '做好了']], [['Ready to collect.', '可以来取了。']]],
    draw(d, r, n) {
      const { g, T } = d, s = ['New', 'Accepted', 'Baking', 'Ready'], z = ['新订单', '已接单', '烘焙中', '做好了']; d.top(T(['The baker’s page', '烘焙师页面']), T([s[n], z[n]]), n === 3); const c = CREAMS[r.s.cream][2], cx = 318, cy = 478, R = 236;
      d.box(48, 180, 540, 596, '#17463c'); const disc = (q, f) => { g.beginPath(); g.arc(cx, cy, q, 0, 7); g.fillStyle = f; g.fill(); }, k = R / 1.018; disc(R + 20, '#2f7a66'); disc(R, c); g.lineWidth = 12; g.strokeStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.arc(cx, cy, R - 10, 0, 7); g.stroke(); g.save(); g.shadowColor = 'rgba(40,20,20,.4)'; g.shadowBlur = 26; g.shadowOffsetY = 10; disc(.658 * k, c); g.restore(); g.lineWidth = 9; g.beginPath(); g.arc(cx, cy, .658 * k - 8, 0, 7); g.stroke();
      for (const q of r.placed) { const x = cx + q.p.x * k, y = cy + q.p.z * k; if (q.kind === 'daisy') { g.fillStyle = '#ffffff'; for (let i = 0; i < 8; i++) { g.beginPath(); g.arc(x + 14 * Math.cos(i * .785), y + 14 * Math.sin(i * .785), 8, 0, 7); g.fill(); } } g.beginPath(); g.arc(x, y, q.kind === 'candle' ? 8 : q.kind === 'daisy' ? 9 : 17, 0, 7); g.fillStyle = { strawberry: '#d8202c', raspberry: '#b3123c', cherry: '#8f0d1f', daisy: '#f2b01e', candle: '#e2532b' }[q.kind]; g.fill(); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,.8)'; g.stroke(); }
      d.text(T(['From above', '俯视图']), 74, 752, 46, { c: '#ffffff' });
      const tops = counted(r.placed.map((q) => q.kind)).map(([t, m]) => [T(TOPS[t]), `× ${m}`]); d.rows(618, 242, 614, [[T(['Cream', '奶油']), T(CREAMS[r.s.cream])], [T(['Two tiers', '两层']), T(['8 in, 5 in', '8 寸、5 寸'])], ...(tops.length ? tops : [[T(['Toppings', '装饰']), T(['None', '无'])]]), [T(['Price', '价格']), gbp(cakePrice(r.placed.map((q) => q.kind)))]], 54, tops.length > 3 ? 74 : 88); d.stages([T(['Accepted', '已接单']), T(['Baking', '烘焙中']), T(['Ready', '做好了'])], n);
    },
  },
  cover: {
    who: ['You run the cafés now', '现在你管理这几家咖啡馆'], font: 'Archivo', bg: '#e4e8ea', paper: '#ffffff', ink: '#14171c', line: '#c3c9cd', bar: '#ffffff', barInk: '#14171c', acc: '#c8203c', accInk: '#ffffff', done: '#176b3f', doneInk: '#ffffff',
    steps: [[['The gap closed on your screen the moment they said yes.', '对方一答应，你屏幕上的空缺就补上了。'], ['See the week', '查看本周']], [['Every day is covered, and the pay is already added up.', '每天都有人上班，工资也已经算好。']]],
    draw(d, r, n) {
      const { T, p } = d, k = canCover(r.s.who) ? r.s.who : 'E', P = STAFF[k]; d.top(T(n ? ['This week', '本周'] : ['Today, Kiln Yard', '今天，Kiln Yard']), T(['Covered', '已排满']), true);
      if (!n) { const x0 = 250, x1 = 1220, at = (h) => x0 + (h - 7) / 11 * (x1 - x0); for (let h = 7; h <= 18; h++) { d.box(at(h), 236, 3, 560, '#c3c9cd'); if (h % 2) d.text(String(h), at(h), 222, 46, { a: 'center' }); } DAY.forEach(([name, a, b, c], i) => { const y = 252 + i * 108, gap = name === 'Oscar'; d.text(name, 48, y + 60, 56); if (gap) { d.box(at(a), y, at(b) - at(a), 84, '#ffffff', '#c8203c', 6); d.box(at(a), y, (at(b) - at(a)) * p, 84, '#fff04d', '#176b3f', 6); d.text(T(P.n), at((a + b) / 2), y + 62, 58, { a: 'center' }); } else d.box(at(a), y, at(b) - at(a), 84, c); }); d.text(T([`${P.n[0]} works 10 to 4 instead of Oscar.`, `${P.n[1]} 代替奥斯卡，10 点到 4 点上班。`]), 48, 894, 54, { max: 1184 }); return; }
      const days = T([['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].join(), ['一', '二', '三', '四', '五', '六', '日'].join()]).split(','), cafes = ['Kiln Yard', 'Station Arch', 'Mill Bridge'], w = 126; days.forEach((q, i) => d.text(q, 356 + i * w + 55, 226, 48, { a: 'center' }));
      cafes.forEach((q, j) => { const y = 252 + j * 124; d.text(q, 48, y + 68, 50, { max: 296 }); days.forEach((_, i) => { const x = 356 + i * w, shut = i === 4, now = i === 3 && !j; d.box(x, y, 110, 104, shut ? '#d3d9dc' : now ? '#fff04d' : '#ffffff', now ? '#176b3f' : null, 6); if (!shut) { const { g } = d; g.strokeStyle = '#176b3f'; g.lineWidth = 12; g.beginPath(); const e = now ? p : 1; g.moveTo(x + 30, y + 54); g.lineTo(x + 30 + 20 * e, y + 54 + 20 * e); if (e > .4) g.lineTo(x + 50 + 32 * e, y + 74 - 44 * e); g.stroke(); } else d.text(T(['Shut', '休息']), x + 55, y + 68, 42, { a: 'center' }); }); });
      d.rows(48, 706, 1184, [[T(['Cover for Oscar', '顶替奥斯卡']), `${P.full}, ${T([`${HOURS} h`, `${HOURS} 小时`])}`], [T(['Added to pay', '计入工资']), gbp(coverCost(k))], [T(['Their week', '本周工时']), T([`${P.week + HOURS} h`, `${P.week + HOURS} 小时`])]], 54, 88);
    },
  },
  halfwall: {
    who: ['You’re the design studio now', '现在你是设计工作室'], font: 'Familjen', bg: '#dfe9ec', paper: '#ffffff', ink: '#13231d', line: '#b7c6cb', bar: '#1d4a7c', barInk: '#ffffff', acc: '#f2c14e', accInk: '#13231d', done: '#1f6b45', doneInk: '#ffffff',
    steps: [[['The whole design arrives, with nothing to retype.', '整套设计直接送到，不用重新录入。'], ['Mark as answered', '标为已回复']], [['Answered. The customer can see it on their side.', '已回复，顾客那边也能看到。']]],
    draw(d, r, n) {
      const { g, T } = d, s = r.s; d.top(T(['Requests', '设计请求']), T(n ? ['Answered', '已回复'] : ['New', '新']), n); const x = 56, y = 196, w = 560, h = 440, wall = WALLS[s.wall][2]; d.box(x, y, w, h, '#d9b27c'); g.fillStyle = 'rgba(90,50,20,.18)'; for (let i = 1; i < 9; i++) g.fillRect(x, y + i * h / 9, w, 3);
      const at = (px, pz) => [x + (px + 2.6) / 5.2 * w, y + (pz + 1.5) / 3 * h], SO = ['#f4ecdc', '#a81e45', '#3a2a22', '#c89a62'], CH = ['#efe6d6', '#e0a02c', '#8a4a22', '#7f8f6a'], RU = ['#f1e8d8', '#e9775a', '#33363a', '#c3bd84'], put = (cx, cz, a, b, c, round) => { const [u, v] = at(cx, cz), q = a / 5.2 * w, t = b / 3 * h; g.fillStyle = c; g.strokeStyle = 'rgba(20,20,20,.55)'; g.lineWidth = 4; g.beginPath(); if (round) g.ellipse(u, v, q / 2, t / 2, 0, 0, 7); else g.roundRect(u - q / 2, v - t / 2, q, t, 14); g.fill(); g.stroke(); };
      put(-.95, .42, 2.2, 1.4, RU[s.rug], s.rug < 2); put(-1.05, -.72, 2.1, .85, SO[s.sofa]); for (const q of [-1.72, -1.05, -.38]) put(q, -.62, .6, .55, 'rgba(255,255,255,.22)'); put(-.95, .42, .8, .5, '#b9703c', true); put(1.55, .42, .8, .75, CH[s.chair], s.chair < 1); put(.34, -.98, .42, .42, '#fff3cf', true); d.box(x - 9, y - 9, w + 18, 26, wall, '#13231d', 4); d.box(x - 9, y - 9, 26, h + 18, wall, '#13231d', 4);
      d.box(56, 672, 96, 96, wall, '#13231d', 4); d.text(T(WALLS[s.wall]), 176, 740, 54, { max: 430 });
      d.rows(660, 244, 572, [...Object.keys(FURNITURE).map((k) => { const v = FURNITURE[k][s[k]]; return [T(v), yuan(v[2])]; }), [T(['Total', '合计']), yuan(flatPrice(s))]], 54, 96); d.stages([T(['Received', '已收到']), T(['Answered', '已回复'])], n + 1);
    },
  },
  thecore: {
    who: ['You’re in the control room now', '现在你在控制室里'], font: 'Core', bg: '#ffffff', paper: '#eceefb', ink: '#14122b', soft: '#3a3860', line: '#c9cbe6', bar: '#14122b', barInk: '#ffffff', acc: '#ffb02e', accInk: '#14122b', done: '#0e7a68', doneInk: '#ffffff',
    steps: [[['Your ticket is on the plan. Gate A has the longest queue.', '你的票已经在平面图上。A 门排队最长。'], ['Send people to gate C', '引导去 C 门']], [['Everyone with a ticket sees the new times straight away.', '所有持票人马上看到新的等候时间。']]],
    draw(d, r, n) {
      const { g, T, p } = d, s = r.s.seat; d.top(T(['Control room', '控制室']), T(SHOW.name)); const cx = 330, cy = 508, ring = (a, b, c) => { g.beginPath(); g.ellipse(cx, cy, a, b, 0, 0, 7); g.fillStyle = c; g.fill(); }; ring(278, 248, '#dfe2f7'); ring(262, 232, '#8d92dd'); ring(196, 168, '#e8ebfb'); ring(186, 158, '#d9377f'); ring(112, 88, '#2d3aa0'); d.box(cx - 112, cy - 46, 60, 92, '#14122b'); d.text(T(['Stage', '舞台']), cx + 24, cy + 15, 42, { a: 'center', c: '#ffffff' });
      const spot = (f, a, b) => [cx + a * Math.sin(f * 6.2832), cy - b * Math.cos(f * 6.2832)]; if (s) { const up = s.tier === 'upper', [x, y] = spot(s.f, up ? 228 : 150, up ? 200 : 122); g.beginPath(); g.arc(x, y, 30, 0, 7); g.fillStyle = '#ffffff'; g.fill(); g.beginPath(); g.arc(x, y, 21, 0, 7); g.fillStyle = '#ffb02e'; g.fill(); g.lineWidth = 6; g.strokeStyle = '#14122b'; g.stroke(); d.text(T([`Block ${s.block}, row ${s.row}, seat ${s.seat}`, `${s.block} 区 ${s.row} 排 ${s.seat} 座`]), 56, 850, 54, { max: 572 }); d.text(T([`Comes in by gate ${s.gate}`, `从 ${s.gate} 门进场`]), 56, 914, 50, { max: 572, c: '#3a3860' }); }
      QUEUES[0].forEach(([k, a], i) => { const b = QUEUES[1][i][1], v = n ? mix(a, b, p) : a, y = 196 + i * 102, hot = v > 8.5, mine = s?.gate === k; if (mine) d.box(650, y - 10, 590, 92, '#fff2d6'); d.text(k, 672, y + 58, 60); d.box(740, y + 14, 270, 48, '#e3e5f5'); d.box(740, y + 14, 270 * v / 14, 48, hot ? '#ffb02e' : '#0e8f7a'); d.text(T([`${Math.round(v)} min`, `${Math.round(v)} 分钟`]), 1226, y + 58, 54, { a: 'right' }); });
      d.box(650, 818, 590, 100, n ? '#0e7a68' : '#ffb02e'); d.text(T(n ? ['Sent to gate C', '已引导去 C 门'] : ['Gate A is slow', 'A 门太慢']), 945, 886, 54, { a: 'center', c: n ? '#ffffff' : '#14122b', max: 550 });
    },
  },
  keycraft: {
    who: ['You’re in the workshop now', '现在你在工坊里'], font: 'Anybody', bg: '#eef1ea', paper: '#ffffff', ink: '#1b2a27', line: '#c2cdc6', bar: '#466b65', barInk: '#ffffff', acc: '#9f3427', accInk: '#ffffff', done: '#1f6b45', doneInk: '#ffffff',
    steps: [[['The build sheet is on the bench.', '装配单已经到了工作台。'], ['Lube the switches', '润轴']], [['82 switches done.', '82 颗轴体润好了。'], ['Tune the stabilisers', '调卫星轴']], [['The long keys no longer rattle.', '长键不再有杂音。'], ['Assemble and test', '组装测试']], [['Built, tested and ready to post.', '装好了，测试通过，可以寄出。']]],
    draw(d, r, n) {
      const { T } = d, s = r.s, t = THEMES[s.theme], c = board(s), K = r.b.keys || {}, all = Object.values(K); d.top(T(['Build sheets', '装机工单']), n < 3 ? `${n}/3` : T(['Done', '完成']), n === 3); d.box(48, 180, 1184, 330, '#cbd8c4');
      if (all.length) { const x0 = Math.min(...all.map((q) => q[0])), x1 = Math.max(...all.map((q) => q[1])), z0 = Math.min(...all.map((q) => q[2])), z1 = Math.max(...all.map((q) => q[3])), k = Math.min(700 / (x1 - x0), 270 / (z1 - z0)), ox = 640 - (x0 + x1) / 2 * k, oy = 345 - (z0 + z1) / 2 * k; d.box(ox + x0 * k - 16, oy + z0 * k - 14, (x1 - x0) * k + 32, (z1 - z0) * k + 28, t.case, 'rgba(0,0,0,.35)', 4); for (const [j, q] of Object.entries(K)) { const wide = q[1] - q[0] > (x1 - x0) / 15 * 1.25; d.box(ox + q[0] * k + 2, oy + q[2] * k + 2, (q[1] - q[0]) * k - 4, (q[3] - q[2]) * k - 4, j === '0' || j === '41' ? t.x : wide ? t.m : t.a, 'rgba(0,0,0,.28)', 2); } }
      d.rows(48, 574, 570, [[T(['Case', '外壳']), T(CASES[s.box].n)], [T(['Switches', '轴体']), T(SWITCHES[s.sw].n)], [T(['Lube', '润滑']), T(LUBE[s.lube].n)]], 54, 80); d.rows(662, 574, 570, [[T(['Keycaps', '键帽']), T(t.n)], [T(['Weight', '重量']), T([`${(c.grams / 1000).toFixed(2)} kg`, `${(c.grams / 1000).toFixed(2)} 公斤`])], [T(['Price', '价格']), yuan(c.price)]], 54, 80); d.stages([T(['Lube', '润轴']), T(['Stabilisers', '卫星轴']), T(['Test', '测试'])], n);
    },
  },
  nightshift: {
    who: ['You own the shop now', '现在你是店主'], font: 'Pixel', bg: '#fff8e8', paper: '#e6f2ef', ink: '#17153a', line: '#c9c2dd', bar: '#17153a', barInk: '#7fe3d4', acc: '#e0324a', accInk: '#ffffff', done: '#1c7a55', doneInk: '#ffffff',
    steps: [[['The shelves show the gaps you left.', '货架上能看到你拿走后留下的空位。'], ['Fill the shelves', '补货']], [['Full again, and the sale is in tonight’s takings.', '补满了，这笔也算进了今晚的营业额。']]],
    draw(d, r, n) {
      const { g, T, p } = d, got = r.got || [], kinds = [...new Set(got)]; d.top(T(['Restock', '补货']), n ? T(['All full', '已补满']) : T([`${got.length} to fill`, `缺 ${got.length} 件`]), n); const show = kinds.slice(0, 5); g.imageSmoothingEnabled = false;
      show.forEach((k, i) => { const y = 184 + i * 120, had = got.filter((q) => q === k).length; d.box(48, y, 1184, 108, '#e6f2ef'); const im = r.pics?.[k]; if (im?.complete && im.width) { const s = Math.min(76 / im.height, 84 / im.width); g.drawImage(im, 104 - im.width * s / 2, y + 50 - im.height * s / 2, im.width * s, im.height * s); } d.text(T(GOODS[k].slice(1)), 176, y + 70, 56, { max: 480 }); for (let j = 0; j < 5; j++) { const on = j >= Math.min(5, had) || n && p * 5 > j; d.box(668 + j * 44, y + 26, 34, 48, on ? '#1c9a86' : null, on ? null : '#e0324a', 5); } d.text(T([`${BACK[k] - (n ? had : 0)} in back`, `库存 ${BACK[k] - (n ? had : 0)}`]), 1212, y + 70, 52, { a: 'right', max: 310 }); });
      if (kinds.length > 5) d.text(T([`and ${kinds.length - 5} more`, `还有 ${kinds.length - 5} 种`]), 48, 812, 44); d.box(48, 830, 1184, 94, '#17153a'); d.text(T(['This sale', '这一笔']), 80, 896, 58, { c: '#ffffff' }); d.text(money(total(got)), 1200, 896, 60, { a: 'right', c: '#ffd166' });
    },
  },
  wideshade: {
    who: ['You’re on the sales desk now', '现在你在销售台'], font: 'Jost', bg: '#e9ece4', paper: '#ffffff', ink: '#1a231e', line: '#bcc5ba', bar: '#2f4a3a', barInk: '#ffffff', acc: '#f2b32e', accInk: '#1a231e', done: '#1f6b45', doneInk: '#ffffff',
    steps: [[['The enquiry arrives ready to price.', '询价单送到，可以直接报价。'], ['Send the quote', '发送报价']], [['Sent. The buyer has a price they can keep for 30 days.', '已发送。买家拿到的价格 30 天内有效。']]],
    draw(d, r, n) {
      const { g, T } = d, s = r.s, q = quote(s); d.top(T(['Sales desk', '销售台']), T(n ? ['Quoted', '已报价'] : ['Waiting', '待报价']), n); d.box(48, 180, 520, 430, '#ffffff', '#bcc5ba', 4); g.strokeStyle = '#e6eae3'; g.lineWidth = 2; for (let i = 1; i < 13; i++) { g.beginPath(); g.moveTo(48 + i * 40, 182); g.lineTo(48 + i * 40, 608); g.stroke(); if (i < 11) { g.beginPath(); g.moveTo(50, 180 + i * 40); g.lineTo(566, 180 + i * 40); g.stroke(); } }
      const cx = 308, by = 510, R = 190, half = { dome: [...Array(17)].map((_, i) => [Math.cos(i / 16 * 1.47), Math.sin(i / 16 * 1.47) * .82]), cone: [[1, 0], [.985, .03], [.15, .85], [.1, .86]], bell: [...Array(12)].map((_, i) => 1 - i / 11).map((u) => [.22 + .78 * u ** 2.3, .93 - .93 * u ** .95]).concat([[.17, 1], [.1, 1.02]]), disc: [...Array(12)].map((_, i) => 1 - i / 11).map((u) => [.27 + .73 * u, .44 - .44 * u ** 1.7]).concat([[.24, .48], [.1, .5]]) }[s.shape];
      g.beginPath(); half.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](cx + x * R, by - y * R)); [...half].reverse().forEach(([x, y]) => g.lineTo(cx - x * R, by - y * R)); g.closePath(); g.fillStyle = FINISH[s.fin].c; g.fill(); g.lineWidth = 5; g.strokeStyle = '#1a231e'; g.stroke(); g.beginPath(); g.moveTo(cx, by - half.at(-1)[1] * R); g.lineTo(cx, 190); g.stroke(); g.lineWidth = 4; g.beginPath(); g.moveTo(cx - R, 548); g.lineTo(cx + R, 548); for (const k of [-1, 1]) { g.moveTo(cx + k * R, 534); g.lineTo(cx + k * R, 562); } g.stroke(); d.text(T(['300 mm', '300 毫米']), cx, 598, 44, { a: 'center' });
      d.rows(612, 240, 620, [[T(['Shade', '灯罩']), T(SHAPES[s.shape].n)], [T(['Finish', '颜色和表面']), T(FINISH[s.fin].n)], [T(['Light', '灯光']), `${s.temp} K`], [T(['Quantity', '数量']), T([`${s.qty.toLocaleString('en-GB')} lamps`, `${s.qty} 盏`])], [T(['Total', '合计']), usd(q.total)]], 54, 88);
      d.box(48, 646, 1184, 266, '#ffffff', n ? '#1f6b45' : '#bcc5ba', n ? 8 : 4); d.text(T(['What the buyer sees', '买家看到的内容']), 80, 714, 48, { c: '#4a5a50' }); d.text(T([`Your ${s.qty.toLocaleString('en-GB')} lamps come to US${usd(q.total)}`, `您的 ${s.qty} 盏灯共 US${usd(q.total)}`]), 80, 788, 54, { max: 1120 }); d.text(T(['FOB Ningbo. This price is valid for 30 days.', '宁波港离岸价（FOB），30 天内有效。']), 80, 862, 52, { max: 1120 });
    },
  },
};
/** Every pair written for the panel, so a test can check that none is missing its other language. */
export const OWNER_PAIRS = () => Object.values(OWNER).flatMap((o) => [o.who, ...o.steps.flat()]);
/** Draws boat f's owner screen into g. r is what the visitor made, n how many times the owner has pressed the button, p how far the last change has got. */
export function paint(g, f, r, n, zh, p = 1) { const S = OWNER[f], d = pen(g, S, (q) => (Array.isArray(q) ? q[zh ? 1 : 0] : q), p); g.save(); S.draw(d, r, n); g.restore(); return d.said; }

/** The page's side: the panel under the stand. room() gives the visit the owner is looking at; tick plays a key. */
export function ownerPage({ w, t, lang, sound, tick }) {
  const $ = (i) => document.getElementById(i), box = $('own'), html = document.documentElement, T = (p) => p[lang() === 'zh' ? 1 : 0], cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'); let open = false, i = 0, r = null, S = null, n = 0, k = 1, coming = false, last = 0, back = null;
  const face = (f) => ({ Familjen: '700 60px Familjen', Archivo: '700 60px Archivo', Core: '700 60px Core', Anybody: '700 60px Anybody', Pixel: '60px Pixel', Jost: '500 60px Jost' })[f];
  function redraw() { const said = paint(g, FLEET[i].id, r, n, lang() === 'zh', k * k * (3 - 2 * k)); w.stand?.write(); if (k >= 1) $('ow-read').textContent = said.join('. '); }
  function run(now) { if (!open || k >= 1) return; const dt = Math.min(.05, (now - last) / 1000); last = now; k = Math.min(1, k + dt / .7); redraw(); requestAnimationFrame(run); }
  function words() { if (!open) return; const [said, act] = S.steps[n]; $('ow-who').textContent = T(S.who); $('ow-say').textContent = T(said); $('ow-act').textContent = act ? T(act) : t('ownBack'); box.setAttribute('aria-label', T(S.who)); redraw(); }
  function act() {
    if (!open) return; const id = FLEET[i].id; if (n >= S.steps.length - 1) { leave(); return; } n++; k = w.calm ? 1 : 0; last = performance.now(); sound(n === S.steps.length - 1 ? 'bell' : 'drop'); if (id === 'nightshift') r.restock?.();
    if (id === 'keycraft' && n === 3) [15, 16, 17, 18, 19, 61].forEach((c, j) => setTimeout(() => open && tick(c), 260 + j * 150)); words(); requestAnimationFrame(run);
  }
  /** Turns the view round. from is where the keyboard goes afterwards. */
  async function enter(j, visit, from) {
    if (open || coming) return; coming = true; try { await Promise.all([w.owners(cv), document.fonts.load(face(OWNER[FLEET[j].id].font), 'Aa1').catch(() => {})]); } catch (e) { console.warn(e); coming = false; return; } coming = false; if (!html.classList.contains('aboard')) return;
    i = j; r = visit; S = OWNER[FLEET[j].id]; n = 0; k = 1; back = from; open = true; html.classList.add('owning'); box.hidden = false; box.style.setProperty('--rm', S.bar === '#ffffff' ? '#20242c' : S.bar); box.style.setProperty('--rma', S.acc === '#c8203c' ? '#fff04d' : S.accInk === '#ffffff' ? '#ffffff' : S.acc); $('ow-open').href = FLEET[j].url; w.turnRound(j, true); words(); sound('bell'); history.pushState({ owner: j }, ''); $('ow-back').focus({ preventScroll: true }); fit();
  }
  function leave(fromHistory) { if (!open) return; open = false; w.turnRound(i, false); html.classList.remove('owning'); box.hidden = true; if (!fromHistory && history.state?.owner != null) history.back(); back?.()?.focus({ preventScroll: true }); }
  /** Off the boat altogether: nothing to turn back to. */
  function drop() { if (open) { open = false; w.turnRound(i, false); html.classList.remove('owning'); box.hidden = true; } }
  function fit() { if (!open || !w.stand) return; const b = box.querySelector('.counter').getBoundingClientRect(), beside = b.left > innerWidth * .4; w.stand.side = beside ? (innerWidth - b.left) / innerWidth : 0; w.stand.low = beside ? .03 : Math.min(.6, (innerHeight - $('ow-say').getBoundingClientRect().top) / innerHeight); }
  function tap(x, y) { w.ray.setFromCamera({ x: x / w.w * 2 - 1, y: 1 - y / w.h * 2 }, w.cam); if (w.stand?.hit(w.ray.ray)) act(); else if (w.pick(x, y)?.who === 'cat') w.life.pet(); }
  $('ow-back').addEventListener('click', () => leave()); $('ow-act').addEventListener('click', act); addEventListener('resize', fit); addEventListener('popstate', (e) => { if (open && e.state?.owner == null) { if (e.state?.aboard != null) leave(true); else drop(); } });
  addEventListener('keydown', (e) => { if (!open) return; if (e.key === 'Escape') { e.stopImmediatePropagation(); leave(); } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.stopImmediatePropagation(); w.stand?.turn(e.key === 'ArrowLeft' ? -.2 : .2, 0); } else if (!['Tab', 'Enter', ' '].includes(e.key)) e.stopImmediatePropagation(); }, true);
  return { enter, leave, tap, drop, words: () => { words(); fit(); }, get open() { return open; } };
}
