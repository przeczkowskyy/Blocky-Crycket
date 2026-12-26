// Świat: kuchnia widziana oczami kota, kocia armia, twierdza z puszek i Król Odkurzacz.
import { THREE, Kit, MAT, RAD, clamp, mix, rnd, pick, rbox, box, ball, cyl, cap, tor, lathe, tri, star, slab, roundPoly, merge, body, sample, RIG, COATS } from './toys.js';

/* ------------------------------------------------------------------ obrazki rysowane kodem */
export function paint(w, h, fn, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); fn(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); }
  return t;
}
export const FONT = '"Luckiest Guy", "Arial Black", sans-serif';
export function paw(g, x, y, r, color, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = color;
  g.beginPath(); g.ellipse(0, r * .28, r * .56, r * .46, 0, 0, 7); g.fill();
  for (const [a, b, s] of [[-.62, -.2, .2], [-.24, -.62, .23], [.24, -.62, .23], [.62, -.2, .2]]) { g.beginPath(); g.ellipse(a * r, b * r, s * r, s * r * 1.25, a * .5, 0, 7); g.fill(); }
  g.restore();
}

/* ------------------------------------------------------------------ kuchnia */
export function kitchen(scene) {
  const G = new THREE.Group(); scene.add(G);
  const tile = paint(1024, 1024, (g, w) => {
    const n = 4, s = w / n;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      g.fillStyle = (x + y) % 2 ? '#F2CDA0' : '#FFF1D8'; g.fillRect(x * s, y * s, s, s);
      const q = g.createLinearGradient(x * s, y * s, (x + 1) * s, (y + 1) * s); q.addColorStop(0, 'rgba(255,255,255,.22)'); q.addColorStop(.5, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(150,80,30,.10)');
      g.fillStyle = q; g.fillRect(x * s, y * s, s, s);
      g.strokeStyle = 'rgba(140,84,44,.42)'; g.lineWidth = 7; g.strokeRect(x * s, y * s, s, s);
      g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 3; g.strokeRect(x * s + 7, y * s + 7, s - 14, s - 14);
    }
  }, 14);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(560, 560), new THREE.MeshStandardMaterial({ map: tile, roughness: .38, envMapIntensity: .45 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; G.add(floor);

  const Y = '#7CCFC0', Y2 = '#97E0D1', W = '#FFF7E8', K = new Kit();
  // szafki po bokach otwartego schowka
  for (const s of [1, -1]) for (let i = 0; i < 4; i++) {
    const x = s * (52 + i * 50);
    K.add('a', rbox(48, 74, 30, 2, 2), Y, x, 49, -112, { mat: 'gloss', g: .1 });
    K.add('a', rbox(41, 48, 3, 1.6, 2), Y2, x, 38, -96.4, { mat: 'gloss', g: .08 });
    K.add('a', rbox(41, 13, 3, 1.6, 2), Y2, x, 74, -96.4, { mat: 'gloss', g: .08 });
    K.add('a', ball(4.6), '#FFFFFF', x - s * 15, 54, -93, { mat: 'gloss' }).add('a', rbox(11, 2.6, 2.6, 1.2), '#FFFFFF', x, 74, -93.6, { mat: 'gloss' });
    K.add('a', box(50, 12, 26), '#6B3F1F', x, 6, -114, { g: .4 });
  }
  // schowek: ciemne wnętrze, ościeżnica, dwa otwarte skrzydła
  K.add('a', box(58, 260, 2), '#2A1826', 0, 128, -150, { g: .3 }).add('a', box(2, 260, 44), '#3A2233', 28, 128, -128, { g: .3 }).add('a', box(2, 260, 44), '#3A2233', -28, 128, -128, { g: .3 });
  for (const s of [1, -1]) {
    K.add('a', rbox(5, 92, 6, 1.4, 2), W, s * 27, 46, -98, { mat: 'gloss' });
    K.add('a', rbox(25, 84, 3.4, 1.4, 2), Y, s * 38.6, 43, -88.6, { ry: s * -52, mat: 'gloss', g: .1 });
    K.add('a', rbox(17, 34, 1.6, 1.2, 2), Y2, s * 38.1, 62, -86.6, { ry: s * -52, mat: 'gloss' }).add('a', rbox(17, 30, 1.6, 1.2, 2), Y2, s * 38.1, 22, -86.6, { ry: s * -52, mat: 'gloss' });
  }
  K.add('a', rbox(60, 6, 8, 1.4, 2), W, 0, 91, -98, { mat: 'gloss' });
  K.add('a', rbox(420, 6, 38, 1.4, 2), '#8C5A33', 0, 97, -110, { mat: 'gloss', g: .1 });
  // nogi stołu i krzesła
  for (const [x, z, r] of [[40, -34, 6], [-44, -44, 6], [58, 26, 5], [-56, 20, 5]]) {
    K.add('a', rbox(r, 120, r, 1.6, 2), '#B9773F', x, 60, z, { g: .22 }).add('a', rbox(r + 1.6, 3, r + 1.6, .8, 2), '#8C5A33', x, 1.5, z);
  }
  // rzeczy na podłodze
  K.add('a', lathe([[0, 0], [7.4, 0], [8.4, .5], [6.6, 5], [6, 5], [5.6, 1.6], [0, 1.4]], 34), '#FF6B5E', 27, 0, -10, { mat: 'gloss', g: .1 }).add('a', ball(11, 3, 11), '#7A4A2A', 27, 2.6, -10, { g: .2 });
  for (let i = 0; i < 26; i++) { const a = rnd(6.3), q = Math.sqrt(Math.random()) * 4.4; K.add('a', tri(1.5, 1.2, .7, .3, .2), pick(['#C77B3B', '#A95F2B', '#E09A52']), 27 + Math.cos(a) * q, 3.9 + rnd(.5), -10 + Math.sin(a) * q, { rx: rnd(360), ry: rnd(360) }); }
  K.add('a', ball(9, 9, 9, 20), '#FF7FA0', -27, 4.5, -16);
  for (let i = 0; i < 16; i++) K.add('a', tor(4.35 - Math.abs(i % 4 - 1.5) * .3, .32, 34, 6), i % 2 ? '#FF9DB6' : '#F2628A', -27, 4.5, -16, { rx: i * 47, ry: i * 71, rz: i * 23 });
  K.add('a', tor(5, .3, 30, 6, 4), '#FF7FA0', -21, .3, -10, { rx: 90, rz: 40 });
  const still = K.solid(); G.add(still);
  still.traverse(o => { if (o.isMesh) o.castShadow = true; });

  // światło z okna na podłodze
  const win = paint(256, 256, g => { g.fillStyle = '#000'; g.fillRect(0, 0, 256, 256); g.filter = 'blur(5px)'; g.fillStyle = '#fff'; for (const x of [22, 134]) for (const y of [22, 134]) g.fillRect(x, y, 98, 98); });
  for (const [x, z, s, r] of [[-15, -30, 34, .5], [20, 8, 26, .5]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s * 1.5), new THREE.MeshBasicMaterial({ map: win, color: '#FFDFA0', transparent: true, opacity: .2, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    m.rotation.set(-Math.PI / 2, 0, r); m.position.set(x, .05, z); G.add(m);
  }
  return G;
}

/* ------------------------------------------------------------------ twierdza: rzeczy, które się rozlatują */
const label = (txt, bg, fg, sub) => paint(256, 256, (g, w, h) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.fillRect(0, 26, w, 14); g.fillRect(0, h - 40, w, 14);
  g.font = '60px ' + FONT; g.textAlign = 'center'; g.fillText(txt, w / 2, 122); g.font = '34px ' + FONT; g.fillText(sub, w / 2, 176);
});
export class Fort {
  constructor(scene, fx) {
    this.g = new THREE.Group(); scene.add(this.g); this.fx = fx; this.bits = []; this.towers = [];
    this.build();
  }
  piece(obj, x, y, z, ry = 0) { obj.position.set(x, y, z); obj.rotation.y = ry; this.g.add(obj); obj.userData.home = [x, y, z, ry]; this.bits.push(obj); return obj; }
  build() {
    const Z = -56;
    const can = (c, l) => {
      const g = new Kit().add('c', cyl(2.6, 2.6, .5, 26), '#E9EDF2', 0, 3.05, 0, { mat: 'metal' }).add('c', cyl(2.6, 2.6, .5, 26), '#E9EDF2', 0, -3.05, 0, { mat: 'metal' }).add('c', tor(2.5, .16, 26, 6), '#FFFFFF', 0, 3.3, 0, { rx: 90, mat: 'metal' }).solid();
      const m = new THREE.Mesh(new THREE.CylinderGeometry(2.52, 2.52, 5.8, 26, 1, true), new THREE.MeshStandardMaterial({ map: l, roughness: .35 })); m.castShadow = m.receiveShadow = true; m.rotation.y = -1.6; g.add(m); return g;
    };
    const cans = [label('NO', '#2E9E8F', '#FFF3D6', 'CATS'), label('DOG', '#E4483F', '#FFF3D6', 'FOOD'), label('PLUM', '#5B3A7E', '#FFE08A', 'JAM'), label('BEANS', '#3E7CC2', '#FFF3D6', '')];
    const cereal = (t, bg, fg, sub) => { const m = new THREE.Mesh(rounded(9, 13, 3.4), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial(i === 4 ? { map: t2(t, bg, fg, sub), roughness: .6 } : { color: bg, roughness: .6 }))); m.castShadow = m.receiveShadow = true; return m; };
    const rounded = (w, h, d) => new THREE.BoxGeometry(w, h, d);
    const t2 = (t, bg, fg, sub) => paint(256, 370, (g, w, h) => {
      g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.arc(w / 2, 235, 116, 0, 7); g.fill();
      g.fillStyle = fg; g.textAlign = 'center'; g.font = '62px ' + FONT; g.fillText(t, w / 2, 92); g.font = '32px ' + FONT; g.fillText(sub, w / 2, 340);
      g.fillStyle = '#FFF6E2'; g.beginPath(); g.ellipse(w / 2, 246, 84, 34, 0, 0, 7); g.fill(); for (let i = 0; i < 16; i++) { g.strokeStyle = ['#E8A33C', '#C9772B'][i % 2]; g.lineWidth = 8; g.beginPath(); g.arc(w / 2 + rnd(-62, 62), 238 + rnd(-16, 10), 10, 0, 7); g.stroke(); }
    });
    // mur
    [[-27, 0], [-21.4, 1], [21.4, 2], [27, 3]].forEach(([x, i]) => { this.piece(can(0, cans[i]), x, 3.3, Z, rnd(-.3, .3)); this.piece(can(0, cans[(i + 1) % 4]), x + rnd(-.4, .4), 9.9, Z, rnd(-.3, .3)); });
    this.piece(cereal('CRUNCH', '#FF8A3D', '#FFF6E2', 'dog flavour'), -13.6, 6.5, Z - .5, .12); this.piece(cereal('POPS', '#3FA7D6', '#FFF6E2', '0% fish'), 13.6, 6.5, Z - .5, -.12);
    // brama z deski z zakazem kotów
    const sign = new THREE.MeshStandardMaterial({ map: paint(512, 400, (g, w, h) => {
      const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#D79A5C'); l.addColorStop(1, '#B97A3F'); g.fillStyle = l; g.fillRect(0, 0, w, h);
      g.strokeStyle = 'rgba(110,60,20,.35)'; g.lineWidth = 4; for (let i = 1; i < 6; i++) { g.beginPath(); g.moveTo(0, i * 66); g.bezierCurveTo(170, i * 66 + rnd(-14, 14), 340, i * 66 + rnd(-14, 14), w, i * 66); g.stroke(); }
      const x = w / 2, y = 198; g.fillStyle = '#FFF7E6'; g.beginPath(); g.arc(x, y, 146, 0, 7); g.fill();
      g.fillStyle = '#3A2A33'; g.beginPath(); g.moveTo(x - 84, y - 96); g.lineTo(x - 30, y - 54); g.lineTo(x + 30, y - 54); g.lineTo(x + 84, y - 96); g.lineTo(x + 80, y + 20); g.quadraticCurveTo(x + 66, y + 82, x, y + 84); g.quadraticCurveTo(x - 66, y + 82, x - 80, y + 20); g.closePath(); g.fill();
      g.fillStyle = '#FFF7E6'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(x + s * 34, y - 2, 13, 17, 0, 0, 7); g.fill(); }
      g.strokeStyle = '#EF3E4A'; g.lineWidth = 30; g.beginPath(); g.arc(x, y, 146, 0, 7); g.moveTo(x - 103, y - 103); g.lineTo(x + 103, y + 103); g.stroke();
    }), roughness: .6 });
    const wood = new THREE.MeshStandardMaterial({ color: '#C08649', roughness: .7 });
    for (const s of [-1, 1]) {
      const geo = new THREE.BoxGeometry(8.6, 13.4, 1.6), uv = geo.attributes.uv; for (let i = 16; i < 20; i++) uv.setX(i, uv.getX(i) / 2 + (s > 0 ? .5 : 0));
      const m = new THREE.Mesh(geo, [wood, wood, wood, wood, sign, wood]); m.castShadow = m.receiveShadow = true; const o = this.piece(m, s * 4.35, 6.7, Z + 1); o.userData.gate = s;
    }
    // wieżyczki: spryskiwacze na gąbkach
    for (const [x, z] of [[-9.5, -40], [9.5, -34], [-20, -47], [20, -47]]) this.tower(x, z);
  }
  tower(x, z) {
    const g = new THREE.Group(); g.position.set(x, 0, z); this.g.add(g);
    const parts = [
      new Kit().add('s', rbox(5.6, 2.6, 4, .5, 2), '#FFD84D').add('s', rbox(5.6, .9, 4.02, .3, 2), '#3DAA6D', 0, 1.6, 0).solid(),
      new Kit().add('s', rbox(3.3, 5.4, 2.6, 1, 3), '#69D2F2', 0, 0, 0, { mat: 'gloss', g: .25 }).add('s', rbox(2.4, 2, .2, .3), '#FFFFFF', 0, -.2, 1.3).add('s', ball(.9, 1.2, .3), '#3AA0DC', 0, -.2, 1.42, { mat: 'gloss' }).solid(),
      new Kit().add('s', cyl(.7, 1.2, 1, 18), '#FFFFFF', 0, -1.2, 0, { mat: 'gloss' }).add('s', rbox(1.7, 1.6, 4.4, .6, 3), '#FF5A4E', 0, 0, .5, { mat: 'gloss' }).add('s', cyl(.42, .55, .9, 14), '#FFFFFF', 0, .1, 3, { rx: 90, mat: 'gloss' }).add('s', rbox(.6, 2, .5, .2), '#FFFFFF', 0, -1.3, 1.6, { rx: 24, mat: 'gloss' })
        .add('s', ball(.62, .7, .2), '#2A1A2E', .42, .5, 2.72, { mat: 'gloss' }).add('s', ball(.62, .7, .2), '#2A1A2E', -.42, .5, 2.72, { mat: 'gloss' }).add('s', rbox(.8, .22, .3, .08), '#B9312B', .42, .92, 2.76, { rz: 20 }).add('s', rbox(.8, .22, .3, .08), '#B9312B', -.42, .92, 2.76, { rz: -20 }).solid(),
    ];
    [1.3, 5, 9].forEach((y, i) => { parts[i].position.y = y; g.add(parts[i]); parts[i].userData.home = [0, y, 0, 0]; });
    this.towers.push({ g, parts, x, z, dead: false, t: rnd(1) });
  }
  reset() {
    this.g.visible = true;
    for (const b of [...this.bits, ...this.towers.flatMap(t => t.parts)]) { const [x, y, z, r] = b.userData.home; b.position.set(x, y, z); b.rotation.set(0, r, 0); b.scale.setScalar(1); b.visible = true; b.userData.v = null; }
    for (const t of this.towers) t.dead = false;
  }
  fling(o, vx, vy, vz) { o.userData.v = { x: vx, y: vy, z: vz, a: rnd(-7, 7), b: rnd(-7, 7), c: rnd(-7, 7), t: 0 }; }
  smash(t) {
    if (t.dead) return; t.dead = true;
    t.parts.forEach((p, i) => this.fling(p, rnd(-9, 9), rnd(16, 24) + i * 3, rnd(-16, -4)));
    this.fx.burst(t.x, 5, t.z, 16, ['#69D2F2', '#FFFFFF', '#FFD84D', '#FF5A4E'], 17); this.fx.puffs(t.x, 2, t.z, 7, 3.4);
  }
  blow() { for (const b of this.bits) { const x = b.position.x; this.fling(b, x * rnd(.5, 1) + rnd(-6, 6), rnd(12, 30) - Math.abs(x) * .4, rnd(-34, -12)); } this.fx.burst(0, 7, -56, 40, ['#D79A5C', '#FFF7E6', '#EF3E4A', '#FFC23D'], 26); this.fx.puffs(0, 4, -56, 16, 6); }
  update(dt, aim) {
    for (const t of this.towers) if (!t.dead) {
      t.g.rotation.y = Math.atan2((aim?.x || 0) - t.x, (aim?.z || 0) - t.z); t.t -= dt;
      const k = Math.max(0, .12 - t.t) / .12; t.parts[2].scale.z = 1 - (t.t < .12 ? k * .2 : 0); t.parts[1].scale.y = 1 - (t.t < .12 ? k * .14 : 0);
      if (t.t < 0) { t.t = rnd(.5, .9); if (aim) this.fx.squirt(t.x, 9.2, t.z, t.g.rotation.y); }
    }
    for (const b of [...this.bits, ...this.towers.flatMap(t => t.parts)]) {
      const v = b.userData.v; if (!v) continue;
      v.t += dt; v.y -= 62 * dt; b.position.x += v.x * dt; b.position.y += v.y * dt; b.position.z += v.z * dt; b.rotation.x += v.a * dt; b.rotation.y += v.b * dt; b.rotation.z += v.c * dt;
      if (b.position.y < 1.4 && v.y < 0) { b.position.y = 1.4; v.y *= -.36; v.x *= .6; v.z *= .6; v.a *= .5; v.b *= .5; v.c *= .5; }
      if (v.t > 2.4) { const s = Math.max(0, 1 - (v.t - 2.4) * 2); b.scale.setScalar(s || .001); if (!s) { b.visible = false; b.userData.v = null; } }
    }
  }
}

/* ------------------------------------------------------------------ cząstki */
export class FX {
  constructor(scene) {
    const mk = (geo, mat, n) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; m.count = 0; m.setColorAt(0, new THREE.Color()); scene.add(m); return m; };
    this.bit = mk(rbox(1, 1, 1, .16, 1), new THREE.MeshStandardMaterial({ roughness: .45 }), 420); this.bit.castShadow = true;
    this.puff = mk(ball(1, 1, 1, 8), new THREE.MeshStandardMaterial({ roughness: 1, emissive: '#F6DDBD', emissiveIntensity: .34 }), 260);
    this.spark = mk(ball(1, 1, 1, 12), new THREE.MeshBasicMaterial({ toneMapped: false, fog: false }), 420);
    this.L = { bit: [], puff: [], spark: [] };
    this.o = new THREE.Object3D(); this.c = new THREE.Color();
    const rg = new THREE.RingGeometry(.82, 1, 60); rg.rotateX(-Math.PI / 2);
    this.rings = [0, 1, 2].map(() => { const m = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, toneMapped: false, side: THREE.DoubleSide })); m.visible = false; scene.add(m); return { m, t: 9, d: 1, R: 1 }; });
  }
  add(k, p) { const l = this.L[k], m = this[k].instanceMatrix.count; if (l.length < m) l.push({ t: 0, life: 1, vx: 0, vy: 0, vz: 0, g: 0, drag: 0, s: 1, grow: 0, a: rnd(6), b: rnd(6), wa: 0, wb: 0, c: '#fff', sx: 1, sy: 1, sz: 1, ...p }); }
  burst(x, y, z, n, colors, v = 14, s = .8) { for (let i = 0; i < n; i++) { const a = rnd(6.3), e = rnd(.1, 1.3), q = rnd(.4, 1) * v; this.add('bit', { x, y, z, vx: Math.cos(a) * Math.cos(e) * q, vy: Math.sin(e) * q * 1.3, vz: Math.sin(a) * Math.cos(e) * q, g: 46, floor: 1, s: rnd(.4, 1) * s, life: rnd(.9, 1.7), wa: rnd(-12, 12), wb: rnd(-12, 12), c: pick(colors) }); } }
  shards(x, y, z, n, colors, v = 14, s = 1) { for (let i = 0; i < n; i++) { const a = rnd(6.3), e = rnd(.1, 1.3), q = rnd(.4, 1) * v; this.add('bit', { x, y, z, vx: Math.cos(a) * Math.cos(e) * q, vy: Math.sin(e) * q * 1.3, vz: Math.sin(a) * Math.cos(e) * q, g: 46, floor: 1, s: rnd(.4, 1) * s, sx: rnd(.6, 1.5), sy: .2, sz: rnd(.5, 1.1), life: rnd(1.6, 2.6), wa: rnd(-14, 14), wb: rnd(-12, 12), c: pick(colors) }); } }
  confetti(x, y, z, n, colors, v = 20) { for (let i = 0; i < n; i++) { const a = rnd(6.3), e = rnd(.5, 1.45), q = rnd(.35, 1) * v; this.add('bit', { x, y, z, vx: Math.cos(a) * Math.cos(e) * q, vy: Math.sin(e) * q, vz: Math.sin(a) * Math.cos(e) * q * .8, g: 9, drag: 1.5, floor: 1, s: rnd(.22, .5), sx: 1.5, sy: .16, life: rnd(2.2, 3.8), wa: rnd(-10, 10), wb: rnd(-10, 10), c: pick(colors) }); } }
  puffs(x, y, z, n, s = 2, v = 7, c = '#F7E3C8') { n = Math.round(n * 1.6); s *= .56; v *= 1.35; for (let i = 0; i < n; i++) { const a = rnd(6.3), q = rnd(.4, 1) * v; this.add('puff', { x: x + Math.cos(a) * s * .3, y: y + rnd(.6), z: z + Math.sin(a) * s * .3, vx: Math.cos(a) * q, vy: rnd(1, 4), vz: Math.sin(a) * q, drag: 3, s: rnd(.5, 1) * s, grow: 1, life: rnd(.45, .9), c }); } }
  sparks(x, y, z, n, colors, v = 16, s = .3, o = {}) { for (let i = 0; i < n; i++) { const a = rnd(6.3), e = rnd(-.3, 1.5), q = rnd(.3, 1) * v; this.add('spark', { x, y, z, vx: Math.cos(a) * Math.cos(e) * q, vy: Math.sin(e) * q, vz: Math.sin(a) * Math.cos(e) * q, g: 12, drag: 1.2, s: rnd(.4, 1) * s, life: rnd(.4, 1.1), c: pick(colors), stretch: 1, ...o }); } }
  squirt(x, y, z, ry) { for (let i = 0; i < 9; i++) { const q = rnd(30, 38), a = ry + rnd(-.05, .05); this.add('bit', { x: x + Math.sin(ry) * 3, y, z: z + Math.cos(ry) * 3, vx: Math.sin(a) * q, vy: rnd(1, 5) - i * .4, vz: Math.cos(a) * q, g: 30, s: rnd(.35, .7), life: rnd(.7, 1), c: pick(['#8FE3FF', '#D6F6FF', '#57C4EE']), floor: 1 }); } }
  ring(x, y, z, R, d, c, rx = 0) { const r = this.rings.reduce((a, b) => a.t / a.d > b.t / b.d ? a : b); r.t = 0; r.d = d; r.R = R; r.m.material.color.set(c); r.m.position.set(x, y, z); r.m.rotation.x = rx; r.m.visible = true; }
  clear() { for (const k in this.L) { this.L[k].length = 0; this[k].count = 0; } for (const r of this.rings) { r.m.visible = false; r.t = 9; } }
  update(dt) {
    const o = this.o;
    for (const k in this.L) {
      const l = this.L[k], m = this[k]; let n = 0;
      for (let i = l.length - 1; i >= 0; i--) {
        const p = l[i]; p.t += dt; if (p.t >= p.life) { l[i] = l[l.length - 1]; l.pop(); continue; }
        const d = Math.exp(-p.drag * dt); p.vx *= d; p.vz *= d; p.vy = p.vy * d - p.g * dt;
        if (p.pull) { const q = p.pull, e = q.k * dt; p.vx += (q.x - p.x) * e; p.vy += (q.y - p.y) * e; p.vz += (q.z - p.z) * e; }
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.a += p.wa * dt; p.b += p.wb * dt;
        if (p.floor && p.y < p.s * .4 && p.vy < 0) { p.y = p.s * .4; p.vy *= -.35; p.vx *= .6; p.vz *= .6; p.wa *= .4; p.wb *= .4; }
      }
      for (const p of l) {
        const u = p.t / p.life, s = p.s * (p.grow ? Math.sin(Math.min(1, u * 1.6 + .25) * Math.PI / 2) * (1 - u * u) : Math.min(1, (1 - u) * 3.5));
        o.position.set(p.x, p.y, p.z); o.rotation.set(p.a, p.b, 0);
        if (p.stretch) { const v = Math.hypot(p.vx, p.vy, p.vz); o.lookAt(p.x + p.vx, p.y + p.vy, p.z + p.vz); o.scale.set(s, s, s * (1 + v * .09)); } else o.scale.set(s * p.sx, s * p.sy, s * p.sz);
        o.updateMatrix(); m.setMatrixAt(n, o.matrix); m.setColorAt(n, this.c.set(p.c)); n++;
      }
      m.count = n; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true;
    }
    for (const r of this.rings) if (r.m.visible) { r.t += dt; const u = r.t / r.d; if (u >= 1) { r.m.visible = false; continue; } const s = r.R * (1 - (1 - u) ** 3); r.m.scale.set(s, s, s); r.m.material.opacity = (1 - u) ** 1.5; }
  }
}

