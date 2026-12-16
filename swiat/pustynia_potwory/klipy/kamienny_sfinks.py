# -*- coding: utf-8 -*-
"""Klipy Kamiennego Sfinksa: posąg, który siedzi i czeka, a w ruchu i w skoku staje się ciężkim, kroczącym kotem.

Silnik ruchu (`Ruch`) i zasady zapisu póz: klipy/straznik_klepsydry.py. Cele łap: (x, z, wysokość, rx, ry, rz, waga);
przednie to „@DlonPL/PP”, tylne „@StopaTL/TP”.
"""
import math

from swiat.pustynia_potwory.klipy.straznik_klepsydry import ZERO, Ruch, dorzuc, faza_kroku, garb, okno

CHWILE = {"atak": 13, "umiejetnosc": 34, "skupienie": 24, "przebudzenie": 32, "trafienie": 4, "unik": 12, "wiwat": 20, "upadek": 50}
KROK_STUDY = 3.2                                                # studów na jeden cykl klipu `ruch` (1,33 s)
PX, PZ, TX, TZ = 0.75, 1.2, 1.55, 0.2                           # kostki łap w siadzie: przednie i tylne
KONCZYNY = [("LapaPL", None, "DlonPL"), ("LapaPP", None, "DlonPP"), ("LapaTL", None, "StopaTL"), ("LapaTP", None, "StopaTP")]


def przod(x=PX, z=PZ, h=0.0, rx=0, ry=0, w=1, s="LP"):
    return {"@DlonP" + q: ((x if q == "L" else -x), z, h, rx, ry if q == "L" else -ry, 0, w) for q in s}


def tyl(x=TX, z=TZ, h=0.0, rx=0, ry=0, w=1, s="LP"):
    return {"@StopaT" + q: ((x if q == "L" else -x), z, h, rx, ry if q == "L" else -ry, 0, w) for q in s}


def _z(*czesci, **kosci):
    out = {}
    for c in czesci:
        out.update(c)
    out.update(kosci)
    return out


OGON_W_GORE = {"Ogon1": (-62, 92, 0), "Ogon2": (0, 42, 0)}       # z pętli przy łapach: do tyłu i łukiem w górę
# postawa na czterech łapach: zad w górę, pierś do przodu i w dół, głowa trzyma poziom
STOI = _z(przod(0.72, 1.35), tyl(1.6, -1.25), OGON_W_GORE, Cialo=((33, 0, 0), (0, 0.95, -0.3)), Piers=((-9, 0, 0), (0, 0.05, 0.3)), Glowa=((-19, 0, 0), (0, 0.1, 0.15)))


def dodaj(p):
    r = Ruch(p, KONCZYNY, _z(przod(), tyl()), {"Glowa": 1.0, "Ogon1": 1.5, "Ogon2": 3.0}, ("Ogon1", "Ogon2"))
    p.zaczep_w("CiosAttachment", "DlonPP", (-0.9, 0.3, 2.7))      # szpony prawej łapy = punkt zwykłego ciosu
    p.zaczep_w("CiosLAttachment", "DlonPL", (0.9, 0.3, 2.7))
    for klip in (idle, ruch, atak, umiejetnosc, skupienie, przebudzenie, trafienie, unik, upadek, wiwat):
        klip(p, r)
    return r


def idle(p, r, n=90):
    """Posąg, który żyje (3 s): prawie niewidoczny oddech, głowa powoli śledzi ofiarę, rusza się sam koniec ogona."""
    kl = []
    for f in range(n + 1):
        t = f / float(n)
        b, c, a = garb(t, 0.95), garb(t, 1.3), math.sin(2 * math.pi * t)
        pz = r.pelna({})
        dorzuc(pz, "Piers", (-1.4 * b, 0, 0.4 * a), (0, 0.06 * b, 0))
        dorzuc(pz, "Glowa", (1.2 * b + 2.2 * c, 8 * math.sin(2 * math.pi * t - 0.5 * b), 1.2 * a), (0, 0.03 * c, 0))
        dorzuc(pz, "Szczeka", (2.0 * c, 0, 0))
        dorzuc(pz, "Ogon2", (-5 * garb(t, 1.6), 13 * garb(t, 0.7) - 7 * garb(t, 2.2), 0))
        kl.append(pz)
    return r.zapisz(p.klip("idle", n, petla=True), kl)


