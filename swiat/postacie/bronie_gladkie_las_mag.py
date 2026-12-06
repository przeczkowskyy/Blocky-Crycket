# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — LAS, MAG: pięć broni puli Lv 1–10 przebudowanych z ikon UI metodą gładką (Paweł 6.12.2026 o wykutej
Różdżce z Patyka na kocie: „broń jest malutka i szara, bez tekstury… przebuduj co trzeba, żeby było dobrze”;
pytanie 183, D-243). Status: decyzja Pawła, czeka na potwierdzenie Karola.

Zastępują stare modele z klocków z `bronie_klas.py` pod TYMI SAMYMI id (katalog, kuźnia, zapisy graczy bez zmian):
  mag_rozdzka_z_patyka      — krzywy patyk z dwoma sękami, ścięty dół, żółta iskra-gwiazdka na czubku (ItemStickWand)
  mag_rozdzka_ze_swieczki   — owinięta rękojeść z mosiężną głowicą i miseczką, biała świeca z zaciekami, płomyk
                              (ItemCandleWand)
  mag_walek_czarodziejski   — wałek z dwiema rączkami, błękitne runy na boku, fioletowa kula na górnej rączce
                              (ItemMagicRollingPin)
  mag_kostur_z_miotly       — krzywy kij, niebieski sznur z klejnotem, wachlarz słomy w górę (ItemBroomStaff)
  mag_kostur_ucznia         — cienkie czerwonobrązowe drzewce, złoty kołnierz, złoty półksiężyc z błękitnym kryształem
                              (ItemApprenticeStaff)

Rozmiar jak bronie Bagna i Dżungli (kostury ok. 2,6–2,7 studa, różdżki i wałek ok. 2,2–2,3; stare różdżki miały 1,5).
Chwyt rodzajowy bez własnego pochylenia (rozdzka / drzewce / miecz z chwyty.py) — korekty chwytu w danych gry zostają.
Płomyk i iskra są małymi bryłami w kolorze (jak w starych modelach), poświaty z ikon pominięte (efekt, nie geometria).

    python -B swiat/postacie/bronie_gladkie_las_mag.py wszystko    # Blender: GLB, rendery, kontrola, plansze
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def _ik(nazwa):
    return os.path.join(REPO, "assets", "processed", nazwa).replace("\\", "/")


def _r(v, n=4):
    return round(float(v), n)


UJECIA = [{"nazwa": "przod", "obrot": (0, 0, -40), "kamera": (0.0, 0.3, 1.0)},
          {"nazwa": "bok", "obrot": (0, 80, -40), "kamera": (0.0, 0.3, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": (-25, -40, -30), "kamera": (0.0, 0.25, 1.0)}]
KORA = [{"ton": "kora_ciemna", "kat": [300, 60]}, {"ton": "kora_jasna", "kat": [150, 210]}]


# =========================================================================== klocki wspólne
def _kij(nazwa, punkty, r0, r1, ton="kora", tony=None, konce=("plaski", "kopula"), segm=14, gladz=3):
    """Krzywy kij: łamana zagęszczona (Catmull-Rom), promień od r0 (dół) do r1 (góra) z lekkim falowaniem."""
    P = [tuple(p) if len(p) == 3 else (p[0], p[1], 0.0) for p in punkty]
    g = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(gladz):
            t = k / float(gladz)
            g.append([_r(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t * t * t)) for j in range(3)])
    g.append([_r(v) for v in P[-1]])
    n = len(g) - 1
    rr = [_r((r0 + (r1 - r0) * i / float(n)) * (1.0 + 0.05 * math.sin(i * 1.9))) for i in range(n + 1)]
    return {"typ": "loft", "nazwa": nazwa, "punkty": g, "a": rr, "b": [_r(v * 0.94) for v in rr], "n": 2.0,
            "segm": segm, "szer": (1, 0, 0), "konce": list(konce), "ton": ton,
            "tony": list(tony if tony is not None else KORA) + [{"ton": "ciecie", "koniec": True, "t": [0.0, 0.5]}]}


def _sek(nazwa, p0, kier, dl, r=0.05, ton="kora"):
    """Krótki ścięty sęk wyrastający z kija w punkcie p0 w kierunku kier."""
    d = math.sqrt(sum(v * v for v in kier))
    k = [v / d for v in kier]
    pm = [_r(p0[i] + k[i] * dl * 0.5) for i in range(3)]
    p1 = [_r(p0[i] + k[i] * dl) for i in range(3)]
    return {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p0], pm, p1], "a": [r * 1.15, r, r * 0.9],
            "b": [r * 1.1, r * 0.95, r * 0.85], "n": 2.0, "segm": 10, "szer": (0, 0, 1), "konce": ["kopula", "plaski"],
            "ton": ton, "tony": [{"ton": "kora_ciemna", "kat": [300, 60]}, {"ton": "ciecie", "koniec": True, "t": [0.6, 1.0]}]}


