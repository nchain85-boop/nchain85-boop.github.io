// Projects made for real businesses. They stay off the public site until the owner agrees in writing,
// even if they are published in the editor. To bring one back, delete its line here,
// run the "Backup copy" action, and take it out of HELD in harbour/source/js/fleet.js too.
export const HELD = [
  'ravenous',
  'hamlets',
  'ward-field',
  'shampooches',
  'dcs',
];

/** The projects that may be shown to the public. */
export const shown = (projects) => (projects ?? []).filter((p) => !HELD.includes(p.slug));
