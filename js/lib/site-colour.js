/** One colour per project, matching its posts. Anything not listed uses the brand's ink. */
const COLOURS = {
  tresmaices: '#d6006c', '10oclock': '#c9b8f2', suhejames: '#ffe88a', bozhan: '#1f3f9e',
  pulse: '#4a3bc0', onestroke: '#17130f', betweentides: '#2c6a6c', 'daily-free-kick': '#1d7540',
  'shixu-shiyang': '#8a3214', lampworks: '#f0b02f', 'seasonal-flow': '#e3a789',
  homepass: '#8fdccf', 'framerate-lab': '#46d3df',
  '3dmodel': '#8a6534', 'autofilm-agent': '#f4c04a', ourwindow: '#d94f78', ravenous: '#d9695b',
  hamlets: '#5c9130', wffs: '#2f5d50', shampooches: '#a8215b', dcs: '#5a1526', cover: '#fff04d',
  inkmark: '#c3122f', pulseandform: '#d3ec6a', keycraft: '#d6c69d',
};
/** Finds the colour from the last part of the live address, then from the slug. */
export function siteColour(project) {
  const repo = String(project?.live_url ?? '').replace(/[?#].*$/, '').replace(/\/+$/, '').split('/').pop().toLowerCase();
  return COLOURS[repo] ?? COLOURS[project?.slug] ?? '#0b1f22';
}