def _walec(nazwa, y0, y1, r, ton, tony=None, konce=("plaski", "plaski"), segm=16, x=0.0, z=0.0, kroki=6, bez=False):
    pkt = [[_r(x), _r(y0 + (y1 - y0) * i / float(kroki)), _r(z)] for i in range(kroki + 1)]
    c = {"typ": "loft", "nazwa": nazwa, "punkty": pkt, "a": r, "b": r, "n": 2.0, "segm": segm, "szer": (1, 0, 0),
         "konce": list(konce), "ton": ton, "tony": list(tony or [])}
    if bez:
        c["bez_decymacji"] = True
    return c


def _pasy(ton, ile, od=0.72, do=1.0):
    """Reguły tonów: `ile` ciemnych pasów w poprzek (zwoje owijki)."""
    return [{"ton": ton, "t": [_r((k + od) / ile), _r((k + do) / ile)]} for k in range(ile)]


def _obrot(nazwa, profil, ton, srodek=(0, 0, 0), skala=(1, 1, 1), rot=(0, 0, 0), segm=20, tony=None, kropki=None,
           bez=False):
    c = {"typ": "obrot", "nazwa": nazwa, "profil": [[_r(a), _r(b)] for a, b in profil], "srodek": [_r(v) for v in srodek],
         "skala": list(skala), "rot": list(rot), "segm": segm, "ton": ton, "tony": list(tony or [])}
    if kropki:
        c["kropki"] = kropki
    if bez:
        c["bez_decymacji"] = True
    return c


def _kula(nazwa, c, r, ton, skala=(1, 1, 1), tony=None, kropki=None, segm=18):
    prof = [[math.sin(math.pi * i / 10.0), -math.cos(math.pi * i / 10.0)] for i in range(11)]
    prof[0][0], prof[-1][0] = 0.0, 0.0
    return _obrot(nazwa, prof, ton, srodek=c, skala=(r * skala[0], r * skala[1], r * skala[2]), segm=segm, tony=tony,
                  kropki=kropki)


def _kolec(nazwa, p0, p1, r, ton, splaszcz=1.0, szer=(1, 0, 0), tony=None):
    """Stożek od p0 (podstawa) do p1 (szpic)."""
    pm = [_r((p0[i] + p1[i]) / 2.0) for i in range(3)]
    return {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p0], pm, [_r(v) for v in p1]],
            "a": [r, r * 0.62, r * 0.12], "b": [r * splaszcz, r * 0.62 * splaszcz, r * 0.12 * splaszcz], "n": 2.0,
            "segm": 8, "szer": szer, "konce": ["plaski", "szpic"], "ton": ton, "tony": list(tony or []),
            "bez_decymacji": True}


def _opis(id_, klucz, paleta, czesci, budzet):
    return {"id": id_, "klucz": klucz, "paleta": paleta, "budzet": budzet, "czesci": czesci,
            "zaczep": "RightGripAttachment", "skala_px": 1.0, "ujecia": UJECIA}