def ruch(p, r, n=40):
    """Krok czterotaktowy (1,33 s): lewa tylna, lewa przednia, prawa tylna, prawa przednia. Łopatki pracują na zmianę,
    głowa nisko i równo, ogon uniesiony. Łapa w podporze jedzie równo do tyłu (KROK_STUDY na cykl)."""
    podp, kl = 0.68, []
    for f in range(n + 1):
        t = f / float(n)
        a = 2 * math.pi * t
        pz = r.pelna(STOI)
        for s, zn, qt, qp in (("L", 1, 0.0, 0.25), ("P", -1, 0.5, 0.75)):
            z, h, rx = faza_kroku(t - qt, KROK_STUDY * podp, podp, 0.5, 16)
            pz["@StopaT" + s] = (zn * 1.6, -1.2 + z, h, rx, zn * 4, 0, 1)
            z, h, rx = faza_kroku(t - qp, KROK_STUDY * podp, podp, 0.62, 18)
            pz["@DlonP" + s] = (zn * 0.72, 1.45 + z, h, rx, zn * 3, 0, 1)
        dorzuc(pz, "Cialo", (1.3 * math.sin(2 * a + 0.8), -4.5 * math.cos(a), -3.2 * math.sin(a - 0.2)), (0.16 * math.sin(a - 0.2), -0.07 * math.cos(2 * a - 0.6), 0))
        dorzuc(pz, "Piers", (-1.0 * math.sin(2 * a + 0.8), 8 * math.sin(a), 4.5 * math.cos(a + 0.2)), (0, -0.05 * math.cos(2 * a + 1.0), 0))
        dorzuc(pz, "Glowa", (1.5 * math.sin(2 * a), -4 * math.sin(a) + 4 * math.cos(a), -2.5 * math.cos(a)))
        dorzuc(pz, "Ogon1", (0, 7 * math.sin(a - 0.8), 0))
        dorzuc(pz, "Ogon2", (0, 9 * math.sin(a - 1.7), 5 * math.sin(a - 1.2)))
        kl.append(pz)
    return r.zapisz(p.klip("ruch", n, petla=True), kl)


def atak(p, r, n=30):
    """Cios łapą (1 s): ciężar w tył, prawa łapa wysoko z boku (kl. 8–10), cięcie szponami w poprzek — trafienie
    w kl. 13, łapa wbija się w ziemię (kl. 15) i dopiero potem wraca."""
    wz = _z(Cialo=((-8, -9, -5), (0.25, 0.12, -0.35)), Piers=(-5, -12, -3), Glowa=((6, 18, 4), (0, -0.05, 0)), LapaPP=(-98, -8, -34), DlonPP=(24, 0, 0))
    wz["@DlonPP"] = (-PX, PZ, 0, 0, 0, 0, 0)
    wz2 = _z(wz, Cialo=((-10, -11, -6), (0.28, 0.14, -0.42)), LapaPP=(-108, -10, -38))
    ud = _z(tyl(TX, 0.15, rx=8), Cialo=((15, 8, 3), (0.1, 0.42, 0.75)), Piers=(10, 12, 3), Glowa=(-18, -16, -2), Szczeka=(17, 0, 0), LapaPP=(-72, 10, 0), Ogon1=(0, 14, 0))
    ud["@DlonPP"] = (-0.15, 3.9, 1.5, -30, 24, 0, 1)
    zi = _z(ud, Cialo=((18, 10, 4), (0.1, 0.3, 0.85)), Piers=(13, 14, 4), Glowa=(-24, -18, -3), Szczeka=(20, 0, 0))
    zi["@DlonPP"] = (0.0, 3.3, 0, 0, 26, 0, 1)
    wr = _z(Cialo=((7, 2, 1), (0.05, 0.12, 0.3)), Piers=(4, 4, 1), Glowa=(-9, -5, 0), Szczeka=(5, 0, 0))
    wr["@DlonPP"] = (-0.5, 2.0, 0.5, 14, 8, 0, 1)
    return r.sekwencja(p.klip("atak", n, petla=False), (0, 8, 10, 13, 15, 20, 25, n), ({}, wz, wz2, ud, zi, zi, wr, {}), {0: "ss", 2: "u", 3: "l"}, ziemia=True)


