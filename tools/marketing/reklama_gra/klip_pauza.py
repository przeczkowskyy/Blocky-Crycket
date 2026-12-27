# -*- coding: utf-8 -*-
"""Krótki film „Pause to hatch your pet…”: taśma petów kręci się nad jajkiem krainy, widz zatrzymuje film i ma swojego peta.
Na taśmie jest dokładnie 100 petów (50, 25, 15, 8 i 2), każdy stoi tyle samo klatek, więc szansa zatrzymania filmu na legendarnym to
naprawdę 2%, tak jak w jajku w grze (swiat/pety_proba/zrodla/DanePetow.luau). W tle prawdziwe przeloty przez krainy.

    BC_EDL=klip_pauza python -B montaz_gra.py out.mp4          # obraz; --klatka jak w reklamie
    python -B klip_pauza.py dzwiek [--muzyka]                  # ścieżka: same efekty (pod modny dźwięk z aplikacji) albo z naszą muzyką
"""
import json
import math
import os
import random
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import montaz_gra as mg
import nakladki as n
from edl import start, uj
from klip_beben import OKNO_H, OKNO_Y, tytul

MUZ = "--muzyka" in sys.argv or os.environ.get("BC_MUZYKA") == "1"
SCIEZKA = os.path.join(mg.M, "muzyka", "k4", "sciezka_muzyka.wav" if MUZ else "sciezka.wav")
TYTUL, STAWKA = "Pause to hatch your pet...", "100 eggs. Only 2 are legendary."
NA_PETA = 8                                          # klatek (przy 60/s) na jednego peta: za szybko, żeby trafić z refleksu, a zdjęcie jest ostre
RUCH = (0, 0, 0, 0, 0, .20, .55, .86)                # przesunięcie taśmy w kolejnych klatkach; od połowy wygrywa następny
RZ = ((50, (196, 204, 214)), (25, (118, 222, 112)), (15, (86, 184, 255)), (8, (198, 128, 255)), (2, (255, 200, 62)))
# kraina: jajko, nazwa, nagranie, ms zegara gry na początku, pety od najczęstszego, miejsce legendarnego (albo None)
KRAINY = (
    ("jajko_dzungli", "JUNGLE EGG", "r2_przelot_dzungla_1", 1500, (("ananasik", "PINEAPPLET"), ("leniwczyk", "LAZY SLOTH"), ("tukanik", "TOUCANET"), ("posazek", "RUIN IDOL"), ("jaguarek", "JAGUAR CUB")), 9),
    ("jajko_pustyni", "DESERT EGG", "r2_przelot_pustynia_1", 3500, (("kaktusik", "CACTUSKIN"), ("fenek", "FENNEC PUP"), ("wielbladek", "CAMEL CALF"), ("skarabeusz", "SUN SCARAB"), ("sfinksik", "LITTLE SPHINX")), None),
    ("jajko_gor", "PEAK EGG", "przelot_gory_1", 1250, (("swistaczek", "WHISTLE PUP"), ("owieczka_chmurka", "CLOUD LAMB"), ("pandka", "SCARF PANDA"), ("irbis", "FROSTPAW LEOPARD"), ("yeti_maluch", "LITTLE YETI")), 12),
    ("jajko_lesne", "FOREST EGG", "h_bieg_1", 0, (("zoledziak", "ACORNY"), ("mchowy_slimak", "MOSSY SNAIL"), ("lisciolis", "LEAF FOX"), ("swietlikowka", "GLOW OWL"), ("jelonek_gaju", "GROVE FAWN")), None),
    ("jajko_bagienne", "SWAMP EGG", "przelot_bagno_1", 700, (("palkus", "CATTAIL"), ("nenufarek", "LILY TURTLE"), ("wazeczka", "DRAGONFLY"), ("ognik", "WISP"), ("perlowa_wydra", "PEARL OTTER")), None),
)
NA_KRAINE = 20                                       # petów z jednego jajka z rzędu
CZAS = len(KRAINY) * NA_KRAINE * NA_PETA / mg.KL
SEG = NA_KRAINE * NA_PETA / mg.KL
LOT = 0.6                                            # przelot w tle zwolniony, żeby nie odciągał oczu od taśmy
YT, YN, YJ = 566, 806, 1200                          # taśma, podpis, jajko (środek ekranu zostaje na znak pauzy TikToka)
KAF, KROK, WYROZ = 232, 246, 1.56