DREWNO = {"kora": "8A5434", "kora_ciemna": "5C3620", "kora_jasna": "A86C44", "ciecie": "E8C28E"}


# =========================================================================== 1. Różdżka z Patyka
def rozdzka_z_patyka():
    # długość: czubek najwyżej ok. 1,47 nad chwytem — dłuższa różdżka wbija się w ziemię w kuli ognia i lodowym
    # pocisku (pierwsza próba 6.12 z czubkiem 1,99: ziemia −0,47 i −0,33); za to gruba i z dużą iskrą
    kij = [(0.06, -0.45), (0.0, -0.15), (-0.075, 0.12), (-0.01, 0.38), (0.075, 0.62), (0.0, 0.85), (0.05, 1.03), (0.0, 1.19)]
    cz = [_kij("patyk", kij, 0.105, 0.062),
          _sek("sek dolny", (-0.045, 0.24, 0.0), (-1.0, 0.75, 0.15), 0.20, 0.055),
          _sek("sek gorny", (0.07, 0.66, 0.0), (1.0, 0.8, -0.1), 0.22, 0.05)]
    # iskra: jasna kulka i sześć promyków (gwiazdka w płaszczyźnie lica)
    c = (0.0, 1.26, 0.0)
    cz.append(_kula("iskra", c, 0.115, "iskra", tony=[{"ton": "iskra_jasna", "ny": [0.25, 1.0]}]))
    for i in range(6):
        a = math.radians(30 + 60 * i)
        dl = 0.215 if i % 2 == 0 else 0.165
        cz.append(_kolec("promyk %d" % i, (c[0] + 0.08 * math.cos(a), c[1] + 0.08 * math.sin(a), 0.0),
                         (c[0] + dl * math.cos(a), c[1] + dl * math.sin(a), 0.0), 0.034, "iskra_promien"))
    paleta = dict(DREWNO, iskra="FFE066", iskra_jasna="FFF7C8", iskra_promien="FFB648")
    return _opis("mag_rozdzka_z_patyka", _ik("ItemStickWand"), paleta, cz, 2600)