def umiejetnosc(p, r, n=54):
    """Uderzenie z góry (1,8 s): przypada do ziemi (kl. 9–14), wybija się (kl. 18), zawisa z łapami nad głową
    (kl. 24–28) i spada obiema przednimi łapami w kl. 34. Wstrząs, powrót do siadu krokiem."""
    przys = _z(przod(0.85, 1.35), tyl(1.6, 0.0), Cialo=((13, 0, 0), (0, -0.08, -0.45)), Piers=((17, 0, 0), (0, -0.25, 0.1)), Glowa=((-26, 0, 0), (0, -0.1, 0.1)), Ogon2=(0, -18, 0))
    wyb = _z(przod(0.75, 1.5, w=0), tyl(1.6, 0.0, rx=20), OGON_W_GORE, Cialo=((-14, 0, 0), (0, 1.2, 0.1)), Piers=(-8, 0, 0), Glowa=(8, 0, 0),
             LapaPL=(-62, 0, 6), LapaPP=(-62, 0, -6))
    lot = _z(przod(w=0), tyl(1.6, 0.2, w=0), OGON_W_GORE, Cialo=((-17, 0, 0), (0, 3.5, 0.5)), Piers=(-8, 0, 0), Glowa=(16, 0, 0), Szczeka=(16, 0, 0),
             LapaPL=(-118, 0, 10), LapaPP=(-118, 0, -10), DlonPL=(30, 0, 0), DlonPP=(30, 0, 0), LapaTL=(38, 0, 6), LapaTP=(38, 0, -6), StopaTL=(25, 0, 0), StopaTP=(25, 0, 0))
    lot2 = _z(lot, Cialo=((-8, 0, 0), (0, 3.55, 0.8)), LapaPL=(-126, 0, 10), LapaPP=(-126, 0, -10), LapaTL=(22, 0, 6), LapaTP=(22, 0, -6))
    ud = _z(przod(0.8, 3.1), tyl(1.65, 0.1, 0.25, 14), OGON_W_GORE, Cialo=((29, 0, 0), (0, 0.75, 0.85)), Piers=((8, 0, 0), (0, -0.1, 0.1)), Glowa=(-30, 0, 0), Szczeka=(24, 0, 0))
    dob = _z(ud, tyl(1.65, 0.1), Cialo=((26, 0, 0), (0, 0.38, 0.8)), Piers=((9, 0, 0), (0, -0.25, 0.1)), Glowa=(-28, 0, 0), Szczeka=(20, 0, 0))
    wst = _z(przod(0.78, 2.2, 0.3, 8), tyl(1.6, 0.1), Cialo=((13, 0, 0), (0, 0.35, 0.3)), Piers=(2, 0, 0), Glowa=(-13, 0, 0), Szczeka=(4, 0, 0), Ogon1=(-12, 40, 0), Ogon2=(0, 16, 0))

    def drzy(f, pz):
        w = okno(f, 8, 11, 14, 16)
        dorzuc(pz, "Cialo", (0, 0, 0.6 * w * math.sin(f * 2.4)))
        if f >= 34:
            w = math.exp(-(f - 34) / 3.0)
            dorzuc(pz, "Piers", (2.6 * w * math.sin((f - 34) * 1.9), 0, 0))
    return r.sekwencja(p.klip("umiejetnosc", n, petla=False), (0, 9, 14, 18, 24, 28, 34, 36, 43, 48, n), ({}, przys, przys, wyb, lot, lot2, ud, dob, dob, wst, {}),
                       {0: "ss", 2: "u", 3: "wy", 5: "we", 6: "wy"}, drzy, ziemia=True, spoz={"Ogon1": 1.5, "Ogon2": 2.5})


