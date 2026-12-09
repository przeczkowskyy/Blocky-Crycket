#!/usr/bin/env python3
"""Części okna ekwipunku wygenerowane w Higgsfield według przyjętej makiety 02 (polecenie Pawła 2026-12-09).

Wejście (assets/raw/, poza repozytorium):
  EqOknoTlo/v1_1.png      puste okno: rama, żółty baner, dwie białe karty, panel statystyk z sześcioma kaflami,
                          pusta pigułka nagłówka plecaka — bez slotów, napisów, X i zakładek (5504 × 3072, białe tło)
  EqKomponenty/v1_1.png   arkusz: cztery zakładki boczne (żółta miecz, niebieska zbroja, różowa naszyjnik, szara sakwa),
                          strzałka w lewo, strzałka w prawo, plakietka poziomu (2752 × 1536, białe tło)

Wynik (assets/processed/CandyEq/): EqOkno1..4.png (tło okna w czterech kaflach — Roblox zmniejsza obrazy ponad 1024 px),
EqZakladka<Kategoria>.png, EqStrzalkaL/P.png, EqPoziom.png, eq_okno.json (wymiary w pikselach makiety 1920 × 1080:
gdzie leżą karty, kafle statystyk, nagłówek i baner na wygenerowanym tle) oraz arkusz kontrolny _podglad_czesci.jpg.
Okno jest dopasowane do ramy z makiety (lewy górny róg i szerokość), reszta wymiarów jest odczytana z obrazu.

    python tools/eq_candy_okno.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyEq"
TLO_ZR = ROOT / "assets/raw/EqOknoTlo/v1_1.png"
KOMP_ZR = ROOT / "assets/raw/EqKomponenty/v1_1.png"
PANEL = (150, 110, 1770, 982)      # prostokąt panelu okna na ekranie 1920 × 1080 (rama, baner, X i zakładki)
TLO = (150, 110, 1670, 982)        # część panelu z ramą okna — cztery kafle
RAMA = (161, 163, 1658)            # rama okna na makiecie 02: lewa krawędź, góra (bez baneru), prawa krawędź
K = 1.25                           # zapas rozdzielczości obrazów tła względem pikseli makiety
INK = (16, 14, 20)
ZAKLADKI = ["Weapons", "Armor", "Jewelry", "Others"]
ZAKLADKI_Y = [349.5, 477.5, 605.5, 734.0]   # środki zakładek na makiecie 02
ZAKLADKA_H = 115                             # wysokość zakładki z obwódką na makiecie 02


def wytnij(rgb, prog=236):
    """Obraz na białym tle -> RGBA: tło (biel połączona z brzegiem obrazu) przezroczyste, pod brzegiem kolor konturu."""
    a = np.asarray(rgb.convert("RGB")).astype(np.int16)
    e, _ = ndimage.label(a.min(axis=2) > prog)
    brzeg = set(int(v) for v in np.concatenate([e[0], e[-1], e[:, 0], e[:, -1]]) if v)
    tlo = ndimage.binary_dilation(np.isin(e, list(brzeg)), iterations=2)
    b = a.astype(np.uint8).copy()
    b[tlo] = INK                                   # przy zmniejszaniu brzeg miesza się z konturem, nie z bielą
    al = Image.fromarray((~tlo).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.8))
    im = Image.fromarray(b).convert("RGBA")
    im.putalpha(al)
    return im, ~tlo


def skaluj(im, w, h):
    return im.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)


def tlo_okna():
    im, maska = wytnij(Image.open(TLO_ZR))
    ys, xs = np.where(maska)
    gx0, gx1, gy0, gy1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    szer = maska[:, gx0:gx1].sum(axis=1)
    gtop = int(np.argmax(szer > 0.97 * (gx1 - gx0)))            # pierwszy wiersz ramy (nad nim sam baner)
    s = (RAMA[2] - RAMA[0]) / (gx1 - gx0)                       # piksel generacji -> piksel makiety
    f = s * K
    wyc = skaluj(im.crop((gx0, gy0, gx1, gy1)), (gx1 - gx0) * f, (gy1 - gy0) * f)
    tw, th = round((TLO[2] - TLO[0]) * K), round((TLO[3] - TLO[1]) * K)
    plotno = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ox, oy = (RAMA[0] - TLO[0]) * K, (RAMA[1] - TLO[1]) * K - (gtop - gy0) * f
    plotno.alpha_composite(wyc, (round(ox), round(oy)))
    for i, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1):
        plotno.crop((cx * tw // 2, cy * th // 2, (cx + 1) * tw // 2, (cy + 1) * th // 2)).save(OUT / f"EqOkno{i}.png")
    # pomiary w pikselach makiety (ekran 1920 × 1080)
    proj = Image.new("RGBA", (1920, 1080), (255, 255, 255, 255))
    proj.alpha_composite(skaluj(plotno, tw / K, th / K), (TLO[0], TLO[1]))
    a = np.asarray(proj.convert("RGB")).astype(np.int16)
    al = np.asarray(skaluj(plotno, tw / K, th / K).getchannel("A"))
    wnetrze = np.zeros((1080, 1920), bool)
    wnetrze[TLO[1]:TLO[1] + al.shape[0], TLO[0]:TLO[0] + al.shape[1]] = al > 200
    e, n = ndimage.label((a.min(axis=2) > 243) & wnetrze)
    pola = sorted(((int(ndimage.sum(e == i)), i) for i in range(1, n + 1)), reverse=True)[:2]
    karty = []
    for _, i in pola:
        yy, xx = np.where(e == i)
        karty.append([int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1])
    karty.sort()
    karta_l, karta_p = karty
    # kafle statystyk: obwódki ciemniejsze od ramy okna
    obw = (a[..., 0] < 150) & (a[..., 2] < 222) & (a.max(axis=2) > 60)
    obw[:karta_l[3], :] = False
    obw[:, karta_l[2] + 20:] = False
    e, n = ndimage.label(ndimage.binary_closing(obw, iterations=2))
    kafle = []
    for sl in ndimage.find_objects(e):
        yy, xx = sl
        if xx.stop - xx.start > 100 and 30 < yy.stop - yy.start < 90:
            kafle.append([xx.start, yy.start, xx.stop, yy.stop])
    kafle.sort(key=lambda k: (round(k[1] / 30), k[0]))
    # nagłówek plecaka: największy niebiały kształt w prawej karcie
    x0, y0, x1, y1 = karta_p
    e, n = ndimage.label(a[y0 + 6:y1 - 6, x0 + 6:x1 - 6].min(axis=2) < 232)
    sl = max(ndimage.find_objects(e), key=lambda s: (s[0].stop - s[0].start) * (s[1].stop - s[1].start))
    naglowek = [sl[1].start + x0 + 6, sl[0].start + y0 + 6, sl[1].stop + x0 + 6, sl[0].stop + y0 + 6]
    zolte = (a[..., 0] > 215) & (a[..., 2] < 130) & (a[..., 1] > 150)
    yy, xx = np.where(zolte)
    baner = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]
    yy, xx = np.where(wnetrze)
    rama = [int(xx.min()), RAMA[1], int(xx.max()) + 1, int(yy.max()) + 1]
    return plotno, {"karta_l": karta_l, "karta_p": karta_p, "kafle_statystyk": kafle, "naglowek": naglowek, "baner": baner,
                    "rama": rama}


def komponenty(karta_p):
    im, maska = wytnij(Image.open(KOMP_ZR))
    e, n = ndimage.label(maska)
    szt = []
    for sl in ndimage.find_objects(e):
        yy, xx = sl
        if (yy.stop - yy.start) * (xx.stop - xx.start) > 40000:
            szt.append((xx.start, yy.start, xx.stop, yy.stop))
    szt.sort(key=lambda r: (r[1] > im.height * 0.45, r[0]))
    assert len(szt) == 7, szt
    wynik = {"zakladki": {}}
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    for kat, cy, (x0, y0, x1, y1) in zip(ZAKLADKI, ZAKLADKI_Y, szt[:4]):
        # lewa obwódka znika: zakładka wychodzi spod karty (aktywna) albo spod ramy okna (pozostałe)
        ym = (y0 + y1) // 2
        gr = int(np.argmax(a[ym, x0:x0 + 80].max(axis=1) > 90)) + 2
        z = im.crop((x0 + gr, y0, x1, y1))
        f = ZAKLADKA_H / (y1 - y0)
        z = skaluj(z, z.width * f * 2, ZAKLADKA_H * 2)
        al = np.asarray(z.getchannel("A")).copy()
        al[:, :2] = al[:, 2:3]
        z.putalpha(Image.fromarray(al))
        z.save(OUT / f"EqZakladka{kat}.png")
        x = karta_p[2] + 1
        wynik["zakladki"][kat] = [x, round(cy - ZAKLADKA_H / 2), round(z.width / 2), ZAKLADKA_H]
    for nazwa, (x0, y0, x1, y1) in zip(("StrzalkaL", "StrzalkaP", "Poziom"), szt[4:]):
        bok = 200 if nazwa != "Poziom" else 128
        skaluj(im.crop((x0, y0, x1, y1)), bok * (x1 - x0) / (y1 - y0), bok).save(OUT / f"Eq{nazwa}.png")
    return wynik


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plotno, dane = tlo_okna()
    dane.update(komponenty(dane["karta_p"]))
    dane.update({"panel": list(PANEL), "tlo": list(TLO), "k": K})
    (OUT / "eq_okno.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    nazwy = [f"EqOkno{i}" for i in range(1, 5)] + ["EqZakladka" + k for k in ZAKLADKI] + ["EqStrzalkaL", "EqStrzalkaP", "EqPoziom"]
    for nzw in nazwy:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", nzw, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyEq/{nzw}.png"], cwd=ROOT, capture_output=True)
    # arkusz kontrolny na kontrastowym tle (widać brzegi wycięcia)
    ark = Image.new("RGBA", (plotno.width + 40, plotno.height + 300), (120, 60, 110, 255))
    ark.alpha_composite(plotno, (20, 20))
    x = 30
    for nzw in nazwy[4:]:
        z = Image.open(OUT / f"{nzw}.png")
        ark.alpha_composite(z, (x, plotno.height + 40))
        x += z.width + 24
    ark.convert("RGB").resize((ark.width * 2 // 3, ark.height * 2 // 3), Image.LANCZOS).save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps(dane))


if __name__ == "__main__":
    main()
