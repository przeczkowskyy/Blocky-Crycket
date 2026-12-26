// Składa całość: interfejs, pętla, kolejność scen, arkusz „O pomyśle”.
import { THREE, readClips, clamp, rnd } from './toys.js';
import { Stage, calm } from './stage.js';
import { kitchen, FX, FONT } from './world.js';
import { Battle } from './battle.js';
import { snd } from './sound.js';
import { BoxShow } from './box.js';
import { CATS, TIERS, rareMats } from './cats.js';
import { ShelfShow, ITEMS } from './shelf.js';
import { sheet } from './sheet.js';

const $ = s => document.getElementById(s);
const st = new Stage($('c'));
const V = new THREE.Vector3();

/* ------------------------------------------------------------------ interfejs */
let pressed = null, onTap = null;
const ui = {
  button(t, c = 'red') { const b = $('go'); b.classList.toggle('off', !t); if (t) { b.textContent = t; b.className = 'g ' + c + (t === 'AGAIN!' ? ' left' : ''); } },
  press() { return new Promise(r => { pressed = r; }); },
  title(v) { $('logo').classList.toggle('off', !v); },
  count(n) { const e = $('cnt'); e.hidden = n == null; e.textContent = n == null ? '' : n + ' cats'; },
  boss(v) { $('boss').classList.toggle('off', !v); },
  hold(v) { $('hold').classList.toggle('off0', !v); $('hold').firstElementChild.style.width = v * 100 + '%'; },
  big(t, n) { const e = $('big'); e.hidden = !t; if (!t) return; e.textContent = ''; if (n != null) { const b = document.createElement('b'); b.textContent = n; e.append(b); } e.append(t); e.classList.remove('in'); void e.offsetWidth; e.classList.add('in'); },
  pop(t, x, y, z) { V.set(x, y, z).project(st.C); if (V.z > 1 || Math.abs(V.x) > .95 || Math.abs(V.y) > .9 || $('pops').childElementCount > 9) return; const e = document.createElement('div'); e.className = 'pop g out'; e.textContent = t; e.style.left = (V.x * .5 + .5) * 100 + '%'; e.style.top = (-V.y * .5 + .5) * 100 + '%'; $('pops').append(e); e.onanimationend = () => e.remove(); },
  flash(c = '#fff', d = .35, a = 1) { const e = $('fl'); e.style.background = c; e.animate([{ opacity: calm ? a * .3 : a }, { opacity: 0 }], { duration: d * 1000, easing: 'ease-out' }); },
  vignette(v) { $('vi').style.opacity = v; },
  ink(v) { $('ink').style.opacity = v; },
  pull(t) { $('pull').hidden = !t; $('pull').textContent = t || ''; },
  swallow(u) { document.querySelectorAll('.hud > *').forEach(e => { if (u <= .001) { e.style.translate = e.style.scale = e.style.rotate = ''; delete e.dataset.x; return; } if (!e.dataset.x) { const r = e.getBoundingClientRect(); e.dataset.x = innerWidth / 2 - r.x - r.width / 2; e.dataset.y = innerHeight / 2 - r.y - r.height / 2; } e.style.translate = `${e.dataset.x * u}px ${e.dataset.y * u}px`; e.style.scale = Math.max(.001, 1 - u); e.style.rotate = u * 400 + 'deg'; }); },
  crack() { const s = $('crack'); let d = ''; for (let i = 0; i < 11; i++) { const a = i / 11 * 6.28 + rnd(-.2, .2); let r = 5, x = Math.cos(a) * 5, y = Math.sin(a) * 5; d += `M${x} ${y}`; while (r < rnd(46, 96)) { r += rnd(12, 24); const q = a + rnd(-.16, .16); d += `L${Math.cos(q) * r} ${Math.sin(q) * r}`; } } s.innerHTML = `<path d="${d}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="#2B1A24" stroke-width=".8" transform="translate(1 1)"/>`; s.animate([{ opacity: 1 }, { opacity: 1, offset: .7 }, { opacity: 0 }], { duration: 1500 }); },
  result(d) {
    const e = $('res'); if (!d) { e.hidden = true; e.textContent = ''; return; }
    e.hidden = false; e.textContent = ''; e.style.setProperty('--c', d.color); e.style.setProperty('--o', TIERS[d.tier].txt); e.classList.toggle('long', d.odds.length > 9);
    const el = (t, c, x, p = e) => { const n = document.createElement(t); n.className = c; if (x) n.textContent = x; p.append(n); return n; };
    const o = el('p', 'odds g out'); [...d.odds].forEach((ch, i) => { const s = el('span', '', ch === ' ' ? '\u00a0' : ch, o); s.style.animationDelay = i * .035 + 's'; });
    el('p', 'name g out in', d.name); const c = el('div', 'chips'); el('span', 'r', TIERS[d.tier].name, c); el('span', '', d.pct, c); el('p', 'say', d.say);
    if (d.tier >= 3) { const s = el('div', '', `Server: you just found ${d.name}, ${d.odds}!`, $('pops')); s.id = 'shout'; s.style.setProperty('--c', d.color); setTimeout(() => s.remove(), 5200); }
  },
  clear() { this.title(false); this.count(null); this.boss(false); this.hold(0); this.big(null); this.result(null); this.pull(null); this.button(null); this.vignette(0); this.ink(0); $('pops').textContent = ''; document.querySelectorAll('.hud > *').forEach(e => { e.style.translate = e.style.scale = e.style.rotate = ''; }); },
};
const tap = e => { snd.start(); const b = $('go'); b.classList.remove('hit'); void b.offsetWidth; b.classList.add('hit'); setTimeout(() => b.classList.remove('hit'), 90); onTap?.(); const p = pressed; pressed = null; p?.(); };
$('go').addEventListener('pointerdown', e => { e.preventDefault(); tap(); });
$('go').addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (!e.repeat) tap(); } });
$('mute').onclick = () => { snd.start(); const on = snd.toggle(); $('mute').classList.toggle('no', !on); $('mute').setAttribute('aria-pressed', on); };