# =========================================================================== 2. Różdżka ze Świeczki
def rozdzka_ze_swieczki():
    cz = []
    # głowica i miseczka z mosiądzu, rękojeść owinięta skórą
    cz.append(_obrot("glowica", [(0, -0.50), (0.10, -0.495), (0.135, -0.45), (0.135, -0.40), (0.10, -0.36), (0, -0.355)],
                     "mosiadz", tony=[{"ton": "mosiadz_jasny", "ny": [0.45, 1.0]}, {"ton": "mosiadz_ciemny", "ny": [-1.0, -0.45]}]))
    cz.append(_walec("rekojesc", -0.38, 0.27, 0.098, "skora", tony=_pasy("skora_ciemna", 8) + [{"ton": "skora_jasna", "kat": [160, 200]}],
                     bez=True))
    cz.append(_obrot("miseczka", [(0, 0.24), (0.15, 0.245), (0.215, 0.30), (0.225, 0.35), (0.18, 0.40), (0, 0.405)], "mosiadz",
                     tony=[{"ton": "mosiadz_jasny", "ny": [0.4, 1.0]}, {"ton": "mosiadz_ciemny", "ny": [-1.0, -0.4]}]))
    # świeca: lekko krzywy walec, stopiony wierzch, zacieki
    # (czubek płomyka ok. 1,46 nad chwytem — ta sama granica co przy Różdżce z Patyka: ziemia w kuli ognia)
    cz.append(_obrot("swieca", [(0, 0.38), (0.165, 0.385), (0.172, 0.55), (0.165, 0.80), (0.160, 0.96), (0.180, 1.02),
                                (0.165, 1.07), (0.08, 1.10), (0, 1.095)], "wosk", segm=22,
                     tony=[{"ton": "wosk_jasny", "ny": [0.5, 1.0]}],
                     kropki=[{"kier": [-0.75, 0.1, 0.65], "r": 26, "ton": "wosk_cien"}]))
    for i, (kat, y_g, dl, r) in enumerate(((20, 1.03, 0.36, 0.052), (95, 1.04, 0.22, 0.046), (165, 1.03, 0.46, 0.054),
                                           (250, 1.04, 0.18, 0.044), (310, 1.03, 0.29, 0.048))):
        a = math.radians(kat)
        x, z = 0.165 * math.sin(a), 0.165 * math.cos(a)
        cz.append({"typ": "loft", "nazwa": "zaciek %d" % i,
                   "punkty": [[_r(x * 0.94), _r(y_g), _r(z * 0.94)], [_r(x), _r(y_g - dl * 0.5), _r(z)],
                              [_r(x * 1.03), _r(y_g - dl), _r(z * 1.03)]],
                   "a": [r * 0.9, r * 0.85, r * 1.15], "b": [r * 0.7, r * 0.7, r * 0.95], "n": 2.0, "segm": 10,
                   "szer": (_r(math.cos(a)), 0, _r(-math.sin(a))), "konce": ["kopula", "kopula"], "ton": "wosk_jasny"})
    # zaciek, który spłynął na miseczkę i wisi kroplą
    cz.append({"typ": "loft", "nazwa": "zaciek na miseczce", "punkty": [[0.06, 0.52, 0.165], [0.10, 0.41, 0.20], [0.11, 0.28, 0.225],
                                                                     [0.11, 0.17, 0.215]],
               "a": [0.05, 0.055, 0.05, 0.06], "b": [0.04, 0.045, 0.04, 0.055], "n": 2.0, "segm": 10, "szer": (1, 0, 0),
               "konce": ["kopula", "kopula"], "ton": "wosk_jasny"})
    # knot i płomyk
    cz.append(_walec("knot", 1.08, 1.17, 0.02, "knot", konce=("plaski", "kopula"), segm=8, kroki=2))
    cz.append(_obrot("plomyk", [(0, 0.0), (0.075, 0.04), (0.10, 0.10), (0.08, 0.16), (0.04, 0.215), (0, 0.26)], "plomien",
                     srodek=(0.0, 1.14, 0.0), skala=(1, 1, 0.8), segm=16, tony=[{"ton": "plomien_zolty", "seg": [0, 1]}]))
    cz.append(_obrot("plomyk srodek", [(0, 0.0), (0.045, 0.035), (0.058, 0.085), (0.033, 0.145), (0, 0.18)], "plomien_jasny",
                     srodek=(0.0, 1.155, 0.045), skala=(1, 1, 0.7), segm=12))
    paleta = {"mosiadz": "C8963C", "mosiadz_jasny": "E8C06A", "mosiadz_ciemny": "8E6424",
              "skora": "7A4A2C", "skora_ciemna": "52301C", "skora_jasna": "96603C",
              "wosk": "EDE6D2", "wosk_jasny": "FBF7EA", "wosk_cien": "CFC3A6", "knot": "3A2A22",
              "plomien": "F47A24", "plomien_zolty": "FFB43C", "plomien_jasny": "FFE27A"}
    return _opis("mag_rozdzka_ze_swieczki", _ik("ItemCandleWand"), paleta, cz, 3000)


