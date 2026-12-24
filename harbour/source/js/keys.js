// How a key sounds, by its switch, its case and its lube. The same recipe as the real Keycraft Lab site: noise and a few ringing tones, no recordings.
const KIND = {
  red: { tones: [[245, .30, 34], [610, .20, 58], [1480, .13, 95]], noise: [2600, .34, 70], low: [420, .30, 46] },
  brown: { tones: [[205, .30, 32], [480, .22, 52], [1020, .10, 90]], noise: [1750, .30, 66], low: [340, .32, 44], bump: [3400, .20, 210] },
  thock: { tones: [[128, .46, 25], [232, .26, 36], [395, .08, 60]], noise: [620, .15, 78], low: [190, .48, 34] },
};
const WIDE = { 13: 2, 27: 1.5, 30: 1.75, 42: 2.25, 44: 2.25, 55: 1.75, 61: 6.25 }; // the long keys, which sound lower
let ac, out;
/** Key number j on the boat's keyboard goes down. */
export function strike(j, { sw = 'thock', box = 'alu', lube = 'light' } = {}) {
  try {
    if (!ac) { ac = new AudioContext(); const c = ac.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 4; out = ac.createGain(); out.gain.value = 1.15; out.connect(c).connect(ac.destination); } if (ac.state === 'suspended') ac.resume();
    const K = KIND[sw], at = ac.currentTime + .002, size = Math.min(1.35, 1 + ((WIDE[j] || 1) - 1) * .09), v = .95 + Math.random() * .1, pc = box === 'pc', g = ac.createGain(), pan = ac.createStereoPanner(), dry = { none: 1.25, light: .8, thick: .5 }[lube], t = at + (K.bump ? .013 : 0); g.gain.value = .9; pan.pan.value = ((j % 15) / 14 - .5) * .7; g.connect(pan).connect(out);
    const tone = (f, a, d) => { const o = ac.createOscillator(), e = ac.createGain(); o.frequency.setValueAtTime(f * 1.05, t); o.frequency.exponentialRampToValueAtTime(f, t + .02); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(a, t + .0012); e.gain.exponentialRampToValueAtTime(.0001, t + 5 / d); o.connect(e).connect(g); o.start(t); o.stop(t + 5.2 / d); };
    const hiss = (f, a, d, q, when = t) => { const n = Math.ceil(ac.sampleRate * 6 / d), b = ac.createBuffer(1, n, ac.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = (Math.random() * 2 - 1) * Math.exp(-i / ac.sampleRate * d); const s = ac.createBufferSource(), l = ac.createBiquadFilter(), e = ac.createGain(); s.buffer = b; l.type = q ? 'bandpass' : 'lowpass'; l.frequency.value = f; l.Q.value = q || .7; e.gain.value = a; s.connect(l).connect(e).connect(g); s.start(when); };
    if (K.bump) hiss(K.bump[0], K.bump[1] * dry, K.bump[2], 1.6, at); K.tones.forEach(([f, a, d], i) => tone(f * v / size * (pc ? .84 : 1), a * (i && pc ? .62 : 1), d * (pc ? 1.2 : 1))); if (!pc) tone(2350 * v, sw === 'thock' ? .008 : .035, 42);
    hiss(K.noise[0] * (pc ? .7 : 1), K.noise[1] * dry * (pc ? .8 : 1), K.noise[2], .9); hiss(K.low[0] / size, K.low[1], K.low[2], 0);
  } catch { /* no audio here: the keys still move */ }
}