def skupienie(p, r, n=42):
    """Skupienie (1,4 s): prostuje się i nieruchomieje (kl. 10), głowa opada, spojrzenie wbija się w cel (błysk oczu
    w kl. 24), cały kamień drży, potem rozluźnia się."""
    wyp = _z(przod(0.75, 1.25), Cialo=(-3, 0, 0), Piers=((-5, 0, 0), (0, 0.2, 0)), Glowa=((-9, 0, 0), (0, 0.15, 0)))
    wb = _z(przod(0.8, 1.3), Cialo=(4, 0, 0), Piers=((8, 0, 0), (0, -0.05, 0.1)), Glowa=((3, 0, 0), (0, -0.1, 0.4)), Szczeka=(7, 0, 0), Ogon2=(-8, 16, 0))
    wb2 = _z(wb, Piers=((10, 0, 0), (0, -0.08, 0.15)), Glowa=((2, 0, 0), (0, -0.12, 0.5)), Szczeka=(10, 0, 0))

    def drzy(f, pz):
        w = okno(f, 13, 24, 28, 34)
        dorzuc(pz, "Glowa", (0, 0, 1.0 * w * math.sin(f * 2.5)))
        dorzuc(pz, "Piers", (0.4 * w * math.sin(f * 2.1), 0, 0))
    return r.sekwencja(p.klip("skupienie", n, petla=False), (0, 10, 14, 21, 24, 32, n), ({}, wyp, wyp, wb, wb2, wb, {}), {2: "we", 3: "wy"}, drzy)


def przebudzenie(p, r, n=60):
    """Posąg ożywa (2 s): drży coraz mocniej (kl. 0–14), głowa wyrywa się z bezruchu (kl. 17), sfinks podnosi zad,
    wbija szpony przed siebie i ryczy (kl. 32–42), po czym siada gotowy do walki."""
    skr = _z(Cialo=(-3, 0, 0), Piers=(-6, 0, 0), Glowa=(-14, -12, 9), Szczeka=(6, 0, 0))
    skr2 = _z(Cialo=(-2, 0, 0), Piers=(-3, 0, 0), Glowa=(-6, 13, -8), Szczeka=(3, 0, 0))
    zb = _z(przod(0.8, 1.9), tyl(1.6, -0.6), OGON_W_GORE, Cialo=((25, 0, 0), (0, 0.7, -0.35)), Piers=((-12, 0, 0), (0, 0.05, 0.1)), Glowa=(0, 0, 0))
    ry = _z(przod(0.95, 2.3, ry=6), tyl(1.65, -0.9), OGON_W_GORE, Cialo=((36, 0, 0), (0, 0.8, -0.1)), Piers=((2, 0, 0), (0, -0.2, 0.3)), Glowa=((-40, 0, 0), (0, 0.1, 0.4)), Szczeka=(32, 0, 0))
    ry2 = _z(ry, Glowa=((-44, 0, 0), (0, 0.12, 0.5)), Szczeka=(36, 0, 0))
    sia = _z(przod(0.78, 1.6, 0.25, 8), tyl(1.6, -0.1), Cialo=((13, 0, 0), (0, 0.35, -0.1)), Piers=(-2, 0, 0), Glowa=(-10, 0, 0), Szczeka=(4, 0, 0), Ogon1=(-12, 40, 0), Ogon2=(0, 16, 0))

    def drzy(f, pz):
        w = min(1.0, f / 14.0) ** 2 * okno(f, -1, 0, 14, 18)
        dorzuc(pz, "Cialo", (0, 0, 0.9 * w * math.sin(f * 2.7)), (0.05 * w * math.sin(f * 2.3), 0, 0))
        dorzuc(pz, "Glowa", (0, 2.0 * w * math.sin(f * 2.2), 1.6 * w * math.sin(f * 2.9)))
        w = okno(f, 30, 33, 41, 46)
        dorzuc(pz, "Glowa", (1.4 * w * math.sin(f * 2.3), 3 * w * math.sin(f * 0.6), 0))
        dorzuc(pz, "Szczeka", (2.5 * w * math.sin(f * 2.0), 0, 0))
    return r.sekwencja(p.klip("przebudzenie", n, petla=False), (0, 14, 17, 21, 27, 32, 37, 43, 51, n), ({}, {}, skr, skr2, zb, ry, ry2, ry, sia, {}), {1: "u", 4: "u"}, drzy)


