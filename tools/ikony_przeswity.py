#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Białe prześwity w ikonach przedmiotów (Karol 19.12.2026, gra na telefonie: „niektóre bronie UI nie są dobrze
wycięte — mają przesmyki białego”).

Przyczyna: tło arkuszy (czysta biel) usuwano wypełnieniem od krawędzi obrazu (tools/process_image.py --bg flood i
podobne cięcia w skryptach ikon), więc biel ZAMKNIĘTA w konturze — między cięciwą a łęczyskiem, w kabłąku szabli,
w uchwycie łopaty, między butami, w środku pasa, w oczkach łańcucha — zostawała nieprzezroczysta. Do tego na brzegu
zostaje cienka jasna obwódka (półprzezroczysta biel po „defringe”).

    python -B tools/ikony_przeswity.py sprawdz [--json wynik.json] <plik.png> …   # wykaz podejrzanych obszarów
    python -B tools/ikony_przeswity.py napraw --do <folder> [--pomin stem[:x,y]] [--luzno stem] <plik.png> …
    python -B tools/ikony_przeswity.py plansza --do <folder> --wyj plansza.jpg <plik.png> …   # przed/po, ciemne i jasne tło
    python -B tools/ikony_przeswity.py podmien --rejestr <obrazy.json> [--sucho] <plik> …  # stary numer obrazu → nowy