# =========================================================================== 3. Wałek Czarodziejski
_RUNY = {  # kreski w układzie (u wzdłuż wałka, v w poprzek), pola −1…1
    "K": [[(-0.8, -1), (-0.8, 1)], [(-0.8, 0), (0.8, 1)], [(-0.8, 0), (0.8, -1)]],
    "I": [[(0, -1), (0, 1)]],
    "B": [[(-0.8, -1), (-0.8, 1)], [(-0.8, 1), (0.8, 0.5), (-0.8, 0), (0.8, -0.5), (-0.8, -1)]],
    "D": [[(-0.9, -1), (-0.9, 1)], [(0.9, -1), (0.9, 1)], [(-0.9, 1), (0.9, -1)], [(-0.9, -1), (0.9, 1)]],
    "N": [[(-0.8, -1), (-0.8, 1)], [(-0.8, 1), (0.8, -1)], [(0.8, -1), (0.8, 1)]],
}


def walek_czarodziejski():
    R = 0.255
    y0, y1 = 0.24, 1.50
    cz = []
    cz.append(_obrot("raczka dolna", [(0, -0.40), (0.085, -0.39), (0.122, -0.32), (0.118, -0.24), (0.085, -0.14), (0.072, 0.0),
                                      (0.078, 0.14), (0.10, 0.24), (0, 0.26)], "raczka",
                     tony=[{"ton": "raczka_jasna", "ny": [0.5, 1.0]}, {"ton": "raczka_ciemna", "ny": [-1.0, -0.6]}]))
    cz.append(_obrot("walek", [(0, y0), (R - 0.05, y0), (R - 0.012, y0 + 0.02), (R, y0 + 0.07), (R, y1 - 0.07),
                               (R - 0.012, y1 - 0.02), (R - 0.05, y1), (0, y1)], "drewno", segm=26,
                     tony=[{"ton": "drewno_ciemne", "seg": [0, 1]}, {"ton": "drewno_ciemne", "seg": [5, 6]}],
                     kropki=[{"kier": [-0.8, 0.0, 0.6], "r": 16, "ton": "drewno_jasne"}]))
    cz.append(_obrot("raczka gorna", [(0, 1.48), (0.10, 1.50), (0.078, 1.60), (0.072, 1.72), (0.085, 1.80), (0, 1.82)], "raczka",
                     tony=[{"ton": "raczka_jasna", "ny": [0.5, 1.0]}]))
    cz.append(_kula("kula", (0.0, 1.925, 0.0), 0.15, "kula", tony=[{"ton": "kula_ciemna", "ny": [-1.0, -0.35]}],
                    kropki=[{"kier": [-0.45, 0.6, 0.66], "r": 22, "ton": "kula_jasna"}]))
    # runy z przodu (i te same z tyłu, żeby wałek był czytelny z obu stron)
    su, sv, gr = 0.085, 0.105, 0.024
    for strona in (1.0, -1.0):
        for i, znak in enumerate("KIBDN"):
            yc = y0 + 0.19 + i * 0.22
            for j, kreska in enumerate(_RUNY[znak]):
                pkt = []
                for (u, v) in kreska:
                    x = v * sv * strona
                    pkt.append([_r(x), _r(yc + u * su), _r(strona * (math.sqrt(R * R - x * x) + 0.004))])
                if len(pkt) == 2:                                   # loft potrzebuje punktu pośredniego
                    m = [(pkt[0][k] + pkt[1][k]) / 2.0 for k in range(3)]
                    m[2] = strona * (math.sqrt(R * R - m[0] * m[0]) + 0.004)
                    pkt = [pkt[0], [_r(v) for v in m], pkt[1]]
                cz.append({"typ": "loft", "nazwa": "runa %s%d%s" % (znak, j, "p" if strona > 0 else "t"), "punkty": pkt,
                           "a": gr, "b": 0.014, "n": 2.0, "segm": 6, "szer": (1, 0, 0), "konce": ["kopula", "kopula"],
                           "ton": "runa", "bez_decymacji": True})
    paleta = {"drewno": "8C5230", "drewno_ciemne": "6A3A20", "drewno_jasne": "A9683E",
              "raczka": "A45E3A", "raczka_jasna": "C27A4C", "raczka_ciemna": "74402A",
              "kula": "B06AE0", "kula_jasna": "E9C8FF", "kula_ciemna": "7A3EB0", "runa": "CFE6FF"}
    return _opis("mag_walek_czarodziejski", _ik("ItemMagicRollingPin"), paleta, cz, 3800)


