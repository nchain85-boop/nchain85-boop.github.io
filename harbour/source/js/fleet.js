// The boats, in the order you meet them. `slug` matches the project in the admin page when it has one there.
const L = 'https://nchain85-boop.github.io/';
export const FLEET = [
  { id: 'freshcoat', kind: 'shops', slug: 'fresh-coat', title: 'Fresh Coat', url: L + 'freshcoat/', hull: 'tub', paint: '#17463c', font: 'Familjen', ink: '#f4efe2',
    en: ['Order a cake you decorate yourself', 'Customers choose the size, cream and flavours, and the price follows. The baker gets each order with everything needed to make it.', 'Repaint the cake'], zh: ['自己动手装饰，再下单的蛋糕店', '顾客选择尺寸、奶油和口味，价格随之变化。烘焙师收到的每张订单都写清了制作所需的一切。', '给蛋糕换个颜色'] },
  { id: 'cover', kind: 'apps', slug: 'cover', title: 'Cover', url: L + 'cover/', hull: 'barge', paint: '#20242c', font: 'Archivo', ink: '#fff04d',
    en: ['Staff rotas that fill their own gaps', 'Someone calls in sick and the gap shows in red. The manager asks the best person, and they say yes on their phone.', 'Fill the gap'], zh: ['能自己补上空缺的排班应用', '有人请病假，空缺会标红。经理询问最合适的人，对方在手机上点一下就答应了。', '补上空缺'] },
  { id: 'halfwall', kind: 'shops', slug: 'halfwall', title: 'Halfwall', url: L + 'halfwall/', hull: 'barge', paint: '#1d4a7c', font: 'Familjen', ink: '#f4efe2',
    en: ['Furnish a whole flat before you buy', 'Turn the flat, swap the furniture and watch the total. Send the finished design to the studio.', 'Repaint the walls'], zh: ['先把整套公寓布置好，再决定买什么', '旋转公寓、更换家具，总价随时更新。完成后把设计发给工作室。', '给墙换个颜色'] },
  { id: 'thecore', kind: 'bookings', slug: 'the-core', title: 'The Core', url: L + 'thecore/', hull: 'barge', paint: '#5a60b8', font: 'Core', ink: '#ffffff',
    en: ['An arena you can take apart', 'Lift off the roof, find a seat and walk the route to it. Staff watch gates and queues from a control room.', 'Lift the layers'], zh: ['可以一层层拆开的场馆', '掀开屋顶，找到座位，沿路线走过去。工作人员在控制室查看入口和排队情况。', '掀开楼层'] },
  { id: 'keycraft', kind: 'shops', slug: 'keycraft', title: 'Keycraft Lab', url: L + 'keycraft/', hull: 'barge', paint: '#5b7f78', font: 'Anybody', ink: '#f7f0dc',
    en: ['Build a keyboard and hear it first', 'The price, weight and sound change with every part. The workshop gets a build sheet for each order.', 'Press the keys'], zh: ['先听声音，再买的定制键盘', '每换一个零件，价格、重量和声音都会变。工坊会收到每张订单的装配单。', '按一按键盘'] },
  { id: 'nightshift', kind: 'shops', slug: 'night-shift', title: 'Night Shift', url: L + 'nightshift/', hull: 'tub', paint: '#2a2a5c', font: 'Pixel', ink: '#ff8ac2',
    en: ['A corner shop drawn in pixels', 'Walk the aisles, fill a basket and pay at the till. The owner sees the same shelves and restocks the gaps.', 'Switch the sign'], zh: ['一间像素画的便利店', '逛货架、装篮子、去柜台付款。店主看到的是同一排货架，并补上空位。', '开关招牌'] },
  { id: 'wideshade', kind: 'shops', slug: 'wideshade', title: 'Wideshade', url: L + 'lampworks/', hull: 'tub', paint: '#2f4a3a', font: 'Jost', ink: '#f2c14e',
    en: ['Made-to-order lamps with bulk prices', 'Buyers set the shade, finish and quantity, and the drawing and price update. The sales desk replies with a quote.', 'Change the shade'], zh: ['按需定制的灯具，批量价即时可见', '买家设定灯罩、饰面和数量，图纸和价格随之更新。销售台回复报价。', '更换灯罩颜色'] },
];
/** Finished work that isn't on a boat and isn't in the admin page yet. */
export const EXTRA = [
  { slug: 'one-window', pic: 'stills/site-one-window.jpg', title: 'One Window', live_url: L + 'onewindow/', summary: 'A window seat you can sit at through a whole year', category: 'shops' },
  { slug: 'catwalk', pic: 'stills/site-catwalk.jpg', title: 'Catwalk', live_url: L + 'catwalk/', summary: 'Design a room for your cat, in 3D', category: 'shops' },
  { slug: 'one-street', pic: 'stills/site-one-street.jpg', title: 'One Street', live_url: L + 'onestreet/', summary: 'A 3D shopping street, from morning to rainy night', category: 'shops' },
  { slug: 'ten-square-metres', pic: 'stills/site-ten-square-metres.jpg', title: 'Ten Square Metres', live_url: L + '10sqm/', summary: 'A rented room made over on a small budget', category: 'shops' },
  { slug: 'hushwood', pic: 'stills/site-hushwood.jpg', title: 'Hushwood', live_url: L + 'hushwood/', summary: 'Tickets for a dark woodland attraction', category: 'bookings' },
];
/** Real businesses. They need the owner's written permission, so they never appear here, whatever the admin page says. */
export const HELD = ['ravenous', 'hamlets', 'ward-field', 'shampooches', 'dcs'];
const key = (u) => String(u ?? '').toLowerCase().replace(/^https?:\/\//, '').replace(/\/+$/, '');
const HELD_URLS = ['ravenous', 'hamlets', 'wffs', 'shampooches', 'dcs'].map((r) => key(L + r));
/** Everything to list: boats first in their own order, then the rest as the admin page orders them. No one appears twice. */
export function listFor(projects = []) {
  const ok = projects.filter((p) => p?.title && !HELD.includes(p.slug) && !HELD_URLS.includes(key(p.live_url))), seen = new Set(), out = [];
  const add = (p) => { const k = key(p.live_url) || p.slug; if (seen.has(k)) return; seen.add(k); out.push(p); };
  for (const f of FLEET) { const p = ok.find((q) => q.slug === f.slug || key(q.live_url) === key(f.url)); add({ ...p, category: p?.category || f.kind, slug: p?.slug ?? f.slug, title: f.title, summary: p?.summary || f.en[0], live_url: f.url, boat: f.id }); }
  ok.forEach(add); EXTRA.forEach(add); return out;
}
/** A link from the admin page is only used if it is an ordinary web address. */
export const safeUrl = (u) => { try { const q = new URL(u); return q.protocol === 'https:' || q.protocol === 'http:' ? q.href : ''; } catch { return ''; } };
