// Dwadzieścia pięć kotów i kot gracza. Ciało wspólne, reszta to przebranie. Przód kota = +Z, stawy jak w RIG.
import { THREE, clamp, mix, sin, cos, PI, abs, RIG, FUTRA, Kit, malo, rnd, pick, box, rbox, ball, cyl, cap, tor, lathe, slab, tri, poly, star, arch, roundPoly, belka, rura, G, M, L, K0, cialo, oczy } from './bryly.js';

const KON = ['LeftUpperArm', 'LeftLowerArm', 'LeftHand', 'RightUpperArm', 'RightLowerArm', 'RightHand', 'LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot', 'RightUpperLeg', 'RightLowerLeg', 'RightFoot'];
const NOGI = KON.slice(6), LR = ['Left', 'Right'];
const lezy = (k, c, z = 1) => { k.drop('UpperTorso', 'LowerTorso', ...KON); c.rest.UpperTorso.set(0, .25, 0); c.rest.Head.set(0, .62, z); c.rest.Tail.set(-.2, .2, -3); };
const szalik = (k, c, x = 1) => { k.add('UpperTorso', tor(.6, .16, 24, 8), c, 0, .84, 0, { rx: 90, s: [1, .84, 1], ...G }); if (x) for (const s of [0, 1]) k.add('UpperTorso', poly([[-.2, 0], [.2, 0], [.26, -1.1], [-.16, -1.2]], .12, .06, .03), c, .28 + s * .22, .82, -.62 - s * .12, { rx: 40 + s * 18, ry: 170, ...G }); };
const gogle = (k, r = '#8C5A33', y = 1.18, z = .8) => { for (const s of [1, -1]) k.add('Head', tor(.3, .09, 18, 7), r, s * .36, y, z, { rx: -14, mat: 'metal' }).add('Head', cyl(.28, .28, .08, 16), '#8FE3FF', s * .36, y, z, { rx: 76, ...G }); k.add('Head', rbox(1.78, .2, 1.56, .06), '#5B3A2A', 0, y, -.02); };
const guziki = (k, c, Y, z = .54) => { for (const y of Y) k.add('UpperTorso', ball(.17, .17, .1, 8), c, 0, y, z, G); };

