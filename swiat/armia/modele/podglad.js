// Podgląd i eksport modeli gry. Uruchamia narzedzia/modele.py (przeglądarka bez okna).
import * as T from '../pokaz/toys.js';
import { THREE, RIG, Kit, jakosc, los0, RAD } from './bryly.js';
import { KOTY, kot } from './koty.js';
import { RZECZY } from './rzeczy.js';
import { KUCHNIA } from './kuchnia.js';
import { IKONY } from './ikony.js';
import { WROGOWIE2 } from './lazienka_wrogowie.js';
import { SWIAT2 } from './lazienka_swiat.js';
import { KOTY2, PUDLA2 } from './koty2.js';
import { KOTY3 } from './koty3.js';
import { WROGOWIE3 } from './wrogowie3.js';
import { SWIAT3 } from './swiaty3.js';
Object.assign(KOTY, KOTY2); Object.assign(KOTY, KOTY3); // na końcu, żeby losowe drobiazgi starych kotów się nie zmieniły
const RZ = { RZECZY: { ...RZECZY, ...KUCHNIA, ...Object.fromEntries(Object.entries(IKONY).map(([n, f]) => ['i_' + n, f])), ...WROGOWIE2, ...SWIAT2, ...PUDLA2, ...WROGOWIE3, ...SWIAT3 } };

