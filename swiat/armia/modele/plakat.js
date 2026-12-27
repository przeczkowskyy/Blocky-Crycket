// Sceny na ikonę i miniatury gry: te same modele co w grze, ustawione w jednym ujęciu, na przezroczystym tle.
// plakat({ w, h, cam, cel, fov, slonce, el: [...] }) → PNG jako data URL. Składa grafika/plakaty.py.
const { THREE, S, W, C, R, fl, T, zloz, postaw, kot, KOTY, RZECZY, KLIPY, los0, jakosc, napisy } = window.PK;
const RAD = Math.PI / 180, V = (...a) => new THREE.Vector3(...a);
function ustaw(g, o) { g.position.set(...(o.poz || [0, 0, 0])); g.rotation.set(...(o.obr || [0, 0, 0]).map(a => a * RAD), 'YXZ'); g.scale.setScalar(o.sk || 1); }
function dajKota(o) {
  los0(7 + Object.keys(KOTY).indexOf(o.id) * 13); const g = postaw(kot(o.id)), B = g.userData.B;
  if (o.klip) T.sample(KLIPY[o.klip], o.t || 0, (b, x, y, z, q) => { if (B[b]) { B[b].position.add(V(x, y, z)); B[b].quaternion.copy(q); } });
  for (const k in o.kosci || {}) if (B[k]) { const [x, y, z] = o.kosci[k]; B[k].rotation.set(x * RAD, y * RAD, z * RAD); }
  if (o.oczy) for (const k of ['OkoL', 'OkoP']) B[k].scale.setScalar(o.oczy);
  ustaw(g, o); return g;
}
function dajKrola(o) {
  const g = zloz(RZECZY.krol()), B = g.userData.B || {}, gl = o.glowa || { poz: [0, 25, 19], obr: [0, 0, 0] };
  B.Glowa.position.set(...gl.poz); B.Glowa.rotation.set(...gl.obr.map(a => a * RAD), 'YXZ'); B.Glowa.scale.setScalar(gl.sk || 1); B.Szczeka.rotation.x = (gl.paszcza ?? 34) * RAD;
  for (const k of ['PowiekaL', 'PowiekaP']) B[k].rotation.set((o.powieki || [0, 0])[0] * RAD, 0, (k === 'PowiekaL' ? -1 : 1) * (o.powieki || [0, 0])[1] * RAD);
  // wąż z ogniw od pokrywy do głowy
  const og = B.Ogniwo; og.visible = false; g.updateMatrixWorld(true);
  const kon = V(0, 0, -1.4).applyMatrix4(B.Glowa.matrix), kier = V(0, 0, -1).applyQuaternion(B.Glowa.quaternion), a = V(0, 30.6, -1.6), kr = new THREE.CubicBezierCurve3(a, a.clone().add(V(...(o.luk || [0, 13, -4]))), kon.clone().addScaledVector(kier, o.dal || 15), kon);
  const n = Math.round(kr.getLength() / 1.35); for (let i = 0; i <= n; i++) { const t = i / n, c = og.clone(); c.visible = true; c.position.copy(kr.getPointAt(t)); c.quaternion.setFromUnitVectors(V(0, 0, 1), kr.getTangentAt(t)); c.scale.setScalar(1.25); g.add(c); }
  if (o.samaPaszcza) g.traverse(m => { if (!m.isMesh) return; let x = m; while (x) { if (x === B.Glowa || (x.type === og.type && x !== og && x.scale.x === 1.25)) return; x = x.parent; } m.visible = false; }); // tylko dysza z wężem
  if (o.samaTwarz) g.traverse(m => { let x = m; while (x) { if (x === B.Glowa || x === og) { m.visible = false; break; } x = x.parent; } }), g.children.filter(c => c.type === og.type && c !== og && c.scale.x === 1.25).forEach(c => { c.visible = false; }); // bez węża i dyszy
  for (const k of o.wSrodku || []) g.add(dajKota(k)); ustaw(g, o); return g;
}
window.plakat = o => {
  W.clear(); jakosc(.95); for (const e of o.el) W.add(e.typ === 'krol' ? dajKrola(e) : e.typ === 'rzecz' ? (() => { los0(7); const g = zloz(RZECZY[e.id]()); ustaw(g, e); return g; })() : dajKota(e));
  fl.visible = false; R.shadowMap.enabled = false; const tlo = S.background; S.background = null; R.setClearAlpha(0);
  C.fov = o.fov || 34; C.aspect = o.w / o.h; C.near = .5; C.far = 600; C.position.set(...o.cam); C.updateProjectionMatrix(); C.lookAt(...o.cel); if (o.przechyl) C.rotateZ(o.przechyl * RAD); C.updateMatrixWorld(); W.updateMatrixWorld(true);
  napisy.textContent = ''; R.setPixelRatio(1); R.setSize(o.w, o.h, false); R.render(S, C); const url = R.domElement.toDataURL('image/png'); S.background = tlo; fl.visible = true; R.shadowMap.enabled = true; return url;
};
