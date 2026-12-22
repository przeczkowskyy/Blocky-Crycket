#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Klip kota „awans” (Paweł 23.12.2026): przysiad → wyskok z pełnym obrotem → lądowanie → pięść w górę → spokój.

    python -B tools/studio/klip_awansu.py            # zapisuje src/shared/KlipyKota/awans.luau
    python -B tools/studio/klip_awansu.py --sprawdz  # stopy nie wchodzą w ziemię, pętla spokój → spokój, bez skoków pozy

Format i osie jak w klipy_kota_z_animsaves.py. Kot patrzy w −Z, stawy bez obrotu w C0. Znaki kątów (stopnie):
ramię / udo X+ = do przodu, kolano X− = zgięcie, tułów i głowa X+ = do tyłu / w górę, ogon X− = w górę,
lewa ręka na bok Z−, prawa na bok Z+, uszy na boki: lewe Z+, prawe Z−.
Obrót w powietrzu (360°) siedzi w kości LowerTorso; dokręcenie przodem do kamery robi KotRasySwiatClient.
"""
import math
import os
import sys

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
CEL = os.path.join(TU, "..", "..", "src", "shared", "KlipyKota", "awans.luau")
DL = 96                                     # 3,2 s przy 30 kl./s
WYBICIE, LADOWANIE, POZA, KONIEC_POZY = 11, 32, 44, 83   # klatki, z których korzysta też AwansEfekt / AwansClient
SKOK = 1.75                                 # studs, najwyższy punkt
KOSCI = ["LowerTorso", "UpperTorso", "Head", "LeftEar", "RightEar", "LeftUpperArm", "LeftLowerArm", "LeftHand",
         "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg",
         "RightLowerLeg", "RightFoot", "Tail", "TailTip"]
# Kreskówkowe wydłużenie prawej łapy przy pięści (wielka głowa ją zasłania): o ile studs wysuwa się każda część
WYCIAG = {"RightUpperArm": (0.13, 0.08, 0), "RightLowerArm": (0, -0.14, 0), "RightHand": (0, -0.12, 0)}
OPOZNIENIE = {"LeftEar": 2, "RightEar": 2, "Tail": 2, "TailTip": 4, "LeftHand": 1, "RightHand": 1, "Head": 1}


def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def obr(x=0, y=0, z=0): return rz(z) @ ry(y) @ rx(x)       # najpierw X, potem Y, na końcu Z (w osiach rodzica)


def wektor(r):
    kat = math.acos(max(-1.0, min(1.0, (np.trace(r) - 1) / 2)))
    if kat < 1e-7:
        return np.zeros(3)
    if math.pi - kat < 1e-4:
        w = np.linalg.eigh((r + r.T) / 2)[1][:, 2]
        return w * kat
    return np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]]) * kat / (2 * math.sin(kat))


def z_wektora(w):
    k = float(np.linalg.norm(w))
    if k < 1e-9:
        return np.eye(3)
    x, y, z = w / k
    m = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(k) * m + (1 - math.cos(k)) * (m @ m)


def nogi(ugiecie, rozstaw=0.0, stopa=0.0):
    """ugiecie = o ile stopni udo idzie w przód (kolano dwa razy tyle w tył, stopa zostaje płasko)."""
    d = {}
    for s, zn in (("Left", -1), ("Right", 1)):
        d[s + "UpperLeg"] = obr(ugiecie, 0, zn * rozstaw)
        d[s + "LowerLeg"] = obr(-2 * ugiecie)
        d[s + "Foot"] = obr(ugiecie + stopa, 0, -zn * rozstaw)
    return d


def poza(tulow=0, glowa=0, glowa_z=0, uszy_x=0, uszy_z=0, lewa=(0, 0, 0), lokiec_l=(0, 0, 0), dlon_l=(0, 0, 0),
         prawa=(0, 0, 0), lokiec_p=(0, 0, 0), dlon_p=(0, 0, 0), ogon=0, ogon_y=0, ogon2=0, tulow_z=0, **n):
    p = {k: np.eye(3) for k in KOSCI}
    p["UpperTorso"], p["Head"] = obr(tulow, 0, tulow_z), obr(glowa, 0, glowa_z)
    p["LeftEar"], p["RightEar"] = obr(uszy_x, 0, uszy_z), obr(uszy_x, 0, -uszy_z)
    p["LeftUpperArm"], p["LeftLowerArm"], p["LeftHand"] = obr(*lewa), obr(*lokiec_l), obr(*dlon_l)
    p["RightUpperArm"], p["RightLowerArm"], p["RightHand"] = obr(*prawa), obr(*lokiec_p), obr(*dlon_p)
    p["Tail"], p["TailTip"] = obr(ogon, ogon_y), obr(ogon2, 0, ogon_y * 0.6)
    p["wyciag"] = n.get("wyciag", 0)
    p.update(nogi(n.get("ugiecie", 0), n.get("rozstaw", 0), n.get("stopa", 0)))
    return p


SPOKOJ = poza(lewa=(6, 0, -8), prawa=(6, 0, 8), lokiec_l=(12, 0, 0), lokiec_p=(12, 0, 0))
PRZYSIAD = poza(tulow=-24, glowa=8, uszy_x=22, uszy_z=48, lewa=(-46, 0, -32), prawa=(-46, 0, 32), lokiec_l=(18, 0, 0),
                lokiec_p=(18, 0, 0), ogon=18, ogon2=-10, ugiecie=58, rozstaw=9)
WYSKOK = poza(tulow=10, glowa=14, uszy_x=26, uszy_z=6, lewa=(120, 0, -46), prawa=(120, 0, 46), lokiec_l=(10, 0, 0),
              lokiec_p=(10, 0, 0), ogon=34, ogon2=24, ugiecie=0, rozstaw=4, stopa=-34)
ODBICIE = poza(tulow=-6, glowa=10, uszy_x=24, uszy_z=24, lewa=(24, 0, -40), prawa=(24, 0, 40), lokiec_l=(14, 0, 0),
               lokiec_p=(14, 0, 0), ogon=28, ogon2=8, ugiecie=26, rozstaw=6, stopa=-14)
W_LOCIE = poza(tulow=-4, glowa=6, uszy_x=6, uszy_z=16, lewa=(8, 0, -84), prawa=(8, 0, 84), lokiec_l=(0, 0, -8),
               lokiec_p=(0, 0, 8), ogon=-18, ogon2=-22, ugiecie=38, rozstaw=13, stopa=-22)
PRZED_ZIEMIA = poza(tulow=-6, glowa=-4, uszy_x=-12, uszy_z=2, lewa=(20, 0, -108), prawa=(20, 0, 108), ogon=-44, ogon2=-26,
                    ugiecie=12, rozstaw=12, stopa=-10)
LAD = poza(tulow=-20, glowa=-6, uszy_x=-8, uszy_z=34, lewa=(24, 0, -58), prawa=(24, 0, 58), lokiec_l=(30, 0, 0),
           lokiec_p=(30, 0, 0), ogon=16, ogon2=12, ugiecie=62, rozstaw=16)
PIESC = dict(tulow=8, glowa=10, glowa_z=10, wyciag=0.85, uszy_x=-10, uszy_z=-6, lewa=(-6, 0, -50), lokiec_l=(0, 0, 100), dlon_l=(0, 0, 20),
             prawa=(0, 0, 132), lokiec_p=(0, 0, 44), dlon_p=(0, 0, 0), ogon=-30, ogon2=-14, ugiecie=0, rozstaw=9, tulow_z=-4)
PIESC_NIZEJ = dict(PIESC, tulow=2, glowa=4, glowa_z=3, wyciag=0.35, prawa=(0, 0, 98), lokiec_p=(0, 0, 72), ugiecie=20, tulow_z=2)


def z(p, **zm):
    return poza(**dict(p, **zm))


KLUCZE = [  # klatka, poza, wygładzenie dojścia do tej pozy
    (0, SPOKOJ, "sin"), (7, PRZYSIAD, "wy"), (8, PRZYSIAD, "sin"), (11, ODBICIE, "sin"), (14, WYSKOK, "wy"), (16, WYSKOK, "sin"),
    (21, W_LOCIE, "sin"), (27, W_LOCIE, "sin"), (LADOWANIE, PRZED_ZIEMIA, "we"), (35, LAD, "wy"), (36, LAD, "sin"),
    (43, z(PIESC, tulow=14, glowa=16, prawa=(0, 0, 140), lokiec_p=(0, 0, 36), wyciag=1.1), "wy"), (POZA + 2, z(PIESC), "sin"),
    (52, z(PIESC_NIZEJ, ogon_y=26), "sin"), (56, z(PIESC, ogon_y=-26), "wy"), (62, z(PIESC, ogon_y=26), "sin"),
    (68, z(PIESC_NIZEJ, ogon_y=-26), "sin"), (72, z(PIESC, ogon_y=26), "wy"), (78, z(PIESC, ogon_y=-20), "sin"),
    (KONIEC_POZY, z(PIESC), "sin"), (DL - 3, SPOKOJ, "sin"), (DL, SPOKOJ, "sin")]
LATWOSC = {"sin": lambda u: 0.5 - 0.5 * math.cos(math.pi * u), "wy": lambda u: 1 - (1 - u) ** 3, "we": lambda u: u * u}


def probka(kosc, f):
    f = max(0.0, min(float(DL), f))
    for (a, pa, _), (b, pb, l) in zip(KLUCZE, KLUCZE[1:]):
        if f <= b:
            u = LATWOSC[l]((f - a) / (b - a))
            ra, rb = pa[kosc], pb[kosc]
            if kosc == "wyciag":
                return ra + (rb - ra) * u
            return ra @ z_wektora(wektor(ra.T @ rb) * u)
    return KLUCZE[-1][1][kosc]


def opad(r_udo, r_kol, r_st):
    """najniższy punkt stopy względem biodra (udo 0,30, podudzie 0,27, stopa 0,18 × 0,62)"""
    kol = r_udo @ np.array([0, -0.30, 0])
    kos = kol + r_udo @ r_kol @ np.array([0, -0.27, 0])
    st = r_udo @ r_kol @ r_st
    return min((kos + st @ np.array([x, -0.18, y]))[1] for x in (-0.25, 0.25) for y in (-0.395, 0.225))


def wysokosc(f, rot):
    """pion kości LowerTorso: na ziemi stopy stoją (z ugięcia nóg), w powietrzu parabola z zawisem"""
    na_ziemi = -0.75 - min(opad(*(rot[s + k] for k in ("UpperLeg", "LowerLeg", "Foot"))) for s in ("Left", "Right"))
    if WYBICIE < f < LADOWANIE:
        u = (f - WYBICIE) / (LADOWANIE - WYBICIE)
        return max(na_ziemi, SKOK * (1 - abs(2 * u - 1) ** 2.4))
    hop = 0.0
    for a, b, h in ((39, 45, 0.28), (54, 59, 0.16), (70, 75, 0.16)):      # drobne podskoki radości przy pięści
        if a < f < b:
            hop = h * math.sin(math.pi * (f - a) / (b - a))
    return na_ziemi + hop


def obrot(f):
    u = max(0.0, min(1.0, (f - WYBICIE + 1) / (LADOWANIE - 1 - WYBICIE + 1)))
    return 360 * (u * u * (3 - 2 * u))


def klatki():
    w = []
    for f in range(DL + 1):
        rot = {k: probka(k, f - (OPOZNIENIE.get(k, 0) if 0 < f < DL else 0)) for k in KOSCI}
        y = wysokosc(f, rot)
        rot["LowerTorso"] = ry(obrot(f))
        rot["wyciag"] = probka("wyciag", f)
        w.append((y, rot))
    return w


def zapisz(kl):
    def l(v): return ("%.4f" % v).rstrip("0").rstrip(".").replace("-0,", "0,") if abs(v) >= 5e-5 else "0"
    o = ["-- Wygenerowane: tools/studio/klip_awansu.py (próbki pozy co 1/30 s). Nie edytować ręcznie — zmienić klucze w generatorze.",
         "return {", "\tdl = %d," % DL, "\tpetla = false,",
         "\tkosci = { %s }," % ", ".join('"%s"' % k for k in KOSCI),
         "\ttryb = { %s }," % ", ".join("2" if k == "LowerTorso" or k in WYCIAG else "1" for k in KOSCI), "\tklatki = {"]
    for y, rot in kl:
        w = []
        for k in KOSCI:
            if k == "LowerTorso":
                w += [0, y, 0]
            elif k in WYCIAG:
                w += [v * rot["wyciag"] for v in WYCIAG[k]]
            w += list(wektor(rot[k]))
        o.append("\t\t{ %s }," % ", ".join(l(v) for v in w))
    o += ["\t},", "}", ""]
    with open(CEL, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(o))


def sprawdz(kl):
    zle = []
    for f, (y, rot) in enumerate(kl):
        dol = 0.75 + y + min(opad(*(rot[s + k] for k in ("UpperLeg", "LowerLeg", "Foot"))) for s in ("Left", "Right"))
        if dol < -0.02:
            zle.append("klatka %d: stopa %.2f pod ziemią" % (f, -dol))
        if f:
            for k in KOSCI:
                d = math.degrees(np.linalg.norm(wektor(kl[f - 1][1][k].T @ rot[k])))
                if d > 75:
                    zle.append("klatka %d: %s skacze o %.0f°" % (f, k, d))
    if np.linalg.norm(wektor(kl[0][1]["LowerTorso"].T @ kl[-1][1]["LowerTorso"])) > 1e-3 or abs(kl[0][0] - kl[-1][0]) > 1e-3:
        zle.append("początek i koniec klipu się nie zgadzają")
    print("klip awans: %d klatek, skok %.2f, najniżej tułów %.2f, uwagi: %s" % (
        DL, max(y for y, _ in kl), min(y for y, _ in kl), zle or "brak"))
    return not zle


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    k = klatki()
    ok = sprawdz(k)
    if "--sprawdz" not in sys.argv:
        zapisz(k)
        print("zapisane:", os.path.relpath(CEL, os.path.join(TU, "..", "..")))
    sys.exit(0 if ok else 1)
