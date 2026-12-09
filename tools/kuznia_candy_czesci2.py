#!/usr/bin/env python3
"""Druga partia części okien kuźni, ulepszania, koła ocen i enchantera (Candy Sky, 9.12.2026): elementy, które
wcześniej rysował kod — Paweł: „zamiast rysowanych wygeneruj sobie arkusz wedle referencji”. Referencje: makiety
22, 23, 24 i obrazek plakietek ocen od Pawła.

Wejście (assets/raw/, poza repozytorium):
  KuzniaKomponenty2/v1_1.png  arkusz 5504 × 3072: biała moneta (pomijana), złoty pierścień, biały pierścień (pasek
                              szansy na kole), złoty i blady pasek osi ocen, miętowa pigułka podpowiedzi, fioletowy
                              panel sceny enchantera, złota ramka zaznaczenia
  OcenyPlakietki/v1_1.png     arkusz 5504 × 3072: plakietki F, D, C, B, A, S, SS, SSS (dwa rzędy)

Wynik: assets/processed/CandyKuznia/*.png (Kuz*, Enc*, Ocena*) i kuznia2.json (wymiary, promienie pierścienia).

    python tools/kuznia_candy_czesci2.py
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
from indeks_sklep_candy_czesci import kawalki  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyKuznia"
RAW = ROOT / "assets/raw"
# promienie toru koła (ułamki boku KuzKolo, kuznia.json) — biały pierścień ma dokładnie tę proporcję
TOR = json.loads((OUT / "kuznia.json").read_text(encoding="utf-8"))["kolo"]


def dziura(c):
    """Biel zamknięta w środku elementu (otwór pierścienia, wnętrze ramki) -> przezroczysta."""
    a = np.asarray(c).copy()
    bialy = a[..., :3].min(axis=2) > 232
    e, _ = ndimage.label(bialy)
    h, w = bialy.shape
    nr = e[h // 2, w // 2]
    if nr:
        otw = ndimage.binary_dilation(e == nr, iterations=2)
        a[otw, 3] = 0
    return Image.fromarray(a, "RGBA")


def zapisz(c, nazwa, wys=None, szer=None):
    if wys:
        c = skaluj(c, wys * c.width / c.height, wys)
    elif szer:
        c = skaluj(c, szer, szer * c.height / c.width)
    c.save(OUT / f"{nazwa}.png")
    return [c.width, c.height]


def pierscien_toru(c):
    """Biały pierścień przeskalowany promieniowo tak, by jego szerokość odpowiadała torowi koła: wynik 1024 px,
    pierścień od promienia torWew/torZew × 512 do 512 (cieniowanie z oryginału zachowane)."""
    a = np.asarray(c).astype(np.float32)
    h, w = a.shape[:2]
    cy, cx = (h - 1) / 2, (w - 1) / 2
    # promienie oryginału: wzdłuż poziomej średnicy, gdzie alfa > 128
    rz = a[int(cy), :, 3] > 128
    xs = np.where(rz)[0]
    ro = cx - xs.min()
    srodek = np.where(rz[: int(cx)])[0]
    ri = cx - srodek.max()
    N = 1024
    Ro, Ri = N / 2, N / 2 * TOR["torWew"] / TOR["torZew"]
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    dx, dy = xx - (N - 1) / 2, yy - (N - 1) / 2
    r = np.hypot(dx, dy)
    t = (r - Ri) / (Ro - Ri)
    rs = ri + t * (ro - ri)
    with np.errstate(invalid="ignore", divide="ignore"):
        sx = cx + np.where(r > 0, dx / r, 0) * rs
        sy = cy + np.where(r > 0, dy / r, 0) * rs
    out = np.zeros((N, N, 4), np.float32)
    for k in range(4):
        out[..., k] = ndimage.map_coordinates(a[..., k], [sy, sx], order=1, mode="constant")
    out[(t < -0.01) | (t > 1.01), 3] = 0
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(OUT / "KuzPierscien.png")
    return [N, N]


def czesci():
    im, maska = wytnij(Image.open(RAW / "KuzniaKomponenty2/v1_1.png"))
    a = np.asarray(im).astype(np.int16)
    dane = {}
    for r in kawalki(im, maska, prog=60000):
        x0, y0, x1, y1 = r
        w, h = x1 - x0, y1 - y0
        sr = a[(y0 + y1) // 2, (x0 + x1) // 2, :3]
        brzeg = a[y0 + h // 2, x0 + int(w * 0.06), :3]          # kolor ścianki przy lewej krawędzi
        zolty = brzeg[0] > 200 and brzeg[2] < 120
        c = im.crop(r)
        if w / h > 4:
            n = "KuzPasekZloty" if zolty else "KuzPasekPusty"
            dane[n] = zapisz(c, n, wys=60)
        elif w / h > 2.2:
            dane["KuzInfo"] = zapisz(c, "KuzInfo", wys=120)
        elif sr[0] > 130 and sr[2] > 180 and sr[1] < 140:          # fiolet
            dane["EncFiolet"] = zapisz(c, "EncFiolet", szer=512)
        elif zolty:
            kat = maska[y0 + int(h * 0.1), x0 + int(w * 0.1)]       # róg ramki pełny, róg okręgu pusty
            n = "KuzZaznaczenie" if kat else "KuzZlotyPierscien"
            dane[n] = zapisz(dziura(c), n, szer=256)
        elif sr.min() > 248:                                        # biały środek = otwór
            dane["KuzPierscien"] = pierscien_toru(dziura(c))
    potrzebne = {"KuzPasekZloty", "KuzPasekPusty", "KuzInfo", "EncFiolet", "KuzZaznaczenie", "KuzZlotyPierscien", "KuzPierscien"}
    assert potrzebne <= set(dane), sorted(dane)
    return dane


OCENY = ["F", "D", "C", "B", "A", "S", "SS", "SSS"]


def oceny():
    im, maska = wytnij(Image.open(RAW / "OcenyPlakietki/v1_1.png"))
    r = kawalki(im, maska, prog=60000)
    assert len(r) == 8, r
    r.sort(key=lambda b: (round(b[1] / 400), b[0]))
    dane = {}
    for o, b in zip(OCENY, r):
        dane["Ocena" + o] = zapisz(im.crop(b), "Ocena" + o, wys=160)
    return dane


def enchanter():
    """Trzeci arkusz (EnchanterOkienka, referencje: makiety 30 i 31): monety tierów I/II/III, biała gwiazdka,
    biały pionowy pasek wiersza księgi (barwiony rzadkością), jasnoniebieska linia podziału i jasna karta informacji."""
    # ten arkusz ma jednolite fioletowe tło (nie białe): tło = kolor bliski rogu, połączony z krawędzią obrazu
    a = np.asarray(Image.open(RAW / "EnchanterOkienka/v1_1.png").convert("RGBA")).astype(np.int16)
    tlo_kol = np.median(a[:40, :40, :3].reshape(-1, 3), axis=0)
    blisko = np.abs(a[..., :3] - tlo_kol).sum(axis=2) < 60
    e, _ = ndimage.label(blisko)
    brzegi = set(np.unique(np.concatenate([e[0], e[-1], e[:, 0], e[:, -1]]))) - {0}
    tlo = np.isin(e, list(brzegi))
    tlo = ndimage.binary_dilation(tlo, iterations=3)                 # zdejmuje fioletową otoczkę z antyaliasingu
    a[tlo, 3] = 0
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    maska = ~tlo
    dane, monety = {}, []
    for r in kawalki(im, maska, prog=60000):
        x0, y0, x1, y1 = r
        w, h = x1 - x0, y1 - y0
        sr = a[(y0 + y1) // 2, (x0 + x1) // 2, :3]
        c = im.crop(r)
        if w / h > 12:
            dane["EncLinia"] = zapisz(c, "EncLinia", wys=24)
        elif w / h < 0.35:
            dane["EncPasek"] = zapisz(c, "EncPasek", szer=48)
        elif w / h > 1.4:
            dane["EncInfoKarta"] = zapisz(c, "EncInfoKarta", szer=512)
        elif sr[0] > 200 and sr[2] < 150:                            # złota moneta (środek złoty albo brąz cyfry)
            monety.append((x0, c))
        elif sr[0] > 90 and sr[2] < 90:                             # brązowa cyfra w środku monety
            monety.append((x0, c))
        else:
            dane["EncGwiazdka"] = zapisz(c, "EncGwiazdka", szer=128)
    monety.sort(key=lambda m: m[0])
    for i, (_, c) in enumerate(monety, 1):
        dane[f"EncTier{i}"] = zapisz(c, f"EncTier{i}", szer=128)
    potrzebne = {"EncLinia", "EncPasek", "EncInfoKarta", "EncGwiazdka", "EncTier1", "EncTier2", "EncTier3"}
    assert potrzebne <= set(dane), sorted(dane)
    return dane


def main():
    dane = {**czesci(), **oceny(), **enchanter()}
    (OUT / "kuznia2.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    for n in dane:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", n, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyKuznia/{n}.png"], cwd=ROOT, capture_output=True)
    ark = Image.new("RGBA", (2000, 700), (120, 60, 110, 255))
    x, y, rz = 20, 20, 0
    for n in dane:
        z = Image.open(OUT / f"{n}.png").convert("RGBA")
        z.thumbnail((300, 200), Image.LANCZOS)
        if x + z.width > 1980:
            x, y, rz = 20, y + rz + 20, 0
        ark.alpha_composite(z, (x, y))
        x += z.width + 20
        rz = max(rz, z.height)
    ark.convert("RGB").save(OUT / "_podglad_czesci2.jpg", quality=90)
    print(json.dumps(dane))


if __name__ == "__main__":
    main()