def trafienie(p, r, n=21):
    """Głowa i pierś odskakują (kl. 4), prawa łapa odrywa się od ziemi i ciężko wraca na miejsce."""
    sz = _z(Cialo=((-6, 5, 3), (0, 0.03, -0.25)), Piers=(-7, 7, 4), Glowa=(-11, -15, 9), Szczeka=(18, 0, 0), Ogon2=(0, 14, 0))
    sz["@DlonPP"] = (-0.85, 1.25, 0.35, 14, 0, 0, 1)
    wr = _z(Cialo=((3, 0, 0), (0, 0, 0.05)), Piers=(5, -1, -1), Glowa=(-4, 3, -2), Szczeka=(4, 0, 0))
    return r.sekwencja(p.klip("trafienie", n, petla=False), (0, 4, 11, n), ({}, sz, wr, {}), {0: "wy"}, ziemia=True)


def unik(p, r, n=27):
    """Ciężki odskok w bok o 1,5 studa (w lewo, najdalej kl. 12) i powrót; w locie łapy pod sobą, głowa pilnuje wroga."""
    def na(dx, h, rx=0):
        out = {}
        for d in (przod(h=h, rx=rx), tyl(h=h * 0.85, rx=rx)):
            for c, v in d.items():
                out[c] = (v[0] + dx,) + v[1:]
        return out
    nisko = _z(na(0, 0), Cialo=((5, 0, 5), (-0.1, -0.05, -0.1)), Piers=((8, 0, 2), (0, -0.2, 0)), Glowa=(-11, 0, -5))
    lot = _z(na(0.8, 0.6, 10), Cialo=((2, -6, -10), (0.85, 0.95, -0.1)), Piers=(-2, -6, -3), Glowa=(0, 12, 9), Ogon1=(-14, 10, 0), Ogon2=(0, 14, 0))
    lad = _z(na(1.5, 0), Cialo=((5, -9, 4), (1.5, 0.05, -0.1)), Piers=((9, -8, 2), (0, -0.2, 0)), Glowa=(-13, 17, -6), Szczeka=(8, 0, 0))
    lot2 = _z(na(0.7, 0.45, 8), Cialo=((2, 2, 7), (0.7, 0.7, 0)), Piers=(-2, 0, 2), Glowa=(0, 0, -6), Ogon1=(-10, 6, 0))
    zi = _z(na(0, 0), Cialo=((4, 0, -2), (0, 0, 0)), Piers=((5, 0, 0), (0, -0.12, 0)), Glowa=(-8, 0, 1))
    return r.sekwencja(p.klip("unik", n, petla=False), (0, 3, 8, 12, 16, 20, 23, n), ({}, nisko, lot, lad, lad, lot2, zi, {}),
                       {1: "wy", 2: "we", 4: "wy", 5: "we"}, ziemia=True, spoz={"Ogon1": 1.0, "Ogon2": 2.0})


