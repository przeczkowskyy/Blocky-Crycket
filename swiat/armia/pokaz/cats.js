// Dziesięć kotów. Zasada: im rzadszy kot, tym większą zasadę łamie, gdy wychodzi z pudła.
// w = liczba losów na milion, suma wszystkich = 1 000 000.
import { THREE, Kit, MAT, RAD, clamp, mix, rnd, pick, rbox, box, ball, cyl, cap, tor, lathe, tri, star, slab, merge } from './toys.js';
import { ease } from './stage.js';
import { snd } from './sound.js';

export const TIERS = [
  { name: 'Common', color: '#F4E3C1', sign: '#C98F50', fg: '#FFF6E6', eye: '#FFE08A', rays: ['#FFC37A', '#F59A4C'] },
  { name: 'Rare', color: '#46B4FF', sign: '#2F8FE8', fg: '#fff', eye: '#7FD0FF', rays: ['#5CC2FF', '#2C8FEA'] },
  { name: 'Epic', color: '#C06BFF', sign: '#8E3FE0', fg: '#fff', eye: '#D79BFF', rays: ['#B768FF', '#7E35D6'] },
  { name: 'Legendary', color: '#FFB81F', sign: '#F08A00', fg: '#FFF3B0', eye: '#FFC21F', rays: ['#FFB52E', '#EE6A12'] },
  { name: 'Mythic', color: '#FF4F93', sign: '#E81E6E', fg: '#fff', eye: '#FF6FA8', rays: ['#FF5C9C', '#C4166A'] },
  { name: 'Secret', color: '#FFFFFF', sign: '#17121C', fg: '#fff', eye: '#FFFFFF', rays: ['#2A2030', '#0B0610'] },
];
TIERS.forEach((t, i) => { t.txt = ['#FFFFFF', '#CFF3FF', '#F6DBFF', '#FFF27A', '#FFC4DE', '#FFFFFF'][i]; });
export const LADDER = [{ t: '1 in 2', k: 0 }, { t: '1 in 25', k: 1 }, { t: '1 in 1,000', k: 2 }, { t: '1 in 25,000', k: 3 }, { t: '1 in 250,000', k: 4 }];

/* ------------------------------------------------------------------ materiały dwóch najrzadszych */
const U = { t: { value: 0 }, r: { value: new THREE.Vector2(800, 600) } };
export const tick = (dt, st) => { U.t.value += dt; U.r.value.set(st.w * st.px, st.h * st.px); };
const NOISE = `float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return ns(p)*.55+ns(p*2.1+3.)*.3+ns(p*4.3+7.)*.15;}
float stz(vec2 p,float t){vec2 i=floor(p),f=fract(p)-.5;float h=h2(i);vec2 o=vec2(h2(i+3.),h2(i+9.))-.5;return smoothstep(.16*h+.03,0.,length(f-o*.6))*step(.55,h)*(.6+.4*sin(t*3.+h*40.));}`;
function galaxy() {
  const m = new THREE.MeshStandardMaterial({ roughness: .4, envMapIntensity: .3 });
  m.onBeforeCompile = s => {
    s.uniforms.uT = U.t; s.uniforms.uR = U.r;
    s.fragmentShader = 'uniform float uT;uniform vec2 uR;\n' + NOISE + '\n' + s.fragmentShader
      .replace('#include <color_fragment>', `vec2 sp=gl_FragCoord.xy/uR.y;float n=fb(sp*5.+uT*.06),n2=fb(sp*8.-uT*.05+4.);
 vec3 gx=mix(vec3(.012,.012,.07),vec3(.32,.03,.34),smoothstep(.35,.72,n));gx=mix(gx,vec3(.01,.34,.55),smoothstep(.5,.85,n2)*.85);
 float sz=stz(sp*46.,uT)+stz(sp*84.+9.,uT)*.7;diffuseColor.rgb=gx;`)
      .replace('#include <opaque_fragment>', `float fz=pow(1.-saturate(dot(normal,normalize(vViewPosition))),2.);outgoingLight+=gx*1.2+vec3(1.,.96,.86)*sz*1.5+vec3(.45,.8,1.)*fz*1.1;\n#include <opaque_fragment>`);
  };
  return m;
}
const voidMat = () => new THREE.ShaderMaterial({ vertexShader: 'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec3 n,v;void main(){float f=pow(1.-clamp(dot(normalize(n),normalize(v)),0.,1.),3.2);gl_FragColor=vec4(vec3(1.,.72,.34)*f*1.5,1.);}' });
export const rareMats = () => [galaxy(), voidMat(), discMat()];   // do przygotowania karty graficznej przed startem
const discMat = (k = 1) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: U.t, k: { value: k } }, vertexShader: 'varying vec2 u;void main(){u=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 u;uniform float t,k;${NOISE}void main(){float r=length(u),a=atan(u.y,u.x);float q=clamp((r-1.)/1.5,0.,1.);float s=a*2.+r*3.4-t*(5.2-q*2.6);float n=fb(vec2(cos(s)*2.2+r*5.,sin(s)*2.2));vec3 c=mix(vec3(1.,.95,.82),vec3(1.,.42,.08),smoothstep(0.,.5,q));c=mix(c,vec3(.5,.05,.12),smoothstep(.5,1.,q));float al=smoothstep(0.,.05,q)*pow(1.-q,1.25)*(.35+n*1.35);gl_FragColor=vec4(c*al*1.7*k,al*k);}` });

/* ------------------------------------------------------------------ wspólne ruchy */
const { sin, cos, PI, abs } = Math;
async function hop(x, c, o = {}) {
  const { h = 7, d = .62, spin = 1, to = [0, 0, 3], from = [0, 1.4, 0] } = o, P = x.P, r = c.root; c.play('skok', { fade: .04 }); snd.whoosh(d * .7, .25);
  await x.st.tween(d, u => { r.position.set(P.x + mix(from[0], to[0], u), mix(from[1], to[1], u) + sin(u * PI) * h, P.z + mix(from[2], to[2], u)); r.rotation.y = spin * u * PI * 2; }, ease.lin); r.rotation.y = 0;
}
const burst = async (x, k = 1) => { snd.pop(1.2); x.flapsTo(-2.3, .16); x.st.shake(.7 * k); x.light(1, .1); };
const LIMBS = ['LeftUpperArm', 'LeftLowerArm', 'LeftHand', 'RightUpperArm', 'RightLowerArm', 'RightHand', 'LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot', 'RightUpperLeg', 'RightLowerLeg', 'RightFoot'];
const lying = (k, c, z = 1) => { k.drop('UpperTorso', 'LowerTorso', ...LIMBS); c.rest.UpperTorso.set(0, .25, 0); c.rest.Head.set(0, .62, z); c.rest.Tail.set(-.2, .2, -3); };