/* ------------------------------------------------------------------ armia: gotowe pozy z naszych klipów, rysowane hurtem */
const ORDER = Object.keys(RIG);
function posedGeo(clips, coat, clip, t) {
  const k = new Kit(); body(k, COATS[coat], 0);
  for (const s of [1, -1]) k.add('Head', ball(.38, .5, .14, 6), '#1E1720', s * .42, .9, .755, { g: 0 }).add('Head', box(.13, .15, .05), '#ffffff', s * .42 - .05, 1, .82, { g: 0 });
  const L = {}, W = {}, P = {}, R = {};
  sample(clips[clip], t, (b, x, y, z, q) => { P[b] = new THREE.Vector3(x, y, z); R[b] = q.clone(); });
  for (const n of ORDER) { const [p, x, y, z] = RIG[n], r = p ? RIG[p] : [0, 0, 0, 0]; const v = new THREE.Vector3(x - r[1], y - r[2], z - r[3]); if (P[n]) v.add(P[n]); L[n] = new THREE.Matrix4().compose(v, R[n] || new THREE.Quaternion(), new THREE.Vector3(1, 1, 1)); W[n] = p ? W[p].clone().multiply(L[n]) : L[n]; }
  for (const p of k.parts) p.m = W[p.bone].clone().multiply(p.m);
  return merge(k.parts);
}
export class Army {
  constructor(scene, clips, n) {
    this.n = n; this.coats = ['orange', 'grey', 'tux', 'cream', 'calico', 'white'];
    this.sets = { run: ['bieg', 6], cheer: ['wiwat', 8], fly: ['spadanie', 4] };
    this.mesh = {};
    for (const s in this.sets) {
      const [clip, f] = this.sets[s];
      this.mesh[s] = Object.fromEntries(this.coats.map(c => [c, Array.from({ length: f }, (_, i) => { const m = new THREE.InstancedMesh(posedGeo(clips, c, clip, i / f * clips[clip].len), MAT.fur, n + 60); m.count = 0; m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; scene.add(m); return m; })]));
    }
    this.cats = []; this.o = new THREE.Object3D(); this.all = Object.values(this.mesh).flatMap(m => Object.values(m).flat());
  }
  // c: {x,y,z,ry,rx,rz,s,coat,set,ph}
  begin() { for (const m of this.all) m.count = 0; }
  put(c) {
    const f = this.sets[c.set][1], m = this.mesh[c.set][c.coat][Math.floor(((c.ph % 1) + 1) % 1 * f)], o = this.o;
    o.position.set(c.x, c.y, c.z); o.rotation.set(c.rx || 0, c.ry || 0, c.rz || 0, 'YXZ'); o.scale.setScalar(c.s || 1); o.updateMatrix(); m.setMatrixAt(m.count++, o.matrix);
  }
  end() { for (const m of this.all) if (m.count) m.instanceMatrix.needsUpdate = true; }
}