def upadek(p, r, n=84):
    """Pada jak przewrócony posąg (2,8 s): wstrząs, przednie łapy uginają się (kl. 18–28), chwieje się i sztywno wali
    na prawy bok (kl. 50), podskakuje raz i zastyga. Ostatnia klatka = leży."""
    lek = _z(Cialo=((-8, 5, -4), (0.05, 0.06, -0.3)), Piers=(-8, 6, -3), Glowa=(-13, -12, -8), Szczeka=(24, 0, 0))
    ugi = _z(przod(0.95, 1.9, ry=10), Cialo=((15, -4, 4), (-0.1, 0.1, 0.2)), Piers=((15, -4, 3), (0, -0.35, 0.1)), Glowa=(8, 9, 8), Szczeka=(10, 0, 0))
    pod = _z(przod(0.9, 1.7, ry=8), Cialo=((6, 4, -5), (0.15, 0.06, 0.05)), Piers=((4, 4, -4), (0, -0.1, 0)), Glowa=(-5, -8, -5), Szczeka=(16, 0, 0))
    lapy = _z(przod(w=0), tyl(w=0), LapaPL=(-14, 0, -4), LapaPP=(-4, 0, 3), LapaTL=(6, 0, -4), LapaTP=(0, 0, 0))
    lezy = _z(lapy, Cialo=((0, -8, 87), (0.9, 0.3, 0)), Piers=(5, 0, 2), Glowa=(8, 6, 4), Szczeka=(9, 0, 0), Ogon1=(0, 108, 0), Ogon2=(0, 82, 0))
    odb = _z(lezy, Cialo=((0, -8, 80), (0.9, 0.55, 0)), Glowa=(2, 0, -6))
    kon = _z(lezy, Glowa=(13, 9, 7), Szczeka=(4, 0, 0))
    return r.sekwencja(p.klip("upadek", n, petla=False), (0, 5, 18, 28, 50, 54, 58, 66, n), ({}, lek, ugi, pod, lezy, odb, lezy, kon, kon),
                       {0: "wy", 3: "we", 4: "wy", 5: "we"}, ziemia=True, spoz={"Ogon1": 2.0, "Ogon2": 3.0})


def wiwat(p, r, n=60):
    """Groźny triumf (pętla 2 s): unosi prawą łapę (kl. 10–16), miażdży nią ziemię (kl. 20) i ryczy nad pokonanym,
    na koniec przeciąga szponami po piasku i wraca do pozy posągu."""
    gora = _z(Cialo=((-7, -4, -4), (0.2, 0.1, -0.25)), Piers=((-6, -5, -2), (0, 0.1, 0)), Glowa=(3, 6, 3), LapaPP=(-112, 0, -10), DlonPP=(28, 0, 0))
    gora["@DlonPP"] = (-PX, PZ, 0, 0, 0, 0, 0)
    gora2 = _z(gora, Cialo=((-9, -5, -5), (0.22, 0.12, -0.3)), LapaPP=(-120, 0, -12))
    ud = _z(Cialo=((14, 4, 2), (0, 0.15, 0.5)), Piers=((10, 4, 2), (0, -0.1, 0.1)), Glowa=((-20, -4, 0), (0, 0, 0.25)), Szczeka=(26, 0, 0), LapaPP=(-50, 0, 0))
    ud["@DlonPP"] = (-0.6, 2.75, 0, 0, 8, 0, 1)
    ry = _z(ud, Cialo=((11, 2, 1), (0, 0.15, 0.4)), Piers=((4, 2, 1), (0, 0.05, 0.1)), Glowa=((-24, 0, 0), (0, 0.1, 0.35)), Szczeka=(33, 0, 0))
    cia = _z(Cialo=((6, 0, 0), (0, 0.05, 0.1)), Piers=(4, 0, 0), Glowa=(-9, 0, 0), Szczeka=(8, 0, 0))
    cia["@DlonPP"] = (-0.7, 1.7, 0, 0, 3, 0, 1)

    def drzy(f, pz):
        w = okno(f, 22, 26, 38, 43)
        dorzuc(pz, "Glowa", (1.3 * w * math.sin(f * 2.3), 4 * w * math.sin(f * 0.5), 0))
        dorzuc(pz, "Szczeka", (2.5 * w * math.sin(f * 2.0), 0, 0))
    return r.sekwencja(p.klip("wiwat", n, petla=True), (0, 10, 16, 20, 26, 38, 48, n), ({}, gora, gora2, ud, ry, ry, cia, {}), {0: "ss", 2: "u", 3: "wy"}, drzy, ziemia=True)
