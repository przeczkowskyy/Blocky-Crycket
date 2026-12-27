# -*- coding: utf-8 -*-
"""Krótki film z gry „What is inside this egg…”: Leśne Jajko drży, a u góry pięć cieni petów z prawdziwymi szansami. Kolejne odpadają,
zostaje 2%, jajko pęka. Układ jak w klip_beben.py: tytuł na rozmytym pasku, okno z grą, dół wolny na opis. Bez lektora, bez generatora.

    BC_EDL=klip_jajko python -B montaz_gra.py out.mp4          # obraz; --klatka jak w reklamie
    python -B klip_jajko.py dzwiek [--muzyka]                  # ścieżka: same efekty (pod modny dźwięk z aplikacji) albo z naszą muzyką

Szanse są z gry (swiat/pety_proba/zrodla/DanePetow.luau, jajko_lesne). Wynik był ustawiony próbą, dlatego tytuł pyta, a nie chwali się szczęściem.
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

import montaz_gra as mg
import nakladki as n
from edl import uj
from klip_beben import OKNO_H, OKNO_Y, tytul

MUZ = "--muzyka" in sys.argv or os.environ.get("BC_MUZYKA") == "1"
SCIEZKA = os.path.join(mg.M, "muzyka", "k3", "sciezka_muzyka.wav" if MUZ else "sciezka.wav")
TYTUL = "What is inside this egg..."
JAJ = "r2_jajko_3"
_p = mg.ev(JAJ, "pekniecie")
START = _p - 4600                                   # jajko stoi już w kadrze
T = dict(peka=4.60, odpada=(1.20, 2.00, 2.80, 3.70), drzy=(0.50, 1.60, 2.80))      # drżenie w nagraniu nasila się w −4,1, −3,0 i −1,8 s
T["wyskok"] = T["peka"] + 0.3585                     # tu wycinamy drugi biały błysk gry; chwila między klatkami, żeby żadna w niego nie trafiła
T["petla"] = T["wyskok"] + 0.001 + (3760 - 746) / 1000.0
CZAS = round((T["petla"] + 0.50) * mg.KL) / mg.KL
PETY = (("zoledziak", "50%", (184, 194, 204)), ("mchowy_slimak", "25%", (107, 214, 107)), ("lisciolis", "15%", (79, 179, 255)), ("swietlikowka", "8%", (194, 123, 255)), ("jelonek_gaju", "2%", (255, 194, 61)))
KAFEL, ODST = 184, 206                               # bok kafla i odstęp środków
UJECIA = [
    uj(0.0, T["peka"], JAJ, [(0.0, START), (T["peka"], _p)], kadr=[(0.0, .5, .5, 1.0), (T["peka"], .5, .53, 1.07)], okno=330, ciosy=[(q, .22 + .14 * i) for i, q in enumerate(T["drzy"])]),
    uj(T["peka"], T["petla"], JAJ, [(T["peka"], _p + 313), (T["wyskok"], _p + 679), (T["wyskok"] + .001, _p + 746), (T["petla"], _p + 3760)],
       kadr=[(T["peka"], .5, .53, 1.07), (T["petla"], .5, .5, 1.0)], okno=330, ciosy=[(T["peka"], 1.2)]),
    # koniec = chwila tuż przed pierwszą klatką, więc film zapętla się bez szwu
    uj(T["petla"], CZAS, JAJ, [(T["petla"], START - (CZAS - T["petla"]) * 1000), (CZAS, START)], kadr=[(T["petla"], .5, .5, 1.0), (CZAS, .5, .5, 1.0)], okno=330),
]
BLYSKI = [(T["peka"], .9, .26), (T["petla"], .45, .14)]
_k = {}


def ikona(nr, cien):
    """Pet z indeksu gry w kaflu: cień albo pełny rysunek."""
    if (nr, cien) not in _k:
        im = Image.open(os.path.join(mg.REPO, "assets", "processed", "PetyIkony2D", PETY[nr][0] + ".png")).convert("RGBA")
        im = im.crop(im.getbbox())
        s = 2 * 146 / max(im.size)
        im = im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)
        if cien:
            c = Image.new("RGBA", im.size, (20, 18, 40, 255))
            c.putalpha(im.getchannel("A"))
            im = c
        _k[nr, cien] = im
    return _k[nr, cien]


def kafel(nr, stan):
    """stan: 0 = cień, 1 = odpadł (rysunek i czerwony krzyżyk)."""
    if ("k", nr, stan) in _k:
        return _k["k", nr, stan]
    w = 2 * KAFEL
    im = Image.new("RGBA", (w + 60, w + 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    kol = PETY[nr][2]
    jas = tuple(int(255 - (255 - v) * .55) for v in kol) if not stan else (150, 152, 166)
    d.rounded_rectangle((30, 36, 30 + w, 36 + w), 66, fill=(16, 14, 36, 235))                      # cień kafla
    d.rounded_rectangle((30, 26, 30 + w, 26 + w), 66, fill=jas + (255,), outline=(20, 18, 40, 255), width=10)
    ik = ikona(nr, not stan)
    im.alpha_composite(ik, (30 + (w - ik.size[0]) // 2, 26 + (w - ik.size[1]) // 2))
    if stan:
        a, b, c, e = 30 + w - 118, 26 + w - 128, 30 + w - 6, 26 + w - 16                              # krzyżyk w rogu: rysunek ma być widać
        for gr, k in ((66, (20, 18, 40, 255)), (40, (255, 58, 58, 255))):
            for x0, y0, x1, y1 in ((a, b, c, e), (a, e, c, b)):
                d.line((x0, y0, x1, y1), fill=k, width=gr)
                for x, y in ((x0, y0), (x1, y1)):
                    d.ellipse((x - gr / 2, y - gr / 2, x + gr / 2, y + gr / 2), fill=k)
    f = mg.czc(112)
    d.text((30 + w / 2, 26 + w + 70), PETY[nr][1], font=f, fill=(255, 255, 255, 255) if not stan else (196, 196, 208, 255), stroke_width=13, stroke_fill=(20, 18, 40, 255), anchor="mm")
    _k["k", nr, stan] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    return _k["k", nr, stan]


def nakladki(m, k, t, u):
    a = np.asarray(k.convert("RGB"))
    v = min(1.0, max(0.0, (t - T["wyskok"] - 0.70) / 0.58)) if u["od"] == T["peka"] else 0.0          # pet ląduje niżej: okno zjeżdża za nim
    y0 = int(u.get("okno", 330) + 270 * v * v * (3 - 2 * v))
    okno = a[y0:y0 + OKNO_H]
    s = cv2.resize(a[y0 + 60:y0 + OKNO_H - 60], (54, 96), interpolation=cv2.INTER_AREA)
    tlo = (cv2.resize(cv2.GaussianBlur(s, (0, 0), 5), (mg.SZ, mg.WY), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.55).astype(np.uint8)
    tlo[OKNO_Y:OKNO_Y + OKNO_H] = okno
    k.paste(Image.fromarray(tlo).convert("RGBA"))
    ti = tytul(TYTUL, 72)
    k.paste(ti, (540 - ti.size[0] // 2, 205 - ti.size[1] // 2), ti)
    y = OKNO_Y + 158
    if t < T["peka"] or t >= T["petla"]:
        for i in range(5):
            q = T["odpada"][i] if i < 4 else 99.0
            stan = int(t < T["peka"] and t >= q)
            sk, ob = 1.0, 0.0
            if stan:
                e = math.exp(-(t - q) * 10)
                sk, ob = (.94 if t > q + .5 else .94 + .06 * math.exp(-(t - q) * 6)) + .22 * e, 5 * e * math.sin((t - q) * 60)
            elif i == 4 and T["odpada"][3] <= t < T["peka"]:                                         # został ostatni: pulsuje coraz szybciej
                v = t - T["odpada"][3]
                sk = 1.06 + .07 * abs(math.sin(math.pi * (2.2 * v + 1.6 * v * v)))
            im = kafel(i, stan)
            m.wklej(k, im, 540 + (i - 2) * ODST, y, sk, 1.0 if t < T["peka"] else n.wsk(t, T["petla"] + .02 * i, .2), ob)
    if T["peka"] + .10 <= t < T["petla"]:
        q = T["peka"] + .10
        m.wklej(k, m.napis("2%", (255, 246, 190), 250, .10, gradient=(255, 172, 20)), 540, OKNO_Y + 160, (.4 + .6 * n.wsk(t, q, .26)) * (1 + .012 * math.sin((t - q) * 7)), n.wyj(t, T["petla"]))


def dzwiek():
    """Same efekty z chwil w nagraniu; muzyka tylko w drugiej wersji."""
    E1, E3, ET, MU = "efekty/s1e1/", "efekty/s1e3/", "efekty/t1/", "muzyka/t1/"
    Z1, Z2, sub, s = "efekty/zap1/", "efekty/zap2/", E1 + "sub.wav", []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    for i, q in enumerate((0.50, 1.05, 1.60, 2.15, 2.80, 3.15, 3.50, 3.80, 4.05, 4.25)):                # drży coraz częściej
        d(Z1 + "jajko.mp3", q, -8 + .8 * i, wyrownaj="szczyt", przed=0.03, czas=0.30, wyjscie=0.1, ton=int(i / 2))
    for i, q in enumerate(T["odpada"]):                                                              # odpada: krótkie „nie”
        d(E3 + "bonk.mp3", q, -4, wyrownaj="szczyt", przed=0.03, czas=0.35, wyjscie=0.15, ton=2 - 2 * i)
        d(E3 + "p_pik.wav", q + .02, -8, ton=-8 - i)
    d(E1 + "narastanie.wav", T["peka"] - 0.03, -8, wyrownaj="szczyt", przed=0.95, czas=1.0, wejscie=0.3, wyjscie=0.03)
    p = T["peka"]
    d(Z1 + "jajko.mp3", p, 6, od=0.60, wyrownaj="szczyt", przed=0.02, czas=0.6, wyjscie=0.3)
    d(Z2 + "swit.mp3", p, 1, wyrownaj="atak", czas=2.6, wejscie=0.02, wyjscie=0.7, ton=3)
    d(Z1 + "rozblysk.mp3", p + .05, 4, wyrownaj="szczyt", przed=0.08, czas=1.4, wyjscie=0.7)
    d(sub, p, 0, wyrownaj="szczyt", przed=0.03, czas=0.8, wyjscie=0.5)
    d(Z2 + "gra_awans.wav", p + .12, -1, wyrownaj="atak", czas=1.5, wyjscie=0.6, ton=7)
    d(E3 + "szing.mp3", p + .55, 0, wyrownaj="szczyt", przed=0.12, czas=0.9, wyjscie=0.5)
    d(ET + "zamach.mp3", T["wyskok"] + .05, 2, wejscie=0.05, czas=0.7, wyjscie=0.2, wyrownaj="atak", ton=5)
    d(Z1 + "mew3.mp3", p + 1.85, 12, wyrownaj="szczyt", przed=0.12, czas=0.36, wyjscie=0.1, ton=3)
    if MUZ:
        d(MU + "praca.mp3", 0.0, -9, "muzyka", czas=p - .02, wejscie=0.002, wyjscie=0.02)
        d(MU + "moc.mp3", p, -5, "muzyka", od=8.02, czas=CZAS - p, wejscie=0.003, wyjscie=0.05)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u["od"] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("czas %.2f s" % CZAS, {k: v if isinstance(v, tuple) else round(v, 2) for k, v in T.items()})
    if "dzwiek" in sys.argv:
        os.makedirs(os.path.join(mg.M, "muzyka", "k3"), exist_ok=True)
        p = os.path.join(mg.M, "scenariusze", "k3_sciezka%s.json" % ("_muzyka" if MUZ else ""))
        with open(p, "w", encoding="utf-8") as f:
            json.dump(dzwiek(), f, ensure_ascii=False, indent=1)
        sys.exit(subprocess.run([sys.executable, "-B", os.path.join(mg.REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", os.path.relpath(SCIEZKA, mg.M).replace("\\", "/"),
                                 "--wykres", SCIEZKA[:-4] + ".png"]).returncode)
