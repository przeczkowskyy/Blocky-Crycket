// Pixelowe miasto nocą w tle nowego ekranu (D-221). Rysowane raz w małej rozdzielczości i powiększane bez wygładzania
// (CSS: image-rendering: pixelated); potem migocze tylko kilka okien na raz, więc nie obciąża komputera.
const plotno = document.getElementById("miasto");
if (plotno && plotno.getContext) {
  const W = 320, H = 180;
  plotno.width = W;
  plotno.height = H;
  const g = plotno.getContext("2d");
  let ziarno = 20261201;
  const los = () => ((ziarno = (ziarno * 1664525 + 1013904223) >>> 0) / 4294967296);
  const px = (x, y, w, h, kolor) => { g.fillStyle = kolor; g.fillRect(x, y, w, h); };

  // niebo: pasy koloru z szachownicą na przejściach
  const PASY = ["#07061a", "#0b0a24", "#120e36", "#1c114c", "#321262", "#571771", "#8c1f72", "#c22a6b"];
  const KONIEC_NIEBA = Math.round(H * 0.86);                    // miasto nisko: jego dachy widać nad taśmą pod oknami
  for (let y = 0; y < KONIEC_NIEBA; y++) {
    const t = (y / KONIEC_NIEBA) * (PASY.length - 1), i = Math.floor(t), f = t - i;
    px(0, y, W, 1, PASY[i]);
    if (f > 0.35) for (let x = (y % 2); x < W; x += f > 0.7 ? 1 : 2) if (f > 0.7 ? (x + y) % 2 === 0 || (x % 4 === 0 && y % 2 === 0) : (x + y) % 4 === 0) px(x, y, 1, 1, PASY[i + 1]);
  }
  px(0, KONIEC_NIEBA, W, H - KONIEC_NIEBA, "#0a0915");

  // gwiazdy
  for (let i = 0; i < 70; i++) px(Math.floor(los() * W), Math.floor(los() * H * 0.45), 1, 1, los() > 0.8 ? "#ffffff" : "#8f86c9");

  // słońce w pasy (nisko nad horyzontem)
  const SX = Math.round(W * 0.7), SY = Math.round(H * 0.68), SR = 34;
  for (let y = -SR; y <= SR; y++) {
    const yy = SY + y;
    if (y > 4 && (y % 6 === 0 || y % 6 === 1)) continue;        // poziome szczeliny w dolnej połowie
    const pol = Math.floor(Math.sqrt(SR * SR - y * y));
    px(SX - pol, yy, pol * 2, 1, y < -12 ? "#ffd319" : y < 6 ? "#ff9a3d" : "#ff3d8b");
  }

  // dwie warstwy budynków i ich okna
  const okna = [];
  const KOLORY_OKIEN = ["#ffd319", "#ffd319", "#2de2e6", "#ff3d8b", "#f2eeff"];
  function warstwa(podstawa, minW, maxW, minH, maxH, kolor, kolorKrawedzi, gestosc) {
    let x = -4;
    while (x < W) {
      const w = minW + Math.floor(los() * (maxW - minW)), h = minH + Math.floor(los() * (maxH - minH)), gora = podstawa - h;
      px(x, gora, w, h + (H - podstawa), kolor);
      px(x, gora, w, 1, kolorKrawedzi);
      px(x, gora, 1, h, kolorKrawedzi);
      if (los() > 0.6) px(x + Math.floor(w / 2), gora - 3 - Math.floor(los() * 6), 1, 9, kolorKrawedzi);   // antena
      for (let oy = gora + 3; oy < podstawa - 2; oy += 4) for (let ox = x + 2; ox < x + w - 2; ox += 3) {
        if (los() < gestosc) okna.push({ x: ox, y: oy, kolor: KOLORY_OKIEN[Math.floor(los() * KOLORY_OKIEN.length)], tlo: kolor, pali: los() > 0.25 });
      }
      x += w + (los() > 0.7 ? 2 : 0);
    }
  }
  warstwa(Math.round(H * 0.9), 14, 30, 22, 70, "#1b1446", "#2c2266", 0.3);
  warstwa(H, 18, 40, 16, 46, "#0e0b24", "#1d1840", 0.42);
  okna.forEach((o) => px(o.x, o.y, 2, 2, o.pali ? o.kolor : o.tlo));

  // dwa neony na bliższych budynkach
  [["#ff3d8b", 0.16], ["#2de2e6", 0.52]].forEach(([kolor, gdzie]) => {
    const x = Math.round(W * gdzie), y = Math.round(H * 0.87);
    px(x, y, 14, 1, kolor); px(x, y + 5, 14, 1, kolor); px(x, y, 1, 6, kolor); px(x + 13, y, 1, 6, kolor);
    px(x + 3, y + 2, 8, 2, kolor);
  });

  // migotanie okien — kilka naraz, co pół sekundy
  const bezRuchu = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!bezRuchu && okna.length) {
    setInterval(() => {
      if (document.hidden) return;
      for (let i = 0; i < 4; i++) {
        const o = okna[Math.floor(Math.random() * okna.length)];
        o.pali = !o.pali;
        px(o.x, o.y, 2, 2, o.pali ? o.kolor : o.tlo);
      }
    }, 500);
  }
}