/* ------------------------------------------------------------------ KRÓL ODKURZACZ */
const TEAL = '#E2344A', DEEP = '#A31D38', CREAM = '#FFF3DC', DARK = '#241A2C', GOLD = '#FFC636';
export class King {
  constructor(scene) {
    const g = this.g = new THREE.Group(); scene.add(g); this.t = 0;
    const k = new Kit(), G = { mat: 'gloss' };
    k.add('b', rbox(18, 9, 21, 3.6, 5), TEAL, 0, 7.2, 0, G).add('b', rbox(19.4, 3, 22.4, 1.4, 3), CREAM, 0, 3.6, 0, G);
    k.add('b', rbox(12.6, 3.6, 1.4, 1.2, 3), DARK, 0, 5.3, 10.5, G);
    for (let i = -3; i <= 3; i++) k.add('b', tri(1.6, 1.9, .9, .35, .22), CREAM, i * 1.62, 7, 11.2, { rz: 180, ...G }).add('b', tri(1.5, 1.5, .9, .35, .22), CREAM, (i + (i < 0 ? .5 : -.5)) * 1.62, 3.7, 11.2, G);
    for (const s of [1, -1]) {
      k.add('b', cyl(5.2, 5.2, 2.6, 34), DARK, s * 10.2, 5.2, -4.6, { rz: 90 }).add('b', tor(4.7, .7, 34, 10), DARK, s * 11.4, 5.2, -4.6, { ry: 90 }).add('b', cyl(2.5, 2.9, 1, 28), '#F3F6F9', s * 11.7, 5.2, -4.6, { rz: -s * 90, mat: 'metal' });
      k.add('b', cyl(2.6, 2.6, 1.8, 26), DARK, s * 9.4, 2.6, 7.4, { rz: 90 }).add('b', cyl(1.1, 1.3, .6, 20), '#F3F6F9', s * 10.6, 2.6, 7.4, { rz: -s * 90, mat: 'metal' });
      k.add('b', tor(2.65, .5, 32, 10), '#F3F6F9', s * 4.3, 10.4, 9.4, { rx: -12, mat: 'metal' }).add('b', cyl(2.6, 2.6, 1.4, 30), DARK, s * 4.3, 10.3, 8.9, { rx: 78 });
    }
    k.add('b', cyl(6.9, 7.4, 2, 40), CREAM, 0, 12.2, -1.6, G).add('b', tor(6.4, .55, 40, 10), '#F3F6F9', 0, 13.2, -1.6, { rx: 90, mat: 'metal' });
    this.bodyG = new THREE.Group(); g.add(this.bodyG); k.mount({ b: this.bodyG });
    // zbiornik i pokrywa z koroną
    this.glass = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 13.4, 44, 1, true), new THREE.MeshPhysicalMaterial({ color: '#D9FBFF', transparent: true, opacity: .26, roughness: .05, envMapIntensity: 2.2, side: THREE.DoubleSide, depthWrite: false })); this.glass.position.set(0, 19.8, -1.6); this.glass.renderOrder = 3; this.bodyG.add(this.glass);
    const l = new Kit().add('l', cyl(6.6, 6.9, 2, 40), CREAM, 0, 0, 0, G).add('l', tor(6.4, .5, 40, 10), '#F3F6F9', 0, -1, 0, { rx: 90, mat: 'metal' }).add('l', cyl(5, 6.4, 1.6, 40), TEAL, 0, 1.6, 0, G)
      .add('l', cyl(3.7, 3.5, 2, 30, true), GOLD, 0, 3.4, 0, { mat: 'metal' }).add('l', cyl(3.45, 3.3, 1.9, 30), '#A93A4B', 0, 3.3, 0).add('l', tor(3.55, .3, 30, 8), GOLD, 0, 2.5, 0, { rx: 90, mat: 'metal' });
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2 + Math.PI / 2; l.add('l', cyl(.12, .95, 2.5, 4), GOLD, Math.cos(a) * 3.6, 5.3, Math.sin(a) * 3.6, { ry: 45 - a / RAD, mat: 'metal' }).add('l', ball(.9), i % 2 ? '#FF4D6D' : '#5CE0E6', Math.cos(a) * 3.7, 6.7, Math.sin(a) * 3.7, G); }
    this.lid = l.solid(); this.lid.position.set(0, 27.4, -1.6); this.bodyG.add(this.lid);
    // oczy
    this.eyes = [1, -1].map(s => {
      const e = new THREE.Group(); e.position.set(s * 4.3, 10.4, 9.5); e.rotation.x = -.2; this.bodyG.add(e);
      const m = new THREE.Mesh(new THREE.SphereGeometry(2.35, 24, 16), new THREE.MeshBasicMaterial({ color: '#2a1420', toneMapped: false })); m.scale.z = .42; e.add(m);
      const p = new Kit().add('p', ball(1.1, 2.3, .5), '#2A0713', 0, 0, .95, { mat: 'gloss', g: 0 }).add('p', ball(.5, .6, .2), '#ffffff', -.35, .6, 1.2, { mat: 'glow', g: 0 }).solid(); e.add(p);
      const lid = new Kit().add('p', rbox(6.4, 3.2, 2.6, 1, 3), DEEP, 0, 1.6, 0, G).solid(); e.add(lid);
      return { e, m, p, lid, s };
    });
    // wąż z pierścieni i paszcza
    this.nr = 52; this.hose = new THREE.InstancedMesh(tor(1.28, .5, 18, 8), new THREE.MeshStandardMaterial({ color: '#3B2C45', roughness: .42 }), this.nr); this.hose.castShadow = true; this.hose.frustumCulled = false; g.add(this.hose);
    this.core = new THREE.InstancedMesh(ball(2.5, 2.5, 2.5, 8), new THREE.MeshStandardMaterial({ color: '#1C1424', roughness: .7 }), this.nr); this.core.frustumCulled = false; g.add(this.core);
    this.head = new THREE.Group(); g.add(this.head);
    const up = new Kit().add('u', cyl(1.6, 2.1, 3.4, 22), '#F3F6F9', 0, 0, -.6, { rx: 90, mat: 'metal' }).add('u', rbox(6, 3, 4, 1.3, 3), TEAL, 0, .5, 2, G).add('u', rbox(14, 2.8, 6.4, 1.2, 4), TEAL, 0, 1.2, 5.2, G).add('u', rbox(14.6, .9, 6.9, .4, 2), CREAM, 0, -.1, 5.3, G).add('u', rbox(12, .5, 5.2, .2), DARK, 0, -.6, 5.3);
    for (let i = 0; i < 8; i++) up.add('u', tri(1.4, 1.7, .7, .3, .18), CREAM, -5.6 + i * 1.6, -.5, 8, { rz: 180, ...G });
    for (const s of [1, -1]) up.add('u', ball(1.7, 1.7, 1.3), '#FFFFFF', s * 3.2, 2.7, 6.9, G).add('u', ball(.8, .9, .6), DARK, s * 3.1, 2.75, 7.45, G).add('u', rbox(2.3, .8, 1.3, .3), DEEP, s * 3.2, 3.45, 7, { rz: s * 18, ...G });
    this.head.add(up.solid());
    const jaw = new Kit().add('j', rbox(13, 1.8, 6, .8, 3), DEEP, 0, -.7, 3, G).add('j', rbox(11.4, .4, 5, .2), '#C22B4B', 0, .25, 3);
    for (let i = 0; i < 7; i++) jaw.add('j', tri(1.4, 1.5, .7, .3, .18), CREAM, -4.8 + i * 1.6, 0, 5.6, G);
    this.jaw = jaw.solid(); this.jaw.position.set(0, -.6, 2.4); this.head.add(this.jaw);
    this.maw = new THREE.Object3D(); this.maw.position.set(0, -.6, 8.4); this.head.add(this.maw);
    // stany (0..1)
    this.s = { wake: 0, rise: 0, open: 0, suck: 0, lid: 1, fill: 0, x: 0, y: 0 }; this.bulges = []; this.inside = [];
    this.pts = Array.from({ length: 5 }, () => new THREE.Vector3()); this.curve = new THREE.CatmullRomCurve3(this.pts, false, 'catmullrom', .5); this.o = new THREE.Object3D(); this.look = new THREE.Vector3(0, 3, 40);
    this.tmp = new THREE.Vector3(); this.tan = new THREE.Vector3();
  }
  swallow(coat) { this.bulges.push({ u: 1, coat }); }
  mawAt(v) { this.g.updateMatrixWorld(true); return this.maw.getWorldPosition(v); }
  update(dt, army) {
    this.t += dt; const s = this.s, t = this.t, shake = s.suck * .16;
    this.bodyG.position.set(rnd(-1, 1) * shake, Math.abs(Math.sin(t * 24)) * shake * 1.6 + Math.sin(t * 2) * .12 * s.wake, rnd(-1, 1) * shake);
    this.bodyG.rotation.z = Math.sin(t * 17) * .012 * s.suck; this.bodyG.scale.set(1 + Math.sin(t * 20) * .012 * s.suck, 1 - Math.sin(t * 20) * .016 * s.suck, 1);
    this.lid.position.y = 27.4 + Math.abs(Math.sin(t * 30)) * .5 * s.suck;
    // wąż: leży zwinięty (rise=0) -> stoi jak kobra (rise=1)
    const r = s.rise, sw = Math.sin(t * 1.7) * 3 * r, P = this.pts, w = (i, a, b) => P[i].set(mix(a[0], b[0], r), mix(a[1], b[1], r), mix(a[2], b[2], r));
    w(0, [8.6, 9, -3], [8.6, 9, -3]); w(1, [15, 3, 0], [14, 20, -7]); w(2, [15, 1.6, 12], [8 + sw * .5, 36, -3]); w(3, [6, 1.6, 17], [1 + sw, 36.5 + Math.sin(t * 2.3), 10]); w(4, [0, 2, 18], [sw * 1.1 + s.x, 25 + Math.sin(t * 2.3 + 1) * 1.2 + s.y - s.suck * 5, 19 + s.suck * 5]);
    for (const b of this.bulges) b.u -= dt * 1.25;
    const done = this.bulges.filter(b => b.u <= 0); this.bulges = this.bulges.filter(b => b.u > 0);
    for (const b of done) if (this.inside.length < 46) this.inside.push({ coat: b.coat, a: rnd(6.3), r: rnd(1.6, 4.3), y: rnd(-4.6, 4.6), w: rnd(2, 4.4), ph: rnd(1), rx: rnd(-.8, .8), rz: rnd(-.8, .8) });
    this.curve.updateArcLengths(); const o = this.o;
    for (let i = 0; i < this.nr; i++) {
      const u = i / (this.nr - 1); this.curve.getPointAt(u, this.tmp); this.curve.getTangentAt(u, this.tan);
      let k = 1; for (const b of this.bulges) k += .95 * Math.exp(-(((u - b.u) / .045) ** 2));
      o.position.copy(this.tmp); o.lookAt(this.tan.add(this.tmp)); o.scale.set(k, k, 1 + (k - 1) * .4); o.updateMatrix(); this.hose.setMatrixAt(i, o.matrix); this.core.setMatrixAt(i, o.matrix);
    }
    this.hose.instanceMatrix.needsUpdate = this.core.instanceMatrix.needsUpdate = true;
    this.head.position.copy(P[4]); this.tmp.copy(this.look).sub(this.g.position); if (r > .02) { const q = this.head.quaternion.clone(); this.head.lookAt(this.look); q.slerp(this.head.quaternion, 1 - Math.exp(-dt * 7)); this.head.quaternion.copy(q); } else this.head.rotation.set(0, 0, 0);
    this.head.position.x += rnd(-1, 1) * shake; this.head.position.y += rnd(-1, 1) * shake;
    this.jaw.rotation.x = s.open * .62 + Math.sin(t * 34) * .05 * s.suck; this.head.scale.setScalar(1 + s.open * .12);
    for (const e of this.eyes) {
      const on = s.wake; e.m.material.color.setRGB(mix(.05, 1, on) * (1 + .25 * Math.sin(t * 9) * s.suck), mix(.02, .52, on), mix(.04, .02, on));
      e.lid.position.y = mix(-1.5, 1.05, clamp(1 - s.lid)); e.lid.rotation.z = -e.s * -.32 * (1 - s.lid); e.p.visible = on > .4; e.p.position.x = Math.sin(t * 1.3) * .35;
    }
    // koty w zbiorniku
    if (army && this.g.visible) {
      const gp = this.g.position, sp = s.suck * 1.5 + .35;
      for (const c of this.inside) { c.a += c.w * sp * dt; c.ph += dt * 2.4; army.put({ x: gp.x + Math.cos(c.a) * c.r, y: gp.y + 18.4 + c.y + Math.sin(t * 2 + c.ph * 6) * .5, z: gp.z - 1.6 + Math.sin(c.a) * c.r, ry: -c.a, rx: c.rx, rz: c.rz, s: .62, coat: c.coat, set: 'fly', ph: c.ph }); }
    }
  }
}
