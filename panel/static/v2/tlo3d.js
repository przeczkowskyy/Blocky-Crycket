// Tło nowego ekranu (D-223): neonowa siatka w perspektywie, poświata na horyzoncie i unoszące się punkty.
// Rysowane w przeglądarce (bez plików graficznych), ok. 30 klatek na sekundę, lekko przesuwa się za wskaźnikiem.
// Przy systemowym „ogranicz ruch” rysuje jedną nieruchomą klatkę; w tle karty stoi.
const plotno = document.getElementById("tlo3d");
if (plotno && plotno.getContext) {
  const g = plotno.getContext("2d");
  const bezRuchu = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let W = 0, H = 0, celX = 0, celY = 0, px = 0, py = 0, ostatnia = 0;
  const pylki = Array.from({ length: 54 }, () => ({ x: Math.random(), y: Math.random(), z: 0.25 + Math.random() * 0.75, f: Math.random() * 6.28 }));

  function rozmiar() {
    W = plotno.width = Math.max(320, Math.round(window.innerWidth));
    H = plotno.height = Math.max(320, Math.round(window.innerHeight));
  }
  function rysuj(t) {
    px += (celX - px) * 0.06;
    py += (celY - py) * 0.06;
    const hor = H * 0.6 + py * 14, vx = W / 2 + px * 46;
    g.fillStyle = "#06070d";
    g.fillRect(0, 0, W, H);
    // dwie miękkie poświaty u góry, wolno wędrujące
    [[0.18 + Math.sin(t * 0.07) * 0.05, 0.16, "160,139,255", 0.2], [0.82 + Math.cos(t * 0.05) * 0.05, 0.26, "69,212,255", 0.13]].forEach((p) => {
      const r = Math.max(W, H) * 0.5, gr = g.createRadialGradient(W * p[0] - px * 20, H * p[1], 0, W * p[0] - px * 20, H * p[1], r);
      gr.addColorStop(0, "rgba(" + p[2] + "," + p[3] + ")");
      gr.addColorStop(1, "rgba(" + p[2] + ",0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, W, H);
    });
    // poświata horyzontu
    const hg = g.createRadialGradient(vx, hor, 0, vx, hor, W * 0.55);
    hg.addColorStop(0, "rgba(255,111,174,0.34)");
    hg.addColorStop(0.35, "rgba(160,139,255,0.14)");
    hg.addColorStop(1, "rgba(160,139,255,0)");
    g.fillStyle = hg;
    g.fillRect(0, hor - H * 0.3, W, H * 0.6);
    // podłoga: linie biegnące do widza
    const faza = (t * 0.16) % 1, ILE = 16;
    g.lineWidth = 1;
    for (let i = 0; i < ILE; i++) {
      const z = (i + faza) / ILE, y = hor + (H - hor) * Math.pow(z, 2.4);
      g.strokeStyle = "rgba(69,212,255," + (0.05 + z * 0.3).toFixed(3) + ")";
      g.beginPath();
      g.moveTo(0, y);
      g.lineTo(W, y);
      g.stroke();
    }
    for (let k = -18; k <= 18; k++) {
      g.strokeStyle = "rgba(160,139,255," + (0.26 - Math.abs(k) * 0.009).toFixed(3) + ")";
      g.beginPath();
      g.moveTo(vx + k * 5, hor);
      g.lineTo(vx + k * W * 0.11, H);
      g.stroke();
    }
    g.strokeStyle = "rgba(255,111,174,0.55)";                   // linia horyzontu
    g.beginPath();
    g.moveTo(0, hor);
    g.lineTo(W, hor);
    g.stroke();
    const maska = g.createLinearGradient(0, hor, 0, H);          // podłoga gaśnie przy horyzoncie
    maska.addColorStop(0, "rgba(6,7,13,0.9)");
    maska.addColorStop(0.5, "rgba(6,7,13,0.2)");
    maska.addColorStop(1, "rgba(6,7,13,0)");
    g.fillStyle = maska;
    g.fillRect(0, hor + 1, W, H - hor);
    // pyłki nad horyzontem
    for (let i = 0; i < pylki.length; i++) {
      const p = pylki[i], y = ((p.y - t * 0.012 * p.z) % 1 + 1) % 1;
      const x = ((p.x + Math.sin(t * 0.3 + p.f) * 0.01 - px * 0.02 * p.z) % 1 + 1) % 1;
      g.fillStyle = "rgba(" + (i % 3 ? "200,210,255" : "255,170,215") + "," + (0.12 + p.z * 0.4 * (0.6 + 0.4 * Math.sin(t * 1.3 + p.f))).toFixed(3) + ")";
      g.fillRect(x * W, y * hor, p.z * 2.2, p.z * 2.2);
    }
  }
  function klatka(teraz) {
    requestAnimationFrame(klatka);
    if (document.hidden || teraz - ostatnia < 33) return;
    ostatnia = teraz;
    rysuj(teraz / 1000);
  }
  rozmiar();
  window.addEventListener("resize", () => { rozmiar(); if (bezRuchu) rysuj(0); });
  if (bezRuchu) rysuj(0);
  else {
    window.addEventListener("pointermove", (ev) => { celX = ev.clientX / window.innerWidth - 0.5; celY = ev.clientY / window.innerHeight - 0.5; }, { passive: true });
    requestAnimationFrame(klatka);
  }
}