const R = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, preserveDrawingBuffer: true }); R.toneMapping = THREE.NeutralToneMapping; R.shadowMap.enabled = true;
const S = new THREE.Scene(); S.background = new THREE.Color('#CFEAE6'); S.add(new THREE.HemisphereLight('#EAF7FF', '#E2A673', 1.5)); const sun = new THREE.DirectionalLight('#FFEBC8', 2.6); sun.position.set(20, 46, 34); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); for (const [k, v] of Object.entries({ left: -60, right: 60, top: 60, bottom: -60, far: 160 })) sun.shadow.camera[k] = v; S.add(sun);
{ const s = new THREE.Scene(); s.background = new THREE.Color('#D9D3C4'); const add = (c, k, w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }; add('#fff', 7, 7, 4, -4, 8, 5); add('#FFE3B0', 5, 3, 8, 9, 3, 3); add('#BFE9FF', 2.4, 4, 8, -9, 2, -2); const p = new THREE.PMREMGenerator(R); S.environment = p.fromScene(s, .035).texture; S.environmentIntensity = .55; }
const fl = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({ color: '#F3DDBB', roughness: .8 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; S.add(fl);
const C = new THREE.PerspectiveCamera(30, 1, .5, 900), W = new THREE.Group(); S.add(W);
T.MAT.metal.metalness = .42; T.MAT.metal.roughness = .26; T.MAT.metal.envMapIntensity = 1;
const MATY = { ...T.MAT, szklo: new THREE.MeshPhysicalMaterial({ vertexColors: true, transparent: true, opacity: .3, roughness: .05, side: 2, depthWrite: false }) };

/* składa kota z kości w pozie spoczynku */
function postaw(o) {
  const g = new THREE.Group(), B = {}; for (const n in RIG) { const b = B[n] = new THREE.Group(); b.position.copy(o.c.rest[n]); (RIG[n][0] ? B[RIG[n][0]] : g).add(b); }
  for (const s of [1, -1]) { const e = B[s > 0 ? 'OkoL' : 'OkoP'] = new THREE.Group(); e.position.set(s * .42, .9, o.c.oczy?.z || .755); B.Head.add(e); }
  for (const n in o.c.kosci) { const [p, x, y, z] = o.c.kosci[n], b = B[n] = new THREE.Group(); b.position.set(x, y, z); B[p].add(b); }
  o.k.mount(B, MATY); g.userData.B = B; return g;
}
const troj = g => { let n = 0; g.traverse(o => { if (o.isMesh) n += o.geometry.index.count / 3; }); return Math.round(n); };
const napisy = document.getElementById('n');
function kadr(w, h, cam, cel, fov = 30) { R.setPixelRatio(1); R.setSize(w, h, false); C.aspect = w / h; C.fov = fov; C.updateProjectionMatrix(); C.position.set(...cam); C.lookAt(...cel); C.updateMatrixWorld(); napisy.textContent = ''; const v = new THREE.Vector3(); for (const g of W.children) if (g.userData.n) { v.copy(g.position).add(new THREE.Vector3(0, -.2, g.userData.z || 2.6)).project(C); const b = document.createElement('b'); b.textContent = g.userData.n; b.style.left = (v.x + 1) / 2 * w + 'px'; b.style.top = (1 - v.y) / 2 * h + 'px'; napisy.append(b); } R.render(S, C); }
window.koty = (ids, q, w, h, o = {}) => { W.clear(); jakosc(q); const { kol = 7, dx = 6.4, dz = 9, ry = -.35, tyl = 0, k = 1 } = o, ile = {}; ids = ids || Object.keys(KOTY); ids.forEach((id, i) => { los0(7 + i * 13); const g = postaw(kot(id)), r = Math.floor(i / kol), c = i % kol; g.position.set((c - (Math.min(kol, ids.length) - 1) / 2) * dx, 0, -r * dz); g.rotation.y = ry + (tyl ? Math.PI : 0); ile[id] = troj(g); g.userData.n = id + ' ' + ile[id]; W.add(g); }); const rz = Math.ceil(ids.length / kol); kadr(w, h, [0, 13 + rz * 7, 30 * k + rz * 9 * k], [0, 2.4, -(rz - 1) * dz / 2], 30); return ile; };
window.rzeczy = (ids, w, h, o = {}) => { W.clear(); jakosc(o.q || .8); const { kol = 5, dx = 16, dz = 18, ry = -.45, cam, cel, fov = 30 } = o, ile = {}; ids = ids || Object.keys(RZ.RZECZY); ids.forEach((id, i) => { los0(7 + i * 13); const g = zloz(RZ.RZECZY[id]()), r = Math.floor(i / kol), c = i % kol; g.position.set((c - (Math.min(kol, ids.length) - 1) / 2) * dx, 0, -r * dz); g.rotation.y = ry; ile[id] = troj(g); g.userData.n = id + ' ' + ile[id]; g.userData.z = dx * .42; W.add(g); }); const rz = Math.ceil(ids.length / kol); kadr(w, h, cam || [0, 20 + rz * 10, 40 + rz * 16], cel || [0, 5, -(rz - 1) * dz / 2], fov); return ile; };
function zloz(o) { const g = new THREE.Group(), B = {}; for (const n in o.kosci) { const [p, x, y, z] = o.kosci[n], b = B[n] = new THREE.Group(); b.position.set(x, y, z); (p ? B[p] : g).add(b); } o.k.mount(new Proxy(B, { get: (t, n) => t[n] || (t[n] = (() => { const b = new THREE.Group(); g.add(b); return b; })()) }), MATY); g.userData.B = B; return g; }

/* ------------------------------------------------------------------ eksport: części w układzie Robloxa (przód = -Z), środek w środku pudełka */
const KOSCI_A = { cialo: ['LowerTorso', 'UpperTorso'], glowa: ['Head', 'LeftEar', 'RightEar'], rekaL: ['LeftUpperArm', 'LeftLowerArm', 'LeftHand'], rekaP: ['RightUpperArm', 'RightLowerArm', 'RightHand'], nogaL: ['LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot'], nogaP: ['RightUpperLeg', 'RightLowerLeg', 'RightFoot'], ogon: ['Tail', 'TailTip'] };
const KOSCI_B = { LowerTorso: 0, UpperTorso: 0, Head: ['Head', 'LeftEar', 'RightEar'], LeftUpperArm: 0, LeftLowerArm: ['LeftLowerArm', 'LeftHand'], RightUpperArm: 0, RightLowerArm: ['RightLowerArm', 'RightHand'], LeftUpperLeg: 0, LeftLowerLeg: ['LeftLowerLeg', 'LeftFoot'], RightUpperLeg: 0, RightLowerLeg: ['RightLowerLeg', 'RightFoot'], Tail: 0, TailTip: 0, OkoL: 0, OkoP: 0 };
const V = new THREE.Vector3(), N3 = new THREE.Matrix3(), c0 = new THREE.Color();
const klasa = m => m === 'szklo' ? 'szklo' : 'p';
// lista brył jednej części → siatka z numerami kolorów; przes = przesunięcie kości względem głównej
function siatka(cz, przes) {
  const P = [], N = [], K = [], F = [], I = []; let v = 0;
  for (const p of cz) {
    const gp = p.geo.attributes.position, gn = p.geo.attributes.normal, w = przes[p.bone] || [0, 0, 0]; p.geo.boundingBox || p.geo.computeBoundingBox(); const y0 = p.geo.boundingBox.min.y, yh = p.geo.boundingBox.max.y - y0 || 1, flip = p.m.determinant() < 0, kol = c0.copy(p.c).getHexString() + p.mat; N3.getNormalMatrix(p.m); K.push([v, v + gp.count, kol]);
    for (let i = 0; i < gp.count; i++) { V.fromBufferAttribute(gp, i); F.push(1 - p.g * (1 - (V.y - y0) / yh)); V.applyMatrix4(p.m); P.push(-(V.x + w[0]), V.y + w[1], -(V.z + w[2])); V.fromBufferAttribute(gn, i).applyMatrix3(N3).normalize(); N.push(-V.x, V.y, -V.z); }
    const n = p.geo.index ? p.geo.index.count : gp.count; for (let i = 0; i < n; i += 3) { const q = [0, 1, 2].map(j => v + (p.geo.index ? p.geo.index.getX(i + j) : i + j)); flip && q.reverse(); I.push(...q); } v += gp.count;
  }
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (let i = 0; i < P.length; i++) { const a = i % 3; mn[a] = Math.min(mn[a], P[i]); mx[a] = Math.max(mx[a], P[i]); }
  const o = mn.map((a, i) => (a + mx[i]) / 2), r = mn.map((a, i) => mx[i] - a), z = x => Math.round(x * 1e4) / 1e4; for (let i = 0; i < P.length; i++) P[i] = z(P[i] - o[i % 3]);
  return { P, N: N.map(z), K, F: F.map(z), I, o: o.map(z), r: r.map(z) };
}
function czesci(kit, grupy, przes) {
  const out = {}; const uzyte = new Set();
  const dodaj = (nazwa, kosci) => { kosci.forEach(b => uzyte.add(b)); for (const kl of ['p', 'szklo']) { const cz = kit.parts.filter(p => kosci.includes(p.bone) && klasa(p.mat) === kl); if (cz.length) out[nazwa + (kl === 'p' ? '' : '_szklo')] = siatka(cz, przes(kosci[0])); } };
  for (const n in grupy) dodaj(n, grupy[n] || [n]); for (const b of new Set(kit.parts.map(p => p.bone))) if (!uzyte.has(b)) dodaj(b, [b]); return out;
}
window.eksportKota = (id, q) => {
  jakosc(q); los0(7 + Object.keys(KOTY).indexOf(id) * 13); const o = kot(id), abs = {}; for (const n in RIG) { const p = RIG[n][0], a = p ? abs[p] : [0, 0, 0], r = o.c.rest[n]; abs[n] = [a[0] + r.x, a[1] + r.y, a[2] + r.z]; }
  const przes = g => Object.fromEntries(Object.keys(abs).map(n => [n, abs[g] ? abs[n].map((x, i) => x - abs[g][i]) : [0, 0, 0]])), rest = {}; for (const n in RIG) { const p = RIG[n][0], a = p ? RIG[p] : [0, 0, 0, 0], r = o.c.rest[n], d = [r.x - (RIG[n][1] - a[1]), r.y - (RIG[n][2] - a[2]), r.z - (RIG[n][3] - a[3])]; if (d.some(x => Math.abs(x) > 1e-4)) rest[n] = [-r.x, r.y, -r.z].map(x => Math.round(x * 1e3) / 1e3); }
  return { cz: czesci(o.k, q < .6 ? KOSCI_A : KOSCI_B, przes), rest, kosci: Object.fromEntries(Object.entries(o.c.kosci).map(([n, [p, x, y, z]]) => [n, [p, -x, y, -z]])), okoZ: o.c.oczy?.z };
};
window.eksportRzeczy = (id, q) => { jakosc(q); los0(7 + Object.keys(RZ.RZECZY).indexOf(id) * 13); const o = RZ.RZECZY[id](); return { cz: czesci(o.k, {}, () => ({})), kosci: Object.fromEntries(Object.entries(o.kosci || {}).map(([n, [p, x, y, z]]) => [n, [p, -x, y, -z]])) }; };
/* ikona na przezroczystym tle, dopasowana do kadru; o: poza kota (klip, czas), kierunek, przybliżenie */
const KLIPY = T.readClips(await (await fetch('../pokaz/clips.json')).json());
window.ikona = (typ, id, px, o = {}) => {
  W.clear(); jakosc(.95); los0(7 + (typ === 'kot' ? Object.keys(KOTY) : Object.keys(RZ.RZECZY)).indexOf(id) * 13); let g;
  if (typ === 'kot') { g = postaw(kot(id)); if (o.klip) { const B = g.userData.B; T.sample(KLIPY[o.klip], o.t || 0, (b, x, y, z, q) => { if (B[b]) { B[b].position.add(new THREE.Vector3(x, y, z)); B[b].quaternion.copy(q); } }); } } else g = zloz(RZ.RZECZY[id]());
  g.rotation.y = o.ry ?? -.45; W.add(g); fl.visible = false; R.shadowMap.enabled = false; const tlo = S.background; S.background = null; R.setClearAlpha(0); g.updateMatrixWorld(true);
  // dopasowanie: rzutujemy wierzchołki, szukamy środka i odległości
  const dir = new THREE.Vector3(...(o.dir || [0, .28, 1])).normalize(), P = []; g.traverse(m => { if (m.isMesh) { const a = m.geometry.attributes.position; for (let i = 0; i < a.count; i += 3) P.push(new THREE.Vector3().fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld)); } });
  const box = new THREE.Box3().setFromPoints(P), c = box.getCenter(new THREE.Vector3()), r = box.getSize(new THREE.Vector3()).length() / 2; C.fov = 22; C.aspect = 1; let d = r / Math.tan(11 * RAD) * 1.1;
  for (let n = 0; n < 6; n++) { C.position.copy(c).addScaledVector(dir, d); C.near = d * .02; C.far = d * 6; C.updateProjectionMatrix(); C.lookAt(c); C.updateMatrixWorld(); let a = [9, 9, -9, -9]; const v = new THREE.Vector3(); for (const p of P) { v.copy(p).project(C); a[0] = Math.min(a[0], v.x); a[1] = Math.min(a[1], v.y); a[2] = Math.max(a[2], v.x); a[3] = Math.max(a[3], v.y); } const q = Math.max(a[2] - a[0], a[3] - a[1]) / 2, h = d * Math.tan(11 * RAD); c.addScaledVector(new THREE.Vector3(1, 0, 0).applyQuaternion(C.quaternion), (a[0] + a[2]) / 2 * h).addScaledVector(new THREE.Vector3(0, 1, 0).applyQuaternion(C.quaternion), (a[1] + a[3]) / 2 * h); d *= q / (o.pelnia || .86); }
  napisy.textContent = ''; R.setPixelRatio(1); R.setSize(px, px, false); R.render(S, C); const url = R.domElement.toDataURL('image/png'); S.background = tlo; fl.visible = true; R.shadowMap.enabled = true; return url;
};
window.PK = { THREE, S, W, C, R, fl, T, zloz, postaw, kot, KOTY, RZECZY: RZ.RZECZY, KLIPY, los0, jakosc, napisy }; // dla plakat.js
window.listy = () => ({ koty: Object.keys(KOTY).filter(n => !KOTY2[n] && !KOTY3[n]), koty3: Object.keys(KOTY3), wrogowie3: Object.keys(WROGOWIE3), swiat3: Object.keys(SWIAT3), koty2: Object.keys(KOTY2), pudla2: Object.keys(PUDLA2), rzeczy: Object.keys(RZECZY), kuchnia: Object.keys(KUCHNIA), ikony: Object.keys(IKONY).map(n => 'i_' + n), wrogowie2: Object.keys(WROGOWIE2), swiat2: Object.keys(SWIAT2) }); window.gotowe = true;
