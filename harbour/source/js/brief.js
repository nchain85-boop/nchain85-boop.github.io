// Turns a visitor's answers into a boat, and into the enquiry Nigel receives.
export const NEEDS = ['shop', 'bookings', 'app', 'show', 'site'];
export const PAINTS = [['Vermilion', '朱红', '#d8432a'], ['Harbour green', '港湾绿', '#17543f'], ['Deep blue', '深蓝', '#1f4a86'], ['Buoy yellow', '浮标黄', '#e9b02e'], ['Slate', '石板灰', '#46545c'], ['Chalk', '粉白', '#e9e5da']];
export const NAME_MAX = 24;
export const blank = () => ({ name: '', needs: [], stage: '', paint: 0, about: '', person: '', email: '' });
/** Characters, not code units, so an emoji or a rare Chinese character counts once and is never cut in half. */
export const boatName = (s) => [...String(s ?? '').replace(/\s+/g, ' ').trim()].slice(0, NAME_MAX).join('');
/** How far along the boat is: 0 bare frame, 1 planked, 2 painted, and the gear it carries. */
export function build(b) { const needs = NEEDS.filter((n) => b.needs?.includes(n)); return { planks: needs.length > 0, paint: needs.length > 0 && b.painted ? b.paint : null, gear: needs.filter((n) => n !== 'site'), name: boatName(b.name) }; }
export function check(b) { const e = {}; if (!NEEDS.some((n) => b.needs?.includes(n))) e.needs = 1; if (!String(b.person ?? '').trim()) e.person = 1; if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(b.email ?? '').trim())) e.email = 1; if ([...String(b.about ?? '').trim()].length < 10) e.about = 1; return e; }
const LABEL = { shop: 'Online shop or ordering', bookings: 'Bookings', app: 'App or internal tool', show: '3D or interactive showpiece', site: 'Business website', new: 'Starting from nothing', old: 'Replacing an existing site', idea: 'Still deciding' };
/** Always written in English for Nigel, whatever language the visitor used, with a note saying which that was. */
export function message(b, lang = 'en') {
  const L = []; const n = boatName(b.name); if (n) L.push(`Business: ${n}`); L.push(`Needs: ${NEEDS.filter((x) => b.needs?.includes(x)).map((x) => LABEL[x]).join(', ')}`); if (LABEL[b.stage]) L.push(`Where they are: ${LABEL[b.stage]}`);
  if (b.painted) L.push(`Boat colour: ${PAINTS[b.paint]?.[0] ?? PAINTS[0][0]}`); L.push(`Site language: ${lang === 'zh' ? 'Chinese' : 'English'}`, '', String(b.about ?? '').trim()); return L.join('\n');
}