def tasma():
    """100 petów: (kraina, rzadkość); w każdej krainie 10, 5, 3 i razem dwa epickie albo epicki i legendarny."""
    los, wy = random.Random(12), []
    for k, (*_, zl) in enumerate(KRAINY):
        ile = [0] * 10 + [1] * 5 + [2] * 3 + [3] * (2 if zl is None else 1)
        while True:
            los.shuffle(ile)
            q = list(ile)
            if zl is not None:
                q.insert(zl, 4)
            pelna = [r for i, r in wy[-2:]] + q
            trojki = any(a == b == c for a, b, c in zip(pelna, pelna[1:], pelna[2:]))
            blisko = zl is not None and 3 in q[max(0, zl - 3):zl + 4]
            if not trojki and not blisko and (k or q[0] == 0 and q[1] == 2):
                break
        wy += [(k, r) for r in q]
    return wy


TASMA = tasma()
assert [sum(r == j for _, r in TASMA) for j in range(5)] == [50, 25, 15, 8, 2]
ZLOTE = [(i * NA_PETA - 2) / mg.KL for i, (_, r) in enumerate(TASMA) if r == 4]          # chwila, gdy legendarny wskakuje na środek
GRANICE = [0.0] + [k * SEG - 2 / mg.KL for k in range(1, len(KRAINY) + 1)]              # zmiana krainy razem z petem, który wskakuje na środek


def _przelot(od, do, k, zero):
    """Tło: prawdziwy przelot przez krainę k; zero = chwila filmu, w której nagranie stoi na początku swojego kawałka."""
    pl, ms = KRAINY[k][2], start(KRAINY[k][2]) + KRAINY[k][3]
    return uj(od, do, pl, [(od, ms + (od - zero) * 1000 * LOT), (do, ms + (do - zero) * 1000 * LOT)], kadr=[(zero, .5, .5, 1.0), (zero + SEG, .5, .5, 1.04)], okno=330, maks_ruch=16,
              ciosy=[(z, .8) for z in ZLOTE], kraj=k)


# dwie ostatnie klatki to już pierwsza kraina, więc film zapętla się bez szwu
UJECIA = [_przelot(GRANICE[k], GRANICE[k + 1], k, k * SEG) for k in range(len(KRAINY))] + [_przelot(GRANICE[-1], CZAS, 0, CZAS)]
_k = {}


def obraz(kat, plik, bok):
    im = Image.open(os.path.join(mg.REPO, "assets", "processed", kat, plik + ".png")).convert("RGBA")
    im = im.crop(im.getbbox())
    s = bok / max(im.size)
    return im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)


