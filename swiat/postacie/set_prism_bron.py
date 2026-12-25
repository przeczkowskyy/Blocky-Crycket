# -*- coding: utf-8 -*-
"""SET PRISM ARCHMAGE — Pryzmatyczny Kostur (model gładki z ikony PrismWeapon.png). Status: propozycja. Rejestruje się w katalogu
bronie_gladkie_legendy (L) w pamięci procesu (set_prism.py); wspólnych plików nie zmienia.

Układ broni: chwyt w zerze, trzonek wzdłuż Y (dół −1,04 jak w dzisiejszych kosturach), księżyc w płaszczyźnie XY."""
import math
import os

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import bronie_gladkie_legendy as L
from swiat.postacie import set_prism_wspolne as W

loft, kula = ZG.loft, ZG.kula
BRON = "prism_bron"
ARKUSZ_PX = 512
SR = [{"ny": [0.35, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.35], "ton": "sd"}]

KS_C, KS_R = np.array([0.0, 1.390]), 0.468                          # księżyc: środek i promień zewnętrzny
OTW = math.radians(32.0)                                           # kierunek otwarcia (na ikonie w prawo; tu trzonek stoi pionowo)
WE_C, WE_R = KS_C + 0.148 * np.array([math.cos(OTW), math.sin(OTW)]), 0.368
OS = (round(float(WE_C[0]), 4), round(float(WE_C[1]), 4), 0.0)     # oś kryształu i obiegu odłamków


def _luki(n=34):
    """Punkty łuku zewnętrznego i wewnętrznego od górnego rogu do dolnego (przez lewą stronę)."""
    d = float(np.linalg.norm(WE_C - KS_C))
    a = (d * d + KS_R ** 2 - WE_R ** 2) / (2 * d)
    fz = math.acos(max(-1.0, min(1.0, a / KS_R)))                  # rogi widziane ze środka zewnętrznego i wewnętrznego
    fw = math.acos(max(-1.0, min(1.0, (a - d) / WE_R)))
    Z, I = [], []
    for i in range(n + 1):
        u = i / n
        kz = OTW + fz + (2 * math.pi - 2 * fz) * u
        kw = OTW + fw + (2 * math.pi - 2 * fw) * u
        Z.append(KS_C + KS_R * np.array([math.cos(kz), math.sin(kz)]))
        I.append(WE_C + WE_R * np.array([math.cos(kw), math.sin(kw)]))
    return np.array(Z), np.array(I)


def _ksiezyc(S):
    """Sierp z ostrą granią z przodu i z tyłu: zewnętrzny skos perłowy, wewnętrzny chłodny (dwa tony z ikony)."""
    Z, I = _luki()
    n = len(Z)
    B = W.Bryla(S)
    #     ułamek od brzegu zewnętrznego do wewnętrznego, wysokość (ułamek grubości)
    prz = ((0.0, 0.32), (0.10, 0.66), (0.48, 1.0), (0.56, 0.94), (0.86, 0.50), (0.86, -0.50), (0.56, -0.94), (0.48, -1.0), (0.10, -0.66), (0.0, -0.32))
    tony = ("s", "s", "sc", "sj", "sd", "sj", "sc", "s", "s", "sd")
    rz = []
    for i in range(n):
        szer = float(np.linalg.norm(Z[i] - I[i]))
        h = 0.012 + 0.098 * min(1.0, szer / 0.23) ** 0.8
        w = []
        for t, m in prz:
            q = Z[i] + (I[i] - Z[i]) * t
            w.append(B.w((q[0], q[1], h * m)))
        rz.append(w)
    k = len(prz)
    for i in range(n - 1):
        for j in range(k):
            j2 = (j + 1) % k
            t = tony[j]
            if j in (1, 7) and 0.30 < (i + 0.5) / (n - 1) < 0.52:
                t = "sj"                                           # długi połysk na zewnętrznym skosie
            B.f([rz[i][j], rz[i][j2], rz[i + 1][j2], rz[i + 1][j]], t)
            if j in (2, 3, 6, 7) or i in (0, 1, n - 3, n - 2):
                B.O.append((rz[i][j], rz[i + 1][j]))
        for j in (2, 7):
            B.O.append((rz[i][j], rz[i + 1][j]))
    for r_, q in ((rz[0], Z[0]), (rz[-1], Z[-1])):
        s = B.w((q[0] + (q[0] - KS_C[0]) * 0.03, q[1] + (q[1] - KS_C[1]) * 0.03, 0.0))
        for j in range(k):
            B.f([r_[j], r_[(j + 1) % k], s], "s")
            B.O += [(r_[j], r_[(j + 1) % k]), (r_[j], s)]
    return B.czesc(), I


