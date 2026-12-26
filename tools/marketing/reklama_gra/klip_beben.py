# -*- coding: utf-8 -*-
"""Krótki film z gry „What does 0.5% look like…”: bęben kuźni, hełm Unique, jeden cios. Układ jak w nagraniach graczy:
tytuł na rozmytym pasku u góry, pod nim okno z grą, dół wolny na opis TikToka. Bez lektora, bez obrazów z generatora.

    BC_EDL=klip_beben python -B montaz_gra.py out.mp4          # obraz; --klatka jak w reklamie
    python -B klip_beben.py dzwiek [--muzyka]                  # ścieżka: same efekty (pod modny dźwięk z aplikacji) albo z naszą muzyką

Szanse na drabince to prawdziwe szanse kuźni (src/shared/KuzniaDane.luau, SZANSE_STALE). Wynik Unique jest w tym nagraniu
ustawiony próbą, dlatego tytuł pyta, jak wygląda 0,5%, a nie chwali się szczęściem.
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import montaz_gra as mg
import nakladki as n
from edl import CIEPLO, uj

MUZ = "--muzyka" in sys.argv or os.environ.get("BC_MUZYKA") == "1"
SCIEZKA = os.path.join(mg.M, "muzyka", "k1", "sciezka_muzyka.wav" if MUZ else "sciezka.wav")
KUZ, AW, WAL = "r2_kuznia_5", "r2_awans999_10", "r2_powrot_12"
TYTUL = "What does 0.5% look like..."
KS, WYN = mg.ev(KUZ, "kuznia_start"), mg.ev(KUZ, "kuznia_wynik")
START = KS + 20                                    # bęben już stoi w kadrze: pierwsza klatka od razu coś pokazuje
T = dict(ostatni=2.75, wynik=3.45)                 # po ostatnim uderzeniu młota kowal długo bierze zamach: ten kawałek leci szybciej
T["awans"] = round(T["wynik"] + 3.0, 3)
T["walka"] = T["awans"] + 1.4
_b, _c = mg.ev(WAL, "cios", 0, kto="wrog"), mg.ev(WAL, "cios", 0, kto="gracz")
_db = [t for t, naz, _ in mg.dziennik(WAL) if naz == "dobicie"]
T["blok"] = T["walka"] + 0.30
T["cios"] = T["blok"] + (_c - _b) / 1000.0
T["burza"] = T["cios"] + 0.45
T["piorun"] = T["burza"] + 0.78
T["rozpad"] = T["burza"] + 1.40
T["huk"] = T["rozpad"] + 0.92
T["petla"] = T["rozpad"] + 1.45
CZAS = round((T["petla"] + 0.48) * mg.KL) / mg.KL
OKNO_Y, OKNO_H = 300, 1260                         # okno z grą: poniżej tytułu, powyżej opisu TikToka
RZ = (("COMMON", "64%", (150, 156, 170)), ("RARE", "25%", (64, 140, 236)), ("EPIC", "8.5%", (168, 78, 232)), ("LEGENDARY", "2%", (240, 152, 22)), ("UNIQUE", "0.5%", (222, 52, 138)))


def _beben():
    """[(sekunda filmu, rzadkość)…] odczytane z barw okienka bębna w nagraniu."""
    p = os.path.join(mg.ROB, "beben_%s.json" % KUZ)
    return [(max(0.0, (KS + ms - START) / 1000.0), r) for ms, r in json.load(open(p)) if ms > -400]


BEBEN = _beben()


def lista():
    a = mg.ev(AW, "poziom") + 480
    t = T
    return [
        uj(0.0, t["wynik"], KUZ, [(0.0, START), (t["ostatni"], START + t["ostatni"] * 1000), (t["wynik"], WYN)], kolor=CIEPLO, kadr=[(0.0, .5, .5, 1.0), (t["wynik"], .5, .5, 1.0)], okno=430,
           ciosy=[((mg.ev(KUZ, "mlot", i) - START) / 1000.0, .22 + .05 * i) for i in range(7)]),
        uj(t["wynik"], t["awans"], KUZ, [(t["wynik"], WYN), (t["awans"], WYN + 3000)], kolor=CIEPLO, kadr=[(t["wynik"], .5, .5, 1.0), (t["awans"], .5, .47, 1.07)], okno=330, ciosy=[(t["wynik"], 1.3)]),
        uj(t["awans"], t["walka"], AW, [(t["awans"], a), (t["walka"], a + 1400)], kadr=[(t["awans"], .5, .5, 1.0), (t["walka"], .5, .5, 1.02)], okno=236, maks_ruch=11, gora=.30, ciosy=[(t["awans"], .6)]),
        uj(t["walka"], t["burza"], WAL, [(t["walka"], _b - 300), (t["blok"], _b), (t["cios"], _c), (t["burza"], _c + 450)], kadr=[(t["walka"], .5, .5, 1.0), (t["burza"], .5, .5, 1.03)], okno=330,
           ciosy=[(t["blok"], .5), (t["cios"], 1.4)]),
        uj(t["burza"], t["rozpad"], WAL, [(t["burza"], _db[0] + 416), (t["piorun"], _db[0] + 1521), (t["piorun"] + .14, _db[0] + 1724), (t["piorun"] + .32, _db[0] + 1816), (t["rozpad"], _db[0] + 1990)],
           kadr=[(t["burza"], .5, .5, 1.0), (t["rozpad"], .5, .5, 1.03)], okno=330, ciosy=[(t["piorun"], 1.8)]),
        uj(t["rozpad"], t["petla"], WAL, [(t["rozpad"], _db[1] + 1190), (t["huk"], _db[1] + 2110), (t["petla"], _db[1] + 2770)], kadr=[(t["rozpad"], .5, .5, 1.0), (t["petla"], .5, .5, 1.03)], okno=330,
           ciosy=[(t["huk"], .9)]),
        # koniec = chwila tuż przed pierwszą klatką, więc film zapętla się bez szwu
        uj(t["petla"], CZAS, KUZ, [(t["petla"], START - (CZAS - t["petla"]) * 1000), (CZAS, START)], kolor=CIEPLO, kadr=[(t["petla"], .5, .5, 1.0), (CZAS, .5, .5, 1.0)], okno=430),
    ]


UJECIA = lista()
BLYSKI = [(T["wynik"], .9, .24), (T["awans"], .5, .14), (T["cios"], .5, .10)]
_c1 = {}


def czc(px, gruba=True):
    k = (px, gruba)
    if k not in _c1:
        _c1[k] = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "seguibl.ttf" if gruba else "segoeuib.ttf"), px)
    return _c1[k]


def tytul(tekst, px):
    k = ("t", tekst, px)
    if k not in _c1:
        f = czc(px, False)
        im = Image.new("RGBA", (int(f.getlength(tekst)) + 60, int(px * 1.7)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((30, im.size[1] / 2), tekst, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255), anchor="lm")
        _c1[k] = im
    return _c1[k]


def szczebel(i, jasny):
    """Jedna pigułka drabinki szans (dwa razy większa, potem zmniejszona: gładkie brzegi)."""
    k = ("s", i, jasny)
    if k not in _c1:
        naz, sz, kol = RZ[i]
        w, h = 700, 128
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if jasny:
            d.rounded_rectangle((20, 20, 20 + w, 20 + h), 40, fill=kol + (255,), outline=(255, 255, 255, 255), width=9)
        else:
            d.rounded_rectangle((20, 20, 20 + w, 20 + h), 40, fill=tuple(int(v * .42 + 14) for v in kol) + (205,), outline=(12, 14, 34, 235), width=7)
        f = mg.czc(68)
        kt = (255, 255, 255, 255) if jasny else (228, 230, 240, 235)
        d.text((50, 20 + h / 2 + 5), naz, font=f, fill=kt, stroke_width=5, stroke_fill=(14, 14, 34, 255), anchor="lm")
        d.text((w - 6, 20 + h / 2 + 5), sz, font=f, fill=kt, stroke_width=5, stroke_fill=(14, 14, 34, 255), anchor="rm")
        _c1[k] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    return _c1[k]


def nakladki(m, k, t, u):
    a = np.asarray(k.convert("RGB"))
    y0 = u.get("okno", 330)
    okno = a[y0:y0 + OKNO_H]
    s = cv2.resize(a[y0 + 60:y0 + OKNO_H - 60], (54, 96), interpolation=cv2.INTER_AREA)
    tlo = cv2.resize(cv2.GaussianBlur(s, (0, 0), 5), (mg.SZ, mg.WY), interpolation=cv2.INTER_CUBIC)
    tlo = (tlo.astype(np.float32) * 0.62).astype(np.uint8)
    tlo[OKNO_Y:OKNO_Y + OKNO_H] = okno
    k.paste(Image.fromarray(tlo).convert("RGBA"))
    ti = tytul(TYTUL, 72)
    k.paste(ti, (540 - ti.size[0] // 2, 205 - ti.size[1] // 2), ti)
    # drabinka szans: świeci rzadkość, która właśnie mija środek bębna
    if t < T["wynik"] or t >= T["petla"] + .40:
        teraz = [r for q, r in BEBEN if q <= t + 1e-6] if t < T["wynik"] else []
        for i, (naz, _, _) in enumerate(RZ):
            j = bool(teraz) and teraz[-1] == naz
            sz = szczebel(i, j)
            sk = 1.0
            if j:
                q = max(q for q, r in BEBEN if q <= t + 1e-6)
                sk = 1 + .10 * math.exp(-(t - q) * 9) + (.03 * math.sin((t - q) * 11) if naz == "UNIQUE" and q > 1.5 else 0)
            m.wklej(k, sz, 18 + sz.size[0] / 2, OKNO_Y + 62 + i * 73, sk)
    if T["wynik"] + .06 <= t < T["awans"]:
        q = T["wynik"] + .06
        m.wklej(k, m.napis("0.5%", (255, 150, 250), 210, .10, gradient=(170, 90, 255)), 540, OKNO_Y + 150, (.4 + .6 * n.wsk(t, q, .26)) * (1 + .012 * math.sin((t - q) * 7)), n.wyj(t, T["awans"]))


def dzwiek():
    """Same efekty z chwil w nagraniu; muzyka tylko w drugiej wersji."""
    sys.path.insert(0, os.path.join(mg.REPO, "swiat", "serial_film"))
    E1, E2, E3, ET, MU = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "efekty/t1/", "muzyka/t1/"
    Z1, Z2, sub, s = "efekty/zap1/", "efekty/zap2/", E1 + "sub.wav", []
    gra = os.path.join(mg.REPO, "assets", "audio", "dzwieki") + os.sep

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    # bęben: stuk przy każdej zmianie, wyżej przy rzadszych; przy zatrzymaniu błysk
    ton = {"COMMON": -7, "RARE": -4, "EPIC": -1, "LEGENDARY": 3, "UNIQUE": 7}
    for q, r in BEBEN:
        if q < T["wynik"]:
            d(E3 + "p_pik.wav", q, -10 if r == "COMMON" else -7, ton=ton[r])
    staje = max(q for q, r in BEBEN if r == "UNIQUE")
    d(Z1 + "blysk.mp3", staje, -2, wyrownaj="szczyt", przed=0.08, czas=0.6, wyjscie=0.3)
    for i in range(7):
        q = (mg.ev(KUZ, "mlot", i) - START) / 1000.0
        d(ET + "kucie.mp3", q, -4 + .35 * i, wyrownaj="szczyt", przed=0.03, czas=0.6, wyjscie=0.3, ton=int(i / 3))
        d(sub, q, -13, wyrownaj="szczyt", przed=0.02, czas=0.4, wyjscie=0.25)
    w = T["wynik"]
    d(E1 + "narastanie.wav", w - 0.03, -8, wyrownaj="szczyt", przed=1.25, czas=1.3, wejscie=0.4, wyjscie=0.03)
    d(ET + "kucie.mp3", w, 1, wyrownaj="szczyt", przed=0.03, czas=0.9, wyjscie=0.4, ton=-2)
    d(Z1 + "rozblysk.mp3", w, 5, wyrownaj="szczyt", przed=0.10, czas=1.5, wyjscie=0.8)
    d(sub, w, 0, wyrownaj="szczyt", przed=0.03, czas=0.9, wyjscie=0.5)
    d(Z2 + "gra_awans.wav", w + 0.05, 0, wyrownaj="atak", czas=1.6, wyjscie=0.7, ton=5)
    d(E3 + "szing.mp3", w + 0.50, 1, wyrownaj="szczyt", przed=0.12, czas=1.0, wyjscie=0.6)
    d(ET + "prad.mp3", w + 1.2, -4, wyrownaj="atak", czas=1.4, wejscie=0.05, wyjscie=0.6)
    q = T["awans"]
    d(ET + "przemiana.mp3", q, 0, wyrownaj="szczyt", przed=0.35, czas=1.2, wyjscie=0.5)
    d(Z2 + "gra_awans.wav", q + 0.35, -1, wyrownaj="atak", ton=7, czas=1.1, wyjscie=0.4)
    d(sub, q, -4, wyrownaj="szczyt", przed=0.03)
    d(ET + "zamach.mp3", T["walka"] + .02, 2, wejscie=0.05, czas=0.5, wyjscie=0.1, wyrownaj="atak")
    d(gra + "sfx_blok_tarcza.wav", T["blok"], 2, wyrownaj="szczyt", przed=0.03)
    d(E3 + "bonk.mp3", T["blok"], -2, wyrownaj="szczyt", przed=0.03, czas=0.5, wyjscie=0.25)
    d(ET + "zamach.mp3", T["cios"] - .75, 7, wejscie=0.05, czas=0.9, wyjscie=0.2, wyrownaj="atak")
    d(Z1 + "gra_cios_krytyczny.wav", T["cios"], 5, wyrownaj="szczyt", przed=0.04)
    d(E3 + "szing.mp3", T["cios"] + 0.02, 3, wyrownaj="szczyt", przed=0.05, czas=0.9, wyjscie=0.5)
    d(sub, T["cios"], 1, wyrownaj="szczyt", przed=0.03)
    d(ET + "prad.mp3", T["burza"], -1, wyrownaj="atak", czas=0.8, wejscie=0.05, wyjscie=0.2)
    d(E1 + "narastanie.wav", T["piorun"] - 0.02, -9, wyrownaj="szczyt", przed=0.6, czas=0.65, wejscie=0.2, wyjscie=0.03)
    d(E1 + "grzmot_bliski.wav", T["piorun"], 4, wyrownaj="szczyt", przed=0.05, czas=0.95, wyjscie=0.6)
    d(E3 + "wystrzal.mp3", T["piorun"], 3, czas=1.0, wyjscie=0.4)
    d(sub, T["piorun"], 2, wyrownaj="szczyt", przed=0.03)
    d(Z2 + "upadek.mp3", T["huk"], 4, wyrownaj="szczyt", przed=0.6, czas=1.3, wejscie=0.1, wyjscie=0.5)
    d(E2 + "deska_pad.mp3", T["huk"] - 0.2, -2, wyrownaj="szczyt", przed=0.05, czas=0.8, wyjscie=0.4)
    d("efekty/miecz_swist.mp3", T["petla"] + .1, -9, wyrownaj="szczyt", przed=0.15, czas=0.4, wyjscie=0.15)
    if MUZ:
        d(MU + "moc.mp3", 0.0, -9, "muzyka", od=0.02, czas=w - .06, wejscie=0.002, wyjscie=0.03)
        d(MU + "moc.mp3", w, -4, "muzyka", od=8.02, czas=CZAS - w, wejscie=0.003, wyjscie=0.05)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u["od"] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("czas %.2f s" % CZAS, {k: round(v, 2) for k, v in T.items()})
    if "dzwiek" in sys.argv:
        os.makedirs(os.path.join(mg.M, "muzyka", "k1"), exist_ok=True)
        p = os.path.join(mg.M, "scenariusze", "k1_sciezka%s.json" % ("_muzyka" if MUZ else ""))
        with open(p, "w", encoding="utf-8") as f:
            json.dump(dzwiek(), f, ensure_ascii=False, indent=1)
        sys.exit(subprocess.run([sys.executable, "-B", os.path.join(mg.REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", os.path.relpath(SCIEZKA, mg.M).replace("\\", "/"),
                                 "--wykres", SCIEZKA[:-4] + ".png"]).returncode)