export const KOTY = {
  /* gracz: rudy kot w czerwonej chuście */
  hero: { futro: 'orange', ubierz(k, c) { k.add('UpperTorso', tor(.58, .15, 24, 8), '#E2344A', 0, .84, 0, { rx: 90, s: [1, .84, 1], ...G }).add('UpperTorso', tri(1.15, .95, .14, .12, .05), '#E2344A', 0, .84, .5, { rz: 180, rx: -14, ...G }).add('UpperTorso', ball(.3, .3, .16, 10), '#FFC636', 0, .56, .62, M); if (!malo()) k.add('UpperTorso', poly([[-.2, 0], [.2, 0], [.26, -.8], [-.2, -.9]], .1, .06, .03), '#C22640', .2, .86, -.58, { rx: 34, ry: 170, ...G }).add('UpperTorso', poly([[-.2, 0], [.2, 0], [.26, -.7], [-.2, -.7]], .1, .06, .03), '#E2344A', -.16, .86, -.6, { rx: 26, ry: 190, ...G }); } },

  /* ---------------------------------------------------------------- karton */
  box: { futro: 'grey', ubierz(k, c) {
    k.drop('UpperTorso', 'LowerTorso'); const m = { mat: 'matt', g: .18 };
    k.add('UpperTorso', rbox(2.55, 1.95, 2.5, .05, 1), '#D09B5F', 0, .02, 0, m).add('UpperTorso', slab(arch(1.49, 1.23), .04, .01, 12), '#1C0F16', 0, -.63, 1.26, { g: 0 }).add('UpperTorso', rbox(.45, .5, .03, .01), '#F1DEB4', 0, .78, 1.27, { g: 0 });
    for (const s of [1, -1]) { k.add('UpperTorso', rbox(2.45, .07, 1.1, .03, 1), '#E0B179', 0, 1.18, s * 1.66, { rx: s * 28, ...m }).add('UpperTorso', rbox(.95, .07, 2.4, .03, 1), '#E0B179', s * 1.62, 1.14, 0, { rz: -s * 30, ...m });
      k.add('UpperTorso', ball(.8, .66, .06, 10), '#8A5528', 0, -.16, -1.27, { g: 0 }); for (const [a, b] of [[-.5, .3], [-.18, .56], [.18, .56], [.5, .3]]) k.add('UpperTorso', ball(.28, .34, .06, 7), '#8A5528', a, b, -1.27, { g: 0 }); }
    c.rest.LeftUpperArm.x = 1.36; c.rest.RightUpperArm.x = -1.36; c.rest.Head.y = 1.12; c.rest.UpperTorso.y += .34; c.rest.LeftUpperLeg.x = .62; c.rest.RightUpperLeg.x = -.62; c.rest.Tail.z = -1.2; } },

  loaf: { futro: 'cream', spi: 1, ubierz(k, c, q) {
    lezy(k, c, .95); const g = { mat: 'fur', g: .2 }; k.add('LowerTorso', rbox(2.9, 1.7, 4.3, .72, 3), '#F0C07A', 0, .05, -1.15, g).add('LowerTorso', rbox(3.16, 1.2, 4.6, .58, 3), '#C8752E', 0, .72, -1.15, g);
    for (const z of [-2.3, -1.2, -.1]) k.add('LowerTorso', rbox(2.3, .16, .42, .16, 2), '#FFE0A6', 0, 1.3, z, { ry: 20, g: 0 }); for (const s of [1, -1]) k.add('LowerTorso', ball(.8, .52, 1), q.paw, s * .68, -.5, 1.08); } },

  sock: { futro: 'white', ubierz(k, c) {
    const P = [[0, 1.2, 0], [0, 1.62, -.06], [.1, 2.04, -.2], [.34, 2.4, -.5], [.76, 2.48, -.92], [1.14, 2.2, -1.24], [1.3, 1.82, -1.42]], C = ['#F2384C', '#FFF6EA'];
    rura(k, 'Head', P, [.98, .92, .82, .72, .66, .62, .6], C, { g: .08 }, 18); k.add('Head', tor(.96, .2, 24, 8), '#3AA0DC', 0, 1.24, 0, { rx: 90, s: [1, .92, 1] }).add('Head', ball(1.16, .9, 1.1), '#3AA0DC', 1.36, 1.62, -1.5);
    for (const s of LR) { k.add(s + 'Foot', rbox(.68, .36, 1, .16), s === 'Left' ? '#3AA0DC' : '#F2384C', 0, -.02, .16).add(s + 'LowerLeg', cyl(.34, .34, .16, 14), '#FFF6EA', 0, -.02, 0); } } },

  bucket: { futro: 'tux', ubierz(k) {
    k.add('Head', lathe([[0, 2.16], [.98, 2.16], [1.04, 2.1], [1.4, .6], [1.34, .6], [.98, 2.02], [0, 2.02]], 30), '#B9C7D6', 0, 0, 0, M).add('Head', tor(1.38, .1, 30, 7), '#E9EFF5', 0, .62, 0, { rx: 90, ...M }).add('Head', tor(1.02, .07, 30, 7), '#E9EFF5', 0, 2.12, 0, { rx: 90, ...M });
    k.add('Head', tor(1.42, .06, 24, 6, PI), '#8FA2B5', 0, 1.1, 0, { rx: 58, ...M }).add('Head', rbox(.9, .9, .06, .2, 2), '#F2384C', 0, 1.36, 1.18, { rx: -13, g: 0 }).add('Head', ball(.44, .36, .1, 8), '#fff', 0, 1.29, 1.25, { rx: -13, g: 0 }); for (const [a, b] of [[-.24, 1.5], [0, 1.6], [.24, 1.5]]) k.add('Head', ball(.17, .2, .1, 6), '#fff', a, b, 1.2, { rx: -13, g: 0 });
    belka(k, 'RightHand', [0, -.17, -.9], [0, -.17, 1.7], .08, .08, '#C98A4B', G, 9); k.add('RightHand', ball(1, .6, .5, 9), '#EAF4F7', 0, -.17, 1.95); for (let i = 0; i < (malo() ? 5 : 9); i++) k.add('RightHand', cap(.1, .8, 6), '#F7FBFC', cos(i * 1.4) * .34, -.17 + sin(i * 1.4) * .2, 2.4, { rx: 90 + sin(i) * 16, ry: cos(i) * 18 }); } },

  yarn: { futro: 'calico', ubierz(k, c) {
    k.drop('UpperTorso', 'LowerTorso'); k.add('UpperTorso', ball(2.7, 2.5, 2.6, 18), '#FF7FA0', 0, .1, 0, { g: .22 }); const n = malo() ? 7 : 16;
    for (let i = 0; i < n; i++) k.add('UpperTorso', tor(1.24 - abs(i % 4 - 1.5) * .06, .09, 24, 5), i % 2 ? '#FF9DB6' : '#E9557F', 0, .1, 0, { rx: i * 47, ry: i * 71, rz: i * 23, g: .1 });
    for (const s of [1, -1]) { belka(k, 'UpperTorso', [s * 1.5, 2, -1.1], [-s * .9, -.2, -.6], .07, .07, '#C98A4B', G, 8); k.add('UpperTorso', ball(.34, .34, .34, 8), s > 0 ? '#3AA0DC' : '#FFC636', s * 1.56, 2.06, -1.12, G); }
    if (!malo()) k.add('LowerTorso', tor(.8, .09, 24, 6, 4.4), '#FF7FA0', -.6, -.62, -1.6, { rx: 90 }).add('LowerTorso', tor(1.3, .09, 24, 6, 2), '#FF7FA0', .5, -.62, -2.4, { rx: 90, rz: 80 });
    c.rest.LeftUpperArm.x = 1.24; c.rest.RightUpperArm.x = -1.24; c.rest.Head.y = 1.2; c.rest.UpperTorso.y += .3; c.rest.Tail.z = -1.1; } },

  /* ---------------------------------------------------------------- puszka */
  cone: { futro: 'orange', ubierz(k, c) {
    k.add('Head', lathe([[.8, 0], [2.05, 1.75], [2.13, 1.7], [.9, -.03]], 30), '#E8F6FF', 0, .1, -.42, { rx: 52, ...G }).add('Head', tor(2.09, .1, 30, 7), '#4FB4FF', 0, 1.17, .96, { rx: 142, ...G });
    k.add('UpperTorso', tor(.62, .17, 22, 8), '#4FB4FF', 0, .86, 0, { rx: 90, s: [1, .86, 1], ...G }).add('UpperTorso', ball(.34, .34, .2, 10), '#FFC636', 0, .7, .6, M);
    for (const a of [40, 140, 270]) k.add('Head', rbox(.24, .5, .1, .06), '#4FB4FF', cos(a * PI / 180) * 1.42, .1 + sin(a * PI / 180) * .86 + .52, -.1 + sin(-a * PI / 180) * .9, { rx: 40, rz: a - 90, ...G }); } },

  plane: { futro: 'white', ubierz(k, c) {
    k.drop(...NOGI); c.rest.LowerTorso.y = 1; const W = '#FFFFFF', S = '#DDE7F2', o = { mat: 'matt', g: 0 };
    for (const s of [1, -1]) k.add('LowerTorso', poly([[s * .12, 3.1], [s * 2.5, -2], [s * .5, -1.6], [s * .12, -2]], .1, .05, .02), W, 0, -.28, .1, { rx: 90, ry: s * 9, ...o }).add('LowerTorso', poly([[3, 0], [-1.8, 0], [-1.8, -1]], .1, .05, .02), S, s * .07, -.3, .1, { ry: -90, rz: 0, rx: s * 5, ...o });
    if (!malo()) for (let i = 0; i < 6; i++) k.add('LowerTorso', box(2 - i * .3, .02, .05), '#8FC4F2', 0, -.2, -1.4 + i * .72, o); k.add('LowerTorso', star(5, .42, .2, .06, .04, .02), '#F2384C', 1.2, -.2, -1.1, { rx: -90, ...o }).add('LowerTorso', star(5, .42, .2, .06, .04, .02), '#F2384C', -1.2, -.2, -1.1, { rx: -90, ...o });
    gogle(k); szalik(k, '#F2384C'); } },

  chef: { futro: 'tux', ubierz(k) {
    const W = '#FFFFFF'; k.add('Head', cyl(.84, .78, .62, 24), W, 0, 1.72, 0, { g: .06 }).add('Head', tor(.8, .07, 24, 6), '#D9E3EC', 0, 1.48, 0, { rx: 90 }).add('Head', ball(1.5, 1.05, 1.5), W, 0, 2.35, 0, { g: .1 }); for (let i = 0; i < 6; i++) k.add('Head', ball(1, .95, 1, 11), W, cos(i * 1.047) * .62, 2.26, sin(i * 1.047) * .62, { g: .12 });
    k.add('UpperTorso', rbox(1.44, 1.24, 1.14, .4, 3), W, 0, .32, 0, { g: .1 }).add('LowerTorso', rbox(1.54, .56, 1.2, .26, 2), W, 0, .2, 0, { g: .1 }); for (const s of [1, -1]) for (const y of [.62, .34, .06]) k.add('UpperTorso', ball(.14, .14, .08, 7), '#2B1A24', s * .22, y, .57, G);
    k.add('UpperTorso', tor(.6, .15, 22, 8), '#F2384C', 0, .86, 0, { rx: 90, s: [1, .86, 1], ...G }).add('UpperTorso', tri(.5, .44, .1, .08, .03), '#F2384C', 0, .82, .62, { rz: 180, ...G }); for (const s of [1, -1]) k.add('Head', cap(.09, .34, 7), '#2B1A24', s * .24, .57, .86, { rz: s * 68 }).add('Head', cap(.06, .16, 6), '#2B1A24', s * .46, .66, .84, { rz: s * 20 });
    belka(k, 'RightHand', [0, -.17, .1], [0, -.17, 1.5], .1, .1, '#2B1A24', G, 9); k.add('RightHand', cyl(.98, .84, .26, 26), '#3A3745', 0, -.17, 2.36, M).add('RightHand', cyl(.84, .84, .06, 22), '#5A5668', 0, -.02, 2.36, M).add('RightHand', ball(1.16, .14, 1), W, .06, 0, 2.36, G).add('RightHand', ball(.5, .34, .5, 10), '#FFB81F', .1, .06, 2.4, G); } },

  umbrella: { futro: 'cream', ubierz(k, c) {
    const Y = '#FFCB1F', g = { mat: 'gloss', g: .14 }; k.add('UpperTorso', rbox(1.46, 1.3, 1.16, .42, 3), Y, 0, .3, 0, g).add('LowerTorso', lathe([[.72, .5], [.86, .1], [1.1, -.42], [1.02, -.42], [.7, .4]], 26), Y, 0, 0, 0, { ...g, s: [1, 1, .84] }).add('UpperTorso', tor(.62, .16, 24, 8), '#E5A800', 0, .86, 0, { rx: 90, s: [1, .84, 1], ...g }); guziki(k, '#2B1A24', [.5, .1], .6);
    for (const s of LR) { k.add(s + 'UpperArm', cap(.27, .26, 12), Y, 0, -.08, 0, g).add(s + 'LowerArm', cyl(.27, .33, .3, 16), Y, 0, -.04, 0, g).add(s + 'Foot', rbox(.68, .5, 1.04, .22, 2), '#F2384C', 0, .06, .16, g); }
    const u = [-.95, 1.15, .1], pr = [[0, 1.02], [.8, .92], [1.6, .6], [2.2, .12], [2.5, -.42], [2.42, -.42], [2.1, .06], [1.5, .5], [.7, .8], [0, .9]].map(p => new THREE.Vector2(p[0], p[1]));
    k.add('UpperTorso', cyl(.06, .06, 4, 8), '#8C5A33', u[0], u[1] + 1.4, u[2], g).add('UpperTorso', tor(.26, .07, 14, 7, PI), '#F2384C', u[0] - .26, u[1] - .6, u[2], { rz: 180, ...g }).add('UpperTorso', ball(.22, .22, .22, 8), '#FFCB1F', u[0] + .5, u[1] + 3.5, u[2], g);
    for (let i = 0; i < 10; i++) { const q = new THREE.LatheGeometry(pr, malo() ? 2 : 4, i * PI / 5, PI / 5); q.deleteAttribute('uv'); k.add('UpperTorso', q, i % 2 ? '#FFF6EA' : '#F2384C', u[0] + .5, u[1] + 2.4, u[2], { ...g, g: .1 }); } } },

  sushi: { futro: 'calico', ubierz(k, c, q) {
    lezy(k, c, 1); k.add('LowerTorso', rbox(2.8, 1.5, 4.3, .66, 3), '#FFFDF6', 0, -.02, -1.1, { g: .1 }); for (let i = 0; i < (malo() ? 26 : 90); i++) { const s = i % 2 ? 1 : -1, z = rnd(-3, .8), y = rnd(-.5, .55); k.add('LowerTorso', ball(.16, .2, .34, 5), i % 3 ? '#FFFFFF' : '#F1EADB', i % 5 ? s * (1.38 - (abs(y) > .35 ? .1 : 0)) : rnd(-1, 1), y, i % 5 ? z : 1.04, { rx: rnd(180), ry: rnd(180), g: 0 }); }
    k.add('LowerTorso', rbox(3, .62, 4.9, .3, 3), '#FF7F50', 0, .9, -1.1, { mat: 'gloss', g: .1 }); for (let i = 0; i < 5; i++) k.add('LowerTorso', rbox(2.5, .1, .2, .05, 2), '#FFD3BA', 0, 1.2, -2.9 + i * .82, { ry: 24, mat: 'gloss', g: 0 }); k.add('LowerTorso', rbox(3.12, 2.24, 1.05, .34, 3), '#1D3B33', 0, .2, -1.3, { mat: 'gloss', g: .1 });
    for (const s of [1, -1]) k.add('LowerTorso', ball(.76, .5, .9), q.paw, s * .7, -.44, 1.12); k.add('Head', ball(.6, .5, .6, 10), '#8FC94A', 0, 1.62, .1).add('Head', ball(.4, .4, .4, 9), '#7AB83A', .24, 1.7, -.1); } },

  /* ---------------------------------------------------------------- zabawki */
  cactus: { futro: 'kaktus', ubierz(k, c) {
    const F = '#4FB35A', D = '#2F8743', g = { g: .2 }; k.drop('Tail', 'TailTip', ...NOGI);
    k.add('Head', rbox(2, 1.86, 1.62, .62, 3), F, 0, .92, -.24, g).add('UpperTorso', rbox(1.8, 1.5, 1.5, .6, 3), F, 0, .26, 0, g);
    for (let i = 0; i < 9; i++) { const a = PI * (.12 + i * .22), x = cos(a), z = -abs(sin(a)); k.add('Head', cap(.09, 1.2, 6), D, x * 1, .95, -.24 + z * .8, { g: 0 }).add('UpperTorso', cap(.09, .9, 6), D, cos(i * .7) * .92, .26, sin(i * .7) * .77, { g: 0 }); }
    for (let i = 0; i < (malo() ? 12 : 30); i++) { const a = i * 2.4, y = .3 + (i % 5) * .32; k.add(i % 2 ? 'Head' : 'UpperTorso', cyl(.005, .06, .34, 5), '#FFFDF0', cos(a) * (i % 2 ? 1.08 : .98), i % 2 ? y : y - .5, (i % 2 ? -.24 - abs(sin(a)) * .86 : sin(a) * .82), { rz: -cos(a) * 80, rx: (i % 2 ? -abs(sin(a)) : sin(a)) * 80, g: 0 }); }
    for (let i = 0; i < 6; i++) k.add('Head', ball(.44, .2, .6, 8), i % 2 ? '#FF7AB0' : '#FF9CC6', sin(i * 1.047) * .3, 1.98, -.24 + cos(i * 1.047) * .3, { ry: i * 60, rx: -26, g: 0 }); k.add('Head', ball(.3, .26, .3, 8), '#FFD23A', 0, 2.08, -.24, { g: 0 });
    for (const [s, n] of [[1, 'Left'], [-1, 'Right']]) { k.drop(n + 'LowerArm', n + 'Hand'); k.add(n + 'UpperArm', cap(.3, .5, 11), F, s * .22, -.1, 0, { rz: 90 }).add(n + 'LowerArm', cap(.3, .6, 11), F, s * .5, .6, 0).add(n + 'LowerArm', ball(.36, .22, .36, 8), '#FF7AB0', s * .5, 1.18, 0); for (let i = 0; i < 3; i++) k.add(n + 'LowerArm', cyl(.005, .05, .3, 5), '#FFFDF0', s * .84, .4 + i * .26, 0, { rz: -s * 80, g: 0 }); c.rest[n + 'UpperArm'].x = s * .9; }
    k.add('LowerTorso', lathe([[0, -.72], [.92, -.72], [1.16, .28], [1.36, .28], [1.36, .62], [1.2, .62], [1.14, .4], [0, .36]], 24), '#D8693A', 0, 0, 0, { mat: 'matt', g: .2 }).add('LowerTorso', cyl(1.12, 1.12, .1, 20), '#5B3A2A', 0, .44, 0); c.rest.UpperTorso.y += .3; } },

  banana: { futro: 'cream', ubierz(k, c) {
    const Y = '#FFD93B', Y2 = '#F2B91E', C = '#FFF3C4', g = { mat: 'gloss', g: .12 }; k.drop('Tail', 'TailTip');
    k.add('Head', rbox(1.98, 1.7, 1.5, .6, 3), Y, 0, .92, -.26, g); belka(k, 'Head', [0, 1.6, -.3], [.12, 2.5, -.5], .72, .34, Y, g, 16); belka(k, 'Head', [.12, 2.4, -.48], [.3, 3, -.72], .34, .2, Y2, g, 12); belka(k, 'Head', [.29, 2.96, -.7], [.36, 3.2, -.8], .22, .2, '#5B3A1E', g, 10);
    k.add('UpperTorso', rbox(1.62, 1.44, 1.34, .52, 3), Y, 0, .24, 0, g).add('LowerTorso', rbox(1.6, .9, 1.28, .42, 3), Y, 0, .14, 0, g).add('LowerTorso', ball(.8, .5, .8, 10), '#5B3A1E', 0, -.3, -.3, g);
    for (const a of [30, 105, 180, 255, 330]) { const r = a * PI / 180; k.add('UpperTorso', poly([[-.44, 0], [.44, 0], [.3, 1], [0, 1.5], [-.3, 1]], .16, .16, .06), Y, sin(r) * .7, .8, cos(r) * .6, { rx: 118, in: new THREE.Matrix4().makeTranslation(sin(r) * .7, .8, cos(r) * .6).multiply(new THREE.Matrix4().makeRotationY(r)).multiply(new THREE.Matrix4().makeTranslation(-sin(r) * .7, -.8, -cos(r) * .6)), ...g });
      k.add('UpperTorso', poly([[-.32, .06], [.32, .06], [.2, .9], [0, 1.3], [-.2, .9]], .12, .06, .02), C, 0, .1, 0, { rx: 118, in: new THREE.Matrix4().makeTranslation(sin(r) * .7, .8, cos(r) * .6).multiply(new THREE.Matrix4().makeRotationY(r)), mat: 'matt', g: 0 }); }
    for (const n of LR) k.add(n + 'UpperArm', cap(.27, .26, 11), Y, 0, -.08, 0, g); } },

  ninja: { futro: 'ninja', ubierz(k, c) {
    const N = '#2C2E44', R = '#F2384C'; k.add('Head', rbox(1.82, 1.62, 1.6, .32, 3), N, 0, .76, 0).add('Head', rbox(1.44, .56, .1, .2, 2), '#F28A2E', 0, .9, .79, { g: 0 }); c.oczy = { z: .87 };
    k.add('Head', rbox(1.88, .3, 1.66, .12, 2), R, 0, 1.36, 0, G).add('Head', ball(.36, .36, .3, 9), R, .5, 1.36, -.86, G); for (const [a, b] of [[24, -8], [-6, 14]]) k.add('Head', poly([[-.16, 0], [.16, 0], [.24, 1.5], [0, 1.3], [-.2, 1.6]], .05, .06, .03), R, .5, 1.34, -.9, { rx: -112 + b, rz: a, ...G });
    k.add('UpperTorso', rbox(1.36, .24, 1.06, .1, 2), '#1D1E2E', 0, .5, 0, { rz: 24 }).add('LowerTorso', rbox(1.5, .28, 1.18, .12, 2), R, 0, .42, 0, G).add('LowerTorso', poly([[-.16, 0], [.16, 0], [.2, -.7], [-.14, -.8]], .05, .06, .03), R, -.3, .36, .6, G);
    belka(k, 'UpperTorso', [.75, -.55, -.66], [-.5, 1.1, -.66], .12, .12, '#1D1E2E', G, 9); belka(k, 'UpperTorso', [-.5, 1.1, -.66], [-1, 1.76, -.66], .1, .1, R, G, 9); k.add('UpperTorso', cyl(.28, .28, .08, 14), '#FFC636', -.52, 1.12, -.66, { rz: 37, ...M });
    belka(k, 'RightHand', [0, -.17, -.3], [0, -.17, .4], .09, .09, R, G, 8); k.add('RightHand', rbox(.42, .12, .1, .04), '#FFC636', 0, -.17, .44, M).add('RightHand', poly([[-.12, 0], [.12, 0], [.1, 1.5], [-.1, 1.8]], .03, .06, .02), '#E9EFF5', 0, -.17, .46, { rx: 90, ...M }); } },

  disco: { futro: 'dysko', ubierz(k) {
    const g = new THREE.IcosahedronGeometry(1.28, malo() ? 2 : 3), P0 = g.attributes.position.array, set = Array.from({ length: 7 }, () => []); for (let i = 0; i < P0.length; i += 9) { const r = rnd(), q = (P0[i] + P0[i + 3] + P0[i + 6]) * .1 + (P0[i + 1] + P0[i + 4] + P0[i + 7]) * .2 + (P0[i + 2] + P0[i + 5] + P0[i + 8]) * .12 + rnd(-.16, .16), a = set[r < .66 ? (q > .62 ? 0 : q > .1 ? 1 : 2) : r < .77 ? 3 : r < .87 ? 4 : r < .94 ? 5 : 6]; for (let j = 0; j < 9; j++) a.push(P0[i + j]); }
    set.forEach((a, i) => { if (!a.length) return; const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); q.computeVertexNormals(); k.add('Head', q, ['#EDE6FF', '#A48FE6', '#6B57B4', '#FF6FAE', '#5FDFFF', '#FFDF6B', '#FFFFFF'][i], 0, 1.86, -.1, { mat: i > 2 ? 'glow' : 'metal', g: 0, s: [1.06, .86, .98] }); });
    for (const s of [1, -1]) k.add('Head', star(5, .46, .24, .16, .05), '#FF4F93', s * .43, .92, .9, { mat: 'gloss', g: .1 }).add('Head', star(5, .31, .16, .06, .03), '#2B1A24', s * .43, .92, .99, { mat: 'gloss', g: 0 }); k.add('Head', rbox(.3, .08, .1, .03), '#FF4F93', 0, .95, .9, { mat: 'gloss' });
    const P = '#C06BFF', o = { mat: 'gloss', g: .14 }; k.add('UpperTorso', tor(.56, .07, 24, 7), '#FFC42E', 0, .66, .12, { rx: 68, mat: 'metal' }).add('UpperTorso', star(5, .26, .13, .1, .03), '#FFC42E', 0, .26, .6, { mat: 'metal', g: 0 }); for (const s of LR) k.add(s + 'LowerLeg', cyl(.3, .56, .5, 18), P, 0, -.12, .04, o).add(s + 'UpperLeg', cap(.31, .16, 11), P, 0, -.12, 0, o).add(s + 'LowerArm', cyl(.26, .46, .36, 16), P, 0, -.28, 0, o); k.add('LowerTorso', rbox(1.5, .5, 1.18, .24, 3), P, 0, .02, 0, o); } },

  rocket: { futro: 'orange', ubierz(k, c) {
    const W = '#F6F9FC', R = '#F2384C'; k.drop(...NOGI); c.rest.LowerTorso.y = 1.7; c.rest.UpperTorso.z = -.2; k.drop('LowerTorso'); k.add('LowerTorso', rbox(1.3, .6, 1, .28, 2), '#F28A2E', 0, .3, -.2);
    k.add('LowerTorso', lathe([[.7, 2.2], [.96, 1.2], [1, 0], [.94, -1.4], [.72, -2.1], [0, -2.1]], 24), W, 0, -.7, .3, { rx: 90, ...G, g: .06 }).add('LowerTorso', lathe([[0, 3.4], [.38, 2.96], [.8, 2.1], [.62, 2.02], [0, 2.02]], 24), R, 0, -.7, .3, { rx: 90, ...G }).add('LowerTorso', tor(.98, .1, 24, 7), R, 0, -.7, .9, { ...G }).add('LowerTorso', tor(.96, .1, 24, 7), R, 0, -.7, -.8, { ...G });
    k.add('LowerTorso', cyl(.82, .6, .5, 20), '#8FA2B5', 0, -.7, -1.98, { rx: 90, ...M }); for (const a of [90, 210, 330]) k.add('LowerTorso', poly([[.7, .3], [.7, -1.1], [1.9, -1.7], [1.9, -.9]], .14, .18, .06), R, 0, -.7, -1, { rx: 90, in: new THREE.Matrix4().makeTranslation(0, -.7, -1).multiply(new THREE.Matrix4().makeRotationZ((a + 90) * PI / 180)).multiply(new THREE.Matrix4().makeTranslation(0, .7, 1)), ...G });
    for (const s of [1, -1]) k.add('LowerTorso', cyl(.3, .3, .12, 14), '#8FE3FF', s * .96, -.62, 1.4, { rz: 90, ...G }).add('LowerTorso', rbox(.44, .4, .8, .16, 2), '#F28A2E', s * .8, -.1, .2);
    k.add('Plomien', lathe([[0, -2.2], [.34, -1.3], [.52, -.5], [.46, 0], [0, 0]], 14), '#FF8A1E', 0, -.7, -2.2, { rx: 90, ...L }).add('Plomien', lathe([[0, -1.4], [.2, -.8], [.3, -.3], [0, .05]], 12), '#FFE36B', 0, -.66, -2.2, { rx: 90, s: [1.1, 1, 1.1], ...L }); c.kosci = { Plomien: ['LowerTorso', 0, 0, 0] };
    gogle(k, '#FFC636'); szalik(k, '#3AA0DC'); } },

  /* ---------------------------------------------------------------- sejf */
  knight: { futro: 'white', ubierz(k, c) {
    const S = '#C4D0DE', D = '#8FA2B5', Y = '#FFC636', R = '#E2344A'; k.add('Head', lathe([[0, 1.02], [.5, .96], [.94, .66], [1.13, .1], [1.13, -.3], [1.03, -.3], [1, .1]], 26), S, 0, 1.06, -.08, { s: [1, .92, .96], ...M }).add('Head', tor(1.1, .1, 26, 7), Y, 0, 1.12, -.08, { rx: 90, s: [1, .96, 1], ...M });
    for (const s of [1, -1]) k.add('Head', rbox(.2, 1.1, 1.24, .1, 2), S, s * .98, .6, -.12, M).add('Head', ball(.3, .3, .2, 9), Y, s * 1.1, 1.1, .1, M); k.add('Head', rbox(1.8, 1.1, .2, .1, 2), S, 0, .6, -.86, M).add('Head', rbox(.2, .62, .16, .06), S, 0, 1.12, .98, M);
    for (let i = 0; i < 7; i++) { const a = i / 6 * 2.1 - .3; k.add('Head', ball(.44, .66, .66, 9), i % 2 ? R : '#FF5A6E', 0, 1.9 + cos(a) * .58, -.1 - sin(a) * 1.16, { rx: -a * 50 }); }
    k.add('UpperTorso', rbox(1.5, 1.1, 1.22, .4, 3), S, 0, .38, 0, M).add('UpperTorso', rbox(1.54, .16, 1.26, .07, 2), Y, 0, -.06, 0, M).add('UpperTorso', ball(.6, .5, .1, 9), R, 0, .34, .6, G).add('LowerTorso', rbox(1.58, .5, 1.26, .22, 2), D, 0, .18, 0, M); for (const s of LR) k.add(s + 'UpperArm', ball(.72, .6, .7, 11), S, 0, .04, 0, M).add(s + 'Foot', rbox(.66, .4, .98, .16), S, 0, .02, .16, M).add(s + 'LowerLeg', cyl(.32, .34, .3, 14), D, 0, -.06, 0, M);
    const t = poly([[-.8, .9], [0, 1.08], [.8, .9], [.76, -.2], [0, -1.1], [-.76, -.2]], .2, .2, .07); k.add('LeftHand', t, Y, .28, -.05, .3, { ry: 60, ...M }).add('LeftHand', poly([[-.66, .76], [0, .92], [.66, .76], [.62, -.16], [0, -.9], [-.62, -.16]], .16, .12, .04), '#2F6FE0', .37, -.05, .36, { ry: 60, ...G }).add('LeftHand', ball(.5, .4, .1, 9), '#fff', .45, -.12, .41, { ry: 60, g: 0 }); for (const [a, b] of [[-.26, .16], [0, .28], [.26, .16]]) k.add('LeftHand', ball(.18, .22, .1, 6), '#fff', .45 + a * .5, .02 + b, .41 - a * .87, { ry: 60, g: 0 });
    belka(k, 'RightHand', [0, -.17, -.4], [0, -.17, .34], .1, .1, '#8C5A33', G, 9); k.add('RightHand', ball(.28, .28, .28, 9), Y, 0, -.17, -.46, M).add('RightHand', rbox(.96, .18, .2, .08, 2), Y, 0, -.17, .4, M).add('RightHand', poly([[-.2, 0], [.2, 0], [.18, 1.9], [0, 2.3], [-.18, 1.9]], .03, .12, .05), '#EAF1F8', 0, -.17, .46, { rx: 90, rz: 0, ...M }); } },

  wizard: { futro: 'grey', ubierz(k) {
    const P = '#6A3BD8', D = '#4A239F', Y = '#FFC636', W = '#F7F4FF'; k.add('Head', lathe([[0, .12], [1.1, .1], [1.72, -.08], [1.78, .02], [1.1, .24], [0, .26]], 28), P, 0, 1.38, -.05, { rx: -7, ...K0 }); rura(k, 'Head', [[0, 1.46, -.08], [0, 2.1, -.16], [.08, 2.7, -.36], [.3, 3.18, -.72], [.66, 3.4, -1.14]], [1, .78, .55, .34, .1], [P], K0, 20); k.add('Head', tor(.96, .13, 24, 7), Y, 0, 1.64, -.08, { rx: 86, ...M });
    for (const [x, y, z, r, s] of [[.42, 2.06, .55, 10, .24], [-.36, 2.4, .3, -16, .18], [-.7, 1.9, .16, 20, .15]]) k.add('Head', star(5, s, s * .5, .08, .02, .02), '#FFE36B', x, y, z, { rz: r, rx: -16, ry: x * 60, ...L });
    for (const [x, y, l, r] of [[0, .1, .74, 0], [.26, .16, .56, 16], [-.26, .16, .56, -16], [.46, .26, .36, 30], [-.46, .26, .36, -30]]) k.add('Head', cap(.19, l, 9), W, x, y - .12, .8, { rz: r, rx: -8, g: .1 }); for (const s of [1, -1]) k.add('Head', cap(.1, .3, 7), W, s * .26, .56, .86, { rz: s * 70, g: 0 });
    k.add('UpperTorso', rbox(1.44, 1.24, 1.14, .4, 3), P, 0, .3, 0, K0).add('LowerTorso', lathe([[.74, .5], [.92, .1], [1.14, -.6], [1.04, -.62], [.7, .4]], 24), P, 0, 0, 0, { s: [1, 1, .9], ...K0 }).add('LowerTorso', tor(1.1, .08, 24, 6), Y, 0, -.58, 0, { rx: 90, s: [1, .9, 1], ...M }).add('LowerTorso', tor(.8, .1, 24, 6), Y, 0, .46, 0, { rx: 90, s: [1, .84, 1], ...M }); for (const s of LR) k.add(s + 'LowerArm', cyl(.24, .46, .5, 16), P, 0, -.24, 0, K0).add(s + 'UpperArm', cap(.27, .26, 11), P, 0, -.08, 0, K0);
    belka(k, 'RightHand', [0, -1.1, .2], [0, 1.9, .3], .1, .1, '#8C5A33', G, 9); k.add('RightHand', ball(.72, .72, .72, 12), '#5CE0FF', 0, 2.34, .32, L).add('RightHand', tor(.44, .09, 18, 6, 4), Y, 0, 2.32, .32, { rz: 146, ...M }); } },

  long: { futro: 'grey', ubierz(k, c) {
    const H = 4.4; c.rest.UpperTorso.y = .25 + H; k.add('LowerTorso', cyl(.62, .66, H + .2, 22), '#A9A6B3', 0, H / 2 + .2, 0, { g: 0, s: [1.04, 1, .8] }).add('LowerTorso', cyl(.42, .44, H, 16), '#F1ECEA', 0, H / 2 + .2, .16, { g: 0, s: [1, 1, .9] }); for (let y = .9; y < H; y += .62) k.add('LowerTorso', cyl(.65, .655, .2, 22, true), '#6E6A7B', 0, y, 0, { g: 0, s: [1.045, 1, .81] });
    k.add('UpperTorso', tor(.6, .13, 22, 7), '#46B4FF', 0, .84, 0, { rx: 90, s: [1, .86, 1], ...G }).add('UpperTorso', ball(.36, .36, .3, 10), '#FFC636', 0, .66, .6, M); } },

  astro: { futro: 'orange', ubierz(k, c) {
    const W = '#F4F7FB', D = '#9FB0C2', R = '#FF6B35', B = '#2F6FE0'; const pr = []; for (let i = 0; i <= 9; i++) { const a = mix(48, 178, i / 9) * PI / 180; pr.push([sin(a) * 1.52, cos(a) * 1.52]); } pr.push([0, -1.4]); for (let i = 7; i >= 0; i--) { const a = mix(50, 160, i / 7) * PI / 180; pr.push([sin(a) * 1.4, cos(a) * 1.4]); }
    k.drop('LeftEar', 'RightEar'); k.add('Head', lathe(pr, 28), W, 0, .84, -.06, { rx: 90, s: [1.02, 1, 1.04], ...G }).add('Head', tor(1.15, .13, 28, 8), '#FFC636', 0, .84, .98, { s: [1.02, 1.04, 1], ...M }); for (const s of [1, -1]) k.add('Head', cyl(.36, .36, .24, 16), D, s * 1.56, .84, -.06, { rz: 90, ...G }).add('Head', cyl(.2, .2, .3, 12), R, s * 1.6, .84, -.06, { rz: 90, ...G }).add('Head', tri(.7, .6, .3, .14, .08), W, s * .74, 2.12, -.1, { rz: -s * 26, ...G }); belka(k, 'Head', [-.4, 2.2, -.4], [-.5, 2.9, -.5], .05, .04, D, M, 7); k.add('Head', ball(.24, .24, .24, 8), '#FF3B30', -.5, 3, -.5, L);
    k.add('UpperTorso', rbox(1.62, 1.34, 1.34, .46, 3), W, 0, .3, 0, G).add('LowerTorso', rbox(1.66, .86, 1.3, .38, 3), W, 0, .14, 0, G).add('UpperTorso', rbox(.94, .5, .16, .1, 2), D, 0, .34, .68, G); for (const [x, q] of [[-.28, '#FF3B30'], [0, '#FFC636'], [.28, '#46E07A']]) k.add('UpperTorso', ball(.18, .18, .12, 8), q, x, .4, .78, L); k.add('UpperTorso', rbox(1.5, 1.5, .7, .24, 2), D, 0, .34, -.86, G).add('LowerTorso', rbox(1.7, .2, 1.34, .08, 2), R, 0, .5, 0, G);
    for (const s of [1, -1]) k.add('UpperTorso', cyl(.24, .24, 1.2, 14), W, s * .38, .34, -1.26, G).add('UpperTorso', ball(.48, .3, .48, 9), R, s * .38, .98, -1.26, G); for (const s of LR) { k.add(s + 'UpperArm', cap(.33, .24, 12), W, 0, -.08, 0, G).add(s + 'LowerArm', cap(.32, .22, 12), W, 0, -.16, 0, G).add(s + 'LowerArm', cyl(.35, .35, .12, 14), R, 0, -.02, 0, G).add(s + 'Hand', rbox(.62, .54, .62, .22, 2), D, 0, -.16, .01, G).add(s + 'UpperLeg', rbox(.68, .5, .7, .2, 2), W, 0, -.12, 0, G).add(s + 'LowerLeg', rbox(.64, .42, .66, .18, 2), W, 0, -.12, 0, G).add(s + 'Foot', rbox(.72, .4, 1.06, .18, 2), D, 0, 0, .15, G); }
    k.add('RightUpperArm', rbox(.1, .3, .4, .04), B, -.32, -.1, 0, G); } },

  volcano: { futro: 'lava', oczy: { kolor: '#FFD02E', mat: 'glow', blik: false }, ubierz(k) {
    const Lv = '#FF6A12', Y = '#FFD23A', g = L; k.add('Head', lathe([[1.16, -.1], [.98, .35], [.72, .95], [.6, 1.3], [.5, 1.32], [.44, 1.05], [0, 1]], 14), '#3A2B32', 0, 1.42, -.1, { g: .3 }).add('Head', cyl(.46, .46, .06, 16), Y, 0, 2.52, -.1, g);
    for (const [a, l] of [[.2, .9], [1.5, .6], [2.6, 1], [4, .7], [5.2, .85]]) k.add('Head', cap(.1, l * .7, 7), Lv, sin(a) * .74, 2.7 - l * .72, -.1 + cos(a) * .74, { rx: cos(a) * 22, rz: -sin(a) * 22, ...g }).add('Head', ball(.27, .27, .27, 7), Lv, sin(a) * .58, 2.68, -.1 + cos(a) * .58, g);
    const cr = (b, x, y, z, w, h, rz) => { k.add(b, box(w, h, .06), Lv, x, y, z, { rz, ...g }); if (!malo()) k.add(b, box(w * .45, h * .8, .08), Y, x, y, z, { rz, ...g }); }; cr('Head', -.62, .62, .752, .07, .5, 24); cr('Head', -.5, .36, .75, .06, .34, -38); cr('Head', .66, 1.16, .745, .07, .42, -28); cr('Head', .56, .86, .752, .05, .3, 40);
    for (const s of [1, -1]) { cr('Head', s * .3, .9, -.755, .1, .7, 20); cr('Head', -.2, .4, -.755, .08, .5, -40); cr('UpperTorso', s * .28, .4, -.51, .09, .6, s * 24); }
    cr('UpperTorso', .34, .6, .52, .08, .56, 30); cr('UpperTorso', .16, .24, .56, .07, .5, -26); cr('UpperTorso', -.36, .4, .52, .08, .62, -18); cr('LowerTorso', -.2, .2, .59, .07, .42, 34); for (const s of LR) { cr(s + 'UpperArm', 0, -.1, .215, .06, .4, 16); cr(s + 'LowerArm', 0, -.2, .205, .06, .3, -20); cr(s + 'UpperLeg', 0, -.1, .28, .07, .34, 14); }
    k.add('LeftEar', tri(.4, .5, .1, .1, .02), Lv, .05, .06, .19, { rz: -22, ...g }).add('RightEar', tri(.4, .5, .1, .1, .02), Lv, -.05, .06, .19, { rz: 22, ...g }); } },

  /* ---------------------------------------------------------------- kosmos */
  ghost: { futro: 'ghost', duch: 1, oczy: { kolor: '#1F6FA8', mat: 'gloss' }, ubierz(k, c) {
    k.drop(...NOGI, 'Tail', 'TailTip', 'LowerTorso'); c.rest.LowerTorso.y = 1.15; const F = '#DDF6FF', D = '#A9DCF2';
    k.add('LowerTorso', lathe([[.62, .62], [.78, .3], [.9, -.2], [1.06, -.72], [.94, -.7], [0, -.4]], 20), F, 0, 0, 0, { g: .24 }); for (let i = 0; i < 7; i++) k.add('LowerTorso', ball(.56, .6, .56, 9), i % 2 ? F : D, sin(i * .898) * .84, -.72, cos(i * .898) * .84); rura(k, 'LowerTorso', [[0, -.4, -.5], [.1, -.9, -1], [.4, -1.1, -1.5], [.9, -.9, -1.9]], [.5, .34, .2, .06], [F], {}, 12);
    for (const n of LR) k.add(n + 'LowerArm', cyl(.22, .42, .46, 14), F, 0, -.24, 0); k.add('UpperTorso', tor(.62, .09, 22, 6), '#8FA2B5', 0, .84, 0, { rx: 90, s: [1, .86, 1], ...M }); for (let i = 0; i < 4; i++) k.add('UpperTorso', tor(.15, .05, 12, 5), '#8FA2B5', .1 * (i % 2), .62 - i * .2, .6, { ry: i % 2 * 90, ...M });
    for (const [x, y, z] of [[-1.3, .6, -.3], [1.4, 1.5, -.5], [1.1, .1, .5]]) k.add('Ogniki', ball(.3, .3, .3, 8), '#7CE0FF', x, y, z, L).add('Ogniki', cyl(.01, .13, .4, 7), '#7CE0FF', x, y + .24, z, L); c.kosci = { Ogniki: ['LowerTorso', 0, 0, 0] }; } },

  dragon: { futro: 'dragon', oczy: { kolor: '#FFD02E', mat: 'glow', blik: false }, ubierz(k, c) {
    const R = '#E5493A', D = '#A92A2C', Y = '#FFC636', C = '#FFE1A0'; for (const s of [1, -1]) { rura(k, 'Head', [[s * .42, 1.4, -.2], [s * .58, 1.95, -.45], [s * .6, 2.4, -.86], [s * .5, 2.62, -1.3]], [.24, .19, .13, .03], [Y], M, 11); k.add('Head', tri(.5, .8, .2, .08, .05), D, s * .92, .6, -.3, { rz: -s * 78, ry: s * 40 }).add('Head', ball(.16, .14, .1, 6), D, s * .16, .74, .86, { g: 0 }).add('Head', box(.34, .1, .12), D, s * .42, 1.24, .78, { rz: s * 18, g: 0 });
      const P = [[0, 0], [.7, 1.3], [2.1, 1.9], [2.5, .9], [1.9, .7], [2, -.1], [1.3, .05], [.9, -.6]].map(([x, y]) => [x * s, y]); k.add('UpperTorso', poly(P, .1, .1, .03), D, s * .35, .5, -.56, { ry: s * 28 }); const w = (a, b, r) => { const Rr = s * 28 * PI / 180, f = p => [s * .35 + p[0] * cos(Rr), .5 + p[1], -.56 - p[0] * sin(Rr) - .03]; belka(k, 'UpperTorso', f(a), f(b), r, r * .7, Y, M, 8); }; w(P[0], P[1], .1); w(P[1], P[2], .09); w(P[1], P[4], .06); w(P[1], P[6], .06); }
    for (const [b, y, z, r, h] of [['Head', 1.42, -.1, 0, .6], ['Head', 1.2, -.72, 55, .6], ['Head', .6, -.76, 90, .54], ['UpperTorso', .5, -.5, 90, .5], ['LowerTorso', .3, -.56, 100, .44]]) k.add(b, tri(.5, h, .18, .08, .05), Y, 0, y, z, { rx: -r, ry: r > 80 ? 0 : 90, ...M });
    for (const y of [.62, .34, .06]) k.add('UpperTorso', rbox(.96 - y * .2, .2, .1, .08, 2), C, 0, y, .53 - y * .06, G); k.add('TailTip', tri(.8, .8, .16, .1, .05), Y, .3, 1.02, 0, { rz: -16, ...M }); for (const s of LR) for (const x of [-.17, 0, .17]) k.add(s + 'Foot', cyl(.02, .07, .24, 6), Y, x, -.06, .66, { rx: 90, ...M }).add(s + 'Hand', cyl(.02, .06, .2, 6), Y, x * .9, -.38, .1, { rx: 180, ...M }); } },

  angel: { futro: 'white', ubierz(k, c) {
    const Y = '#FFD23A', W = '#FFFFFF', S = '#DCEBFA'; k.drop(...NOGI); c.rest.LowerTorso.y = 1.35; k.add('Head', tor(.78, .12, 28, 8), '#FFE36B', 0, 2.32, -.1, { rx: 78, ...L });
    for (const s of [1, -1]) for (let r = 0; r < 2; r++) for (let i = 0; i < (malo() ? 4 : 5); i++) { const a = (18 + i * 22 - r * 6) * PI / 180, l = (r ? 1 : 1.7) * (1 - i * .08); k.add('UpperTorso', cap(.2 - r * .02, l, 8), r ? S : W, s * (.5 + cos(a) * l * .62), .52 + sin(a) * l * .62, -.6 - i * .05 + r * .14, { rz: s * (a * 180 / PI - 90), g: .12, s: [1, 1, .55] }); }
    k.add('UpperTorso', rbox(1.42, 1.22, 1.12, .4, 3), W, 0, .32, 0, { g: .1 }).add('LowerTorso', lathe([[.7, .5], [.86, .1], [1.08, -.5], [.98, -.52], [.66, .4]], 24), W, 0, 0, 0, { s: [1, 1, .88], g: .14 }).add('LowerTorso', tor(1.04, .08, 24, 6), Y, 0, -.48, 0, { rx: 90, s: [1, .88, 1], ...M }).add('LowerTorso', tor(.78, .1, 24, 6), Y, 0, .48, 0, { rx: 90, s: [1, .84, 1], ...M }).add('UpperTorso', ball(.34, .34, .16, 9), Y, 0, .56, .58, M); for (const n of LR) k.add(n + 'LowerArm', cyl(.24, .42, .46, 14), W, 0, -.24, 0, { g: .1 });
    for (const [x, y, z, r] of [[0, -.95, .1, 1.6], [-.9, -.95, .2, 1.1], [.9, -.95, 0, 1.16], [.3, -.95, .8, 1.1], [-.4, -.95, -.8, 1.16], [.5, -.92, -.7, 1]]) k.add('LowerTorso', ball(r, r * .72, r, 11), W, x, y, z, { g: .16 }); belka(k, 'RightHand', [0, -.1, -.2], [0, .2, 1.4], .08, .1, Y, M, 9); k.add('RightHand', cyl(.5, .1, .5, 18), Y, 0, .26, 1.62, { rx: 80, ...M }); } },

  galaxy: { futro: 'galaxy', oczy: { kolor: '#FFFFFF', mat: 'glow', blik: false }, ubierz(k, c) {
    const C = ['#FFFFFF', '#BFE8FF', '#FF9AD6', '#FFE9A8'], n = malo() ? 1 : 2; const gw = (b, w, h, d, cy, i) => { for (let j = 0; j < i * n; j++) { const f = j % 6, a = rnd(-.42, .42), e = rnd(-.42, .42), r = rnd(.05, .12), P = f < 2 ? [a * w, cy + e * h, (f ? 1 : -1) * d / 2] : f < 4 ? [(f % 2 ? 1 : -1) * w / 2, cy + e * h, a * d] : [a * w, cy + h / 2, e * d]; k.add(b, ball(r * 2, r * 2, r * 2, 5), pick(C), ...P, L); } };
    gw('Head', 1.7, 1.5, 1.5, .75, 12); gw('UpperTorso', 1.3, 1.1, 1, .34, 7); gw('LowerTorso', 1.44, .74, 1.12, .15, 4); for (const s of LR) { gw(s + 'UpperLeg', .54, .46, .56, -.12, 2); gw(s + 'LowerArm', .42, .5, .42, -.16, 2); }
    for (const [b, x, y, z, w, h, q] of [['Head', -.5, 1.1, .7, .9, .7, '#7A35D8'], ['Head', .5, .3, .7, .8, .5, '#C23F9E'], ['Head', .4, 1, -.7, 1, .9, '#C23F9E'], ['Head', -.4, .5, -.7, .8, .6, '#2F6FE0'], ['UpperTorso', -.3, .5, -.46, .7, .7, '#7A35D8'], ['UpperTorso', .3, .3, .46, .7, .6, '#2F6FE0']]) k.add(b, ball(w, h, .16, 10), q, x, y, z, { g: 0, mat: 'gloss' });
    k.add('Orbita', tor(2.7, .035, 40, 5), '#BFE8FF', 0, 0, 0, { rx: 90, ...L }); for (const [q, s, a] of [['#FF8A5C', .8, 0], ['#7CE0FF', .56, 2.1], ['#FFD97A', .96, 4.2]]) { k.add('Orbita', ball(s, s, s, 13), q, cos(a) * 2.7, 0, sin(a) * 2.7, { ...G, g: .3 }); if (s > .9) k.add('Orbita', tor(s * .82, .07, 24, 5), '#FFF0C8', cos(a) * 2.7, 0, sin(a) * 2.7, { rx: 66, ...L }); } c.kosci = { Orbita: ['LowerTorso', 0, 1.5, 0] }; } },

  blackhole: { futro: 'void', oczy: { kolor: '#FFFFFF', mat: 'glow', blik: false }, ubierz(k, c) {
    const pas = (b, r, w, q, o = {}) => k.add(b, lathe([[r, -.02], [r + w, -.02], [r + w, .02], [r, .02]], 40), q, 0, 0, 0, { ...L, ...o }); const T = [[2.35, .16, '#FFF6D8'], [2.52, .3, '#FFD66B'], [2.84, .34, '#FF9A2E'], [3.2, .34, '#E4541C'], [3.56, .3, '#8E2412'], [3.88, .2, '#4A1410']]; for (const [r, w, q] of T) pas('Dysk', r, w, q);
    for (let i = 0; i < 14; i++) { const a = i * 2.4, r = 2.7 + (i % 5) * .3; k.add('Dysk', ball(.16, .1, .34, 5), i % 3 ? '#FFE9B0' : '#FF9A2E', cos(a) * r, .06, sin(a) * r, { ry: -a * 57.3, ...L }); }
    k.add('Aura', lathe([[1.5, -.02], [1.6, -.02], [1.6, .02], [1.5, .02]], 40), '#FFB45C', 0, 0, 0, { rx: 90, s: [1.34, 1, 1.5], ...L }).add('Aura', lathe([[1.62, -.02], [1.68, -.02], [1.68, .02], [1.62, .02]], 40), '#E4541C', 0, 0, 0, { rx: 90, s: [1.34, 1, 1.5], ...L }); c.kosci = { Dysk: ['LowerTorso', 0, .9, 0], Aura: ['LowerTorso', 0, 1.35, -.9] };
    for (const s of [1, -1]) k.add(s > 0 ? 'LeftEar' : 'RightEar', tri(.96, 1.04, .1, .16, .03), '#FF9A2E', s * .02, -.16, -.26, { rz: -s * 22, ...L }); } },
};

/* ------------------------------------------------------------------ złożenie jednego kota */
export function kot(id) {
  const d = KOTY[id], q = FUTRA[d.futro], k = new Kit(), c = { rest: {}, kosci: {} };
  for (const n in RIG) { const [p, x, y, z] = RIG[n], r = p ? RIG[p] : [0, 0, 0, 0]; c.rest[n] = new THREE.Vector3(x - r[1], y - r[2], z - r[3]); }
  cialo(k, q); d.ubierz(k, c, q); if (id !== 'disco' && id !== 'bucket') oczy(k, { ...d.oczy, ...c.oczy });
  return { k, c, d, q };
}