def _poswiata(I):
    """Świecąca wstęga na wewnętrznej krawędzi sierpa (Neon) — widać ją z przodu, z tyłu i z boku."""
    n = len(I)
    pts, a = [], []
    for i in range(2, n - 2, 1):
        u = i / (n - 1)
        q = I[i] + (WE_C - I[i]) * 0.004
        pts.append((round(float(q[0]), 4), round(float(q[1]), 4), 0.0))
        a.append(round(0.008 + 0.036 * math.sin(math.pi * u) ** 0.7, 4))
    return loft("Swiec_Ksiezyc", pts, a, [round(v * 0.62, 4) for v in a], "k3", segm=6, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True)


def kostur():
    S = BRON
    dol = KS_C[1] - KS_R
    cz = [loft(S, [(0, -0.86, 0), (0, -0.40, 0), (0, 0.10, 0), (0, dol - 0.02, 0)], [0.070, 0.066, 0.066, 0.070], [0.070, 0.066, 0.066, 0.070], "f",
               segm=12, konce=("plaski", "plaski"), ile=10, bez_decymacji=True,
               tony=[{"kat": [35, 95], "ton": "fjj"}, {"kat": [215, 275], "ton": "fj"}, {"kat": [130, 200], "ton": "fd"}, {"kat": [310, 360], "ton": "fd"}])]
    # wrzosowa owijka w miejscu chwytu, ze srebrnymi obrączkami po bokach (pięść obejmuje środek)
    cz.append(loft(S, [(0, -0.165, 0), (0, 0.165, 0)], 0.078, 0.078, "fd", segm=12, konce=("plaski", "plaski"), bez_decymacji=True))
    for zn in (1, -1):
        pts = []
        for i in range(19):
            u = i / 18.0
            k = zn * 2 * math.pi * 1.5 * u
            pts.append((0.080 * math.cos(k), -0.15 + 0.30 * u, 0.080 * math.sin(k)))
        cz.append(loft(S, pts, 0.013, 0.013, "l", segm=4, kopula=0.5, bez_decymacji=True))
    for y in (-0.185, 0.185):
        cz.append(loft(S, [(0, y - 0.026, 0), (0, y + 0.026, 0)], 0.092, 0.092, "s", segm=14, kopula=0.45, bez_decymacji=True, tony=SR))
    # górna kapa: dwa srebrne wałki i kielich, w którym siedzi sierp
    for y, r, h in ((dol - 0.115, 0.112, 0.040), (dol - 0.035, 0.138, 0.046)):
        cz.append(loft(S, [(0, y - h * 0.5, 0), (0, y + h * 0.5, 0)], r, r, "s", segm=16, kopula=0.55, bez_decymacji=True, tony=SR))
    cz.append(loft(S, [(0, dol + 0.005, 0), (0, dol + 0.055, 0), (0, dol + 0.115, 0)], [0.120, 0.110, 0.060], [0.125, 0.122, 0.118], "s", segm=14,
                   konce=("plaski", "kopula"), kopula=0.3, bez_decymacji=True, tony=SR))
    for zz in (1.0, -1.0):                                          # odłamek na kapie z przodu i z tyłu
        cz.append(W.klejnot_plaski(S, (0.0, dol + 0.055, zz * 0.118), [(0.0, 0.082), (-0.052, 0.0), (0.0, -0.082), (0.052, 0.0)], 0.046, przod=(0, 0, zz),
                                   spod=0.03, ram=0.008))
    # dolne okucie i kryształ
    for y, r, h in ((-0.800, 0.096, 0.034), (-0.862, 0.112, 0.040)):
        cz.append(loft(S, [(0, y - h * 0.5, 0), (0, y + h * 0.5, 0)], r, r, "s", segm=14, kopula=0.5, bez_decymacji=True, tony=SR))
    cz.append(W.krysztal(S, (0, -1.045, 0), (0, -0.845, 0), 0.086, rodzaj="diament", faza=0.2, bok=(1, 0, 0), ram=0.009, zmiana=1))
    ks, I = _ksiezyc(S)
    cz += [ks, _poswiata(I)]
    # wielki kryształ wiruje w osi wnętrza sierpa, dwa odłamki krążą wokół niego
    cz.append(W.krysztal("Krysztal", (OS[0], OS[1] - 0.310, 0), (OS[0], OS[1] + 0.310, 0), 0.165, rodzaj="diament", faza=0.26, bok=(1, 0, 0), ram=0.014))
    odl = []
    for nr, (kat, dy, dl, r) in enumerate(((62.0, -0.075, 0.225, 0.052), (242.0, 0.045, 0.180, 0.043)), start=1):
        rho = 0.255
        x, z = OS[0] + rho * math.sin(math.radians(kat)), rho * math.cos(math.radians(kat))
        n = "Orbita_%d" % nr
        cz.append(W.krysztal(n, (x - 0.03, OS[1] + dy - dl / 2, z), (x + 0.03, OS[1] + dy + dl / 2, z), r, rodzaj="diament", segm=5, faza=0.4 * nr, bok=(1, 0, 0),
                             ram=0.007, zmiana=nr))
        odl.append((n, rho, kat))
    cz.append(W.gwiazdka("Swiec_Ksiezyc", (KS_C[0] - 0.281, KS_C[1] + 0.253, 0.108), 0.085))
    cz.append(W.gwiazdka("Swiec_Ksiezyc", (KS_C[0] - 0.281, KS_C[1] + 0.253, -0.108), 0.085, przod=(0, 0, -1)))
    for i, c in enumerate(cz):
        c.setdefault("nazwa", "c%d" % i)
    neon = "9FF2FF"
    zacz = {"Efekt_Orbita": L.zaczep(OS, opis="środek sierpa; oś Y = oś obrotu kryształu i obiegu dwóch odłamków"),
            "Efekt_Iskry": L.zaczep(OS, opis="iskry wokół kryształu"),
            "Efekt_Smuga0": L.zaczep((0.0, dol, 0.0), opis="początek smugi zamachu: nasada sierpa"),
            "Efekt_Smuga1": L.zaczep((0.0, KS_C[1] + KS_R, 0.0), opis="koniec smugi zamachu: szczyt sierpa")}
    ef_cz = {"Swiec_Ksiezyc": {"neon": neon, "puls": 0.7}, "Krysztal": {"wir": 30}}
    for n, rho, kat in odl:
        ef_cz[n] = {"orbita": 1.0, "promien": rho, "kat": kat}
    ef = L.efekty_wzor(BRON, "Pryzmatyczny Kostur", "Prism Archmage", "mag", "5CEFF6", "F765EC", "aura,orbita,wir,smuga,puls", zacz, ef_cz, 0.55,
                       orbita={"predkosc": 45, "os": "Efekt_Orbita", "kepler": False})
    return {"id": BRON, "klucz": BRON, "paleta": dict(W.P, k3=neon), "budzet": 6500, "czesci": cz, "efekty": ef, "skala_px": 1.0,
            "siatki": {BRON: {"budzet": 6500}, "Swiec_Ksiezyc": {"budzet": 600, "neon": neon}, "Krysztal": {"budzet": 600},
                       "Orbita_1": {"budzet": 300}, "Orbita_2": {"budzet": 300}},
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.05, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (0, 0, 0), "kamera": (-0.75, 0.2, -0.75)},
                       {"nazwa": "bok", "obrot": (0, 0, 0), "kamera": (1.0, 0.1, 0.15)}]}