def kafel(kr, rz, wygrany):
    """Granatowy kafel z petem; tło zawsze takie samo, żeby taśma nie migała. Wygrany ma jasną ramkę w kolorze rzadkości."""
    if (kr, rz, wygrany) not in _k:
        w, kol = int(KAF * WYROZ) if wygrany else KAF, RZ[rz][1]
        s, z = 2 * w, 2 * (46 if wygrany else 12)
        im = Image.new("RGBA", (s + 2 * z, s + 2 * z), (0, 0, 0, 0))
        if wygrany:
            g = Image.new("RGBA", im.size, kol + (0,))
            ImageDraw.Draw(g).rounded_rectangle((z - 14, z - 14, z + s + 14, z + s + 14), 92, fill=kol + (225,))
            im = g.filter(ImageFilter.GaussianBlur(26))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((z, z, z + s, z + s), 82 if wygrany else 56, fill=(44, 42, 84, 255), outline=kol + (255,), width=24 if wygrany else 12)
        ik = obraz("PetyIkony2D", KRAINY[kr][4][rz][0], int(s * .80))
        im.alpha_composite(ik, (z + (s - ik.size[0]) // 2, z + (s - ik.size[1]) // 2))
        if not wygrany:                                                                    # sąsiedzi przygaszeni
            c = Image.new("RGBA", im.size, (14, 14, 34, 0))
            c.putalpha(im.getchannel("A").point(lambda v: int(v * .54)))
            im.alpha_composite(c)
        _k[kr, rz, wygrany] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    return _k[kr, rz, wygrany]


def pas():
    """Ciemny pas pod taśmą z miękkimi brzegami."""
    if "pas" not in _k:
        y = np.arange(OKNO_H, dtype=np.float32) + OKNO_Y
        a = np.clip((y - (YT - 262)) / 40, 0, 1) * np.clip(((YN + 74) - y) / 60, 0, 1) * 150
        im = np.zeros((OKNO_H, mg.SZ, 4), np.uint8)
        im[..., :3], im[..., 3] = (12, 12, 32), a[:, None]
        _k["pas"] = Image.fromarray(im)
    return _k["pas"]


def nakladki(m, k, t, u):
    a = np.asarray(k.convert("RGB"))
    okno = a[u["okno"]:u["okno"] + OKNO_H]
    s = cv2.resize(okno[60:-60], (54, 96), interpolation=cv2.INTER_AREA)
    tlo = (cv2.resize(cv2.GaussianBlur(s, (0, 0), 5), (mg.SZ, mg.WY), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.50).astype(np.uint8)
    tlo[OKNO_Y:OKNO_Y + OKNO_H] = (cv2.GaussianBlur(okno, (0, 0), 3.2).astype(np.float32) * 0.82).astype(np.uint8)
    k.paste(Image.fromarray(tlo).convert("RGBA"))
    k.alpha_composite(pas(), (0, OKNO_Y))
    for tx, px, y in ((TYTUL, 72, 176), (STAWKA, 46, 252)):
        ti = tytul(tx, px)
        k.paste(ti, (540 - ti.size[0] // 2, y - ti.size[1] // 2), ti)
    f = int(round(t * mg.KL)) % (len(TASMA) * NA_PETA)
    i, r = divmod(f, NA_PETA)
    e = RUCH[r]
    wyg = i + (e >= .5)
    sw = f - (wyg * NA_PETA - 2)                                                            # ile klatek wygrany już stoi na środku
    for j in (-2, 3, -1, 2, 0, 1):
        o = j - e
        if i + j == wyg:
            continue
        kr, rz = TASMA[(i + j) % len(TASMA)]
        m.wklej(k, kafel(kr, rz, False), 540 + o * KROK + math.copysign(min(1.0, abs(o)), o) * KAF * (WYROZ - 1) / 2, YT, 1.0)
    kr, rz = TASMA[wyg % len(TASMA)]
    sk = 1.0 + (.10 * math.exp(-sw / 3.0) if rz == 4 else 0)
    if rz == 4:                                                                             # nagroda na zrzucie ekranu: promienie i napis
        m.wklej(k, promienie(), 540, YT, 1.0, .95, 3.0 * sw)
        m.wklej(k, m.napis("LEGENDARY!", (255, 246, 190), 112, .10, gradient=(255, 172, 20)), 540, YN + 112, 1.0 + .10 * math.exp(-sw / 3.0))
    m.wklej(k, kafel(kr, rz, True), 540, YT, sk)
    if "zn" not in _k:                                                                      # znacznik środka
        z = Image.new("RGBA", (152, 104), (0, 0, 0, 0))
        ImageDraw.Draw(z).polygon([(16, 14), (136, 14), (76, 90)], fill=(255, 255, 255, 255), outline=(16, 14, 36, 255), width=10)
        _k["zn"] = z.resize((76, 52), Image.LANCZOS)
    m.wklej(k, _k["zn"], 540, YT - KAF * WYROZ / 2 - 26, 1.0)
    kol = RZ[rz][1]
    m.wklej(k, podpis(kr, rz), 540, YN, 1.0 + (.08 * math.exp(-sw / 3.0) if rz == 4 else 0))
    # jajko krainy: drży co cztery pety, podskakuje przy legendarnym
    kraj, q = u["kraj"], t % SEG
    if ("jajko", kraj) not in _k:
        _k["jajko", kraj] = obraz("JajkaIkony2D", KRAINY[kraj][0], 430)
    v = q % (4 * NA_PETA / mg.KL)
    ob = 7.5 * math.exp(-v * 6.5) * math.sin(v * 46)
    sk = (.55 + .45 * n.wsk(t, u["od"], .24) if kraj else 1.0) * (1 + .035 * math.exp(-v * 9))
    y = YJ
    for z in ZLOTE:
        if 0 <= t - z < .5:
            y -= 70 * math.sin(math.pi * (t - z) / .5)
    m.wklej(k, cien(), 540, YJ + 212, .8 + .2 * min(1.0, sk) - (YJ - y) / 400, .55)
    m.wklej(k, _k["jajko", kraj], 540, y, sk, 1.0, ob)
    m.wklej(k, m.napis(KRAINY[kraj][1], (255, 255, 255), 62), 540, 1486, 1.0)


def promienie():
    if "pr" not in _k:
        b = 1240
        yy, xx = np.mgrid[0:b, 0:b].astype(np.float32) - b / 2
        r, f = np.hypot(xx, yy), np.arctan2(yy, xx)
        a = np.clip((np.cos(f * 14) + .15) * 2.2, 0, 1) * np.clip((b / 2 - r) / (b * .30), 0, 1) ** 1.3
        im = np.zeros((b, b, 4), np.uint8)
        im[..., :3], im[..., 3] = (255, 206, 74), a * 215
        _k["pr"] = Image.fromarray(im).resize((b // 2 + 120, b // 2 + 120), Image.LANCZOS)
    return _k["pr"]


def cien():
    if "cien" not in _k:
        im = Image.new("RGBA", (460, 120), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((50, 30, 410, 90), fill=(8, 10, 24, 255))
        _k["cien"] = im.filter(ImageFilter.GaussianBlur(14))
    return _k["cien"]


def podpis(kr, rz):
    """Imię peta i jego szansa w jajku."""
    if ("p", kr, rz) not in _k:
        naz, pr, kol = KRAINY[kr][4][rz][1], "%d%%" % RZ[rz][0], RZ[rz][1]
        a, b = mg.napis(naz, (255, 255, 255), 74), mg.napis(pr, kol, 104)
        a, b = a.crop(a.getbbox()), b.crop(b.getbbox())
        im = Image.new("RGBA", (a.size[0] + b.size[0] + 12, max(a.size[1], b.size[1]) + 12), (0, 0, 0, 0))
        im.alpha_composite(a, (0, (im.size[1] - a.size[1]) // 2 + 4))
        im.alpha_composite(b, (a.size[0] + 12, (im.size[1] - b.size[1]) // 2))
        _k["p", kr, rz] = im
    return _k["p", kr, rz]


def dzwiek():
    """Tykanie taśmy: każda rzadkość ma swoją wysokość, legendarny błyszczy. Muzyka tylko w drugiej wersji."""
    E1, E3, ET, MU = "efekty/s1e1/", "efekty/s1e3/", "efekty/t1/", "muzyka/t1/"
    Z1, s = "efekty/zap1/", []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    for i, (_, r) in enumerate(TASMA):
        q = (i * NA_PETA - 2) / mg.KL if i else 0.0
        d(E3 + "p_pik.wav", q, (-15, -13, -10, -7, -4)[r], ton=(-9, -5, -2, 3, 10)[r])
    for z in ZLOTE:
        d(E3 + "szing.mp3", z, 2, wyrownaj="szczyt", przed=0.05, czas=1.0, wyjscie=0.6)
        d(Z1 + "rozblysk.mp3", z + .05, -1, wyrownaj="szczyt", przed=0.08, czas=1.2, wyjscie=0.7)
    for k in range(len(KRAINY)):
        for v in (0.0, 1.0667, 2.1333):
            d(Z1 + "jajko.mp3", k * SEG + v + .03, -5, wyrownaj="szczyt", przed=0.03, czas=0.30, wyjscie=0.1, ton=k - 2)
        if k:
            d(ET + "zamach.mp3", GRANICE[k], -2, wejscie=0.05, czas=0.5, wyjscie=0.2, wyrownaj="atak", ton=4)
    if MUZ:
        d(MU + "praca.mp3", 0.0, -8, "muzyka", czas=12.04, wejscie=0.002, wyjscie=0.02)
        d(MU + "praca.mp3", 12.04, -8, "muzyka", czas=CZAS - 12.04, wejscie=0.002, wyjscie=0.03)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u["od"] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("czas %.3f s" % CZAS, "legendarne:", [round(z, 2) for z in ZLOTE], "".join("CUREL"[r] for _, r in TASMA))
    if "dzwiek" in sys.argv:
        os.makedirs(os.path.join(mg.M, "muzyka", "k4"), exist_ok=True)
        p = os.path.join(mg.M, "scenariusze", "k4_sciezka%s.json" % ("_muzyka" if MUZ else ""))
        with open(p, "w", encoding="utf-8") as f:
            json.dump(dzwiek(), f, ensure_ascii=False, indent=1)
        sys.exit(subprocess.run([sys.executable, "-B", os.path.join(mg.REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", os.path.relpath(SCIEZKA, mg.M).replace("\\", "/"),
                                 "--wykres", SCIEZKA[:-4] + ".png"]).returncode)
