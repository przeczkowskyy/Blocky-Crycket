// Kula przewodnika: trójwymiarowa chmura punktów na sferze, rysowana na każdym <canvas class="orb">. Kolor i ruch
// zależą od tego, co robi przewodnik (śpi, łączy się, słucha, mówi), a puls — od głośności głosu. Jedna pętla na
// wszystkie kule, ok. 30 klatek na sekundę; stoi, gdy karta jest w tle.
const N = 190, PUNKTY = [];
for (let i = 0; i < N; i++) {
  const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), f = i * 2.399963;
  PUNKTY.push([Math.cos(f) * r, y, Math.sin(f) * r, i * 0.37]);
}
const KOLORY = {
  wyl: [[160, 139, 255], [69, 212, 255]],
  laczy: [[241, 242, 248], [160, 139, 255]],
  slucha: [[69, 212, 255], [155, 229, 100]],
  mowi: [[255, 111, 174], [245, 184, 46]],
};
const bezRuchu = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let zrodlo = () => ({ tryb: "wyl", poziom: 0 }), wygladzony = 0, kat = 0, ostatnia = 0;

/** fn() → { tryb: "wyl" | "laczy" | "slucha" | "mowi", poziom: 0–1 } */
export function ustawZrodloKuli(fn) { if (typeof fn === "function") zrodlo = fn; }

function rysuj(c, t, s) {
  const w = c.clientWidth, h = c.clientHeight;
  if (!w || !h) return;
  const d = Math.min(2, window.devicePixelRatio || 1);
  if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); }
  const g = c.getContext("2d");
  g.setTransform(d, 0, 0, d, 0, 0);
  g.clearRect(0, 0, w, h);
  const kol = KOLORY[s.tryb] || KOLORY.wyl, cx = w / 2, cy = h / 2, R = Math.min(w, h) * 0.33;
  const oddech = 1 + Math.sin(t * 1.3) * 0.025 + wygladzony * 0.16;
  const poswiata = g.createRadialGradient(cx, cy, R * 0.1, cx, cy, R * 1.5);
  poswiata.addColorStop(0, "rgba(" + kol[0] + "," + (0.28 + wygladzony * 0.3) + ")");
  poswiata.addColorStop(0.55, "rgba(" + kol[1] + ",0.08)");
  poswiata.addColorStop(1, "rgba(" + kol[1] + ",0)");
  g.fillStyle = poswiata;
  g.fillRect(0, 0, w, h);
  const sinY = Math.sin(kat), cosY = Math.cos(kat), sinX = Math.sin(0.42), cosX = Math.cos(0.42);
  const rzut = PUNKTY.map((p) => {
    const fala = oddech + wygladzony * 0.2 * Math.sin(p[1] * 6 + t * 7 + p[3]) + (s.tryb === "laczy" ? 0.06 * Math.sin(t * 5 + p[3] * 3) : 0);
    const x = (p[0] * cosY + p[2] * sinY) * fala, z0 = (-p[0] * sinY + p[2] * cosY) * fala, y0 = p[1] * fala;
    const y = y0 * cosX - z0 * sinX, z = y0 * sinX + z0 * cosX, per = 1 / (2.6 - z);
    return [cx + x * R * per * 2.6, cy + y * R * per * 2.6, z, (p[1] + 1) / 2];
  }).sort((a, b) => a[2] - b[2]);
  for (let i = 0; i < rzut.length; i++) {
    const p = rzut[i], glebia = (p[2] + 1.3) / 2.6, m = p[3];
    const r = Math.round(kol[0][0] * (1 - m) + kol[1][0] * m), gg = Math.round(kol[0][1] * (1 - m) + kol[1][1] * m), b = Math.round(kol[0][2] * (1 - m) + kol[1][2] * m);
    g.fillStyle = "rgba(" + r + "," + gg + "," + b + "," + (0.16 + glebia * 0.84).toFixed(2) + ")";
    const rozm = Math.max(0.7, R * 0.028 * (0.45 + glebia * 1.1));
    g.beginPath();
    g.arc(p[0], p[1], rozm, 0, 6.2832);
    g.fill();
  }
  g.strokeStyle = "rgba(" + kol[1] + "," + (0.22 + wygladzony * 0.4) + ")";   // pierścień wokół kuli
  g.lineWidth = Math.max(1, R * 0.016);
  g.beginPath();
  g.ellipse(cx, cy, R * (1.3 + wygladzony * 0.16), R * 0.36, -0.42 + Math.sin(t * 0.5) * 0.12, 0, 6.2832);
  g.stroke();
}

function klatka(teraz) {
  requestAnimationFrame(klatka);
  if (document.hidden || teraz - ostatnia < 33) return;
  const dt = Math.min(0.1, (teraz - ostatnia) / 1000);
  ostatnia = teraz;
  const kule = document.querySelectorAll("canvas.orb");
  if (!kule.length) return;
  let s;
  try { s = zrodlo() || {}; } catch (err) { s = {}; }
  const cel = Math.max(0, Math.min(1, Number(s.poziom) || 0));
  wygladzony += (cel - wygladzony) * (cel > wygladzony ? 0.5 : 0.14);
  if (!bezRuchu) kat += dt * (s.tryb === "mowi" ? 0.9 : s.tryb === "slucha" ? 0.55 : s.tryb === "laczy" ? 2.2 : 0.3);
  for (let i = 0; i < kule.length; i++) rysuj(kule[i], bezRuchu ? 0 : teraz / 1000, { tryb: s.tryb || "wyl" });
}
requestAnimationFrame(klatka);