def _ikona_biala(wyj):
    from PIL import Image
    os.makedirs(wyj, exist_ok=True)
    cel = os.path.join(wyj, "PrismWeapon_biale.png")
    if not os.path.isfile(cel):
        im = Image.open(os.path.join(ZG.REPO, "assets", "processed", "SklepPremium", "PrismWeapon.png")).convert("RGBA")
        t = Image.new("RGBA", im.size, (255, 255, 255, 255))
        t.alpha_composite(im)
        t.convert("RGB").save(cel)
    return cel


def zarejestruj(robocze):
    L.IKONY[BRON] = (_ikona_biala(robocze), (0, 0, ARKUSZ_PX, ARKUSZ_PX), 1.0)
    L.BRONIE[BRON] = kostur
    L.NAZWY[BRON] = "Pryzmatyczny Kostur / Prism Staff (Prism Archmage, legenda, Mag)"
    L.KLASY[BRON] = "mag"
    L.AKTORZY[BRON] = dict(L._AK["mag"])                           # chwyt „drzewce” jak dzisiejsze kostury w grze
    L.RODZAJE_BRONI[BRON] = "kostur"
    L.SKRYPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "set_prism_blender.py")
    L.zarejestruj()


def buduj():
    L.main(["wszystko", "--tylko", BRON])
