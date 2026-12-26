// Pierwsze sekundy: prowadzisz armię, Król Odkurzacz wciąga wszystkich, zostajesz sam.
import { THREE, Cat, Kit, RAD, clamp, mix, rnd, pick, rbox, box, ball, cyl, cap, tor } from './toys.js';
import { Army, King, Fort, paint } from './world.js';
import { ease } from './stage.js';
import { snd } from './sound.js';

const small = Math.min(innerWidth, innerHeight) < 560;
export const N = small ? 118 : 163;

/* bohater: goły kot, ściereczka w kratkę zamiast peleryny i drewniana łyżka */
export function makeHero(clips) {
  const hero = new Cat(clips, {
    coat: 'orange', q: 2, dress: k => {
      k.add('UpperTorso', tor(.6, .13, 26, 8), '#EF3E4A', 0, .83, 0, { rx: 90, s: [1, .82, 1] }).add('UpperTorso', ball(.36, .3, .26), '#EF3E4A', 0, .76, .5).add('UpperTorso', rbox(.2, .4, .1, .05), '#FFF6EA', .13, .52, .55, { rz: 16 }).add('UpperTorso', rbox(.2, .36, .1, .05), '#EF3E4A', -.13, .54, .55, { rz: -18 });
      k.add('RightHand', cyl(.075, .085, 2.3, 12), '#C98A4B', 0, -.17, .5, { rx: 90, mat: 'gloss' }).add('RightHand', ball(.8, .3, 1.05), '#DDA05E', 0, -.17, 2.0, { mat: 'gloss' }).add('RightHand', ball(.56, .1, .76), '#A9692F', 0, -.05, 2.02);
    },
  });
  const tex = paint(128, 128, g => { g.fillStyle = '#FFF6EA'; g.fillRect(0, 0, 128, 128); g.fillStyle = 'rgba(239,62,74,.55)'; for (let i = 0; i < 4; i++) { g.fillRect(i * 32, 0, 16, 128); g.fillRect(0, i * 32, 128, 16); } });
  const geo = new THREE.PlaneGeometry(1.75, 2.1, 8, 10), cape = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: .85 }));
  cape.castShadow = true; hero.bones.UpperTorso.add(cape); hero.wind = .3;
  const p = geo.attributes.position, b = p.array.slice();
  const up = hero.update.bind(hero);
  hero.update = dt => {
    up(dt); const t = hero.t, w = hero.wind;
    for (let i = 0; i < p.count; i++) {
      const x = b[i * 3], v = (1.05 - b[i * 3 + 1]) / 2.1, a = v * (.16 + w * 1.25), wave = Math.sin(t * (4 + w * 11) - v * 5 + x * 1.4) * .16 * v * (.4 + w);
      p.setXYZ(i, x * (.72 + v * .45), .84 - Math.cos(a) * v * 2.0, -.56 - Math.sin(a) * v * 2.0 - .1 * v + wave);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  return hero;
}

export class Battle {
  constructor(st, clips, fx, ui) {
    Object.assign(this, { st, clips, fx, ui }); const S = st.S;
    this.army = new Army(S, clips, N); this.king = new King(S); this.fort = new Fort(S, fx);
    this.hero = makeHero(clips); S.add(this.hero.root);
    this.hero.root.traverse(o => { if (o.isMesh) o.castShadow = true; });
    const f = new Kit().add('f', rbox(.62, 11, .34, .16), '#EEF2F6', 0, 8.6, 0, { mat: 'metal' }).add('f', rbox(2.6, 1.7, .4, .18, 3), '#EEF2F6', 0, 2.8, 0, { mat: 'metal' });
    for (let i = 0; i < 4; i++) f.add('f', cyl(.16, .1, 3, 10), '#EEF2F6', -.99 + i * .66, 1, 0, { mat: 'metal' });
    this.fork = f.solid(); S.add(this.fork);
    // smugi powietrza
    this.air = new THREE.InstancedMesh(box(1, 1, 1), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .5, depthWrite: false, fog: false }), 90); this.air.frustumCulled = false; this.air.count = 0; S.add(this.air);
    this.gusts = Array.from({ length: 90 }, () => ({ u: Math.random(), a: rnd(6.3), r: rnd(4, 30), z: rnd(-34, 2), v: rnd(.7, 1.5) }));
    this.o = new THREE.Object3D(); this.maw = new THREE.Vector3(); this.v3 = new THREE.Vector3();
    this.layout();
  }
  layout() {
    const L = [];
    for (let r = 0; r < 13; r++) for (let c = -10; c <= 10; c++) { const x = c * 3.2 + (r % 2) * 1.6 + rnd(-.5, .5), z = -17 + r * 3.5 + rnd(-.6, .6); if (Math.abs(x) < (z > -7 ? 4.7 : 2.2)) continue; L.push([x, z, Math.hypot(x * 1.1, z - 1)]); }
    L.sort((a, b) => a[2] - b[2]); this.spots = L.slice(0, N);
  }
  reset() {
    const coats = this.army.coats; this.fort.reset(); this.fx.clear(); snd.vac(0);
    this.cats = this.spots.map(([hx, hz], i) => ({ hx, hz, x: hx, y: 0, z: hz, ry: Math.PI + rnd(-.12, .12), rx: 0, rz: 0, s: rnd(.9, 1.06), coat: coats[(i * 7 + (i >> 2)) % 6], set: 'cheer', ph: rnd(1), sp: rnd(.85, 1.2), st: 'idle', d: rnd(6.3) }));
    const k = this.king; k.g.position.set(0, 0, -134); k.g.rotation.y = 0; Object.assign(k.s, { wake: 0, rise: 0, open: 0, suck: 0, lid: 1, x: 0, y: 0 }); k.bulges = []; k.inside = []; k.g.visible = true;
    const h = this.hero; h.root.position.set(0, 0, 0); h.root.rotation.set(0, Math.PI, 0); h.root.scale.setScalar(1); h.root.visible = true; h.play('idle', { fade: 0 }); h.wind = .3; h.add = Object.fromEntries(Object.keys(h.add).map(b => [b, [0, 0, 0]])); Object.assign(h.mood, { wide: 1, open: 0, angry: .7, lid: 0, happy: 0 });
    this.fork.visible = false; this.air.count = 0; this.mode = 'idle'; this.speed = 0; this.follow = null; this.flag = 0; this.hold = 1; this.active = true; this.stepT = 0;
    this.st.dark = 0; this.st.lamp.intensity = 0; this.st.sky.set('#BFE4E2'); this.st.cam.tside = this.st.cam.side = 0;
  }
  update(dt) {
    const { hero, king, army, fort, st } = this, H = hero.root.position, C = st.C.position;
    army.begin();
    if (this.mode === 'run') {
      H.z -= this.speed * dt; hero.wind = clamp(this.speed / 24);
      this.stepT -= dt; if (this.stepT < 0) { this.stepT = .05; snd.step(); }
      for (const t of fort.towers) if (!t.dead && H.z - 9 < t.z) { fort.smash(t); st.shake(.8); snd.thump(.6); snd.noise(900, 200, .3, .3); this.ui.pop('+25', t.x, 9, t.z); }
    }
    if (this.follow) { const f = this.follow; st.go([f.p[0] + H.x * .4, f.p[1], f.p[2] + H.z], [f.l[0], f.l[1], f.l[2] + H.z], f.f, f.k || 5); }
    if (this.cats) for (const c of this.cats) {
      if (c.st === 'gone') continue;
      if (c.st === 'idle') { c.ph += dt * .95 * c.sp; c.y = 0; }
      if (c.st === 'run') { c.set = 'run'; c.ph += dt * 2.7 * c.sp * clamp(this.speed / 12, .3, 1.15); c.d += dt; c.x = mix(c.x, c.hx * .9 + Math.sin(c.d * 2) * .5, 1 - Math.exp(-dt * 2)); c.z = H.z + c.hz + Math.sin(c.d * 1.7 + c.hx) * 1.2; c.y = Math.abs(Math.sin(c.ph * 6.28)) * .35; }
      if (c.st === 'stop') { c.z = mix(c.z, H.z + c.hz, 1 - Math.exp(-dt * 4)); c.y = 0; c.ph = mix(c.ph, Math.floor(c.ph) + .02, 1 - Math.exp(-dt * 9)); c.set = 'cheer'; }
      if (c.st === 'panic') {
        c.set = 'run'; c.ph += dt * 5.5; const back = ((0 - c.ry + 9.4248) % 6.2832) - 3.1416; c.ry += back * (1 - Math.exp(-dt * 6)); c.x += Math.sin(c.d * 9 + this.sT * 11) * dt * 3;
        c.z -= dt * clamp(this.sT * 2.4 - .4, 0, 7); c.y = Math.abs(Math.sin(c.ph * 6.28)) * .3; if (this.sT > c.grab) { c.st = 'fly'; c.u = 0; c.p = [c.x, c.y, c.z]; c.w = rnd(5, 9) * (Math.random() < .5 ? 1 : -1); c.D = rnd(.85, 1.25) + Math.hypot(c.x, c.z - this.maw.z) * .008; if (Math.random() < .3) snd.mew(rnd(.9, 1.7), .08); }
      }
      if (c.st === 'fly') {
        c.u += dt / c.D; const u = Math.min(1, c.u), e = u * u * (.4 + .6 * u), m = this.maw, r = Math.sin(u * Math.PI) * (3 + Math.abs(c.p[0]) * .22), a = c.d + u * c.w;
        c.set = 'fly'; c.ph += dt * 4; c.x = mix(c.p[0], m.x, e) + Math.cos(a) * r; c.y = mix(c.p[1], m.y, 1 - (1 - e) ** 1.4) + Math.sin(a) * r * .7 + Math.sin(u * Math.PI) * 3; c.z = mix(c.p[2], m.z, e);
        c.rx += dt * c.w * .8; c.rz += dt * c.w; c.sc = mix(1, .34, u ** 4); if (c.u >= 1) { c.st = 'gone'; king.swallow(c.coat); this.ui.count(--this.left); if (Math.random() < .5) snd.pop(rnd(.7, 1.5)); continue; }
      }
      if (Math.hypot(c.x - C.x, c.y + 2 - C.y, c.z - C.z) < 8.5) continue;
      army.put({ ...c, s: c.s * (c.sc || 1) });
    }
    // bohater trzyma się widelca i powiewa jak flaga
    if (this.flag > 0) {
      const F = this.fork.position, t = this.st.t, k = this.flag, h = this.hold, A = hero.add, sw = 1 + (1 - h) * .9;
      hero.root.position.set(F.x + Math.sin(t * 7) * .22 * sw, 4.3 + Math.sin(t * 9) * .3 * sw, F.z - 2.72 - (1 - h) * .5); hero.root.rotation.set(Math.PI / 2 + Math.sin(t * 11) * .12 * sw, Math.sin(t * 6.3) * .1 * sw, Math.sin(t * 5) * .16 * sw, 'YXZ');
      A.LeftUpperArm = [-3.02, 0, -.1]; A.RightUpperArm = h < .34 ? [-1.1 + Math.sin(t * 25) * .6, 0, .5] : [-3.02, 0, .1]; A.Head = [-1.12 + Math.sin(t * 15) * .08, Math.sin(t * 10) * .12, 0];
      A.LeftUpperLeg = [.25 + Math.sin(t * 24) * .5, 0, 0]; A.RightUpperLeg = [.25 + Math.sin(t * 24 + 2.4) * .5, 0, 0]; A.LeftLowerLeg = [.35 + Math.sin(t * 24 - 1) * .4, 0, 0]; A.RightLowerLeg = [.35 + Math.sin(t * 24 + 1.4) * .4, 0, 0]; A.LowerTorso = [Math.sin(t * 13) * .08, 0, 0]; A.Tail = [1.5, 0, 0]; A.TailTip = [-1.35 + Math.sin(t * 20) * .3, 0, Math.sin(t * 17) * .4]; A.LeftEar = [1.1, 0, .2]; A.RightEar = [1.1, 0, -.2];
      this.hold = clamp(h - dt * .3, .1, 1); this.ui.hold(this.hold);
    }
    // smugi
    const s = king.s.suck; if (s > .05) {
      king.mawAt(this.maw); let n = 0; const o = this.o;
      for (const g of this.gusts) { g.u += dt * g.v * .9; if (g.u > 1) { g.u = 0; g.a = rnd(6.3); g.r = rnd(6, 32); g.z = rnd(-32, 4); } const P = u => { const q = u ** 1.7, r = g.r * (1 - q), a = g.a + q * 4.4; return this.v3.set(this.maw.x + Math.cos(a) * r, mix(Math.abs(Math.sin(a)) * g.r * .5 + .8, this.maw.y, q), mix(H.z + g.z + 14, this.maw.z, q)); }; const p = P(g.u); o.position.copy(p); const q = P(Math.min(1, g.u + .05)); const l = o.position.distanceTo(q); o.lookAt(q); const w = .13 * s * Math.sin(g.u * Math.PI); o.scale.set(w, w, l * 1.5); o.updateMatrix(); this.air.setMatrixAt(n++, o.matrix); }
      this.air.count = n; this.air.instanceMatrix.needsUpdate = true;
    } else this.air.count = 0;
    fort.update(dt, this.mode === 'run' ? H : null); hero.update(dt); king.update(dt, army); this.extra?.(army, dt); army.end();
  }
  tap() {   // mocniejsze stukanie w przycisk
    if (this.mode === 'run') { this.speed += 1.6; this.st.kick(.8); snd.mew(rnd(.9, 1.5), .12); const c = pick(this.cats); this.ui.pop('MEOW!', c.x, 6, c.z); }
    if (this.flag > 0) { this.hold = clamp(this.hold + .13, .1, 1); this.hero.bump(-1.6); snd.thump(.25); this.fx.sparks(this.fork.position.x, 4.4, this.fork.position.z, 4, ['#fff', '#FFD84D'], 9, .22); }
  }
  async play() {
    const { st, ui, hero, king, fx, fork } = this, H = hero.root.position, go = (n, d, o) => hero.play(n, { fade: d ?? .15, ...o });
    this.reset(); this.left = N; ui.clear(); ui.title(true); const tl = st.tall; st.focus.set(0, 0, -10); st.shadowR = 48;
    st.cut([0, 4.4, 30], [0, 6.5, -40], 40); tl ? st.go([0, 8.6, 17.5], [0, 7, -26], 42, 1.5) : st.go([0, 6.8, 14], [0, 2.6, -26], 44, 1.5);
    ui.button('CHARGE!', 'red'); await ui.press();
    // ---- szarża
    ui.title(false); ui.count(N); snd.crowd(); snd.rise(.6); st.kick(-5); go('wiwat', .1, { speed: 1.4 }); hero.mood.open = 1; hero.bump(2.4); st.shake(.5);
    await st.wait(.42);
    hero.mood.open = 0; go('bieg', .12, { speed: 1.25 }); ui.button('FASTER!', 'red'); this.mode = 'run'; this.speed = 7; for (const c of this.cats) c.st = 'run'; snd.whoosh(.6, .3); st.kick(9);
    this.follow = tl ? { p: [0, 6.4, 13.5], l: [0, 5.6, -22], f: 50, k: 4 } : { p: [0, 6.6, 12.5], l: [0, 2.8, -22], f: 50, k: 4 }; st.tween(1.1, u => { this.speed = Math.max(this.speed, mix(7, 21, u)); });
    const foc = st.every(() => st.focus.set(0, 0, H.z - 12));
    await new Promise(r => { const off = st.every(() => { if (H.z < -45) { off(); r(); } }); });
    // ---- skok przez bramę, zwolnione tempo
    ui.button(null); this.mode = 'leap'; this.follow = null; this.fort.blow(); snd.boom(); st.shake(2.2); st.slow = .26; go('skok', .05); hero.wind = .8; hero.bump(3);
    for (const t of this.fort.towers) this.fort.smash(t);
    st.go([2.2, 2.3, H.z + 8.5], [-.4, 6.6, H.z - 13], 54, 9); const z0 = H.z;
    for (const c of this.cats) c.st = 'run';
    await st.tween(.62, u => { H.z = mix(z0, z0 - 6.5, u); H.y = Math.sin(u * Math.PI) * 5.4; this.speed = 5; }, ease.lin);
    st.slow = 1; H.y = 0; hero.bump(-5); go('idle', .12); fx.puffs(0, .4, H.z, 8, 2.4); snd.thump(.6); hero.wind = .25; this.mode = 'look'; for (const c of this.cats) c.st = 'stop';
    // ---- schowek się budzi
    st.go([0, 4.6, H.z + 15], [0, 14, -100], 50, 2.6); hero.mood.angry = 0; hero.mood.wide = 1.18; hero.lookY = 1;
    king.look.set(0, 6, -20); snd.growl();
    st.tween(.5, u => { king.s.wake = u; king.s.lid = 1 - u * .55; }); await st.wait(.75);
    st.tween(.3, u => { king.s.lid = mix(.45, 0, u); }); ui.boss(true); snd.boom(); st.shake(1.4);
    st.tween(1.15, u => { king.g.position.z = mix(-134, -88, u); }, ease.out); st.tween(1.0, u => { king.s.rise = u; }, ease.back);
    const zb = H.z; go('bieg', .1, { speed: -1.1 }); st.tween(1.1, u => { H.z = mix(zb, -37, u); }, ease.out);
    st.go([0, 5.2, -17], [0, 15.5, -84], 54, 3); fx.puffs(-8, 2, -96, 10, 7, 14); fx.puffs(8, 2, -96, 10, 7, 14);
    await st.wait(1.1); go('idle', .1);
    st.tween(.25, u => { king.s.open = u; }, ease.back); snd.growl(); st.shake(2.4); st.kick(-6); await st.wait(.6);
    // ---- wciąganie
    foc(); st.focus.set(0, 0, -40); const m = king.mawAt(new THREE.Vector3()); this.maw.copy(m);
    const T = 4.1; const far = this.cats.map(c => Math.hypot(c.x, c.z - m.z)), lo = Math.min(...far), hi = Math.max(...far);
    this.cats.forEach((c, i) => { c.st = 'panic'; c.grab = .35 + (far[i] - lo) / (hi - lo) * (T - 1.1) + rnd(-.25, .35); });
    this.sT = 0; const run = st.every(dt => { this.sT += dt; });
    snd.vac(1); st.tween(.5, u => { king.s.suck = u; }); hero.mood.wide = 1.3; hero.mood.open = .9;
    // widelec spada ze stołu, bohater się łapie
    fork.visible = true; fork.rotation.set(0, .7, .05); fork.position.set(0, 60, -30.6); await st.tween(.34, u => { fork.position.y = mix(48, -.9, u); }, ease.in2);
    snd.thump(1); snd.osc('triangle', 1900, 1500, .5, .2, { wet: 1 }); st.shake(1.3); fx.puffs(0, .3, -30.6, 7, 2); fx.burst(0, .5, -30.6, 10, ['#FFF1D8', '#F2CDA0'], 13, .6);
    st.tween(.7, u => { fork.rotation.z = .05 + Math.sin(u * 26) * .08 * (1 - u); });
    hero.root.rotation.y = 0; go('bieg', .08, { speed: 2 }); const z1 = H.z; await st.tween(.26, u => { H.z = mix(z1, -33.2, u); }, ease.out);
    ui.button('HOLD ON!', 'gold'); hero.clip = null; hero.w = 1; hero.wind = 1; this.hold = .85; this.flag = 1; ui.hold(1);
    tl ? st.go([-9, 6.6, -13.5], [4.1, 8.4, -56], 60, 3.4) : st.go([-7.8, 5.4, -20.5], [3.6, 7.6, -56], 58, 3.4);
    await st.wait(T - .6); await st.wait(.9);
    // ---- pełny
    run(); ui.button(null); ui.hold(0); ui.count(null); this.cats.forEach(c => { if (c.st !== 'gone') { c.st = 'gone'; king.swallow(c.coat); } });
    snd.vac(0); st.tween(.35, u => { king.s.suck = 1 - u; king.s.open = 1 - u; });
    this.flag = 0; hero.add = Object.fromEntries(Object.keys(hero.add).map(b => [b, [0, 0, 0]])); hero.root.rotation.set(0, 0, 0); const y1 = H.y; H.z = -33.6; go('trafienie', .1, { speed: .9 });
    await st.tween(.3, u => { H.y = mix(y1, 0, u); }, ease.in2); hero.bump(-7); snd.thump(.8); fx.puffs(H.x, .3, H.z, 9, 2.2); hero.wind = .1; hero.mood.open = 0; st.tween(.75, u => { fork.rotation.z = mix(.05, -1.5, u); fork.position.y = mix(-.9, .1, u); }, ease.bounce).then(() => 0); snd.osc('triangle', 1700, 1500, .6, .22, { at: .28, wet: 1 }); snd.thump(.4);
    await st.wait(.35); // beknięcie
    st.tween(.5, u => { king.lid.rotation.x = -Math.sin(u * Math.PI) * .5; }); st.tween(.3, u => { king.s.open = Math.sin(u * Math.PI) * .9; }); snd.osc('sawtooth', 95, 48, .55, .5, { lp: 420, a: .03 }); fx.puffs(0, 31, -88, 6, 4, 6, '#E8DDF2'); st.shake(.7);
    ui.big('CATS TAKEN', N); await st.wait(.95);
    // ---- wraca do schowka z kotami, widać je do końca gry
    ui.boss(false); king.s.lid = .35; hero.root.rotation.y = Math.PI; go('idle', .2); hero.mood.wide = 1; hero.lookY = .6;
    st.tween(2.2, u => { king.g.position.z = mix(-88, -124, u); king.s.rise = 1 - u * .8; }, ease.io); tl ? st.go([1.9, 4.6, -20.5], [-.5, 9, -80], 46, 1.8) : st.go([4.6, 3.5, -25], [-1.4, 8.4, -80], 46, 1.8);
    await st.wait(1.25); ui.big('GET THEM BACK'); hero.mood.angry = .9; go('wiwat', .2, { speed: .9 }); snd.win(1); await st.wait(1.25); go('idle', .3);
    ui.big(null);
  }
  // szybkie ustawienie sceny po bitwie (dla przycisku „do pudeł”)
  skip() {
    this.reset(); const { king, hero } = this; this.cats.forEach(c => { c.st = 'gone'; }); this.fort.g.visible = false; king.g.position.z = -124; Object.assign(king.s, { wake: 1, rise: .2, lid: .35, open: 0, suck: 0 });
    king.inside = this.cats.slice(0, 40).map(c => ({ coat: c.coat, a: rnd(6.3), r: rnd(1.6, 4.3), y: rnd(-4.6, 4.6), w: rnd(2, 4.4), ph: rnd(1), rx: rnd(-.8, .8), rz: rnd(-.8, .8) })); hero.root.position.set(0, 0, -33.6); hero.mood.angry = 0; this.ui.clear(); this.fork.visible = true; this.fork.position.set(0, -.9, -30.6); this.mode = 'done'; this.st.focus.set(0, 0, -44);
  }
}