# =========================================================================== 4. Kostur z Miotły
def kostur_z_miotly():
    kij = [(0.05, -0.98), (0.0, -0.66), (-0.05, -0.32), (-0.01, 0.0), (0.035, 0.30), (-0.02, 0.60), (0.0, 0.94)]
    cz = [_kij("kij", kij, 0.098, 0.082, konce=("plaski", "plaski")),
          _sek("sek", (-0.04, -0.36, 0.0), (-1.0, 0.6, 0.2), 0.16, 0.05)]
    # postrzępiony kołnierz słomy pod sznurem
    for i in range(7):
        a = math.radians(i * 360.0 / 7 + 12)
        dx, dz = math.sin(a), math.cos(a)
        cz.append(_kolec("slomka dol %d" % i, (0.085 * dx, 0.94, 0.085 * dz), (0.20 * dx, 0.70 - 0.05 * (i % 2), 0.17 * dz),
                         0.055, "sloma_ciemna" if i % 2 else "sloma", splaszcz=0.6, szer=(_r(dz), 0, _r(-dx))))
    # wachlarz słomy: bryła obrotowa spłaszczona przód–tył + postrzępione końce i kreski słomy
    sz = 0.60
    cz.append(_obrot("sloma", [(0, 0.90), (0.115, 0.905), (0.15, 1.02), (0.22, 1.24), (0.31, 1.46), (0.37, 1.63), (0.30, 1.66),
                               (0, 1.60)], "sloma", skala=(1, 1, sz), segm=22,
                     tony=[{"ton": "sloma_ciemna", "seg": [6, 7]}, {"ton": "sloma_jasna", "ny": [0.3, 1.0]}]))
    for i, (x, dl, ton) in enumerate(((-0.33, 0.20, "sloma"), (-0.22, 0.30, "sloma_jasna"), (-0.10, 0.24, "sloma"),
                                      (0.02, 0.34, "sloma_jasna"), (0.13, 0.25, "sloma"), (0.24, 0.31, "sloma_jasna"),
                                      (0.34, 0.19, "sloma"))):
        for z in (0.07, -0.07):
            cz.append(_kolec("kosmyk %d%s" % (i, "p" if z > 0 else "t"), (x * 0.92, 1.58, z), (x * 1.22, 1.60 + dl, z * 1.5),
                             0.075, ton, splaszcz=0.55))
    for i, x in enumerate((-0.19, -0.065, 0.065, 0.19)):                 # ciemne kreski słomy na licu i z tyłu
        for strona in (1.0, -1.0):
            pkt = []
            for k in range(5):
                t = k / 4.0
                y = 1.08 + 0.50 * t
                rr = 0.17 + (0.36 - 0.17) * t                            # promień wachlarza na tej wysokości
                xx = x * (0.55 + 0.85 * t)
                zz = strona * (sz * math.sqrt(max(rr * rr - xx * xx, 0.0004)) + 0.004)
                pkt.append([_r(xx), _r(y), _r(zz)])
            cz.append({"typ": "loft", "nazwa": "kreska %d%s" % (i, "p" if strona > 0 else "t"), "punkty": pkt, "a": 0.016,
                       "b": 0.01, "n": 2.0, "segm": 6, "szer": (1, 0, 0), "konce": ["szpic", "szpic"], "ton": "sloma_ciemna",
                       "bez_decymacji": True})
    # niebieski sznur z klejnotem i dwoma zwisającymi końcami
    cz.append(_walec("sznur", 0.90, 1.10, 0.165, "sznur", tony=_pasy("sznur_ciemny", 4, 0.74) + [{"ton": "sznur_jasny", "kat": [165, 195]}],
                     segm=18, bez=True))
    cz[-1]["b"] = 0.125
    cz.append(_obrot("klejnot", [(0, -0.085), (0.075, -0.03), (0.075, 0.03), (0, 0.085)], "klejnot", srodek=(0.0, 1.0, 0.135),
                     skala=(1, 1, 0.55), rot=(0, 0, 0), segm=6, tony=[{"ton": "klejnot_jasny", "ny": [0.2, 1.0]}], bez=True))
    for i, (x0, dl) in enumerate(((0.13, 0.34), (0.165, 0.24))):
        cz.append({"typ": "loft", "nazwa": "koniec sznura %d" % i,
                   "punkty": [[x0, 0.95, 0.06], [x0 + 0.05, 0.95 - dl * 0.45, 0.08], [x0 + 0.02, 0.95 - dl, 0.07]],
                   "a": 0.026, "b": 0.022, "n": 2.0, "segm": 8, "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "ton": "sznur",
                   "tony": _pasy("sznur_ciemny", 4, 0.7), "bez_decymacji": True})
    paleta = dict(DREWNO, sloma="C9A460", sloma_jasna="E3C582", sloma_ciemna="97743C",
                  sznur="3E86D8", sznur_jasny="7DB8F2", sznur_ciemny="2A5C9E", klejnot="57C2F5", klejnot_jasny="C6F0FF")
    return _opis("mag_kostur_z_miotly", _ik("ItemBroomStaff"), paleta, cz, 4200)