export const CATS = [
  /* 1 ---------------------------------------------------------------- nie wychodzi z pudła */
  { id: 'box', name: 'Box Cat', tier: 0, w: 500755, odds: '1 in 2', pct: '50.0755%', say: 'Refuses to leave the box.', pl: 'Nie wychodzi z pudła. Pudło dostaje nogi.', role: 'Czołg: karton to pancerz',
    cat: { coat: 'grey' },
    dress(k, c) {
      k.drop('UpperTorso', 'LowerTorso'); const m = { mat: 'matt', g: .18 };
      k.add('UpperTorso', rbox(2.55, 1.95, 2.5, .05, 1), '#D09B5F', 0, .02, 0, m).add('UpperTorso', slab(archS(1.49, 1.23), .04, .01, 12), '#1C0F16', 0, -.63, 1.26, { g: 0 }).add('UpperTorso', rbox(.45, .5, .03, .01), '#F1DEB4', 0, .78, 1.27, { g: 0 });
      for (const s of [1, -1]) k.add('UpperTorso', rbox(2.45, .07, 1.1, .03, 1), '#E0B179', 0, 1.18, s * 1.66, { rx: s * 28, ...m }).add('UpperTorso', rbox(.95, .07, 2.4, .03, 1), '#E0B179', s * 1.62, 1.14, 0, { rz: -s * 30, ...m });
      c.rest.LeftUpperArm.x = 1.36; c.rest.RightUpperArm.x = -1.36; c.rest.Head.y = 1.12; c.rest.UpperTorso.y += .34; c.rest.LeftUpperLeg.x = .62; c.rest.RightUpperLeg.x = -.62;
    },
    async enter(x, c) {
      const { st } = x, r = c.root; x.signUp(); x.box.visible = false; r.scale.setScalar(2.38); r.position.z = x.P.z; c.play('idle', { fade: 0 }); const R = c.rest, S = { l: 1.36, h: 1.12 }; R.LowerTorso.y = .02; R.LeftUpperArm.x = .2; R.RightUpperArm.x = -.2; R.Head.y = -.9; c.mood.lid = 1;
      for (const s of ['Left', 'Right']) { R[s + 'UpperLeg'].y = .6; }
      c.bump(-3); snd.thump(.4); await st.wait(.3); snd.pop(.7); await st.tween(.2, u => { R.LowerTorso.y = mix(.02, .75, u); R.LeftUpperLeg.y = R.RightUpperLeg.y = mix(.6, 0, u); }, ease.back); c.bump(3); await st.wait(.16);
      snd.pop(1); await st.tween(.14, u => { R.LeftUpperArm.x = mix(.2, S.l, u); R.RightUpperArm.x = -R.LeftUpperArm.x; }, ease.back); c.bump(2); await st.wait(.18); x.look(); snd.pop(1.5); await st.tween(.2, u => { R.Head.y = mix(-.9, S.h, u); }, ease.back); c.bump(4); x.reveal(this); c.mood.lid = 0;
      await st.tween(.5, u => { const s = mix(2.38, 1.35, u); r.scale.setScalar(s); r.position.z = x.P.z + u * 2; }, ease.back); x.land(c, .8); snd.mew(.8);
    },
    idle(x, c, t) { c.add.UpperTorso = [0, 0, sin(t * 3) * .06]; c.add.Head = [0, sin(t * 1.3) * .3, sin(t * 3 + .5) * .08]; } },

  /* 2 ---------------------------------------------------------------- tost */
  { id: 'loaf', name: 'Loaf Cat', tier: 0, w: 250000, odds: '1 in 4', pct: '25%', say: 'Already asleep.', pl: 'Wyskakuje jak tost i zasypia w locie.', role: 'Czołg: śpi, więc nie boi się ogórka',
    cat: { coat: 'cream' },
    dress(k, c, q) {
      lying(k, c, .95); const g = { mat: 'fur', g: .2 }; k.add('LowerTorso', rbox(2.9, 1.7, 4.3, .72, 4), '#F0C07A', 0, .05, -1.15, g).add('LowerTorso', rbox(3.16, 1.2, 4.6, .58, 4), '#C8752E', 0, .72, -1.15, g);
      for (const z of [-2.3, -1.2, -.1]) k.add('LowerTorso', rbox(2.3, .16, .42, .08, 2), '#FFE0A6', 0, 1.3, z, { ry: 20, g: 0 }); for (const s of [1, -1]) k.add('LowerTorso', ball(.8, .52, 1), q.paw, s * .68, -.5, 1.08);
    },
    async enter(x, c) {
      const { st, fx } = x, r = c.root, z = x.P.z; x.mask(c, 1); burst(x); fx.puffs(0, 5, z, 8, 2.2, 5); snd.osc('triangle', 1700, 1690, .5, .25, { wet: 1 }); r.position.set(0, 1, z); r.rotation.x = -.25;
      await st.tween(.36, u => { r.position.y = mix(1, 9.6, u); r.rotation.x = mix(-.5, -.1, u); }, ease.out); x.boxAway(.2); await st.tween(.34, u => { r.position.set(0, mix(9.6, 0, u), z + u * 2.6); r.rotation.x = mix(-.1, 0, u); }, ease.in2);
      x.mask(c, 0); x.look(-.8); x.land(c, 1.5); x.reveal(this); c.mood.lid = 1; r.rotation.y = -.55;
    },
    idle(x, c, t, dt) { c.root.rotation.y = -.55; c.mood.lid = 1; c.add.LowerTorso = [0, 0, 0]; c.mid.scale.y *= 1 + sin(t * 2) * .03; if (((t % 1.4) < dt)) x.ui.pop('z', c.root.position.x + 1.5 + rnd(.6), 5.6, x.P.z + 3); } },

  /* 3 ---------------------------------------------------------------- uderza w ekran */
  { id: 'bucket', name: 'Bucket Cat', tier: 0, w: 200000, odds: '1 in 5', pct: '20%', say: 'Sees nothing. Fears nothing.', pl: 'Idzie na oślep i wali głową w twój ekran.', role: 'Nic nie widzi, więc laser na niego nie działa',
    cat: { coat: 'tux' },
    dress(k) {
      const M = { mat: 'metal', g: .1 }; k.add('Head', lathe([[0, 2.16], [.98, 2.16], [1.04, 2.1], [1.4, .6], [1.34, .6], [.98, 2.02], [0, 2.02]], 36), '#B9C7D6', 0, 0, 0, M).add('Head', tor(1.38, .1, 36, 8), '#E9EFF5', 0, .62, 0, { rx: 90, ...M }).add('Head', tor(1.16, .06, 36, 8), '#8FA2B5', 0, 1.6, 0, { rx: 90, ...M }).add('Head', tor(1.02, .07, 36, 8), '#E9EFF5', 0, 2.12, 0, { rx: 90, ...M });
      k.add('Head', tor(1.42, .06, 24, 6, PI), '#8FA2B5', 0, 1.1, 0, { rx: 58, ...M }).add('Head', rbox(.9, .9, .06, .2, 2), '#F2384C', 0, 1.36, 1.18, { rx: -13, g: 0 }).add('Head', ball(.44, .36, .1), '#fff', 0, 1.29, 1.25, { rx: -13, g: 0 }); for (const [a, b] of [[-.24, 1.5], [0, 1.6], [.24, 1.5]]) k.add('Head', ball(.17, .2, .1), '#fff', a, b, 1.2, { rx: -13, g: 0 });
      k.add('RightHand', cyl(.08, .08, 2.6, 10), '#C98A4B', 0, -.17, .5, { rx: 90, mat: 'gloss' }).add('RightHand', ball(1, .6, .5), '#EAF4F7', 0, -.17, 1.95); for (let i = 0; i < 9; i++) k.add('RightHand', cap(.09, .8, 6), '#F7FBFC', cos(i * 1.4) * .34, -.17 + sin(i * 1.4) * .2, 2.4, { rx: 90 + sin(i) * 16, ry: cos(i) * 18 });
    },
    async enter(x, c) {
      const { st } = x, r = c.root, z = x.P.z; x.mask(c, 1); burst(x); await hop(x, c, { h: 6, spin: 1 }); x.boxAway(.2); x.land(c, .8); x.look(0, 1.05); st.cam.tside = 0; c.play('bieg', { speed: .9, fade: .1 }); snd.step(); const cz = z + (st.tall ? 9.1 : 10.4);
      await st.tween(.62, u => { r.position.z = mix(z + 3, cz, u); r.position.y = abs(sin(u * PI * 3)) * .4; }, ease.lin); x.mask(c, 0); x.ui.crack(); snd.thump(1); snd.osc('triangle', 520, 505, .9, .4, { wet: 1 }); st.shake(2.2); st.cam.sh = 2; c.bump(-10); x.reveal(this); c.play('trafienie', { fade: .05 });
      await st.tween(.55, u => { r.position.z = mix(cz, z + 2.4, u); r.position.y = sin(u * PI) * 2; }, ease.out); x.look(); x.land(c, .8); c.play('idle', { fade: .3 });
    },
    idle(x, c, t) { const k = Math.exp(-t * .5); c.add.UpperTorso = [sin(t * 5) * .1 * k, 0, cos(t * 5) * .16 * (k + .2)]; c.add.Head = [0, sin(t * 2) * .25, cos(t * 5 + 1) * .14 * (k + .2)]; } },

  /* 4 ---------------------------------------------------------------- spada z góry */
  { id: 'umbrella', name: 'Umbrella Cat', tier: 1, w: 40000, odds: '1 in 25', pct: '4%', say: 'Never been wet. Not once.', pl: 'Wylatuje poza kadr i spokojnie spływa na parasolce.', role: 'Osłania drużynę przed spryskiwaczami',
    cat: { coat: 'white' },
    dress(k, c) {
      const Y = '#FFCB1F', G = { mat: 'gloss', g: .14 }; k.drop('LeftFoot', 'RightFoot'); k.add('UpperTorso', rbox(1.46, 1.3, 1.16, .42, 4), Y, 0, .3, 0, G).add('LowerTorso', lathe([[.72, .5], [.86, .1], [1.1, -.42], [1.02, -.42], [.7, .4]], 30), Y, 0, 0, 0, { ...G, s: [1, 1, .84] }).add('UpperTorso', tor(.62, .16, 26, 8), '#E5A800', 0, .86, 0, { rx: 90, s: [1, .84, 1], ...G });
      for (const y of [.5, .1]) k.add('UpperTorso', ball(.17, .17, .1), '#2B1A24', 0, y, .6, G); for (const s of ['Left', 'Right']) k.add(s + 'UpperArm', cap(.27, .26, 14), Y, 0, -.08, 0, G).add(s + 'LowerArm', cyl(.27, .33, .3, 18), Y, 0, -.04, 0, G).add(s + 'Foot', rbox(.66, .62, 1.02, .22, 3), '#F2384C', 0, .1, .16, G).add(s + 'Foot', rbox(.7, .14, 1.08, .06), '#fff', 0, -.12, .16, G);
      c.um = new THREE.Group(); c.um.position.set(-.9, 1.15, .62); c.bones.UpperTorso.add(c.um); const u = new Kit(); u.add('u', cyl(.06, .06, 4, 10), '#8C5A33', 0, 1.4, 0, G).add('u', tor(.26, .07, 14, 8, PI), '#F2384C', -.26, -.6, 0, { rz: 180, ...G }).add('u', ball(.22), '#FFCB1F', 0, 3.5, 0, G);
      const prof = [[0, 1.02], [.8, .92], [1.6, .6], [2.2, .12], [2.5, -.42], [2.42, -.42], [2.1, .06], [1.5, .5], [.7, .8], [0, .9]].map(p => new THREE.Vector2(p[0], p[1])); for (let i = 0; i < 10; i++) { const g = new THREE.LatheGeometry(prof, 4, i * PI / 5, PI / 5); g.deleteAttribute('uv'); u.add('u', g, i % 2 ? '#FFF6EA' : '#F2384C', .5, 2.4, 0, { ...G, g: .1 }).add('u', cyl(.035, .035, .1, 6), '#fff', .5, 2.4, 0, G); } c.um.add(u.solid()); c.um.rotation.z = -.06;
    },
    async enter(x, c) {
      const { st, fx } = x, r = c.root, z = x.P.z; x.mask(c, 1); burst(x); c.add.RightUpperArm = [-1.75, 0, 0]; c.play('spadanie', { fade: .05 }); snd.whoosh(.5, .35); await st.tween(.34, u => { r.position.y = mix(1, 40, u); }, ease.in2); x.boxAway(.2); x.signUp(); await st.wait(.35);
      x.look(1.2, 1.1); st.cam.tside = 0; let on = true; x.cur.off.push(st.every(() => { if (on) for (let i = 0; i < 2; i++) { const a = rnd(-8, 8); fx.add('bit', { x: a, y: 19, z: z + 2.6 + rnd(-3, 3), vx: 0, vy: -26, vz: 0, g: 10, s: .2, sx: .5, sz: .5, sy: 3, life: 1, c: '#9FE0FF', a: 0, b: 0 }); if (abs(a) < 3.4 && r.position.y < 12) fx.add('bit', { x: a, y: r.position.y + 6.6, z: z + 3.4, vx: a * 3, vy: rnd(5, 9), vz: 3, g: 34, s: rnd(.07, .15), life: .6, c: '#D6F6FF' }); } }));
      x.mask(c, 0); snd.osc('sine', 660, 990, 1.2, .12, { wet: 1, a: .2 }); await st.tween(1.5, u => { r.position.set(sin(u * PI * 2.6) * 2.6 * (1 - u), mix(15, 0, u), z + 2.6); r.rotation.z = cos(u * PI * 2.6) * .26 * (1 - u); r.rotation.y = sin(u * 5) * .4 * (1 - u); }, ease.out2);
      x.look(.4); x.land(c, .55); x.reveal(this); c.play('idle', { fade: .2 }); on = true; setTimeout(() => { on = false; }, 2600);
    },
    idle(x, c, t) { c.add.RightUpperArm = [-1.5, 0, -.1]; c.add.RightLowerArm = [-.7, 0, 0]; c.um.rotation.y = t * .8; c.root.rotation.y = sin(t * .8) * .25; } },

  /* 5 ---------------------------------------------------------------- pałeczki */
  { id: 'sushi', name: 'Sushi Cat', tier: 1, w: 8000, odds: '1 in 125', pct: '0.8%', say: 'Do not eat. He bites back.', pl: 'Olbrzymie pałeczki wyjmują go z pudła jak nigiri.', role: 'Kocha wodę, w łazience bije podwójnie',
    cat: { coat: 'calico' },
    dress(k, c, q) {
      lying(k, c, 1); k.add('LowerTorso', rbox(2.8, 1.5, 4.3, .66, 4), '#FFFDF6', 0, -.02, -1.1, { g: .1 }); for (let i = 0; i < 120; i++) { const s = i % 2 ? 1 : -1, z = rnd(-3, .8), y = rnd(-.5, .55); k.add('LowerTorso', ball(.13, .16, .3, 5), i % 3 ? '#FFFFFF' : '#F1EADB', i % 5 ? s * (1.38 - (abs(y) > .35 ? .1 : 0)) : rnd(-1, 1), y, i % 5 ? z : 1.04, { rx: rnd(180), ry: rnd(180), g: 0 }); }
      k.add('LowerTorso', rbox(3, .62, 4.9, .3, 4), '#FF7F50', 0, .9, -1.1, { mat: 'gloss', g: .1 }); for (let i = 0; i < 5; i++) k.add('LowerTorso', rbox(2.5, .1, .2, .05, 2), '#FFD3BA', 0, 1.2, -2.9 + i * .82, { ry: 24, mat: 'gloss', g: 0 }); k.add('LowerTorso', rbox(3.12, 2.24, 1.05, .34, 3), '#1D3B33', 0, .2, -1.3, { mat: 'gloss', g: .1 });
      for (const s of [1, -1]) k.add('LowerTorso', ball(.76, .5, .9), q.paw, s * .7, -.44, 1.12); k.add('Head', ball(.5, .5, .5), '#8FC94A', 0, 1.62, .1);
    },
    async enter(x, c) {
      const { st, fx } = x, r = c.root, z = x.P.z, K = x.props; x.mask(c, 1); r.scale.setScalar(1.3); r.position.set(0, .8, z); r.rotation.y = -.5; const s = [1, -1].map(q => { const g = new Kit().add('c', cyl(.42, .2, 26, 14), '#B3262E', 0, 13, 0, { mat: 'gloss', g: 0 }).add('c', cyl(.44, .42, 3.4, 14), '#FFC42E', 0, 24, 0, { mat: 'gloss' }).solid(); K.add(g); return { g, q }; }), set = (y, w) => s.forEach(({ g, q }) => { g.position.set(q * w, y, .2); g.rotation.z = -q * .13; g.rotation.x = .12; });
      burst(x); x.signUp(); set(20, 3); await st.tween(.34, u => set(mix(20, 1.2, u), 2.9), ease.out); snd.osc('square', 900, 700, .05, .3); snd.osc('square', 900, 700, .05, .3, { at: .09 }); await st.tween(.12, u => set(1.2, mix(2.9, 1.75, u)), ease.in2); c.bump(4);
      x.look(.8, 1.1); await st.tween(.5, u => { const y = mix(0, 6.4, u); set(1.2 + y, 1.75); r.position.y = .8 + y; r.rotation.z = sin(u * 14) * .06; }, ease.io); x.boxAway(.2); await st.tween(.34, u => { r.position.z = z + u * 2.8; s.forEach(({ g }) => { g.position.z = .2 + u * 2.8; }); }); await st.wait(.12);
      snd.pop(.6); st.tween(.3, u => { const w = mix(1.75, 4, u); s.forEach(({ g, q }) => { g.position.x = q * w; g.position.y = 7.6 + u * 24; }); }, ease.in2); await st.tween(.26, u => { r.position.y = mix(7.2, 0, u); }, ease.in2); x.mask(c, 0); x.look(-.7); x.land(c, 1.7); x.reveal(this); K.clear(); r.rotation.z = 0;
    },
    idle(x, c, t) { c.root.rotation.y = -.5 + sin(t * .9) * .14; c.mid.scale.x *= 1 + sin(t * 7) * .03 * Math.exp(-t * .6); c.add.Head = [0, sin(t * 1.4) * .22, sin(t * 2.2) * .1]; } },

  /* 6 ---------------------------------------------------------------- gasi światło i robi imprezę */
  { id: 'disco', name: 'Disco Cat', tier: 2, w: 1000, odds: '1 in 1,000', pct: '0.1%', say: 'The floor is his now.', pl: 'Gasi kuchnię, zapala parkiet i tańczy.', role: 'Muzyka przyspiesza całą armię',
    cat: { coat: { fur: '#FFFAF1', dark: '#E8DCC8', light: '#FFFFFF', paw: '#FFFAF1', tip: '#FF4F93' } },
    dress(k) {
      const g = new THREE.IcosahedronGeometry(1.28, 3), P0 = g.attributes.position.array, set = Array.from({ length: 7 }, () => []); for (let i = 0; i < P0.length; i += 9) { const r = Math.random(), q = (P0[i] + P0[i + 3] + P0[i + 6]) * .1 + (P0[i + 1] + P0[i + 4] + P0[i + 7]) * .2 + (P0[i + 2] + P0[i + 5] + P0[i + 8]) * .12 + rnd(-.16, .16), a = set[r < .66 ? (q > .62 ? 0 : q > .1 ? 1 : 2) : r < .77 ? 3 : r < .87 ? 4 : r < .94 ? 5 : 6]; for (let j = 0; j < 9; j++) a.push(P0[i + j]); }
      set.forEach((a, i) => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); q.computeVertexNormals(); k.add('Head', q, ['#D8CBFF', '#A48FE6', '#6B57B4', '#FF6FAE', '#5FDFFF', '#FFDF6B', '#FFFFFF'][i], 0, 1.86, -.1, { mat: 'glow', g: 0, s: [1.06, .86, .98] }); });
      for (const s of [1, -1]) k.add('Head', star(5, .46, .24, .16, .05), '#FF4F93', s * .43, .92, .86, { mat: 'gloss', g: .1 }).add('Head', star(5, .31, .16, .06, .03), '#2B1A24', s * .43, .92, .94, { mat: 'gloss', g: 0 }); k.add('Head', rbox(.3, .08, .1, .03), '#FF4F93', 0, .95, .9, { mat: 'gloss' });
      const P = '#C06BFF', o = { mat: 'gloss', g: .14 }; k.add('UpperTorso', tor(.56, .07, 26, 8), '#FFC42E', 0, .66, .12, { rx: 68, mat: 'metal' }).add('UpperTorso', star(5, .26, .13, .1, .03), '#FFC42E', 0, .26, .6, { mat: 'metal', g: 0 }); for (const s of ['Left', 'Right']) k.add(s + 'LowerLeg', cyl(.3, .56, .5, 20), P, 0, -.12, .04, o).add(s + 'UpperLeg', cap(.31, .16, 14), P, 0, -.12, 0, o).add(s + 'LowerArm', cyl(.26, .46, .36, 18), P, 0, -.28, 0, o); k.add('LowerTorso', rbox(1.5, .5, 1.18, .24, 3), P, 0, .02, 0, o);
    },
    async enter(x, c) {
      const { st } = x, z = x.P.z, K = x.props, cs = ['#FF4F93', '#46E0FF', '#FFC42E', '#7CFF8A', '#C06BFF']; c.root.visible = false; snd.osc('sine', 300, 40, .5, .5); await st.tween(.22, u => { st.dark = mix(.5, 1.12, u); }); st.spotI = 0; x.light(0, .1); await st.wait(.35);
      // parkiet
      const fl = [], n = 5; for (let i = -n; i <= n; i++) for (let j = -3; j <= 4; j++) { const m = new THREE.Mesh(box(2.3, .16, 2.3), new THREE.MeshBasicMaterial({ color: '#111', toneMapped: false })); m.position.set(i * 2.46, .08, j * 2.46 + 1); K.add(m); fl.push({ m, i, j }); }
      const beams = cs.concat(cs).map((q, i) => { const g = new THREE.ConeGeometry(2.6, 34, 20, 1, true); g.translate(0, -17, 0); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: q, transparent: true, opacity: .17, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false })); m.position.set((i - 4.5) * 1.6, 25, -3); K.add(m); return m; }), col = new THREE.Color(); let bt = 0, k = 0, last = -1;
      x.cur.off.push(st.every(dt => { bt += dt * 2.15; const b = Math.floor(bt * 2); if (b !== last) { last = b; if (k > .4) { b % 2 ? snd.noise(6000, 5000, .05, .12) : snd.osc('sine', 130, 45, .14, .55); if (b % 4 === 3) snd.noise(1800, 900, .1, .2); snd.osc('sawtooth', [110, 110, 131, 147, 98, 98, 131, 165][b % 8], 100, .16, .12, { lp: 900 }); } for (const f of fl) f.c = cs[(abs(f.i * 3 + f.j * 5 + b * 7 + ((f.i * f.j) % 3))) % 5]; } const pu = 1 - (bt * 2 % 1) * .55; for (const f of fl) { col.set(f.c || '#111').multiplyScalar(k * pu * .8); f.m.material.color.copy(col); } beams.forEach((m, i) => { m.rotation.z = sin(bt * 1.1 + i * 1.3) * .75; m.rotation.x = -.35 + cos(bt * .8 + i) * .3; m.material.opacity = .15 * k; }); }));
      x.box.visible = false; st.lamp.color.set('#FF4F93'); st.lamp.position.set(0, 12, z + 8); snd.thump(1); await st.tween(.12, u => { k = u; st.lamp.intensity = 60 * u; }); c.root.visible = true; c.root.position.set(14, 0, z + 2.6); c.root.rotation.y = -1.4; c.play('bieg', { speed: .4, fade: 0 }); c.root.rotation.z = -.2; x.signUp(); x.look(.2); snd.whoosh(.6, .3);
      await st.tween(.7, u => { c.root.position.x = mix(14, 0, u); c.root.rotation.y = mix(-1.4, -PI * 4, u); }, ease.out); c.root.rotation.set(0, 0, 0); c.play('idle', { fade: .1 }); x.land(c, .8); x.reveal(this); st.tween(.5, u => { st.dark = mix(1.12, .62, u); });
    },
    idle(x, c, t) { const b = t * 2.15 * PI, s = sin(b), q = Math.floor(t * 2.15 / 4) % 2, A = c.add; A.LowerTorso = [0, s * .3, s * .1]; A.UpperTorso = [abs(s) * .1, -s * .35, -s * .14]; A.Head = [abs(cos(b)) * .16, s * .25, s * .12]; A.RightUpperArm = q ? [-2.7 + s * .5, 0, .5] : [-.4 + s * 1.2, 0, .3]; A.LeftUpperArm = q ? [-.4 - s * 1.1, 0, -.4] : [-2.7 - s * .5, 0, -.5]; A.LeftUpperLeg = [-Math.max(0, s) * .9, 0, 0]; A.RightUpperLeg = [-Math.max(0, -s) * .9, 0, 0]; c.root.position.y = abs(s) * .35; c.root.rotation.y = q ? s * .3 : 0; } },

  /* 7 ---------------------------------------------------------------- nie mieści się w kadrze */
  { id: 'long', name: 'Long Cat', tier: 2, w: 200, odds: '1 in 5,000', pct: '0.02%', say: 'Still coming out of the box.', pl: 'Wychodzi z pudła i nie przestaje. Kamera musi za nim jechać aż do księżyca.', role: 'Sięga klamki: otwiera zamknięte drzwi',
    cat: { coat: 'grey' },
    dress(k, c) { c.tube = new Kit().add('t', cyl(.62, .62, 1, 28, true), '#A9A6B3', 0, .5, 0, { g: 0, s: [1.04, 1, .8] }).solid(); c.tube.scale.y = .01; c.bones.LowerTorso.add(c.tube); c.belly = new Kit().add('t', cyl(.42, .42, 1, 20, true), '#F1ECEA', 0, .5, .16, { g: 0, s: [1, 1, .9] }).solid(); c.belly.scale.y = .01; c.bones.LowerTorso.add(c.belly); c.rg = new THREE.InstancedMesh(cyl(.632, .632, .36, 28, true), new THREE.MeshStandardMaterial({ color: '#6E6A7B', roughness: .8 }), 90); c.rg.count = 0; c.rg.castShadow = true; c.rg.frustumCulled = false; c.bones.LowerTorso.add(c.rg); c.L = 0; },
    len(c, L) { c.L = L; c.rest.UpperTorso.y = .25 + L; c.tube.scale.y = c.belly.scale.y = Math.max(.01, L); const o = this.o ||= new THREE.Object3D(); let n = 0; for (let y = L - .5; y > .2 && n < 90; y -= 1.15) { o.position.set(0, y, 0); o.rotation.set(0, 0, 0); o.scale.set(1.045, 1, .81); o.updateMatrix(); c.rg.setMatrixAt(n++, o.matrix); } c.rg.count = n; c.rg.instanceMatrix.needsUpdate = true; },
    async enter(x, c) {
      const { st, fx, ui } = x, r = c.root, z = x.P.z, K = x.props, S = 1.35; burst(x); x.signUp(); r.position.set(0, -2.6, z); this.len(c, 0); c.play('spadanie', { fade: 0 }); c.lookY = 1; st.cam.tside = 0;
      // rzeczy po drodze: półka z zegarem, chmura, księżyc z drzemiącym ptakiem
      const G = { mat: 'gloss' }, p = new Kit().add('p', rbox(5, .5, 3, .2), '#B9773F', 6.6, 21, 0).add('p', cyl(1.7, 1.7, .7, 30), '#F2384C', 6.4, 23.2, .2, { rx: 90, ...G }).add('p', cyl(1.4, 1.4, .1, 30), '#FFF6E6', 6.4, 23.2, .6, { rx: 90 }).add('p', rbox(.14, 1, .1, .04), '#2B1A24', 6.4, 23.6, .7).add('p', rbox(.8, .14, .1, .04), '#2B1A24', 6.7, 23.2, .7);
      for (const [a, b, q] of [[-6, 38, 1], [6.5, 47, .8], [-5.4, 55, 1.1]]) for (const [u, v, w] of [[0, 0, 3.4], [-2, -.3, 2.4], [2, -.3, 2.6], [.7, 1, 2.4]]) p.add('p', ball(w * q, w * q * .8, w * q * .7), '#FFFFFF', a + u * q, b + v * q, -2); p.add('p', ball(9, 9, 9, 26), '#FFE9A8', 3.4, 76, -2).add('p', ball(1.6, 1.6, .6), '#EFCB74', 1.8, 74.6, 2.2).add('p', ball(1, 1, .5), '#EFCB74', 4.8, 77.8, 1.9).add('p', ball(1.2, 1.2, .5), '#EFCB74', 5, 73.6, 1.6); K.add(p.solid()); const sky0 = st.sky.clone(), night = new THREE.Color('#1B2A55'), day = new THREE.Color('#7FCBEF');
      const hide = []; st.S.children.forEach(o => { if (o.isGroup && o !== r && o !== x.g && o !== K && o.visible && o !== x.battle.hero.root) hide.push(o); });
      x.light(0, .9); const D = 3.7, top = 70, head = () => r.position.y + (2.6 + c.L) * S; let dn = 0; snd.rise(D); let nx = .15;
      await st.tween(D, u => { r.position.y = mix(-2.6, 0, Math.min(1, u * 9)); this.len(c, u * top / S); r.rotation.y = sin(u * 9) * .1; const y = head(), q = clamp((y - 22) / 14); if (y > 13) x.sign.visible = false; if (y > 30 && !dn) { dn = 1; hide.forEach(o => { o.visible = false; }); } st.dark = mix(.5, 0, q); st.sky.copy(sky0).lerp(day, q).lerp(night, clamp((y - 48) / 16)); st.cut([0, Math.max(5.6, y - 1), z + (st.tall ? 15 : 16)], [0, Math.max(5.1, y - (st.tall ? 1.4 : .2)), z], 42); if (u > nx) { nx += .09; snd.pop(.5 + u * 1.6); } c.lag = sin(u * 60) * .2; }, t => t * t * (1.6 - .6 * t));
      // bęc w księżyc
      snd.thump(1); snd.osc('triangle', 420, 400, .7, .4, { wet: 1 }); st.shake(1.6); c.bump(-.7); fx.sparks(1, head() + 1.6, z + 2, 18, ['#FFE9A8', '#fff'], 12, .3); c.mood.wide = 1.3; c.lookY = -1; c.lookX = 0; ui.pop('BONK', 1.4, head() + 2.6, z + 2); await st.wait(.5); snd.mew(.7, .3); c.mood.open = .8; await st.wait(.45); c.mood.open = 0;
      // cała kamera leci w dół po kocie
      let back = 0; const y0 = head(), P = c.root; snd.osc('sine', 1300, 160, .75, .25); x.box.visible = false; x.g.visible = true;
      await st.tween(.8, u => { const y = mix(y0, 5, u), q = clamp((y - 22) / 14); if (y < 31 && !back) { back = 1; hide.forEach(o => { o.visible = true; }); } st.sky.copy(sky0).lerp(day, q).lerp(night, clamp((y - 48) / 16)); st.dark = mix(.35, 0, q); st.cut([0, Math.max(5, y), z + 14.5], [0, Math.max(4, y - 1), z], 42); }, ease.in2); st.sky.copy(sky0); K.clear();
      // ciało składa się jak harmonijka
      const L0 = c.L; P.position.z = z + 1.5; await st.tween(.3, u => { this.len(c, mix(L0, 1, u)); }, ease.in2); c.bump(-9); st.shake(2); snd.thump(1); st.tween(.6, u => { this.len(c, mix(1, 3.2, u)); }, ease.elastic); c.play('idle', { fade: .2 }); c.lookY = 0; c.mood.wide = 1; r.rotation.y = 0; x.look(1.7, 1.24); x.reveal(this);
    },
    idle(x, c, t) { this.len(c, 3.2 + sin(t * 1.7) * .5); c.add.UpperTorso = [0, sin(t * 1.1) * .3, sin(t * 1.7) * .13]; c.add.Head = [0, sin(t * .9) * .3, 0]; },
    async leave(x, c) { await x.st.tween(.2, u => this.len(c, 3 * (1 - u))); } },

  /* 8 ---------------------------------------------------------------- niszczy podłogę */
  { id: 'volcano', name: 'Volcano Cat', tier: 3, w: 40, odds: '1 in 25,000', pct: '0.004%', say: 'Your floor was in the way.', pl: 'Pudło płonie, podłoga pęka, a on wychodzi z lawy.', role: 'Wybuch rozbija całą bazę, ale ładuje się długo',
    cat: { coat: { fur: '#54434B', dark: '#33262D', light: '#7A5F66', paw: '#33262D', tip: '#FF7A1E' }, eye: '#FFD02E', eyeMat: 'glow' },
    dress(k) {
      const L = '#FF6A12', Y = '#FFD23A', g = { mat: 'glow', g: 0 }; k.add('Head', lathe([[1.16, -.1], [.98, .35], [.72, .95], [.6, 1.3], [.5, 1.32], [.44, 1.05], [0, 1]], 11), '#3A2B32', 0, 1.42, -.1, { g: .3 }).add('Head', cyl(.46, .46, .06, 20), Y, 0, 2.52, -.1, g);
      for (const [a, l] of [[.2, .9], [1.5, .6], [2.6, 1], [4, .7], [5.2, .85]]) k.add('Head', cap(.1, l * .7, 8), L, sin(a) * .74, 2.7 - l * .72, -.1 + cos(a) * .74, { rx: cos(a) * 22, rz: -sin(a) * 22, ...g }).add('Head', ball(.27, .27, .27), L, sin(a) * .58, 2.68, -.1 + cos(a) * .58, g);
      const cr = (b, x, y, z, w, h, rz) => k.add(b, rbox(w, h, .06, .025, 1), L, x, y, z, { rz, ...g }).add(b, rbox(w * .45, h * .8, .08, .02, 1), Y, x, y, z, { rz, ...g }); cr('Head', -.62, .62, .752, .07, .5, 24); cr('Head', -.5, .36, .75, .06, .34, -38); cr('Head', .66, 1.16, .745, .07, .42, -28); cr('Head', .56, .86, .752, .05, .3, 40);
      cr('UpperTorso', .34, .6, .52, .08, .56, 30); cr('UpperTorso', .16, .24, .56, .07, .5, -26); cr('UpperTorso', -.36, .4, .52, .08, .62, -18); cr('LowerTorso', -.2, .2, .59, .07, .42, 34); for (const s of ['Left', 'Right']) { cr(s + 'UpperArm', 0, -.1, .215, .06, .4, 16); cr(s + 'LowerArm', 0, -.2, .205, .06, .3, -20); cr(s + 'UpperLeg', 0, -.1, .28, .07, .34, 14); }
      k.add('LeftEar', tri(.4, .5, .1, .1, .02), L, .05, .06, .19, { rz: -22, ...g }).add('RightEar', tri(.4, .5, .1, .1, .02), L, -.05, .06, .19, { rz: 22, ...g });
    },
    async enter(x, c) {
      const { st, fx } = x, r = c.root, z = x.P.z, K = x.props, B = x.box; r.visible = false; snd.growl(); x.eye.c.set('#FF7A1E'); st.tween(.9, u => { st.dark = mix(.5, .95, u); }); st.lamp.color.set('#FF6A12'); st.lamp.position.set(0, 3, z + 3);
      // pęknięcia w podłodze
      const cr = new THREE.Group(); K.add(cr); const seg = []; for (let i = 0; i < 9; i++) { let a = i / 9 * 6.283 + rnd(-.2, .2), px = cos(a) * 1.6, pz = sin(a) * 1.6; for (let j = 0; j < 6; j++) { a += rnd(-.55, .55); const l = rnd(1.5, 2.8), nx = px + cos(a) * l, nz = pz + sin(a) * l, w = .62 * (1 - j / 7); const m = new THREE.Mesh(box(1, .06, 1), new THREE.MeshBasicMaterial({ color: j < 2 ? '#FFD23A' : '#FF6A12', toneMapped: false })); m.position.set((px + nx) / 2, .07, (pz + nz) / 2); m.rotation.y = -Math.atan2(nz - pz, nx - px); m.userData.s = [l * 1.06, w]; m.visible = false; cr.add(m); seg.push([m, j]); px = nx; pz = nz; } }
      st.tween(1, u => { for (const [m, j] of seg) { const q = clamp(u * 7 - j); m.visible = q > 0; m.scale.set(m.userData.s[0] * q, 1, m.userData.s[1] * (.5 + q * .5)); } }, ease.lin); snd.noise(200, 80, 1.1, .6, { type: 'lowpass' });
      let fire = true; x.cur.off.push(st.every(() => { if (fire) for (let i = 0; i < 3; i++) fx.add('spark', { x: rnd(-3, 3), y: rnd(.4, 4.6), z: z + rnd(-3, 3.4), vx: rnd(-1, 1), vy: rnd(5, 13), vz: rnd(-1, 1), s: rnd(.3, 1), life: rnd(.3, .7), c: pick(['#FFD23A', '#FF8A1E', '#FF4A12']) }); })); await st.tween(1, u => { x.wig = .6 + u * 1.7; st.shake(.3 + u * .9); st.lamp.intensity = u * 90; }, ease.lin);
      // erupcja
      x.wig = 0; x.signUp(); B.visible = false; st.slow = .4; x.ui.flash('#FFD23A', .5); snd.boom(); st.shake(3); fx.burst(0, 2.5, z, 40, ['#D09B5F', '#E0B179', '#7A4E2B', '#2B1A24'], 27, 1); fx.ring(0, .3, z, 34, .9, '#FF8A1E'); fx.ring(0, .3, z, 22, .6, '#FFD23A'); r.visible = true; x.mask(c, 1); r.position.set(0, -6, z + 1); c.play('wiwat', { fade: 0, speed: .8 }); x.look(1, 1.12); st.cam.tside = 0;
      const col = new THREE.Mesh(cyl(1.9, 3, 1, 20, true), new THREE.MeshBasicMaterial({ color: '#FF8A1E', toneMapped: false, transparent: true, opacity: .95 })); col.position.set(0, 0, 1); K.add(col); let er = true; x.cur.off.push(st.every(() => { if (er) for (let i = 0; i < 5; i++) { const a = rnd(6.3), q = rnd(3, 11); fx.add('spark', { x: cos(a) * 1.8, y: rnd(1, 7), z: z + 1 + sin(a) * 1.8, vx: cos(a) * q, vy: rnd(18, 34), vz: sin(a) * q, g: 48, s: rnd(.5, 1.5), life: rnd(.7, 1.3), c: pick(['#FFD23A', '#FF8A1E', '#FF4A12', '#FFF0B0']) }); } }));
      await st.tween(.42, u => { col.scale.set(1, 26 * u, 1); col.position.y = 13 * u; r.position.y = mix(-6, 8, u); r.rotation.y = u * 6.28; }, ease.out); st.slow = 1; await st.tween(.35, u => { col.scale.set(1 - u, 26, 1 - u); r.position.y = 8 + sin(u * PI) * .6; }, ease.lin); er = false; K.remove(col); fire = false; c.play('spadanie', { fade: .05 });
      await st.tween(.26, u => { r.position.y = mix(8, 0, u); r.position.z = z + 1 + u * 1.4; }, ease.in2); x.mask(c, 0); x.land(c, 2.2, '#6A545C'); snd.boom(); fx.ring(0, .3, z + 2, 28, .7, '#FFB81F'); x.look(.5); x.reveal(this); c.play('idle', { fade: .2 }); c.mood.angry = .8;
    },
    idle(x, c, t, dt) { const h = c.bones.Head, v = this.v ||= new THREE.Vector3(); h.getWorldPosition(v); if (Math.random() < dt * 26) x.fx.add('spark', { x: v.x, y: v.y + 3.6, z: v.z, vx: rnd(-3, 3), vy: rnd(8, 15), vz: rnd(-2, 3), g: 26, s: rnd(.2, .55), life: rnd(.5, 1), c: pick(['#FFD23A', '#FF8A1E', '#FF4A12']) }); if (Math.random() < dt * 5) x.fx.add('puff', { x: v.x, y: v.y + 4, z: v.z, vx: rnd(-1, 1), vy: rnd(4, 7), vz: 0, s: rnd(.8, 1.7), grow: 1, life: 1.2, c: '#5B4750' }); if ((t % 2.6) < dt) { c.bump(3); snd.osc('sine', 90, 40, .4, .3); x.fx.sparks(v.x, v.y + 3.6, v.z, 16, ['#FFD23A', '#FF8A1E'], 16, .4, { g: 30 }); } c.add.Head = [sin(t * 2) * .05, sin(t * .9) * .25, 0]; } },

  /* 9 ---------------------------------------------------------------- podmienia niebo */
  { id: 'galaxy', name: 'Galaxy Cat', tier: 4, w: 4, odds: '1 in 250,000', pct: '0.0004%', say: 'Older than the kitchen.', pl: 'Kuchnia znika. Gwiazdy rysują kota, zanim się pojawi.', role: 'Zatrzymuje czas w całej bazie',
    get cat() { const m = galaxy(); return { coat: { fur: '#fff', dark: '#fff', light: '#fff', paw: '#fff', tip: '#fff' }, eye: '#FFFFFF', eyeMat: 'glow', mats: { fur: m, matt: m, gloss: m } }; },
    dress(k, c) {
      k.parts = k.parts.filter(p => !(p.c.r < .02 && p.bone === 'Head')); c.orb = new THREE.Group(); c.orb.position.y = 2.1; c.mid.add(c.orb); c.pl = [['#FF8A5C', .5, 2.5, 1.5, 0], ['#7CE0FF', .36, 3, 1.05, 2], ['#FFD97A', .74, 3.6, .7, 4]].map(([q, s, R, w, a], i) => { const g = new THREE.Group(); g.rotation.set(.5 - i * .34, 0, i * .32 - .2); const p = new Kit().add('p', ball(s * 1.3, s * 1.3, s * 1.3, 16), q, 0, 0, 0, { mat: 'gloss', g: .3 }); if (i === 2) p.add('p', tor(s * 1.05, .08, 30, 6), '#FFF0C8', 0, 0, 0, { rx: 70, s: [1, 1, .4], mat: 'glow' }); const b = p.solid(); const tr = new THREE.Mesh(new THREE.TorusGeometry(R, .018, 6, 90), new THREE.MeshBasicMaterial({ color: '#BFE8FF', transparent: true, opacity: .45, fog: false })); tr.rotation.x = PI / 2; g.add(b, tr); c.orb.add(g); return { b, R, w, a }; });
    },
    async enter(x, c) {
      const { st, fx } = x, r = c.root, z = x.P.z, K = x.props; snd.osc('sine', 220, 55, 1.2, .4, { wet: 1 }); x.signUp(); c.root.visible = false;
      // kopuła gwiazd
      const n = 1500, a = new Float32Array(n * 3), v = new THREE.Vector3(); for (let i = 0; i < n; i++) { v.randomDirection().multiplyScalar(rnd(50, 90)); if (v.y < -8) v.y = -v.y; v.toArray(a, i * 3); } const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(a, 3)); const sm = new THREE.PointsMaterial({ color: '#fff', size: 2.4 * st.px, sizeAttenuation: false, transparent: true, opacity: 0, fog: false }), stars = new THREE.Points(sg, sm); K.add(stars);
      const dome = new THREE.Mesh(new THREE.SphereGeometry(96, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: { t: U.t, k: { value: 0 } }, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 p;uniform float t,k;${NOISE}void main(){float n=fb(p.xy*3.+p.z*2.+t*.02),m=fb(p.yx*5.-p.z*3.-t*.03+5.);vec3 c=mix(vec3(.005,.007,.035),vec3(.16,.02,.2),smoothstep(.4,.8,n));c=mix(c,vec3(.01,.16,.3),smoothstep(.5,.9,m)*.8);gl_FragColor=vec4(c,k);\n#include <colorspace_fragment>\n}` })); dome.renderOrder = -1; K.add(dome);
      const hid = []; await st.tween(.9, u => { dome.material.uniforms.k.value = u; sm.opacity = u; st.dark = mix(.5, 1.1, u); x.box.rotation.y = u * 5; x.box.position.y = u * 4; x.box.scale.setScalar(1 - u * .8); }, ease.in2); x.box.visible = false; st.S.children.forEach(o => { if ((o.isGroup || o.isMesh) && o !== K && o !== r && o !== x.g && o !== x.rays && o.visible && !o.isInstancedMesh && o !== x.battle.hero.root) { o.visible = false; o.userData.hid = true; hid.push(o); } }); x.cur.off.push(() => hid.forEach(o => { o.visible = true; o.userData.hid = false; }), st.every(dt => { stars.rotation.y += dt * .025; }));
      // gwiazdozbiór kota
      const Q = [[-1.6, 6.6], [-1.9, 8.8], [-.7, 7.3], [.7, 7.3], [1.9, 8.8], [1.6, 6.6], [1.5, 4.4], [.5, 3.6], [1.3, 2.4], [1.2, .5], [-1.2, .5], [-1.3, 2.4], [-.5, 3.6], [-1.5, 4.4], [-1.6, 6.6]].map(([a, b]) => new THREE.Vector3(a * 1.3, b * .98, 2.5)), dot = new THREE.MeshBasicMaterial({ color: '#fff', toneMapped: false, fog: false }), ln = new THREE.MeshBasicMaterial({ color: '#9FDCFF', transparent: true, opacity: .9, toneMapped: false, fog: false }), cg = new THREE.Group(); K.add(cg); x.look(.6, 1.06); st.cam.tside = 0;
      for (let i = 0; i < Q.length; i++) { const d = new THREE.Mesh(ball(.42, .42, .42, 8), dot); d.position.copy(Q[i]); cg.add(d); snd.osc('sine', 523 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 21, 19, 16, 12][i] / 12), 523 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 21, 19, 16, 12][i] / 12), .5, .16, { wet: 1 }); st.tween(.2, u => d.scale.setScalar(u), ease.back); if (i) { const l = new THREE.Mesh(box(.07, .07, 1), ln); cg.add(l); const p = Q[i - 1], q = Q[i]; await st.tween(.075, u => { const e = p.clone().lerp(q, u); l.position.copy(p).add(e).multiplyScalar(.5); l.lookAt(K.localToWorld(e.clone())); l.scale.z = Math.max(.01, p.distanceTo(e)); }, ease.lin); } }
      for (const s of [1, -1]) { const e = new THREE.Mesh(ball(.7, .9, .4, 12), dot); e.position.set(s * .85, 5.7, 2.5); cg.add(e); } snd.win(2); await st.wait(.38);
      r.position.set(0, 1.2, z + 2.5); r.visible = true; c.play('spadanie', { fade: 0 }); K.remove(cg); st.lamp.color.set('#9FDCFF'); fx.sparks(0, 5, z + 2, 46, ['#fff', '#9FDCFF', '#FF9AC6', '#FFE9A8'], 26, .32, { g: 0 }); fx.ring(0, 5, z + 1, 26, 1, '#9FDCFF', PI / 2); snd.boom(); x.reveal(this, { ray: .34, noconf: 1 }); x.look(.9); c.mood.wide = 1.1;
    },
    idle(x, c, t) { c.root.position.y = 1.2 + sin(t * 1.3) * .35; c.root.rotation.y = sin(t * .6) * .3; for (const p of c.pl) { p.a += .016 * p.w * 1.4; p.b.position.set(cos(p.a) * p.R, 0, sin(p.a) * p.R); } if (Math.random() < .06) x.fx.add('spark', { x: rnd(-4, 4), y: rnd(1, 9), z: x.P.z + rnd(0, 4), vy: .6, s: .16, life: 1.4, c: '#CDEBFF' }); } },

  /* 10 --------------------------------------------------------------- zjada interfejs */
  { id: 'void', name: 'Black Hole Cat', tier: 5, w: 1, odds: '1 in 1,000,000', pct: '0.0001%', say: 'He ate your buttons. He gave them back. This time.', pl: 'Wciąga tabliczkę, pudło, podłogę i twoje przyciski. Potem oddaje.', role: 'Wciąga Króla Odkurzacza. Tak, odwrotnie.',
    get cat() { const m = voidMat(); return { coat: { fur: '#fff', dark: '#fff', light: '#fff', paw: '#fff', tip: '#fff' }, eye: '#FFFFFF', eyeMat: 'glow', mats: { fur: m, matt: m, gloss: m } }; },
    dress(k, c) { k.parts = k.parts.filter(p => !(p.c.r < .02 && p.bone === 'Head')); c.disc = [[2.3, 1.32, 0], [2.5, 0, 0]].map(([s, rx], i) => { const m = new THREE.Mesh(new THREE.RingGeometry(1, 2.5, 120, 1), discMat(i ? .75 : 1.15)); m.scale.setScalar(s); m.position.set(0, i ? 2.5 : 1.9, i ? -1 : 0); m.rotation.x = rx; c.mid.add(m); return m; }); },
    async enter(x, c) {
      const { st, fx, ui } = x, r = c.root, z = x.P.z, K = x.props; c.root.visible = false; x.eye.open = 0; x.eye.c.set('#fff'); st.tween(.3, u => { st.lamp.intensity = 30 * (1 - u); }); await st.wait(.85); x.eye.open = 1.5; snd.osc('sine', 60, 36, 2.6, .8, { a: 1 }); await st.wait(.4);
      // punkt, który wciąga wszystko
      const core = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), new THREE.MeshBasicMaterial({ color: '#000', fog: false })), halo = new THREE.Mesh(new THREE.RingGeometry(1, 2.5, 120, 1), discMat(1.3)); core.position.set(0, 5, 3); halo.position.copy(core.position); halo.rotation.x = 1.2; K.add(core, halo); const cp = new THREE.Vector3(0, 5, z + 3); snd.vac(.9);
      let on = true; x.cur.off.push(() => { on = false; snd.vac(0); }, st.every(() => { if (!on) return; for (let i = 0; i < 5; i++) { const a = rnd(6.3), q = rnd(9, 22), px = cos(a) * q, py = Math.max(.4, 5 + sin(a) * q * .7); fx.add('bit', { x: px, y: py, z: z + rnd(-5, 8), vx: -sin(a) * 9, vy: cos(a) * 9, vz: 0, s: rnd(.25, .9), life: rnd(.5, .85), wa: 8, wb: 8, c: pick(['#FFF1D8', '#F2CDA0', '#7CCFC0', '#D09B5F', '#F2384C']), pull: { x: 0, y: 5, z: z + 3, k: 22 } }); } }));
      const b = x.box, s = x.board, sp = x.sign, H = x.battle.hero.root, h0 = H.position.clone(), f0 = st.cam.f; x.wig = 0; x.battle.hero.play('spadanie');
      await st.tween(2.3, u => { const e = u * u * u; core.scale.setScalar(.05 + u * 2.1); halo.scale.setScalar(.05 + u * 2.3); b.scale.setScalar(Math.max(.001, 1 - clamp(e * 1.5))); b.rotation.set(e * 6, e * 9, e * 4); b.position.set(0, e * 5, e * 3); s.scale.setScalar(Math.max(.001, 1 - clamp(e * 2))); s.rotation.z = e * 14; s.position.y = -21.4 - e * 3; H.position.lerpVectors(h0, cp, clamp(e * 1.15 - .1)); H.rotation.x = e * 9; H.scale.setScalar(Math.max(.001, 1 - clamp(e * 1.2 - .15))); ui.swallow(clamp(u * 1.5 - .45) ** 2); st.dark = mix(.5, 1.2, u); st.shake(.3 + u * 1.5); st.cam.roll = e * .5; st.cam.tf = mix(40, 58, e); ui.ink(clamp(u * 6 - 5)); }, ease.lin);
      // cisza
      on = false; snd.vac(0); ui.ink(1); st.cam.roll = 0; st.cam.sh = 0; K.clear(); fx.clear(); b.visible = false; s.visible = false; x.g.visible = false; const hid = []; st.S.children.forEach(o => { if ((o.isGroup || o.isMesh) && o !== K && o !== r && o !== x.rays && o.visible && !o.isInstancedMesh) { o.visible = false; o.userData.hid = true; hid.push(o); } }); const put = () => { hid.forEach(o => { o.visible = true; o.userData.hid = false; }); hid.length = 0; s.scale.setScalar(1); s.position.y = -21.4; s.rotation.z = 0; b.rotation.set(0, 0, 0); x.g.visible = true; H.position.copy(h0); H.rotation.x = 0; H.scale.setScalar(1); }; x.cur.off.push(put, () => ui.swallow(0));
      const sky = st.sky.clone(); st.sky.set('#000'); x.cur.off.push(() => { st.sky.copy(sky); }); r.visible = true; r.position.set(0, .8, z + 2); c.play('idle', { fade: 0 }); c.disc.forEach(d => { d.material.uniforms.k.value = 0; }); c.mood.lid = 1; x.mask(c, 0); await st.wait(1.0); st.cut([0, 5, z + 12], [0, 4.6, z], 40); ui.ink(0); c.mood.lid = .96; await st.wait(.25);
      snd.osc('sine', 1046, 1046, .8, .2, { wet: 1 }); await st.tween(.35, u => { c.mood.lid = 1 - u; }, ease.out); await st.wait(.6); snd.rise(.5); await st.wait(.45);
      // zapłon pierścienia
      snd.boom(); snd.win(5); st.shake(3); x.look(.8, 1.05); c.disc.forEach((d, i) => { const s1 = d.scale.x; st.tween(.7, u => { d.scale.setScalar(s1 * u); d.material.uniforms.k.value = (i ? .75 : 1.15) * u; }, ease.back); }); fx.ring(0, 5, z + 1, 40, 1.1, '#FFB45C', PI / 2); fx.sparks(0, 5, z + 1, 60, ['#fff', '#FFD9A0', '#FF9A3C'], 34, .3, { g: 0 }); x.reveal(this, { norays: 1, noconf: 1 }); await st.wait(.5); await st.tween(.7, u => ui.swallow(1 - u), ease.back); ui.swallow(0); snd.pop(1.4);
    },
    idle(x, c, t) { c.root.position.y = .8 + sin(t * 1.1) * .3; c.root.rotation.y = sin(t * .5) * .22; c.disc[0].rotation.z = t * .4; c.disc[0].rotation.x = 1.32 + sin(t * .7) * .06; if (Math.random() < .25) { const a = rnd(6.3); x.fx.add('spark', { x: cos(a) * 7, y: 4 + sin(a) * 5, z: x.P.z + 2, vx: -sin(a) * 7, vy: cos(a) * 7, s: .2, life: 1.1, c: '#FFD9A0', pull: { x: 0, y: 4, z: x.P.z + 2, k: 5 } }); } } },
];
function archS(w, h) { const s = new THREE.Shape(), r = w / 2; s.moveTo(-r, 0); s.lineTo(r, 0); s.lineTo(r, h - r); s.absarc(0, h - r, r, 0, PI, false); s.lineTo(-r, 0); return s; }
for (const c of CATS) Object.defineProperty(c, 'color', { value: TIERS[c.tier].color, enumerable: true });