Po naprawie pliki wgrywa tools/wgraj_obrazy.py (osobny rejestr w folderze --do); pole `zastepuje` wpisu rejestru
(numer i plik starej ikony) mówi, który numer w plikach gry podmienić — robi to `podmien` (tylko „rbxassetid://<stary>”).

Wykrywanie (obszar = spójny kawałek jasnych, nieprzezroczystych pikseli): bardzo jasny (średnio ≥ 238), szary bez
koloru (nasycenie ≤ 5), w większości czysta biel (≥ 60% pikseli ≥ 245), otoczony głównie czarnym konturem albo
przezroczystością (≤ 45% kolorowego sąsiedztwa). Tak wygląda tło arkusza; rysowane białe rzeczy (kości, kły, mleko,
gumowce) mają cieniowanie, odcień i kropki rastra, a odblaski graniczą z kolorem. Fałszywe trafienia wyklucza się
ręcznie (--pomin stem albo stem:x,y — punkt w obszarze, który zostaje).

Naprawa: obszar i 3 px wokół (tylko szare piksele, także ciemnoszare przejście do czarnego konturu) przechodzą
„kolor → przezroczystość” względem bieli (biel znika, szary brzeg robi się półprzezroczystą czernią i zlewa z
konturem); ta sama operacja na jasnych szarych pikselach
zewnętrznego brzegu usuwa jasną obwódkę. Plik wynikowy ma tę samą nazwę w folderze --do (oryginał zostaje).
Renderów z Blendera (assets/processed/IkonyPrzedmiotow/) to nie dotyczy — nie mają tła.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

K8 = np.ones((3, 3), bool)


def _kanaly(im):
    a = np.asarray(im.convert("RGBA")).astype(np.int32)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    mn = np.minimum(np.minimum(r, g), b)
    mx = np.maximum(np.maximum(r, g), b)
    luma = (299 * r + 587 * g + 114 * b) // 1000
    return a, al, mn, mx, luma


def obszary(im, luzno=False):
    """Zwraca (lista obszarów-kandydatów, mapa etykiet). Obszar: id, rozmiar, bbox, punkt, cechy.
    luzno=True: łagodniejsze progi dla ikon, w których tło wyszło lekko szare albo podbarwione (sprawdzone okiem)."""
    a, al, mn, mx, luma = _kanaly(im)
    h, w = al.shape
    s = max(h, w) / 512.0
    op = al >= 160
    jasne = op & (mn >= 205) & (mx - mn <= 30)
    ciemne = op & (luma < 80)
    lab, n = ndi.label(jasne, structure=K8)
    wynik = []
    if not n:
        return wynik, lab
    rozm = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    prog = max(8, int(20 * s * s))
    for i in np.nonzero(rozm >= prog)[0] + 1:
        c = lab == i
        ring = ndi.binary_dilation(c, K8, iterations=max(2, int(round(3 * s)))) & ~c
        nr = max(1, int(ring.sum()))
        f_ciem = (ring & ciemne).sum() / nr
        f_prz = (ring & (al < 160)).sum() / nr
        f_kol = 1 - f_ciem - f_prz - (ring & jasne).sum() / nr
        ys, xs = np.nonzero(c)
        k = len(ys) // 2
        o = {"id": int(i), "rozmiar": int(c.sum()), "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
             "punkt": [int(xs[k]), int(ys[k])], "f_ciemne": round(float(f_ciem), 3), "f_przezr": round(float(f_prz), 3),
             "f_kolor": round(float(f_kol), 3), "jasnosc": round(float(luma[c].mean()), 1),
             "nasycenie": round(float((mx - mn)[c].mean()), 1), "biale245": round(float((mn[c] >= 245).mean()), 3)}
        if luzno:
            o["tlo"] = (o["jasnosc"] >= 222 and o["nasycenie"] <= 12 and o["biale245"] >= 0.1 and o["f_kolor"] <= 0.5
                        and o["f_ciemne"] + o["f_przezr"] >= 0.5)
        else:
            o["tlo"] = (o["jasnosc"] >= 238 and o["nasycenie"] <= 5 and o["biale245"] >= 0.6 and o["f_kolor"] <= 0.45
                        and o["f_ciemne"] + o["f_przezr"] >= 0.55)
        wynik.append(o)
    return wynik, lab


def istotny(lista, im):
    """Czy ikona ma prześwit wart naprawy (co najmniej jeden obszar tła ≥ 50 px w skali 512)."""
    s = max(im.size) / 512.0
    return any(o["tlo"] and o["rozmiar"] >= 50 * s * s for o in lista)


def _kolor_do_przezr(a, maska):
    """„Kolor → przezroczystość” względem bieli na pikselach maski (tylko obniża alfę)."""
    rgb = a[..., :3].astype(np.float64)
    al = a[..., 3].astype(np.float64)
    mn = rgb.min(axis=2)
    alfa_c = (255.0 - mn) / 255.0
    nowa = a.copy()
    ac = np.clip(alfa_c, 1e-6, 1.0)[..., None]
    kol = np.clip((rgb - 255.0 * (1.0 - ac)) / ac, 0, 255)
    nowa[..., :3] = np.where(maska[..., None], kol.round().astype(np.int32), a[..., :3])
    nowa[..., 3] = np.where(maska, np.round(al * alfa_c).astype(np.int32), a[..., 3])
    nowa[..., 3] = np.where(nowa[..., 3] == 0, 0, nowa[..., 3])
    return nowa


def napraw_obraz(im, pomin_punkty=(), luzno=False):
    lista, lab = obszary(im, luzno)
    a, al, mn, mx, luma = _kanaly(im)
    h, w = al.shape
    s = max(h, w) / 512.0
    wybrane = []
    for o in lista:
        if not o["tlo"]:
            continue
        if any(lab[y, x] == o["id"] for x, y in pomin_punkty if 0 <= x < w and 0 <= y < h):
            continue
        wybrane.append(o)
    m = np.zeros(al.shape, bool)
    for o in wybrane:
        m |= lab == o["id"]
    szare = (mx - mn) <= 40
    # obszar tła + 3 px szarego przejścia do konturu (szary 60–200 między bielą a czernią inaczej zostaje jasną kreską)
    m2 = m | (ndi.binary_dilation(m, K8, iterations=max(2, int(round(3 * s)))) & szare & (mn >= 60))
    nowa = _kolor_do_przezr(a, m2)
    # jasna obwódka: zewnętrzny brzeg (piksele widoczne przy przezroczystych), jasne i szare
    przez = nowa[..., 3] < 40
    brzeg = ndi.binary_dilation(przez, K8, iterations=max(1, int(round(2 * s)))) & ~przez
    mnn = nowa[..., :3].min(axis=2)
    mxn = nowa[..., :3].max(axis=2)
    halo = brzeg & (mnn >= 100) & ((mxn - mnn) <= 40) & ~m2
    nowa = _kolor_do_przezr(nowa, halo)
    nowa[..., :3] = np.where((nowa[..., 3] == 0)[..., None], 0, nowa[..., :3])
    return Image.fromarray(nowa.astype(np.uint8), "RGBA"), wybrane, int(halo.sum())


def _pomin(lista):
    d = {}
    for p in lista or []:
        stem, _, pkt = p.partition(":")
        e = d.setdefault(stem, [])
        if pkt:
            x, y = pkt.split(",")
            e.append((int(x), int(y)))
        else:
            e.append(None)
    return d


def cmd_sprawdz(a):
    wynik = {}
    for p in a.pliki:
        im = Image.open(p)
        lista, _ = obszary(im)
        tlo = [o for o in lista if o["tlo"]]
        wynik[p] = {"istotny": istotny(lista, im), "tlo": tlo}
        if tlo:
            print("%s %-60s %s" % ("!!" if wynik[p]["istotny"] else "  ", p, [(o["rozmiar"], o["punkt"]) for o in tlo]))
    print("sprawdzonych: %d, z prześwitem do naprawy: %d" % (len(wynik), sum(v["istotny"] for v in wynik.values())))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


def cmd_napraw(a):
    pom = _pomin(a.pomin)
    os.makedirs(a.do, exist_ok=True)
    for p in a.pliki:
        stem = os.path.splitext(os.path.basename(p))[0]
        if None in pom.get(stem, []):
            print("  pomijam (ręcznie):", stem)
            continue
        im = Image.open(p).convert("RGBA")
        nowy, wybrane, halo = napraw_obraz(im, [x for x in pom.get(stem, []) if x], stem in (a.luzno or []))
        cel = os.path.join(a.do, stem + ".png")
        nowy.save(cel, optimize=True)
        print("  %-44s obszarów %2d (%6d px), obwódka %5d px -> %s" % (
            stem, len(wybrane), sum(o["rozmiar"] for o in wybrane), halo, cel.replace(os.sep, "/")))


def cmd_plansza(a):
    C = a.rozmiar
    kol = a.kolumny
    n = len(a.pliki)
    wier = (n + kol - 1) // kol
    W, H = kol * (4 * C + 40), wier * (C + 28)
    out = Image.new("RGB", (W, H), (16, 14, 24))
    dr = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    tla = [(34, 30, 52, 255), (34, 30, 52, 255), (236, 232, 224, 255), (236, 232, 224, 255)]
    for i, p in enumerate(a.pliki):
        stem = os.path.splitext(os.path.basename(p))[0]
        przed = Image.open(p).convert("RGBA")
        po = Image.open(os.path.join(a.do, stem + ".png")).convert("RGBA")
        x0 = (i % kol) * (4 * C + 40) + 8
        y0 = (i // kol) * (C + 28)
        for j, (obr, tlo) in enumerate(zip((przed, po, przed, po), tla)):
            t = Image.alpha_composite(Image.new("RGBA", obr.size, tlo), obr)
            t.thumbnail((C, C), Image.LANCZOS)
            out.paste(t.convert("RGB"), (x0 + j * (C + 4) + (C - t.size[0]) // 2, y0 + 2 + (C - t.size[1]) // 2))
        dr.text((x0, y0 + C + 7), "%d. %s   (przed | po | przed | po)" % (i + 1, stem), fill=(235, 235, 235), font=font)
    out.save(a.wyj, quality=90)
    print(a.wyj, out.size)


def cmd_podmien(a):
    import re
    with open(a.rejestr, encoding="utf-8") as f:
        ob = json.load(f).get("obrazy", {})
    pary = {e["zastepuje"]["obraz"]: e["obraz"] for e in ob.values() if e.get("obraz") and e.get("zastepuje")}
    print("par stary → nowy: %d" % len(pary))
    wzor = re.compile(r"rbxassetid://(\d+)(?!\d)")
    for p in a.pliki:
        with open(p, encoding="utf-8", newline="") as f:
            t = f.read()
        n = [0]

        def zamien(m):
            if m.group(1) in pary:
                n[0] += 1
                return "rbxassetid://" + pary[m.group(1)]
            return m.group(0)
        nowy = wzor.sub(zamien, t)
        print("  %-60s podmian: %d" % (p, n[0]))
        if n[0] and not a.sucho:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(nowy)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="co", required=True)
    s = sub.add_parser("sprawdz")
    s.add_argument("--json")
    s.add_argument("pliki", nargs="+")
    n = sub.add_parser("napraw")
    n.add_argument("--do", required=True)
    n.add_argument("--pomin", action="append")
    n.add_argument("--luzno", action="append", help="stem ikony z łagodniejszymi progami (tło lekko szare/podbarwione)")
    n.add_argument("pliki", nargs="+")
    p = sub.add_parser("plansza")
    p.add_argument("--do", required=True)
    p.add_argument("--wyj", required=True)
    p.add_argument("--rozmiar", type=int, default=200)
    p.add_argument("--kolumny", type=int, default=2)
    p.add_argument("pliki", nargs="+")
    z = sub.add_parser("podmien")
    z.add_argument("--rejestr", required=True)
    z.add_argument("--sucho", action="store_true")
    z.add_argument("pliki", nargs="+")
    a = ap.parse_args()
    {"sprawdz": cmd_sprawdz, "napraw": cmd_napraw, "plansza": cmd_plansza, "podmien": cmd_podmien}[a.co](a)


if __name__ == "__main__":
    main()
