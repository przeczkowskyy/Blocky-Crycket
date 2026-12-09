#!/usr/bin/env python3
"""Części okien Index (makiety 08–09, D-257) i sklepu za Robuxy (makieta 11, D-260) w stylu Candy Sky, wygenerowane
w Higgsfield według makiet (metoda Pawła z 2026-12-09: makieta jako wzór, części generowane, w grze składane z żywymi
napisami), oraz nowe ikony heksów Dive Strike i Agility (D-256).

Wejście (assets/raw/, poza repozytorium):
  CandyOknoTlo/v1_1.png       puste okno 5504 × 3072 na białym tle: rama, pusty żółty baner, białe wnętrze
                              (to samo okno w Index i w sklepie — na makietach 08, 09 i 11 rama jest wspólna)
  IndeksKomponenty/v1_1.png   arkusz 2752 × 1536: 4 zakładki krain, pasek postępu, plakietka rzadkości, panel zestawu
                              (zwykły i złoty), slot przedmiotu, slot „?”, mały kafel
  SklepKomponenty/v1_1.png    arkusz 2752 × 1536: 3 pigułki sekcji, fioletowa pigułka, karta produktu, ramka ikony,
                              zielony guzik ceny, 3 naklejki, znaczek Robux, licznik z „+”, Diament, handlarz w kapturze
  DrzewkoIkonyV2/v1_1.png     Dive Strike (lewa połowa) i Agility (prawa)

Wynik: assets/processed/CandyOkna/*.png i okna.json (wymiary w pikselach makiety 1920 × 1080 i obrazów części);
ikony heksów nadpisują assets/processed/DrzewkoHeksy/HexDiveStrike.png i HexAgility.png (stare w _przed_obrysem/).

    python tools/indeks_sklep_candy_czesci.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eq_candy_okno import skaluj, wytnij  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyOkna"
RAW = ROOT / "assets/raw"
HEKSY = ROOT / "assets/processed/DrzewkoHeksy"
K = 1.15
PIGULKA_H = 120


def kawalki(im, maska, prog=3000):
    e, _ = ndimage.label(maska)
    w = []
    for sl in ndimage.find_objects(e):
        yy, xx = sl
        if (yy.stop - yy.start) * (xx.stop - xx.start) > prog:
            w.append((xx.start, yy.start, xx.stop, yy.stop))
    w.sort(key=lambda r: (round(r[1] / 150), r[0]))
    return w


def zapisz(im, r, nazwa, wys=None, szer=None):
    x0, y0, x1, y1 = r
    c = im.crop((x0, y0, x1, y1))
    if wys:
        c = skaluj(c, wys * c.width / c.height, wys)
    elif szer:
        c = skaluj(c, szer, szer * c.height / c.width)
    c.save(OUT / f"{nazwa}.png")
    return c


def wyczysc_wnetrze(c: Image.Image, ramka: float) -> Image.Image:
    """Panel zestawu: generator zostawił w środku blade duchy ikon — wnętrze (bez obwódki) zalewa się medianą
    koloru wiersza, więc zostaje gładki panel z tym samym delikatnym cieniowaniem góra–dół."""
    a = np.asarray(c).copy()
    h, w = a.shape[:2]
    m = int(round(min(h, w) * ramka))
    srodek = a[m:h - m, m:w - m, :3]
    med = np.median(srodek.reshape(srodek.shape[0], -1, 3), axis=1)
    a[m:h - m, m:w - m, :3] = med[:, None, :].astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def na_bialo(c: Image.Image) -> Image.Image:
    """Szara plakietka -> jasna (do barwienia ImageColor3 w grze): jasność rozciągnięta tak, by lico było prawie białe,
    ciemny obrys zostaje ciemny."""
    a = np.asarray(c).astype(np.float32)
    l = a[..., :3].mean(axis=2)
    lico = np.percentile(l[a[..., 3] > 200], 70)
    k = np.clip(l / max(lico, 1), 0, 1.15)
    rgb = np.clip(k * 245, 0, 255)
    a[..., 0] = a[..., 1] = a[..., 2] = rgb
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def plyta():
    im, maska = wytnij(Image.open(RAW / "CandyOknoTlo/v1_1.png"))
    s = 1920 / im.width
    ys, xs = np.where(maska)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    panel = [round(x0 * s), round(y0 * s), round(x1 * s), round(y1 * s)]
    pw, ph = panel[2] - panel[0], panel[3] - panel[1]
    plotno = skaluj(im.crop((x0, y0, x1, y1)), pw * K, ph * K)
    tw, th = plotno.size
    for i, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1):
        kafel = plotno.crop((cx * tw // 2, cy * th // 2, (cx + 1) * tw // 2, (cy + 1) * th // 2))
        assert max(kafel.size) <= 1024, kafel.size
        kafel.save(OUT / f"OknoPlyta{i}.png")
    a = np.asarray(skaluj(im, 1920, 1080).convert("RGB")).astype(np.int16)
    al = np.asarray(skaluj(im, 1920, 1080).getchannel("A")) > 200
    zolte = (a[..., 0] > 215) & (a[..., 1] > 150) & (a[..., 2] < 130) & al
    yy, xx = np.where(zolte)
    baner = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]
    # wnętrze: największa jasna plama poniżej baneru (w środku cienkiej niebieskiej linii)
    biale = (a.min(axis=2) > 236) & al
    biale[:baner[3] + 4] = False
    e, n = ndimage.label(biale)
    rozm = ndimage.sum(biale, e, range(1, n + 1))
    yy, xx = np.where(e == int(np.argmax(rozm)) + 1)
    wnetrze = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]
    return {"panel": panel, "baner": baner, "wnetrze": wnetrze, "k": K}


def indeks():
    im, maska = wytnij(Image.open(RAW / "IndeksKomponenty/v1_1.png"))
    r = kawalki(im, maska)
    assert len(r) == 12, r
    for nazwa, x in zip(("IdxKrainaZielona", "IdxKrainaTurkusowa", "IdxKrainaPomaranczowa", "IdxKrainaFioletowa"), r[0:4]):
        zapisz(im, x, nazwa, wys=PIGULKA_H)
    zapisz(im, r[4], "IdxPasek", wys=PIGULKA_H)
    pl = zapisz(im, r[6], "IdxPlakietka", wys=PIGULKA_H)
    na_bialo(pl).save(OUT / "IdxPlakietka.png")
    dane = {}
    for nazwa, x in (("IdxPanel", r[7]), ("IdxPanelZloty", r[8])):
        c = im.crop(x)
        c = skaluj(c, 640, 640 * c.height / c.width)
        wyczysc_wnetrze(c, 0.06).save(OUT / f"{nazwa}.png")
        dane[nazwa] = [c.width, c.height]
    for nazwa, x in (("IdxSlot", r[9]), ("IdxSlotPusty", r[10]), ("IdxKafel", r[11])):
        zapisz(im, x, nazwa, szer=256)
    return dane


def sklep():
    im, maska = wytnij(Image.open(RAW / "SklepKomponenty/v1_1.png"))
    r = kawalki(im, maska)
    assert len(r) == 14, r
    for nazwa, x in zip(("SklSekcjaPomaranczowa", "SklSekcjaFioletowa", "SklSekcjaNiebieska", "SklPssst"), r[0:4]):
        zapisz(im, x, nazwa, wys=PIGULKA_H)
    dane = {}
    c = im.crop(r[4])
    c = skaluj(c, 640, 640 * c.height / c.width)
    c.save(OUT / "SklKarta.png")
    dane["SklKarta"] = [c.width, c.height]
    zapisz(im, r[5], "SklRamkaIkony", szer=256)
    zapisz(im, r[6], "SklKup", wys=PIGULKA_H)
    zapisz(im, r[7], "SklNaklejka", wys=PIGULKA_H)
    zapisz(im, r[10], "SklRobux", szer=128)
    zapisz(im, r[11], "SklLicznik", wys=PIGULKA_H)
    zapisz(im, r[12], "SklDiament", szer=128)
    # handlarz: generator dorysował krawędź muru pod kapturem — cięcie tuż nad nią
    x0, y0, x1, y1 = r[13]
    a = np.asarray(im.crop(r[13]))
    ciemne = (a[..., 3] > 128) & (a[..., :3].max(axis=2) < 90)
    wiersze = ciemne.mean(axis=1)
    linia = int(np.argmax(wiersze > 0.85)) if (wiersze > 0.85).any() else a.shape[0]
    h = im.crop((x0, y0, x1, y0 + max(1, linia - 8)))
    bb = h.getbbox()
    h = h.crop(bb)
    skaluj(h, 400, 400 * h.height / h.width).save(OUT / "SklHandlarz.png")
    return dane


def ikony():
    im, maska = wytnij(Image.open(RAW / "DrzewkoIkonyV2/v1_1.png"))
    kopia = HEKSY / "_przed_obrysem"
    kopia.mkdir(exist_ok=True)
    pol = im.width // 2
    for nazwa, (a, b) in (("HexDiveStrike", (0, pol)), ("HexAgility", (pol, im.width))):
        m = maska.copy()
        m[:, :a] = False
        m[:, b:] = False
        ys, xs = np.where(m)
        c = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
        bok = int(max(c.size) * 1.06)
        kw = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
        kw.alpha_composite(c, ((bok - c.width) // 2, (bok - c.height) // 2))
        if not (kopia / f"{nazwa}.png").exists():
            shutil.copy2(HEKSY / f"{nazwa}.png", kopia / f"{nazwa}.png")
        kw.resize((512, 512), Image.LANCZOS).save(HEKSY / f"{nazwa}.png")


NAZWY = ([f"OknoPlyta{i}" for i in range(1, 5)]
         + ["IdxKrainaZielona", "IdxKrainaTurkusowa", "IdxKrainaPomaranczowa", "IdxKrainaFioletowa", "IdxPasek",
            "IdxPlakietka", "IdxPanel", "IdxPanelZloty", "IdxSlot", "IdxSlotPusty", "IdxKafel"]
         + ["SklSekcjaPomaranczowa", "SklSekcjaFioletowa", "SklSekcjaNiebieska", "SklPssst", "SklKarta", "SklRamkaIkony",
            "SklKup", "SklNaklejka", "SklRobux", "SklLicznik", "SklDiament", "SklHandlarz"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dane = {"okno": plyta()}
    dane["obrazy"] = {**indeks(), **sklep()}
    for n in NAZWY:
        dane["obrazy"].setdefault(n, list(Image.open(OUT / f"{n}.png").size))
    ikony()
    (OUT / "okna.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    for n in NAZWY:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", n, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyOkna/{n}.png"], cwd=ROOT, capture_output=True)
    for n in ("HexDiveStrike", "HexAgility", "HexPowerSlash", "HexManaFlow", "HexIceBolt"):
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", n, "status=awaiting_approval",
                        f"processed=assets/processed/DrzewkoHeksy/{n}.png"], cwd=ROOT, capture_output=True)
    # arkusz kontrolny części
    ark = Image.new("RGBA", (2000, 900), (120, 60, 110, 255))
    x, y, rz = 20, 20, 0
    for n in NAZWY[4:]:
        z = Image.open(OUT / f"{n}.png").convert("RGBA")
        z.thumbnail((300, 160), Image.LANCZOS)
        if x + z.width > 1980:
            x, y, rz = 20, y + rz + 20, 0
        ark.alpha_composite(z, (x, y))
        x += z.width + 20
        rz = max(rz, z.height)
    ark.convert("RGB").save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps(dane["okno"]))


if __name__ == "__main__":
    main()
