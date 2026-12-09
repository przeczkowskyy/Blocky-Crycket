#!/usr/bin/env python3
"""Części okna drzewka umiejętności Candy Sky wygenerowane w Higgsfield według przyjętej makiety 05 (metoda Pawła
z 2026-12-09: makieta jako wzór, części generowane, w grze składane z żywymi napisami i heksami).

Wejście (assets/raw/, poza repozytorium):
  DrzewkoTlo/v1_1.png          puste okno 5504 × 3072 na białym tle: rama, pusty żółty baner, panel mapy z siatką heksów
  DrzewkoKomponenty/v1_1.png   arkusz 2752 × 1536: sześć pustych heksów (biały, niebieski, zielony, fioletowy, złoty,
                               szary), żółta i niebieska pigułka zakładki, pusty licznik

Wynik (assets/processed/CandyDrzewko/):
  DrzOkno1..4.png       tło okna w czterech kaflach (Roblox zmniejsza obrazy ponad 1024 px)
  DrzHeks<Kolor>.png    heksy: Bialy, Niebieski, Zielony, Fioletowy, Zloty, Szary (szerokość 256 px)
  DrzZakladkaZolta/Niebieska.png, DrzLicznik.png
  drzewko.json          wymiary w pikselach makiety 1920 × 1080: panel, baner, prostokąt mapy; geometria heksa
  _podglad_czesci.jpg   arkusz kontrolny

    python tools/drzewko_candy_czesci.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eq_candy_okno import skaluj, wytnij  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyDrzewko"
TLO_ZR = ROOT / "assets/raw/DrzewkoTlo/v1_1.png"
KOMP_ZR = ROOT / "assets/raw/DrzewkoKomponenty/v1_1.png"
K = 1.15                     # zapas rozdzielczości tła względem pikseli makiety (kafel tła nie może przekroczyć 1024 px)
KOLORY = ["Bialy", "Niebieski", "Zielony", "Fioletowy", "Zloty", "Szary"]
HEKS_W = 256


def tlo():
    im, maska = wytnij(Image.open(TLO_ZR))
    s = 1920 / im.width                                  # generacja ma kadr makiety: 5504 px -> 1920 px
    ys, xs = np.where(maska)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    panel = [round(x0 * s), round(y0 * s), round(x1 * s), round(y1 * s)]
    pw, ph = panel[2] - panel[0], panel[3] - panel[1]
    plotno = skaluj(im.crop((x0, y0, x1, y1)), pw * K, ph * K)
    tw, th = plotno.size
    for i, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1):
        kafel = plotno.crop((cx * tw // 2, cy * th // 2, (cx + 1) * tw // 2, (cy + 1) * th // 2))
        assert max(kafel.size) <= 1024, kafel.size
        kafel.save(OUT / f"DrzOkno{i}.png")
    # pomiary w pikselach makiety
    a = np.asarray(skaluj(im, 1920, 1080).convert("RGB")).astype(np.int16)
    al = np.asarray(skaluj(im, 1920, 1080).getchannel("A")) > 200
    zolte = (a[..., 0] > 215) & (a[..., 1] > 150) & (a[..., 2] < 130) & al
    yy, xx = np.where(zolte)
    baner = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]
    # biała obwódka panelu mapy: największa jasna plama w oknie poniżej baneru
    biale = (a.min(axis=2) > 232) & al
    biale[:baner[3] + 4] = False
    e, n = ndimage.label(biale)
    rozm = ndimage.sum(biale, e, range(1, n + 1))
    i = int(np.argmax(rozm)) + 1
    yy, xx = np.where(e == i)
    rama = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]
    # grubość obwódki: w połowie wysokości od lewej krawędzi obwódki do pierwszego niebiałego piksela
    ym = (rama[1] + rama[3]) // 2
    g = 0
    while biale[ym, rama[0] + g]:
        g += 1
    mapa = [rama[0] + g, rama[1] + g, rama[2] - g, rama[3] - g]
    return {"panel": panel, "baner": baner, "mapa": mapa, "obwodka": g, "k": K, "kafle": [tw, th]}


def komponenty():
    im, maska = wytnij(Image.open(KOMP_ZR))
    e, n = ndimage.label(maska)
    szt = []
    for sl in ndimage.find_objects(e):
        yy, xx = sl
        if (yy.stop - yy.start) * (xx.stop - xx.start) > 30000:
            szt.append((xx.start, yy.start, xx.stop, yy.stop))
    gora = sorted([r for r in szt if r[3] < im.height * 0.5], key=lambda r: r[0])
    dol = [r for r in szt if r[1] >= im.height * 0.5]
    assert len(gora) == 6 and len(dol) == 3, (gora, dol)
    pigulki = sorted([r for r in dol if r[0] < im.width * 0.5], key=lambda r: r[1])
    licznik = [r for r in dol if r[0] >= im.width * 0.5][0]
    dane = {}
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    for kolor, (x0, y0, x1, y1) in zip(KOLORY, gora):
        f = HEKS_W / (x1 - x0)
        h = skaluj(im.crop((x0, y0, x1, y1)), HEKS_W, (y1 - y0) * f)
        h.save(OUT / f"DrzHeks{kolor}.png")
        if kolor == "Niebieski":
            # geometria lica: kolumna środkowa niebieskiego heksa — obrys, lico, ciemniejsza warga, obrys
            kol = a[y0:y1, (x0 + x1) // 2]
            jasn = kol.mean(axis=1)
            ciemne = jasn < 70
            hh = y1 - y0
            gora_lica = int(np.argmax(~ciemne[2:])) + 2
            # dół lica: ostatni wiersz przed dolną wargą — warga jest ciemniejsza od lica o ponad 25
            lico = np.median(jasn[int(hh * 0.35):int(hh * 0.6)])
            dolne = np.where((jasn < lico - 22) & (np.arange(hh) > hh * 0.6) & ~ciemne)[0]
            dol_lica = int(dolne.min()) if len(dolne) else int(hh * 0.86)
            dane["heks"] = {"obraz": [HEKS_W, h.height], "w_do_h": round((x1 - x0) / hh, 4),
                            "lico_gora": round(gora_lica / hh, 4), "lico_dol": round(dol_lica / hh, 4)}
    for nazwa, (x0, y0, x1, y1) in zip(("DrzZakladkaZolta", "DrzZakladkaNiebieska"), pigulki):
        skaluj(im.crop((x0, y0, x1, y1)), 120 * (x1 - x0) / (y1 - y0), 120).save(OUT / f"{nazwa}.png")
    x0, y0, x1, y1 = licznik
    skaluj(im.crop((x0, y0, x1, y1)), 120 * (x1 - x0) / (y1 - y0), 120).save(OUT / "DrzLicznik.png")
    return dane


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dane = tlo()
    dane.update(komponenty())
    (OUT / "drzewko.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    nazwy = ([f"DrzOkno{i}" for i in range(1, 5)] + [f"DrzHeks{k}" for k in KOLORY]
             + ["DrzZakladkaZolta", "DrzZakladkaNiebieska", "DrzLicznik"])
    for nzw in nazwy:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", nzw, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyDrzewko/{nzw}.png"], cwd=ROOT, capture_output=True)
    ark = Image.new("RGBA", (1800, 620), (120, 60, 110, 255))
    x = 20
    for nzw in nazwy[4:]:
        z = Image.open(OUT / f"{nzw}.png").convert("RGBA")
        z.thumbnail((240, 240), Image.LANCZOS)
        ark.alpha_composite(z, (x, 20 if "Heks" in nzw else 320))
        x = x + z.width + 20 if "Heks" in nzw or x > 900 else x + z.width + 20
        if nzw == "DrzHeksSzary":
            x = 20
    tlo_m = Image.new("RGBA", (1, 1))
    del tlo_m
    ark.convert("RGB").save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps(dane))


if __name__ == "__main__":
    main()
