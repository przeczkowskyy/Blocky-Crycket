// Otwieranie: karton, oczy w ciemności, łapa waląca w tabliczkę z szansą, promienie i oprawa odsłony.
import { THREE, Cat, Kit, MAT, clamp, mix, rnd, pick, rbox, box, ball, cyl, tor, slab, roundPoly } from './toys.js';
import { paint, paw, FONT } from './world.js';
import { ease } from './stage.js';
import { snd } from './sound.js';
import { TIERS, LADDER, tick } from './cats.js';

export const KRAFT = '#D09B5F', KRAFT2 = '#E0B179', INSIDE = '#7A4E2B';
export const arch = (w, h, y = 0) => { const s = new THREE.Shape(), r = w / 2; s.moveTo(-r, y); s.lineTo(r, y); s.lineTo(r, y + h - r); s.absarc(0, y + h - r, r, 0, Math.PI, false); s.lineTo(-r, y); return s; };

export function signText(t, bg, fg, edge) {
  return paint(720, 320, (g, w, h) => {
    const r = 46; g.clearRect(0, 0, w, h); g.fillStyle = bg; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, r); g.fill();
    g.globalAlpha = .12; g.fillStyle = '#000'; for (let i = 0; i < 26; i++) g.fillRect(0, i * 13, w, 3); g.globalAlpha = 1;
    g.lineWidth = 16; g.strokeStyle = edge; g.beginPath(); g.roundRect(20, 20, w - 40, h - 40, r - 12); g.stroke();
    let f = 190; g.textAlign = 'center'; g.textBaseline = 'middle'; do { g.font = `${f}px ${FONT}`; f -= 6; } while (g.measureText(t).width > w - 96);
    g.lineJoin = 'round'; g.lineWidth = 26; g.strokeStyle = '#2B1A24'; g.strokeText(t, w / 2, h / 2 + 14); g.fillStyle = fg; g.fillText(t, w / 2, h / 2 + 14);
  });
}

