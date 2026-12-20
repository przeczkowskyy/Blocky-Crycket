#!/usr/bin/env python3
"""Części okna opcji (D-312) wycięte z przyjętej makiety 47 (assets/makiety/candy-sky/47_okno_opcji.jpg; Paweł 20.12.2026:
„akceptuję makiety, możesz budować w studio”). Rama okna, pigułki i panele to części wspólne Candy (Shared.CandyKit) —
stąd pochodzą tylko małe ikony, których w zestawie nie było: guzik z zębatką, nutka, głośnik, bilet, pole wyboru,
miecz, pierścień, gałka suwaka. Wszystkie leżą na JEDNYM arkuszu (jedno wgranie), okno bierze je przez ImageRect.

Użycie: python tools/opcje_candy_czesci.py <makieta.png 2752 × 1536>
Wynik:  assets/processed/CandyOkna/OpcjeIkony.png (1024 × 512) + _podglad_opcje_ikony.jpg + wpis w okna.json („opcje”).
"""
import json
import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
WYN = ROOT / "assets/processed/CandyOkna"
# nazwa: (ramka w makiecie, rodzaj tła, bok komórki na arkuszu)
CZESCI = {
    "Zebatka": ((1780, 1240, 2030, 1490), "ciemne", 256),
    "Nuta": ((262, 492, 388, 608), "jasne", 192),
    "Glosnik": ((262, 602, 388, 718), "jasne", 192),
    "Bilet": ((1712, 1042, 1848, 1158), "jasne", 192),
    "Pole": ((272, 1172, 350, 1258), "jasne", 192),
    "Miecz": ((352, 1162, 448, 1268), "jasne", 192),
    "Pierscien": ((878, 1174, 958, 1268), "jasne", 192),
    "Galka": ((972, 494, 1066, 598), "kolo", 192),
}
TOL = {"jasne": 26, "ciemne": 30}


def tlo_zalane(c, tol):
    """Maska tła: piksele podobne do rogu, osiągalne od brzegu (wnętrza obwiedzionych kształtów zostają)."""
    w, h = c.size
    px = c.load()
    wzor = max((px[1, 1], px[w - 2, 1], px[1, h - 2], px[w - 2, h - 2]), key=sum) if tol == TOL["jasne"] else px[1, 1]
    maska = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        q.append((x, 0)), q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)), q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or maska[y][x]:
            continue
        p = px[x, y]
        if max(abs(p[0] - wzor[0]), abs(p[1] - wzor[1]), abs(p[2] - wzor[2])) > tol:
            continue
        maska[y][x] = True
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    return maska


def wytnij(im, ramka, rodzaj):
    c = im.crop(ramka).convert("RGB")
    k = 4                                                    # powiększenie przed maską: gładka krawędź
    c = c.resize((c.width * k, c.height * k), Image.LANCZOS)
    w, h = c.size
    a = Image.new("L", (w, h), 255)
    if rodzaj == "kolo":                                     # gałka suwaka: koło z ciemnym obrysem, pod nią tor suwaka
        px = c.load()
        cx, cy = w // 2, h // 2
        ciemne = lambda p: p[0] + p[1] + p[2] < 150
        # obrys gałki: najwyższy i najniższy ciemny piksel na osi (pod gałką jest szary cień, po bokach tor suwaka)
        gora = min(y for y in range(h) if ciemne(px[cx, y]))
        dol = max(y for y in range(h) if ciemne(px[cx, y]))
        xs = [x for x in range(w) if ciemne(px[x, gora + 6])]
        cx, cy, r = (min(xs) + max(xs)) // 2, (gora + dol) // 2, (dol - gora) // 2 + 2
        ap = a.load()
        for y in range(h):
            for x in range(w):
                if (x - cx) ** 2 + (y - cy) ** 2 > (r + 1) ** 2:
                    ap[x, y] = 0
    else:
        m = tlo_zalane(c, TOL[rodzaj])
        ap = a.load()
        for y in range(h):
            for x in range(w):
                if m[y][x]:
                    ap[x, y] = 0
    a = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.6))   # zjada jasną obwódkę tła
    c = c.convert("RGBA")
    c.putalpha(a)
    return c.crop(c.getbbox())


def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    assert im.size == (2752, 1536), im.size
    arkusz = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
    opis, x, y, wiersz = {}, 8, 8, 0
    for nazwa, (ramka, rodzaj, bok) in CZESCI.items():
        c = wytnij(im, ramka, rodzaj)
        s = (bok - 16) / max(c.size)
        c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.LANCZOS)
        if x + c.width + 8 > 1024:
            x, y, wiersz = 8, y + wiersz + 16, 0
        arkusz.alpha_composite(c, (x, y))
        opis[nazwa] = [x, y, c.width, c.height]
        x += c.width + 16
        wiersz = max(wiersz, c.height)
    arkusz.save(WYN / "OpcjeIkony.png")
    pod = Image.new("RGB", arkusz.size, (120, 60, 110))
    pod.paste(arkusz, (0, 0), arkusz)
    pod.save(WYN / "_podglad_opcje_ikony.jpg", quality=90)
    p = WYN / "okna.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["opcje"] = {"arkusz": "OpcjeIkony.png", "rozmiar": list(arkusz.size), "czesci": opis,
                  "zrodlo": "makieta 47 (assets/makiety/candy-sky/47_okno_opcji.jpg)"}
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for n, o in opis.items():
        print("%-10s %s" % (n, o))


if __name__ == "__main__":
    main()