# =========================================================================== 5. Kostur Ucznia
def kostur_ucznia():
    cz = []
    cz.append(_walec("drzewce", -0.98, 1.00, 0.066, "drzewce",
                     tony=_pasy("drzewce_ciemne", 9, 0.86) + [{"ton": "drzewce_jasne", "kat": [160, 200]}],
                     konce=("kopula", "plaski"), segm=14, kroki=10, bez=True))
    cz.append(_obrot("kolnierz", [(0, 0.95), (0.105, 0.955), (0.125, 1.00), (0.092, 1.05), (0.112, 1.10), (0.085, 1.16),
                                  (0, 1.165)], "zloto",
                     tony=[{"ton": "zloto_jasne", "ny": [0.35, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.4]}], bez=True))
    # półksiężyc: łuk od górnego rogu (50°) przez lewą stronę do dolnego rogu (325°), najgrubszy naprzeciw otwarcia
    cx, cy, Rk = 0.02, 1.46, 0.285
    pkt, aa, bb = [], [], []
    n = 22
    for i in range(n + 1):
        t = i / float(n)
        th = math.radians(50.0 + (325.0 - 50.0) * t)
        g = math.sin(math.pi * t) ** 0.75                                # grubość: 0 na rogach, 1 w środku łuku
        rad = 0.016 + 0.098 * g                                          # półgrubość w płaszczyźnie (promieniowo)
        # środek przekroju przesunięty na zewnątrz, żeby wewnętrzna krawędź była łukiem o mniejszym promieniu
        rr = Rk + 0.045 * g
        pkt.append([_r(cx + rr * math.cos(th)), _r(cy + rr * math.sin(th)), 0.0])
        aa.append(_r(0.018 + 0.05 * g))                                  # półgrubość przód–tył
        bb.append(_r(rad))
    cz.append({"typ": "loft", "nazwa": "polksiezyc", "punkty": pkt, "a": aa, "b": bb, "n": 2.2, "segm": 14, "szer": (0, 0, 1),
               "konce": ["szpic", "szpic"], "ton": "zloto",
               "tony": [{"ton": "zloto_jasne", "kat": [60, 120]}, {"ton": "zloto_ciemne", "kat": [240, 300]}],
               "waga_budzetu": 1.4})
    # kryształ w środku: wydłużony ośmiościan, lekko pochylony
    cz.append(_obrot("krysztal", [(0, -0.21), (0.085, -0.05), (0.085, 0.05), (0, 0.21)], "krysztal", srodek=(cx + 0.02, cy, 0.0),
                     skala=(1, 1, 0.75), rot=(0, 0, -12), segm=6,
                     tony=[{"ton": "krysztal_jasny", "ny": [0.2, 1.0]}, {"ton": "krysztal_ciemny", "ny": [-1.0, -0.3]}], bez=True))
    paleta = {"drzewce": "8A3F2A", "drzewce_jasne": "A9553A", "drzewce_ciemne": "5E2A1C",
              "zloto": "E2A63A", "zloto_jasne": "F8D36E", "zloto_ciemne": "A8731E",
              "krysztal": "5AC8FA", "krysztal_jasny": "CDF2FF", "krysztal_ciemny": "2E86D0"}
    return _opis("mag_kostur_ucznia", _ik("ItemApprenticeStaff"), paleta, cz, 3000)