/* ------------------------------------------------------------------ gra */
let battle, show, shelf, fx, epoch = 0, pulls = 0;
const SCRIPT = ['bucket', 'slipper', 'sushi', 'long', 'opener', 'volcano'];   // pierwsze odsłony pokazują kolejne stopnie, dalej losuje tabela
const roll = T => { let n = Math.random() * 1e6; for (const c of T) if ((n -= c.w) < 0) return c; return T[0]; };
const plan = () => pulls < SCRIPT.length ? [...CATS, ...ITEMS].find(q => q.id === SCRIPT[pulls]) : roll(pulls % 3 === 1 ? ITEMS : CATS);
function restart() { epoch++; st.stop(); pressed = null; ui.clear(); show.reset(); shelf.reset(); onTap = () => battle.tap(); return epoch; }
async function fromStart() { const me = restart(); battle.reset(); await battle.play(); if (me === epoch) boxes(); }
async function boxes(first) {
  if (first !== undefined) { restart(); battle.skip(); }
  onTap = null; let next = first, cur = null; await show.heroIn();
  for (;;) {
    const d = next || plan(), s = ITEMS.includes(d) ? shelf : show, fresh = !cur && !next; next = null;
    if (cur !== s) { if (cur) await cur.exit(); await s.arrive(); cur = s; }
    if (fresh && s === show) { ui.button('OPEN!', 'teal'); await ui.press(); ui.button(null); }
    pulls++; await s.open(d);
    if (pulls === SCRIPT.length) ui.pull('Od teraz losuje prawdziwa tabela szans');
    ui.button('AGAIN!', 'teal'); await ui.press(); ui.button(null); ui.pull(null);
  }
}
const dlg = $('sheet');
$('info').onclick = () => { snd.vac(0); dlg.showModal(); };
dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
sheet($('shin'), CATS, ITEMS, TIERS, { close: () => dlg.close(), start: () => { dlg.close(); fromStart(); }, box: () => { dlg.close(); boxes(null); }, show: c => { dlg.close(); boxes(c); } });

const update = dt => { st.step(dt); const d = dt * st.slow; battle.update(d); show.update(d); shelf.update(d); fx.update(d); };
// raz przed startem rysuje wszystko, także ukryte: karta graficzna przygotowuje się pod ekranem ładowania, a nie w środku szarży
function warm() {
  const back = []; for (const s of [show, shelf]) s.write('1 in 2', TIERS[0].sign, TIERS[0].fg);
  const tmp = new THREE.Group(), box = new THREE.BoxGeometry(); rareMats().forEach(m => tmp.add(new THREE.Mesh(box, m))); st.S.add(tmp);
  st.S.traverse(o => { const { visible, frustumCulled, count } = o; back.push(() => { o.visible = visible; o.frustumCulled = frustumCulled; if (o.isInstancedMesh) o.count = count; }); o.visible = true; o.frustumCulled = false; if (o.isInstancedMesh && !count) o.count = 1; });
  st.render(); st.S.remove(tmp); back.forEach(f => f());
}
async function boot() {
  const clips = readClips(await (await fetch('./clips.json')).json());
  await Promise.race([Promise.all([document.fonts.load('60px ' + FONT, 'CATS 1'), document.fonts.load('800 16px Nunito', 'aż')]), new Promise(r => setTimeout(r, 2500))]);
  kitchen(st.S); fx = new FX(st.S); battle = new Battle(st, clips, fx, ui); show = new BoxShow(st, clips, fx, ui, battle); shelf = new ShelfShow(st, clips, fx, ui, battle, show);
  const test = location.hash === '#test';
  fromStart(); for (let i = 0; i < 20; i++) update(1 / 60); warm(); st.render();
  $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 450);
  if (test) {
    window.demo = { st, ui, battle, show, shelf, fx, CATS, ITEMS, tap, boxes, fromStart, async run(s) { for (let i = 0; i < s * 60; i++) { update(1 / 60); for (const a of document.getAnimations()) a.currentTime = (a.currentTime || 0) + 1000 / 60; for (let k = 0; k < 8; k++) await 0; } st.render(); } };
  } else {
    let last = performance.now(), slow = 0;
    const loop = t => {
      const dt = clamp((t - last) / 1000, .001, .05); last = t; if (!dlg.open && !document.hidden) { update(dt); st.render(); }
      slow = dt > .034 ? slow + 1 : Math.max(0, slow - 2); if (slow > 90 && st.px > 1) { st.px = Math.max(1, st.px - .35); st.size(); slow = 0; }
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
  window.ready = true;
}
boot().catch(e => { console.error(e); $('load').querySelector('p').textContent = 'Nie udało się uruchomić sceny 3D w tej przeglądarce.'; });