export class BoxShow {
  constructor(st, clips, fx, ui, battle) {
    Object.assign(this, { st, clips, fx, ui, battle, ease }); this.P = new THREE.Vector3(0, 0, -46);
    const g = this.g = new THREE.Group(); g.position.copy(this.P); g.visible = false; st.S.add(g);
    this.makeBox(); this.makeSign(); this.makeArm();
    this.props = new THREE.Group(); this.props.position.copy(this.P); st.S.add(this.props);
    // promienie za kotem
    this.rays = new THREE.Mesh(new THREE.PlaneGeometry(150, 150), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { a: { value: new THREE.Color() }, b: { value: new THREE.Color() }, t: { value: 0 }, k: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform vec3 a,b;uniform float t,k;void main(){float r=length(u),q=atan(u.y,u.x);float s=smoothstep(-.05,.05,sin(q*11.+t*.7));vec3 c=mix(a,b,s);c=mix(c*1.25+.12,c,smoothstep(0.,.42,r));gl_FragColor=vec4(c,k);\n#include <colorspace_fragment>\n}' }));
    this.rays.position.set(0, 7, this.P.z - 13); this.rays.visible = false; st.S.add(this.rays);
    this.shadowMat = new THREE.MeshBasicMaterial({ color: '#1A0D18', fog: false }); this.cur = null; this.t = 0; this.wig = 0; this.ready = false;
  }
  makeBox() {
    const B = this.box = new THREE.Group(); this.g.add(B); const W = 6, H = 4.6, D = 6, k = new Kit(), o = { mat: 'matt', g: .2 };
    k.add('b', rbox(W, H, .22, .06, 1), KRAFT, 0, H / 2, -D / 2, o).add('b', rbox(.22, H, D, .06, 1), KRAFT, W / 2, H / 2, 0, o).add('b', rbox(.22, H, D, .06, 1), KRAFT, -W / 2, H / 2, 0, o).add('b', rbox(W, .22, D, .06, 1), KRAFT, 0, .11, 0, o);
    const f = roundPoly([[-W / 2, 0], [W / 2, 0], [W / 2, H], [-W / 2, H]], .06); f.holes.push(arch(3.5, 2.9, .75)); k.add('b', slab(f, .24, .03, 14), KRAFT, 0, 0, D / 2, o);
    B.add(k.solid());
    const inn = new THREE.Mesh(new THREE.BoxGeometry(W - .3, H - .3, D - .3), new THREE.MeshBasicMaterial({ color: '#1C0F16', side: THREE.BackSide, fog: false })); inn.position.y = H / 2 + .12; B.add(inn); this.inner = inn;
    const decal = (w, h, x, y, z, ry, fn) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: paint(Math.round(w * 110), Math.round(h * 110), fn), transparent: true, roughness: .95, polygonOffset: true, polygonOffsetFactor: -2 })); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; B.add(m); return m; };
    const INKC = '#6B3A1C';
    decal(5.4, .8, 0, 4.05, D / 2 + .13, 0, (c, w, h) => { c.fillStyle = INKC; c.font = `${h * .82}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('MEOW INSIDE', w / 2, h / 2 + 5); });
    for (const s of [1, -1]) decal(.95, 1.7, s * 2.42, 1.7, D / 2 + .13, 0, (c, w, h) => { c.strokeStyle = c.fillStyle = INKC; c.lineWidth = 9; if (s > 0) { for (const x of [.3, .7]) { c.beginPath(); c.moveTo(w * x, h * .78); c.lineTo(w * x, h * .2); c.moveTo(w * (x - .15), h * .34); c.lineTo(w * x, h * .17); c.lineTo(w * (x + .15), h * .34); c.stroke(); } c.fillRect(w * .1, h * .84, w * .8, 9); } else paw(c, w / 2, h * .5, w * .44, INKC); });
    decal(4.4, 3.6, W / 2 + .13, 2.4, 0, Math.PI / 2, (c, w, h) => paw(c, w / 2, h / 2, h * .42, INKC)); decal(4.4, 3.6, -W / 2 - .13, 2.4, 0, -Math.PI / 2, (c, w, h) => paw(c, w / 2, h / 2, h * .42, INKC));
    // klapy: przód, tył, boki
    this.flaps = [[0, D / 2, W, D / 2, 0], [0, -D / 2, W, D / 2, Math.PI], [W / 2, 0, D, 2.2, Math.PI / 2], [-W / 2, 0, D, 2.2, -Math.PI / 2]].map(([x, z, w, l, ry], i) => {
      const h = new THREE.Group(), q = new THREE.Group(); h.position.set(x, H, z); h.rotation.y = ry; B.add(h); h.add(q);
      q.add(new Kit().add('f', rbox(w - .1, .14, l - .04, .05, 1), KRAFT2, 0, .03 - (i > 1 ? .1 : 0), -l / 2, { mat: 'matt', g: 0 }).solid()); return q;
    });
    this.tape = new Kit().add('t', rbox(1.05, .05, D + .1, .02), '#F1DEB4', 0, H + .13, 0, { mat: 'gloss', g: 0 }).add('t', rbox(1.05, 1.1, .05, .02), '#F1DEB4', 0, H - .4, D / 2 + .16, { mat: 'gloss', g: 0 }).solid(); this.tape.children.forEach(m => { m.castShadow = false; }); B.add(this.tape); this.tape.children[0].renderOrder = 1;
    // oczy w ciemności
    this.eyes = [1, -1].map(s => {
      const e = new THREE.Group(); e.position.set(s * .72, 2.15, 1.3); B.add(e); const m = new THREE.Mesh(ball(.95, 1.25, .2, 16), new THREE.MeshBasicMaterial({ color: '#FFE08A', toneMapped: false, fog: false })); e.add(m);
      const p = new THREE.Mesh(ball(.3, .92, .16, 12), new THREE.MeshBasicMaterial({ color: '#1C0F16', fog: false })); p.position.z = .08; e.add(p); return { e, m, p, s };
    });
    this.eye = { open: 0, x: 0, y: 0, c: new THREE.Color('#FFE08A') }; this.blink = 1;
    this.beam = new THREE.Mesh(new THREE.CylinderGeometry(9, 2.4, 24, 32, 1, true), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color() }, k: { value: 0 } }, vertexShader: 'varying float v;void main(){v=uv.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying float v;uniform vec3 c;uniform float k;void main(){gl_FragColor=vec4(c*1.4,k*pow(1.-v,1.6)*smoothstep(0.,.12,v)*.42);}' })); this.beam.position.y = H + 11.6; this.beam.visible = false; this.g.add(this.beam);
  }
  makeSign() {
    const s = this.sign = new THREE.Group(); s.position.set(0, 30, 4.4); this.g.add(s); this.board = new THREE.Group(); this.board.position.y = -21.4; s.add(this.board);
    this.board.add(new Kit().add('s', slab(roundPoly([[-3.6, -1.6], [3.6, -1.6], [3.6, 1.6], [-3.6, 1.6]], .5), .3, .06), KRAFT, 0, 0, 0, { mat: 'matt', g: 0 }).solid());
    this.faces = [0, Math.PI].map(r => { const m = new THREE.Mesh(new THREE.PlaneGeometry(7.1, 3.16), new THREE.MeshStandardMaterial({ transparent: true, roughness: .7, emissive: '#ffffff', emissiveIntensity: .22 })); m.position.z = r ? -.17 : .17; m.rotation.y = r; this.board.add(m); return m; });
    s.add(new Kit().add('s', cyl(.07, .07, 22, 6), '#EADFC8', 2.4, -9, 0).add('s', cyl(.07, .07, 22, 6), '#EADFC8', -2.4, -9, 0).solid());
    this.sw = { a: 0, v: 0, b: 0, w: 0, y: 14 }; this.tex = {};
  }
  write(t, c, fg = '#fff') { const k = t + c, x = this.tex[k] ||= signText(t, c, fg, c === '#17121C' ? '#fff' : 'rgba(255,255,255,.85)'); for (const f of this.faces) { f.material.map = x; f.material.emissiveMap = x; f.material.needsUpdate = true; } }
  makeArm() {
    const N = this.aN = 26, M = this.aM = 18, ix = []; for (let i = 0; i < N - 1; i++) for (let j = 0; j < M; j++) { const a = i * M + j, b = i * M + (j + 1) % M; ix.push(a, b, a + M, b, b + M, a + M); }
    const ag = new THREE.BufferGeometry(); ag.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * M * 3), 3)); ag.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N * M * 3), 3)); ag.setIndex(ix); this.arm = new THREE.Mesh(ag, new THREE.MeshStandardMaterial({ color: '#FFF8EC', roughness: .8 })); this.arm.castShadow = true; this.arm.frustumCulled = false; this.g.add(this.arm);
    const W = '#FFF8EC', K = '#F58A98', k = new Kit().add('p', ball(2.3, 2, 2.1), W, 0, .5, 0).add('p', ball(1, .85, .3), K, 0, .45, -.95, { g: 0 }); for (const [x, y] of [[-.78, 1.25], [0, 1.55], [.78, 1.25]]) k.add('p', ball(.9, .95, 1), W, x, y, 0).add('p', ball(.42, .46, .24), K, x, y + .02, -.47, { g: 0 });
    this.paw = k.solid(); this.g.add(this.paw); this.reach = 0; this.o3 = new THREE.Object3D(); this.cv = new THREE.CatmullRomCurve3([0, 1, 2, 3].map(() => new THREE.Vector3()));
  }
  pose(dt) {
    const u = this.reach, p = this.cv.points, L = (i, a, b) => p[i].set(mix(a[0], b[0], u), mix(a[1], b[1], u), mix(a[2], b[2], u)); this.arm.visible = this.paw.visible = u > .02;
    if (u > .02) {
      const q = clamp((u - .3) / .7); L(0, [0, 1.6, -1], [0, 1.6, .5]); L(1, [0, 1.6, .2], [.5, 1.9, 3.6]); L(2, [0, 1.65, 1.2], [1.3, 3.3, 6.6]); L(3, [0, 1.8, 2.1], [.9, 2.2, 6.4]); p[3].y = mix(p[3].y, this.hitY ?? 7.6, q * q); p[3].z = mix(p[3].z, 6.1, q); this.cv.updateArcLengths();
      const { aN: N, aM: M } = this, ps = this.arm.geometry.attributes.position, ns = this.arm.geometry.attributes.normal, q0 = this.q0 ||= new THREE.Vector3(), tg = this.tg ||= new THREE.Vector3(), sx = this.sx ||= new THREE.Vector3(), up = this.up ||= new THREE.Vector3();
      for (let i = 0; i < N; i++) { const t = i / (N - 1); this.cv.getPoint(t, q0); this.cv.getTangent(t, tg); sx.set(1, 0, 0).addScaledVector(tg, -tg.x).normalize(); up.crossVectors(tg, sx); const r = mix(.8, .68, t); for (let j = 0; j < M; j++) { const a = j / M * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), nx = sx.x * c + up.x * s, ny = sx.y * c + up.y * s, nz = sx.z * c + up.z * s; ps.setXYZ(i * M + j, q0.x + nx * r, q0.y + ny * r, q0.z + nz * r); ns.setXYZ(i * M + j, nx, ny, nz); } } ps.needsUpdate = ns.needsUpdate = true;
      this.paw.position.copy(p[3]); const t = this.cv.getTangent(1); this.paw.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), t);
    }
    // oczy
    this.blink -= dt; if (this.blink < 0) this.blink = rnd(1.4, 3.6); const b = this.blink < .14 ? .1 : 1, e = this.eye;
    for (const q of this.eyes) { q.e.scale.y += (Math.max(.02, e.open * b) - q.e.scale.y) * Math.min(1, dt * 26); q.e.visible = e.open > .02; q.m.material.color.copy(e.c); q.p.position.x = e.x * .2; q.p.position.y = e.y * .16; }
    // tabliczka: wahadło i obrót
    const s = this.sw; s.v += (-s.a * 34 - s.v * 1.9) * dt; s.a += s.v * dt; this.sign.rotation.x = s.a; this.sign.rotation.z = Math.sin(this.t * 1.3) * .012; this.board.rotation.y = s.b; this.board.scale.setScalar(1 + (s.p || 0)); s.p = (s.p || 0) * Math.exp(-dt * 9); this.sign.position.y = 30 + s.y;
    // drżenie kartonu
    const w = this.wig; this.box.rotation.z = Math.sin(this.t * 37) * .035 * w; this.box.rotation.x = Math.sin(this.t * 31 + 1) * .025 * w; this.box.position.y = Math.abs(Math.sin(this.t * 29)) * .22 * w;
  }
  /* ---- pomocnicy dla wejść kotów */
  flapsTo(a, d = .18, e = ease.back) { const f = this.flaps, s = f.map(q => q.rotation.x); this.tape.visible = false; return this.st.tween(d, u => f.forEach((q, i) => { q.rotation.x = mix(s[i], a * (i > 1 ? 1.08 : 1), u); }), e); }
  spawn(d) {
    const c = new Cat(this.clips, { ...d.cat, dress: d.dress }); c.root.position.copy(this.P); c.root.scale.setScalar(1.35); this.st.S.add(c.root); c.play('idle', { fade: 0 }); this.cur = { d, c, off: [], t: 0 }; return c;
  }
  mask(c, on) { c.root.traverse(o => { if (!o.isMesh) return; if (on) { o.userData.m ||= o.material; o.material = this.shadowMat; } else if (o.userData.m) { o.material = o.userData.m; o.userData.m = null; } }); for (const e of c.eyes) e.g.visible = !on; if (c.mouth) c.mouth.visible = !on; }
  async boxAway(d = .28) { const b = this.box; await this.st.tween(d, u => { b.scale.setScalar(1 - u * .999); b.position.y = u * 1.5; }, ease.in2); this.fx.puffs(0, 1.6, this.P.z, 9, 2.6); this.box.visible = false; }
  land(c, k = 1, col) { c.bump(-6.5 * k); this.fx.puffs(c.root.position.x, .3, c.root.position.z, Math.round(7 * k), Math.min(2.6, 2.1 * k), 8, col); this.st.shake(.75 * k); snd.thump(.6 + k * .2); }
  look(dy = 0, near = 1) { const t = this.st.tall, z = this.P.z; const q = this.st.far; this.st.go([0, 5 + dy + (q - 1) * 2, z + (t ? 13.4 : 14.4) * near * q], [0, (t ? 5.6 - 1.3 * clamp((this.st.a - .5) * 6) : 3.7) + dy, z], 40, 5); this.st.cam.tside = t ? 0 : .2; }
  signUp() { const s = this.sw, y = s.y; this.st.tween(.35, u => { s.y = mix(y, 16, u); }, ease.in2); }
  reveal(d, o = {}) {
    const k = d.tier, { fx, ui, st } = this, z = this.P.z; ui.flash(k === 5 ? '#FFD9A0' : '#fff', .3 + k * .05, .9); if (this.beam.visible) this.light(0, .12); snd.win(k); st.shake(.5 + k * .4); this.signUp(); ui.vignette(k > 1 ? .5 : .25);
    const u = this.rays.material.uniforms, R = TIERS[k].rays; u.b.value.set(R[0]); u.a.value.set(R[1]); if (!o.norays && !(o.ray < .9)) st.wait(.32).then(() => { this.battle.king.g.visible = false; }); this.rays.visible = !o.norays; st.tween(.3, q => { u.k.value = q * (o.ray ?? 1); });
    st.lamp.color.set(d.color); st.lamp.position.set(0, 7, z - 5); st.tween(.4, q => { st.lamp.intensity = q * 40; });
    if (!o.noconf) { fx.confetti(0, 5, z - 1, 26 + k * 22, [d.color, '#fff', '#FFC42E', '#F2384C', '#7CCFC0'], 19 + k * 3); if (k > 1) fx.sparks(0, 4.5, z, 16 + k * 10, [d.color, '#fff'], 20, .36); if (k > 2) fx.ring(0, .3, z, 24, .8, d.color); }
    ui.result(d); this.heroTo(1); const h = this.battle.hero; h.play('wiwat', { speed: 1.1 }); h.mood.happy = 1; h.bump(3); snd.mew(rnd(.9, 1.3));
  }
  /* ---- przebieg */
  reset() {
    this.g.visible = false; this.drop3(); this.props.clear(); this.rays.visible = false; this.battle.king.g.visible = true; this.rays.material.uniforms.k.value = 0; this.beam.visible = false; this.ready = false; this.wig = 0; this.reach = 0; this.eye.open = 0; Object.assign(this.sw, { a: 0, v: 0, b: 0, y: 16 });
    const st = this.st; st.dark = 0; st.lamp.intensity = 0; st.spotI = undefined; st.sky.set('#BFE4E2'); st.cam.tside = 0; this.battle.army.all[0].parent.children.forEach(o => { if (o.userData.hid) { o.visible = true; o.userData.hid = false; } });
  }
  drop3() { const c = this.cur; if (!c) return; for (const f of c.off) f(); c.c.root.removeFromParent(); c.c.root.traverse(o => { o.geometry?.dispose(); }); this.cur = null; this.props.clear(); }
  spot(k) { const t = this.st.tall, z = this.P.z; return t ? (k ? [-2.85, z - 2.2] : [-4.5, z + .4]) : [-6.4, z + 2.4]; }
  heroTo(k) { if (!this.st.tall) return; const p = this.battle.hero.root.position, a = [p.x, p.z], b = this.spot(k); this.st.tween(.3, u => { p.set(mix(a[0], b[0], u), Math.sin(u * Math.PI) * 1.4, mix(a[1], b[1], u)); }, ease.lin); }
  async heroIn() {
    const { st, ui, battle } = this, h = battle.hero, H = h.root; ui.count(null); st.focus.set(0, 0, this.P.z + 2); st.shadowR = 21; const d0 = st.dark; st.tween(.8, u => { st.dark = mix(d0, .5, u); }); ui.vignette(.6);
    this.view(); const a = [H.position.x, H.position.z], b = this.spot(0); h.play('bieg', { speed: 1.2 }); H.rotation.y = Math.atan2(b[0] - a[0], b[1] - a[1]);
    await st.tween(.5, u => { H.position.set(mix(a[0], b[0], u), 0, mix(a[1], b[1], u)); }, ease.io); h.play('idle'); H.rotation.y = st.tall ? .55 : 1.9; battle.fork.visible = false; h.mood.angry = 0; h.lookY = .6;
  }
  arrive() { return this.drop(); }
  view() { const t = this.st.tall, z = this.P.z; this.st.go([0, t ? 6.4 : 5.6, z + (t ? 18 : 17.5) * (1 + (this.st.far - 1) * .5)], [0, t ? 5.7 : 5.1, z], 40, 3.4); this.st.cam.tside = 0; }
  async drop() {
    const { st, fx, ui } = this, h = this.battle.hero; this.g.visible = true; this.ready = true; const b = this.box; this.sign.visible = true; b.visible = true; b.scale.setScalar(1); b.rotation.set(0, 0, 0); this.flaps.forEach(f => { f.rotation.x = 0; }); this.tape.visible = true; this.reach = 0; this.eye.open = 0; this.eye.c.set('#FFE08A'); this.eye.x = this.eye.y = 0; this.wig = 0; this.board.visible = true; this.sw.b = 0; this.write('? ? ?', KRAFT); this.box.position.y = 40; snd.osc('sine', 900, 260, .42, .12);
    const g = this.g; await st.tween(.42, u => { g.position.y = mix(38, 0, u); g.rotation.z = (1 - u) * .22; this.sw.y = 16; }, ease.in2); g.rotation.z = 0; snd.thump(1); snd.noise(500, 120, .25, .4, { type: 'lowpass' }); st.shake(1.5); fx.puffs(0, .4, this.P.z, 16, 3.4, 13); h.bump(5); h.mood.wide = 1.25;
    st.tween(.5, u => { const q = Math.sin(u * Math.PI * 2.5) * (1 - u) * .22; b.scale.set(1 + q * .7, 1 - q, 1 + q * .7); }, ease.lin); st.tween(.6, u => { this.sw.y = mix(16, 0, u); }, ease.bounce);
    await st.wait(.45); h.mood.wide = 1; this.eye.open = 1; snd.pop(1.3); ui.pop('?', 0, 6.4, this.P.z + 3);
  }
  raysOff() { this.heroTo(0); const { st } = this, u = this.rays.material.uniforms.k, k0 = u.value; this.battle.king.g.visible = true; st.lamp.intensity = 0; this.ui.vignette(.6); return st.tween(.22, q => { u.value = k0 * (1 - q); }).then(() => { this.rays.visible = false; }); }
  async exit() { if (this.cur) await this.leave(); else if (this.ready) await this.boxAway(); this.g.visible = false; this.ready = false; }
  async leave() { const { st } = this, c = this.cur.c, x = c.root.position.x; this.ui.result(null); this.raysOff(); this.view(); if (this.cur.d.leave) await this.cur.d.leave(this, c); c.mood.lid = 0; c.play('bieg', { speed: 1.5, fade: .08 }); snd.whoosh(.3, .2); const z = c.root.position.z, r = c.root.rotation.y; await st.tween(.42, q => { c.root.position.x = mix(x, 24, q); c.root.rotation.y = mix(r, Math.PI / 2, Math.min(1, q * 4)); c.root.position.y = Math.abs(Math.sin(q * 12)) * .5; }, ease.in2); this.drop3(); const h = this.battle.hero; h.play('idle'); h.mood.happy = 0; st.tween(.3, q => { st.dark = mix(st.dark, .5, q); }); this.ui.vignette(.6); }
  async slap(r, i, last) {
    const { st, fx } = this, T = TIERS[r.k]; this.eye.y = 1; const tease = last && r.k >= 2;
    this.wig = .25 + i * .14; await st.tween(.16, u => { this.reach = u * .3; }, ease.out); snd.pop(.8 + i * .1);
    if (tease) { await st.wait(.24); await st.tween(.22, u => { this.reach = .3 * (1 - u); }); this.eye.open = 0; this.wig = 0; await st.wait(.45 + r.k * .12); this.eye.open = 1.25; this.wig = .5 + r.k * .12; snd.rise(.35 + r.k * .1); await st.wait(.3 + r.k * .1); } else await st.wait(.06 + i * .04);
    await st.tween(tease ? .1 : .13, u => { this.reach = mix(tease ? 0 : .3, 1, u); }, ease.in2);
    // trafienie
    snd.slap(i); st.shake(.55 + i * .3 + (tease ? .7 : 0)); st.kick(-1.4 - i * .5); const s = this.sw, z = this.P.z + 5; s.v -= 1.5 + i * .3; s.p = .16 + i * .035; this.write(r.t, T.sign, T.fg); fx.sparks(0, 8.4, z, 10 + i * 6, [T.color, '#fff'], 15 + i * 3, .3); if (i) fx.ring(0, 8.4, z + .3, 5 + i * 1.6, .4, T.color, Math.PI / 2);
    this.eye.c.set(T.eye); st.lamp.color.set(T.color); st.lamp.position.set(0, 9, z + 2); st.lamp.intensity = 10 + i * 6; const h = this.battle.hero; h.bump(2 + i); h.mood.wide = 1 + i * .08; const n = Math.PI * 2 * (1 + (i > 1) + (tease ? 1 : 0));
    st.tween(.5 + i * .06, u => { s.b = n * u; }, ease.out).then(() => { s.b = 0; }); await st.wait(.05); await st.tween(.2, u => { this.reach = 1 - u; }, ease.io); await st.wait(last ? .22 : .16 + i * .05);
  }
  async open(d) {
    const { st, ui } = this; if (this.cur) { await this.leave(); await this.drop(); await st.wait(.15); } else if (!this.ready) await this.drop();
    this.view(); const r = [...LADDER.slice(0, d.tier), { t: d.odds, k: d.tier }];
    for (let i = 0; i < r.length; i++) await this.slap(r[i], i, i === r.length - 1);
    const T = TIERS[d.tier], pre = .3 + d.tier * .16; this.eye.open = d.tier > 1 ? 1.3 : 1; snd.rise(pre); this.beam.material.uniforms.c.value.set(T.color); await st.tween(pre, u => { this.wig = mix(.5, 1.5 + d.tier * .3, u); st.lamp.intensity = 8 + u * 30; });
    this.wig = 0; const c = this.spawn(d); this.cur.busy = true; await d.enter(this, c); if (this.cur) { this.cur.busy = false; this.cur.t = 0; } this.eye.open = 0; this.beam.visible = false; await st.wait(.7);
  }
  light(k, d = .15) { const u = this.beam.material.uniforms.k; this.beam.visible = true; const a = u.value; return this.st.tween(d, q => { u.value = mix(a, k, q); }); }
  update(dt) {
    this.t += dt; tick(dt, this.st); if (this.g.visible) this.pose(dt); this.rays.material.uniforms.t.value += dt; const c = this.cur; if (c) { if (!c.busy) { c.t += dt; c.d.idle?.(this, c.c, c.t, dt); } c.c.update(dt); }
  }
}
