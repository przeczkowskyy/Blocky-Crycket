// Dźwięki robocze liczone w przeglądarce (bez plików). Startują dopiero po pierwszym dotknięciu.
let A = null, out, rev, on = true, vacN = null;
const now = () => A.currentTime;
export const snd = {
  get on() { return on; },
  start() {
    if (A) { A.resume?.(); return; }
    try { A = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
    const c = A.createDynamicsCompressor(); c.threshold.value = -16; c.ratio.value = 5; out = A.createGain(); out.gain.value = on ? .55 : 0; out.connect(c).connect(A.destination);
    const n = A.sampleRate * 1.6, b = A.createBuffer(2, n, A.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3; }
    rev = A.createConvolver(); rev.buffer = b; const g = A.createGain(); g.gain.value = .32; rev.connect(g).connect(out);
  },
  toggle() { on = !on; if (A) out.gain.setTargetAtTime(on ? .55 : 0, now(), .03); return on; },
  osc(type, f0, f1, d, v = .3, o = {}) {
    if (!A) return; const t = now() + (o.at || 0), s = A.createOscillator(), g = A.createGain(); s.type = type; s.frequency.setValueAtTime(f0, t); s.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d * (o.bend || 1));
    g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + (o.a || .006)); g.gain.exponentialRampToValueAtTime(.0001, t + d); let n = s;
    if (o.lp) { const l = A.createBiquadFilter(); l.type = 'lowpass'; l.frequency.setValueAtTime(o.lp, t); o.lp2 && l.frequency.exponentialRampToValueAtTime(o.lp2, t + d); n.connect(l); n = l; }
    n.connect(g); g.connect(out); if (o.wet) g.connect(rev); s.start(t); s.stop(t + d + .05);
  },
  noise(f0, f1, d, v = .3, o = {}) {
    if (!A) return; const t = now() + (o.at || 0), n = Math.ceil(A.sampleRate * d), b = A.createBuffer(1, n, A.sampleRate), c = b.getChannelData(0); for (let i = 0; i < n; i++) c[i] = Math.random() * 2 - 1;
    const s = A.createBufferSource(); s.buffer = b; const f = A.createBiquadFilter(); f.type = o.type || 'bandpass'; f.Q.value = o.q || .9; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + d);
    const g = A.createGain(); g.gain.setValueAtTime(o.up ? .0001 : v, t); o.up ? g.gain.exponentialRampToValueAtTime(v, t + d * .95) : 0; g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(f).connect(g); g.connect(out); if (o.wet) g.connect(rev); s.start(t);
  },
  thump(v = .7) { this.osc('sine', 150, 42, .26, v); this.noise(900, 160, .09, v * .5, { type: 'lowpass' }); },
  slap(k = 0) { this.noise(2600, 900, .08, .7); this.osc('triangle', 260 + k * 60, 120, .12, .5); this.osc('square', 392 * 2 ** (k * 4 / 12), 392 * 2 ** (k * 4 / 12) * 1.01, .3, .11, { at: .05, lp: 3200, wet: 1 }); this.osc('square', 392 * 2 ** ((k * 4 + 7) / 12), 392 * 2 ** ((k * 4 + 7) / 12), .42, .1, { at: .12, lp: 3600, wet: 1 }); },
  pop(p = 1) { this.osc('sine', 260 * p, 820 * p, .11, .32); },
  whoosh(d = .4, v = .3) { this.noise(300, 2600, d, v, { q: .6 }); },
  rise(d = 1.2) { this.noise(200, 5200, d, .22, { up: 1, q: .7 }); this.osc('sawtooth', 90, 520, d, .09, { lp: 500, lp2: 4200, a: d * .8 }); },
  boom() { this.osc('sine', 110, 28, 1.1, 1, { wet: 1 }); this.noise(1600, 90, .8, .6, { type: 'lowpass', wet: 1 }); },
  win(k = 0) { const r = 261.6 * 2 ** ([0, 2, 5, 7, 9, 0][k] / 12), n = [0, 4, 7, 12, 16, 19, 24].slice(0, 3 + k); n.forEach((s, i) => { const f = r * 2 ** (s / 12); this.osc('triangle', f, f, .5 + k * .16, .24, { at: i * .07, wet: 1 }); this.osc('sawtooth', f, f, .36 + k * .1, .05, { at: i * .07, lp: 2600, wet: 1 }); }); },
  mew(p = 1, v = .22) { this.osc('sawtooth', 430 * p, 760 * p, .13, v * .8, { lp: 1500, lp2: 2600, a: .03 }); this.osc('sawtooth', 760 * p, 380 * p, .34, v, { at: .1, lp: 2600, lp2: 900, a: .04, wet: 1 }); },
  crowd() { for (let i = 0; i < 9; i++) setTimeout(() => this.mew(.8 + Math.random() * .8, .07), Math.random() * 500); },
  step() { this.noise(700 + Math.random() * 500, 240, .035, .14, { type: 'lowpass' }); },
  growl() { this.osc('sawtooth', 74, 38, 1.5, .5, { lp: 380, lp2: 900, a: .2, wet: 1 }); this.osc('square', 58, 44, 1.5, .22, { lp: 300, a: .2 }); this.noise(300, 900, 1.3, .3, { a: .3 }); },
  vac(k) {
    if (!A) return;
    if (k > 0 && !vacN) {
      const n = A.sampleRate * 2, b = A.createBuffer(1, n, A.sampleRate), c = b.getChannelData(0); for (let i = 0; i < n; i++) c[i] = Math.random() * 2 - 1;
      const s = A.createBufferSource(); s.buffer = b; s.loop = true; const f = A.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 500; f.Q.value = .5; const g = A.createGain(); g.gain.value = 0;
      const o = A.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 120; const l = A.createBiquadFilter(); l.type = 'lowpass'; l.frequency.value = 700; const og = A.createGain(); og.gain.value = .16; s.connect(f).connect(g); o.connect(l).connect(og).connect(g); g.connect(out); s.start(); o.start(); vacN = { s, o, f, g };
    }
    if (vacN) { const t = now(); vacN.g.gain.setTargetAtTime(k * .5, t, .12); vacN.f.frequency.setTargetAtTime(400 + k * 1100, t, .25); vacN.o.frequency.setTargetAtTime(90 + k * 170, t, .3); if (k <= 0) { const v = vacN; vacN = null; v.s.stop(t + 1); v.o.stop(t + 1); } }
  },
};