# =========================================================================== katalog (dopisywany do bronie_gladkie)
BRONIE = {"mag_rozdzka_z_patyka": rozdzka_z_patyka, "mag_rozdzka_ze_swieczki": rozdzka_ze_swieczki,
          "mag_walek_czarodziejski": walek_czarodziejski, "mag_kostur_z_miotly": kostur_z_miotly,
          "mag_kostur_ucznia": kostur_ucznia}
NAZWY = {"mag_rozdzka_z_patyka": "Różdżka z Patyka", "mag_rozdzka_ze_swieczki": "Różdżka ze Świeczki",
         "mag_walek_czarodziejski": "Wałek Czarodziejski", "mag_kostur_z_miotly": "Kostur z Miotły",
         "mag_kostur_ucznia": "Kostur Ucznia"}
KLUCZE = {"mag_rozdzka_z_patyka": _ik("ItemStickWand"), "mag_rozdzka_ze_swieczki": _ik("ItemCandleWand"),
          "mag_walek_czarodziejski": _ik("ItemMagicRollingPin"), "mag_kostur_z_miotly": _ik("ItemBroomStaff"),
          "mag_kostur_ucznia": _ik("ItemApprenticeStaff")}
# rodzaj chwytu jak w bronie_klas.BRONIE (katalog i dane gry bez zmian); kontrola w spoczynku, chodzie, ataku i trzech
# czarach Kota-Maga (stara różdżka była krótka, bo dłuższa wbijała się w ziemię w kuli ognia — tu liczone z siatki)
_KLIPY = ("idle", "chod", "atak", "kula_ognia", "lodowy_pocisk", "bariera")
_CHWYT = {"mag_rozdzka_z_patyka": "rozdzka", "mag_rozdzka_ze_swieczki": "rozdzka", "mag_walek_czarodziejski": "miecz",
          "mag_kostur_z_miotly": "drzewce", "mag_kostur_ucznia": "drzewce"}
AKTORZY = {i: {"aktor": "kot_mag", "chwyt": _CHWYT[i], "klipy": _KLIPY, "atak": ("atak", 9), "spoczynek": ("idle", 0),
               "kamera": (-0.7, 0.2, 0.85)} for i in BRONIE}
POCHYLENIE = {}


def zarejestruj(bg):
    """Wpis w katalogu bronie_gladkie (wywołuje bronie_gladkie._dolacz_krainy przy imporcie)."""
    bg.BRONIE.update(BRONIE)
    bg.AKTORZY.update(AKTORZY)
    bg.NAZWY.update(NAZWY)
    bg.POCHYLENIE.update(POCHYLENIE)
    if hasattr(bg, "KLUCZE"):
        bg.KLUCZE.update(KLUCZE)


if __name__ == "__main__":
    from swiat.postacie import bronie_gladkie as _bg
    zarejestruj(_bg)
    argv = sys.argv[1:] or ["wszystko"]
    if "--tylko" not in argv:
        argv += ["--tylko", ",".join(BRONIE)]
    sys.exit(_bg.main(argv))
