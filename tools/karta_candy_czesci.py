#!/usr/bin/env python3
"""Części karty przedmiotu i menu kołowego Candy Sky wygenerowane w Higgsfield według przyjętych makiet 03 i 04
(metoda Pawła z 2026-12-09: makieta jako wzór, części generowane, w grze składane z żywymi napisami).

Wejście (assets/raw/, poza repozytorium):
  KartaKomponenty/v1_1.png   arkusz 2752 × 1536 na białym tle: pusta karta (fioletowy nagłówek, białe wnętrze),
                             pusty pierścień z dwiema podziałkami, rybka, czerwony X, pusta plakietka oceny

Wynik (assets/processed/CandyKarta/):
  CandyKartaRama.png       karta z BIAŁYM nagłówkiem, do rozciągania w pionie (Slice): środek to pas między nagłówkiem
                           a dolną wargą; z ciemniejszego pasa ramy wycięte są powtarzalne wiersze, żeby dolny brzeg
                           był niski i karta mogła być krótka
  CandyKartaNaglowek.png   biały kształt nagłówka (barwiony w grze kolorem rzadkości przez ImageColor3)
  CandyKartaOcena.png      plakietka oceny rozjaśniona do bieli (barwiona kolorem oceny)
  CandyMenuPierscien.png   pierścień menu kołowego (otwór przezroczysty), CandyMenuRybka.png, CandyMenuAnuluj.png
  karta.json               wymiary: wysokości brzegów Slice, prostokąt nagłówka, promienie pierścienia
  _podglad_czesci.jpg      arkusz kontrolny na kontrastowym tle

    python tools/karta_candy_czesci.py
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
OUT = ROOT / "assets/processed/CandyKarta"
ZR = ROOT / "assets/raw/KartaKomponenty/v1_1.png"
SZER = 512                 # szerokość obrazu karty (na ekranie 1080p karta ma ok. 250 px)
NAZWY = ["CandyKartaRama", "CandyKartaNaglowek", "CandyKartaOcena", "CandyMenuPierscien", "CandyMenuRybka", "CandyMenuAnuluj"]


def sztuki(maska):
    e, _ = ndimage.label(maska)
    szt = []
    for sl in ndimage.find_objects(e):
        yy, xx = sl
        if (yy.stop - yy.start) * (xx.stop - xx.start) > 20000:
            szt.append((xx.start, yy.start, xx.stop, yy.stop))
    szt.sort()
    assert len(szt) == 5, szt
    karta, pierscien = szt[0], szt[1]
    rybka, anuluj, ocena = sorted(szt[2:], key=lambda r: r[1])
    return karta, pierscien, rybka, anuluj, ocena


def karta(im, r):
    k = im.crop(r)
    a = np.asarray(k).astype(np.float32)
    rgb = a[..., :3]
    h, w = rgb.shape[:2]
    xm = w // 2
    # fiolet nagłówka: piksele kolumny środkowej z przewagą czerwieni i błękitu nad zielenią
    kol = rgb[:, xm]
    fiol = (kol[:, 0] - kol[:, 1] > 40) & (kol[:, 2] - kol[:, 1] > 80)
    ys = np.where(fiol)[0]
    n0, n1 = int(ys.min()), int(ys.max()) + 1
    P = np.median(rgb[n0 + 20:n1 - 20, xm - 100:xm + 100].reshape(-1, 3), axis=0)
    O = np.median(rgb[n1 + 6:n1 + 12, xm - 100:xm + 100].reshape(-1, 3), axis=0)     # linia pod nagłówkiem
    # pokrycie fioletem: rzut na odcinek obwódka–fiolet, tylko blisko tego odcinka i przy fioletowym rdzeniu
    d = P - O
    rz = ((rgb - O) @ d) / float(d @ d)
    reszta = np.linalg.norm(rgb - O - rz[..., None] * d, axis=2)
    rdzen = np.linalg.norm(rgb - P, axis=2) < 40
    okolica = ndimage.binary_dilation(rdzen, iterations=5)
    okolica[n1 + 14:] = False
    pokr = np.where(okolica & (reszta < 48), np.clip(rz, 0, 1), 0.0)
    pokr[rdzen] = 1.0
    baza = np.clip(rgb + pokr[..., None] * (255.0 - P), 0, 255)
    rama = np.dstack([baza, a[..., 3]]).astype(np.uint8)
    maska = np.zeros((h, w, 4), np.uint8)
    maska[..., :3] = 255
    maska[..., 3] = (pokr * a[..., 3]).astype(np.uint8)
    # pionowa budowa: koniec linii pod nagłówkiem, skok ramy na ciemniejszy pas, początek dolnych rogów wnętrza
    lin = np.where((np.abs(kol - O).sum(axis=1) < 60) & (np.arange(h) > n1) & (np.arange(h) < n1 + 40))[0]
    gora = int(lin.max()) + 8                                   # koniec górnego brzegu (pod linią nagłówka)
    pas = rgb[:, int(w * 0.035)]
    skok = int(np.argmax(pas[gora + 4:h - 100, 0] - pas[gora:h - 104, 0] < -25)) + gora + 4   # jaśniejsza rama -> ciemniejszy pas
    biel = (rgb.min(axis=2) > 243)
    szer_bieli = biel[:, w // 4:3 * w // 4].sum(axis=1)
    dol_bieli = int(np.where(szer_bieli > 0.9 * (w // 2))[0].max())        # ostatni wiersz białego wnętrza
    rog = dol_bieli - 70                                                   # nad dolnymi rogami wnętrza
    # wycinamy powtarzalne wiersze ciemniejszego pasa (skok+24 .. rog), żeby dolny brzeg był niski
    c0, c1 = skok + 24, rog
    assert c1 - c0 > 60, (c0, c1)
    wiersze = np.r_[0:c0, c1:h]
    rama, maska = rama[wiersze], maska[wiersze]
    f = SZER / w
    nh = round(rama.shape[0] * f)
    rama_im = Image.fromarray(rama, "RGBA").resize((SZER, nh), Image.LANCZOS)
    maska_im = Image.fromarray(maska, "RGBA").resize((SZER, nh), Image.LANCZOS)
    al = np.asarray(maska_im.getchannel("A"))
    yy, xx = np.where(al > 8)
    nx0, ny0, nx1, ny1 = max(0, int(xx.min()) - 2), max(0, int(yy.min()) - 2), int(xx.max()) + 3, int(yy.max()) + 3
    rama_im.save(OUT / "CandyKartaRama.png")
    maska_im.crop((nx0, ny0, nx1, ny1)).save(OUT / "CandyKartaNaglowek.png")
    wnetrze_x = np.where(biel[(gora + skok) // 2])[0]
    return {
        "obraz": [SZER, nh],
        "slice_gora": round(gora * f) + 1,                      # wiersze górnego brzegu (rama, nagłówek, linia)
        "slice_dol": nh - round((skok - 20) * f),               # wiersze dolnego brzegu (skok ramy, rogi, warga)
        "naglowek": [nx0, ny0, nx1 - nx0, ny1 - ny0],
        "fiolet": [round(n0 * f, 1), round(n1 * f, 1)],
        "wnetrze_x": [round(int(wnetrze_x.min()) * f, 1), round((int(wnetrze_x.max()) + 1) * f, 1)],
        "dol_wnetrza_od_dolu": round((h - dol_bieli) * f, 1),
        "kolor_naglowka_makiety": [int(v) for v in P],
    }


def pierscien(im, r):
    p = im.crop(r)
    a = np.asarray(p).copy()
    h, w = a.shape[:2]
    e, _ = ndimage.label(a[..., :3].min(axis=2) > 236)
    otwor = e == e[h // 2, w // 2]
    assert otwor.sum() > 0.1 * h * w / 4
    yy, xx = np.where(otwor)
    r_otw = ((xx.max() - xx.min() + 1) / w + (yy.max() - yy.min() + 1) / h) / 4
    otwor = ndimage.binary_dilation(otwor, iterations=2)
    al = Image.fromarray(np.where(otwor, 0, a[..., 3]).astype(np.uint8))
    a[otwor, :3] = (16, 14, 20)
    out = Image.fromarray(a, "RGBA")
    out.putalpha(al)
    out.resize((512, 512), Image.LANCZOS).save(OUT / "CandyMenuPierscien.png")
    # grubość obwódki otworu: do pierwszego jasnego piksela pasa na lewo od otworu
    wiersz = np.asarray(p.convert("RGB")).astype(int)[h // 2 - 70]
    x = int(xx.min())
    while x > 0 and wiersz[x - 1].max() < 235:
        x -= 1
    return {"r_otworu": round(float(r_otw), 4), "r_pasa_wewn": round((w / 2 - x) / w, 4)}


def ocena(im, r):
    o = np.asarray(im.crop(r)).astype(np.float32)
    lum = o[..., :3].mean(axis=2)
    h, w = lum.shape
    twarz = float(np.median(lum[int(h * 0.25):int(h * 0.5), int(w * 0.3):int(w * 0.7)]))
    szary = np.clip(lum * (250.0 / twarz), 0, 255)
    out = np.dstack([szary, szary, szary, o[..., 3]]).astype(np.uint8)
    Image.fromarray(out, "RGBA").resize((128, 128), Image.LANCZOS).save(OUT / "CandyKartaOcena.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    im, maska = wytnij(Image.open(ZR))
    r_karta, r_pier, r_ryb, r_x, r_ocena = sztuki(maska)
    dane = {"karta": karta(im, r_karta), "pierscien": pierscien(im, r_pier)}
    ocena(im, r_ocena)
    for nazwa, (x0, y0, x1, y1) in (("CandyMenuRybka", r_ryb), ("CandyMenuAnuluj", r_x)):
        bok = 256
        f = bok / max(x1 - x0, y1 - y0)
        skaluj(im.crop((x0, y0, x1, y1)), (x1 - x0) * f, (y1 - y0) * f).save(OUT / f"{nazwa}.png")
    (OUT / "karta.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    for nzw in NAZWY:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", nzw, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyKarta/{nzw}.png"], cwd=ROOT, capture_output=True)
    ark = Image.new("RGBA", (1500, 660), (120, 60, 110, 255))
    x = 20
    for nzw in NAZWY:
        z = Image.open(OUT / f"{nzw}.png").convert("RGBA")
        if z.height > 600:
            z = z.resize((round(z.width * 600 / z.height), 600), Image.LANCZOS)
        ark.alpha_composite(z, (x, 20))
        x += z.width + 20
    ark.convert("RGB").save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps(dane))


if __name__ == "__main__":
    main()
