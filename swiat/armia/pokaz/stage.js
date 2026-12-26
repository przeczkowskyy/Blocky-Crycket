// Scena i reżyser: render, światło, kamera, czas, krzywe ruchu.
import { THREE, clamp, mix, rnd } from './toys.js';

export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = Math.min(innerWidth, innerHeight) < 560;

/* krzywe */
export const ease = {
  lin: t => t, in: t => t * t * t, out: t => 1 - (1 - t) ** 3, io: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, in2: t => t * t, out2: t => 1 - (1 - t) ** 2,
  back: t => { const c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; }, bounce: t => { const n = 7.5625, d = 2.75; return t < 1 / d ? n * t * t : t < 2 / d ? n * (t -= 1.5 / d) * t + .75 : t < 2.5 / d ? n * (t -= 2.25 / d) * t + .9375 : n * (t -= 2.625 / d) * t + .984375; },
  elastic: t => t === 0 || t === 1 ? t : 2 ** (-10 * t) * Math.sin((t * 10 - .75) * 2.0944) + 1,
};

export class Stage {
  constructor(canvas) {
    const R = this.R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.02;
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
    this.px = Math.min(devicePixelRatio || 1, small ? 2 : 1.75);
    const S = this.S = new THREE.Scene();
    this.sky = new THREE.Color('#BFE4E2'); S.background = this.sky; S.fog = new THREE.Fog(this.sky, 95, 330);
    this.hemi = new THREE.HemisphereLight('#EAF7FF', '#E2A673', 1.25); S.add(this.hemi);
    const d = this.sun = new THREE.DirectionalLight('#FFEBC8', 2.7); d.castShadow = true; d.shadow.mapSize.set(small ? 1536 : 2048, small ? 1536 : 2048); d.shadow.bias = -.0006; d.shadow.normalBias = .05; d.shadow.radius = 3; S.add(d, d.target);
    this.spot = new THREE.SpotLight('#FFF3D8', 0, 80, .5, .7, 0); S.add(this.spot, this.spot.target);
    this.lamp = new THREE.PointLight('#ffffff', 0, 60, 1.2); S.add(this.lamp);
    this.env();
    this.C = new THREE.PerspectiveCamera(45, 1, .3, 700);
    this.cam = { p: new THREE.Vector3(0, 8, 18), l: new THREE.Vector3(0, 4, -20), f: 42, tp: new THREE.Vector3(0, 8, 18), tl: new THREE.Vector3(0, 4, -20), tf: 42, k: 4, sh: 0, side: 0, tside: 0, roll: 0 };
    this.focus = new THREE.Vector3(); this.shadowR = 44; this.dark = 0; this.t = 0; this.slow = 1; this.tw = new Set(); this.each = new Set(); this.freeze = 0;
    addEventListener('resize', () => this.size()); this.size();
  }
  env() {   // miękkie „softboxy” do odbić na plastiku i metalu
    const s = new THREE.Scene(), add = (c, k, w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
    s.background = new THREE.Color('#D9D3C4');
    add('#ffffff', 7, 7, 4, -4, 8, 5); add('#FFE3B0', 5, 3, 8, 9, 3, 3); add('#BFE9FF', 2.4, 4, 8, -9, 2, -2); add('#ffffff', 3, 10, 1.2, 0, 4, -9); add('#B77A46', .8, 22, 22, 0, -7, 0);
    const p = new THREE.PMREMGenerator(this.R); this.S.environment = p.fromScene(s, .035).texture; this.S.environmentIntensity = .55; p.dispose();
  }
  size() { const w = innerWidth, h = innerHeight; this.w = w; this.h = h; this.a = w / h; this.R.setPixelRatio(this.px); this.R.setSize(w, h, false); }
  get tall() { return this.a <= 1; }   // ta sama granica co układ napisów w index.html
  get far() { return this.tall ? 1 + .55 * clamp((this.a - .5) * 2) : 1; }   // niska ramka w pionie: kamera dalej, żeby postać zmieściła się między napisem a przyciskiem
  /* czas */
  tween(d, fn, e = ease.io) { return new Promise(r => { fn(e(0)); this.tw.add({ t: 0, d: Math.max(.0001, d), fn, e, r }); }); }
  wait(d) { return new Promise(r => this.tw.add({ t: 0, d, fn: null, r })); }
  every(fn) { this.each.add(fn); return () => this.each.delete(fn); }
  stop() { this.tw.clear(); this.each.clear(); this.slow = 1; }
  /* kamera */
  cut(p, l, f = 42) { const c = this.cam; c.p.set(...p); c.tp.set(...p); c.l.set(...l); c.tl.set(...l); c.f = c.tf = f; }
  go(p, l, f = 42, k = 4) { const c = this.cam; c.tp.set(...p); c.tl.set(...l); c.tf = f; c.k = k; }
  shake(v) { this.cam.sh = Math.min(3, Math.max(this.cam.sh, calm ? v * .15 : v)); }
  kick(f) { this.cam.f += calm ? 0 : f; }
  step(real) {
    const dt = real * this.slow; this.t += dt;
    for (const w of [...this.tw]) { w.t += dt; const u = Math.min(1, w.t / w.d); w.fn?.(w.e(u)); if (u >= 1) { this.tw.delete(w); w.r(); } }
    for (const f of [...this.each]) f(dt, real);
    const c = this.cam, q = 1 - Math.exp(-c.k * real);
    c.p.lerp(c.tp, q); c.l.lerp(c.tl, q); c.f = mix(c.f, c.tf, q); c.side = mix(c.side, c.tside, 1 - Math.exp(-5 * real)); c.sh *= Math.exp(-real * 5);
    const n = c.sh, t = this.t * 31, C = this.C;
    C.position.set(c.p.x + Math.sin(t * 1.1) * n * .5, Math.max(.6, c.p.y + Math.sin(t * 1.37 + 2) * n * .5), c.p.z);
    C.lookAt(c.l.x + Math.sin(t * .9 + 1) * n * .35, c.l.y + Math.sin(t * 1.21) * n * .35, c.l.z);
    C.rotateZ(c.roll + Math.sin(t * .8) * n * .012);
    // pion: tyle samo widać w poziomie co na szerokim ekranie w środku kadru
    const hmin = c.f * .86 * Math.PI / 180, v = 2 * Math.atan(Math.tan(hmin / 2) / this.a) * 180 / Math.PI;
    C.fov = Math.min(84, Math.max(c.f, v)); C.aspect = this.a;
    Math.abs(c.side) > .001 ? C.setViewOffset(this.w, this.h, -this.w * c.side, 0, this.w, this.h) : C.clearViewOffset();
    C.updateProjectionMatrix();
    // światło
    const k = this.dark; this.hemi.intensity = mix(1.25, .3, k); this.sun.intensity = mix(2.7, .35, k); this.S.environmentIntensity = mix(.55, .2, k); this.spot.intensity = this.spotI ?? mix(0, 3.4, k);
    this.S.fog.color.copy(this.sky); this.S.background = this.sky;
    const f = this.focus; this.sun.target.position.copy(f); this.sun.position.set(f.x + 26, f.y + 62, f.z + 34); this.spot.position.set(f.x + 5, f.y + 34, f.z + 14); this.spot.target.position.copy(f);
    const s = this.sun.shadow.camera, r = this.shadowR; if (s.right !== r) { s.left = -r; s.right = r; s.top = r; s.bottom = -r; s.near = 5; s.far = 170; s.updateProjectionMatrix(); }
  }
  render() { this.R.render(this.S, this.C); }
}
