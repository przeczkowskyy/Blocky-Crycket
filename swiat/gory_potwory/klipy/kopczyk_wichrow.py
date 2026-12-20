# -*- coding: utf-8 -*-
"""WINDCAIRN — klipy ruchu i walki (30 kl./s). Charakter: zimny i cierpliwy; kamienie wiszą na wietrze i robią wszystko zamiast rąk.

Kamień 3 to „głowa” z oczami: nigdy się nie obraca wokół osi, tylko kołysze. Wiatr (łuki śniegu) ma własną kość.
CHWILE = klatka trafienia. KROK_STUDY = ile studów sunie w jednym cyklu ruchu.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 12, "umiejetnosc": 29, "uscisk_korzeni": 30, "trafienie": 4, "unik": 8}
KROK_STUDY = 3.0
K = ["Kamien%d" % i for i in range(1, 6)]
SPOCZ = {"Kamien1": (0.15, 0.95, 0.05), "Kamien2": (-0.2, 1.95, -0.05), "Kamien3": (0.0, 3.2, 0.0), "Kamien4": (0.25, 4.5, -0.1), "Kamien5": (-0.1, 5.3, 0.1)}
KIER = {"Kamien1": 1, "Kamien2": -1, "Kamien4": 1, "Kamien5": -1}       # w którą stronę kręci się kamień


def _wis(q, f, okres, sila=1.0, obroty=1):
    """Warstwa wspólna: kamienie unoszą się każdy w swoim rytmie i kręcą w przeciwne strony, wiatr krąży."""
    t = f / float(okres)
    for i, n in enumerate(K):
        q.prz(n, y=0.11 * sila * fala(t, 1, 0.17 * i))
        if n in KIER:
            q.obr(n, ry=360.0 * obroty * KIER[n] * t)
    q.obr("Kamien3", ry=5 * sila * fala(t), rz=2 * sila * fala(t, 1, 0.25))
    q.obr("Wiatr", ry=360.0 * t)
    q.prz("Wiatr", y=0.08 * fala(t, 2))


def idle(q, f):                                              # 2,4 s
    _wis(q, f, 72)


def ruch(q, f):                                              # 1,0 s: sunie przechylony, dolne kamienie ciągną się jak ogon
    _wis(q, f, 30, 0.6)
    t = f / 30.0
    q.obr("Cialo", rx=13 + 1.5 * fala(t))
    for n, dz in (("Kamien1", -0.75), ("Kamien2", -0.4), ("Kamien4", 0.1), ("Kamien5", 0.25)):
        q.prz(n, z=dz + 0.12 * fala(t, 1, 0.2 * K.index(n)), x=0.1 * fala(t, 1, 0.25 + 0.2 * K.index(n)))


def atak(q, f):                                              # 0,9 s: najniższy kamień wylatuje jak dysk i wraca (klatka 12)
    q.obr("Cialo", rx=kr(f, (0, 0), (7, -9), (12, 11, "we3"), (16, 6), (27, 0)))
    q.prz("Kamien1", z=kr(f, (0, 0), (7, -0.9), (12, 4.6, "we3"), (14, 4.9, "wy"), (24, 0), (27, 0)), y=kr(f, (0, 0), (7, 0.5), (12, 1.3), (24, 0), (27, 0)),
          x=kr(f, (0, 0), (7, 0.6), (12, 0), (18, -0.7), (24, 0), (27, 0)))
    q.obr("Kamien1", ry=kr(f, (0, 0), (7, -90), (14, 720, "l"), (24, 1080, "wy"), (27, 1080)), rz=kr(f, (0, 0), (7, 20), (12, 0), (27, 0)))
    for i, n in enumerate(K[1:]):
        q.prz(n, z=kr(f, (0, 0), (7, -0.12 * (i + 1)), (13, 0.2), (27, 0)), y=drg(f, 12, 0.1, 6 + i, 5))
    q.obr("Kamien3", rx=kr(f, (0, 0), (7, -6), (12, 10), (27, 0)))
    q.obr("Wiatr", ry=kr(f, (0, 0), (7, -40), (27, 360)))


def lodowy_pocisk(q, f):                                     # 1,5 s: kamienie rozsuwają się w łuk, między nimi rośnie sopel, pchają go naraz (klatka 29)
    cele = {"Kamien1": (-1.7, 1.6, 1.3), "Kamien2": (1.7, 1.6, 1.3), "Kamien4": (-2.3, 4.7, 1.3), "Kamien5": (2.3, 4.7, 1.3)}       # cztery kamienie wokół głowy, przed nią ognisko
    luk_ = {n: tuple(c[i] - SPOCZ[n][i] for i in range(3)) for n, c in cele.items()}
    otw = kr(f, (0, 0), (14, 1, "wy"), (24, 1), (27, 1.12), (29, 0.86, "we3"), (33, 0.9), (45, 0))
    pchn = kr(f, (0, 0), (24, 0), (27, -0.5), (29, 1.5, "we3"), (33, 1.0), (45, 0))
    for n, (dx, dy, dz) in luk_.items():
        q.prz(n, x=dx * otw, y=dy * otw, z=dz * otw + pchn)
        q.obr(n, rx=kr(f, (0, 0), (14, 80), (33, 80), (45, 0)), ry=KIER[n] * kr(f, (0, 0), (14, 180), (33, 180), (45, 360)))
    q.prz("Kamien3", z=kr(f, (0, 0), (14, -0.3), (27, -0.6), (29, 0.4, "we3"), (45, 0)), y=0.06 * math.sin(2 * math.pi * f / 3.0) * kr(f, (14, 0), (18, 1), (27, 1), (29, 0)))
    q.obr("Kamien3", rx=kr(f, (0, 0), (27, -8), (29, 10, "we3"), (45, 0)))
    q.obr("Wiatr", ry=kr(f, (0, 0), (27, 540, "we"), (45, 720, "wy")))
    q.prz("Wiatr", y=kr(f, (0, 0), (14, 0.3), (29, -0.2), (45, 0)))


def zaspa(q, f):                                             # 1,6 s: kamienie opadają w krąg wokół celu, spod nich wyrasta zaspa (klatka 30)
    krag = {"Kamien1": 45, "Kamien2": 135, "Kamien4": 225, "Kamien5": 315}
    lot = kr(f, (0, 0), (5, -0.08), (20, 1, "s"), (36, 1), (46, 0, "s"), (48, 0))
    for n, a in krag.items():
        sx, sy, sz = SPOCZ[n]
        cel = (1.7 * math.sin(math.radians(a)) - sx, 0.42 - sy, 5.2 + 1.7 * math.cos(math.radians(a)) - sz)
        q.prz(n, x=cel[0] * lot, y=cel[1] * lot + luk(f, 5, 24, 2.2) + luk(f, 36, 46, 1.6) + drg(f, 24, -0.1, 5, 3), z=cel[2] * lot)
        q.obr(n, ry=KIER[n] * kr(f, (0, 0), (24, 360, "wy"), (36, 360), (48, 720)))
    q.prz("Kamien3", y=kr(f, (0, 0), (20, -0.9), (36, -0.9), (48, 0)), z=kr(f, (0, 0), (20, 0.7), (36, 0.7), (48, 0)))
    q.obr("Kamien3", rx=kr(f, (0, 0), (20, 14), (30, 18), (36, 14), (48, 0)))
    q.obr("Wiatr", ry=kr(f, (0, 0), (48, 360)))
    q.prz("Wiatr", y=kr(f, (0, 0), (20, -1.4), (36, -1.4), (48, 0)))


def trafienie(q, f):                                         # 0,6 s: stos rozsypuje się do połowy i składa z powrotem
    roz = kr(f, (0, 0), (4, 1, "wy3"), (7, 0.9), (16, 0, "s"), (18, 0))
    for n, (dx, dy, dz) in (("Kamien1", (-1.1, 0.3, -0.6)), ("Kamien2", (1.3, -0.2, -0.9)), ("Kamien4", (-1.2, 0.5, -1.0)), ("Kamien5", (0.9, 0.9, -1.2))):
        q.prz(n, x=dx * roz, y=dy * roz, z=dz * roz)
        q.obr(n, rz=KIER[n] * 35 * roz, ry=KIER[n] * 80 * roz)
    q.prz("Kamien3", z=-0.6 * roz)
    q.obr("Kamien3", rx=-12 * roz, rz=kr(f, (0, 0), (4, 9), (9, -6), (14, 3), (18, 0)))
    q.obr("Wiatr", ry=120 * roz)


def unik(q, f):                                              # 0,8 s: kamienie rozlatują się na boki, cios przechodzi środkiem
    bok = kr(f, (0, 0), (2, -0.08), (8, 1, "wy3"), (14, 1), (22, 0, "s"), (24, 0))
    for n, dx in (("Kamien1", -2.3), ("Kamien2", 2.5), ("Kamien3", -2.7), ("Kamien4", 2.4), ("Kamien5", -2.2)):
        q.prz(n, x=dx * bok, y=0.3 * math.sin(math.pi * bok) * (1 if dx > 0 else -1))
        if n != "Kamien3":
            q.obr(n, ry=KIER[n] * 180 * bok)
    q.obr("Kamien3", ry=22 * bok, rz=-8 * bok)
    q.prz("Wiatr", y=-0.5 * bok)
    q.obr("Wiatr", ry=kr(f, (0, 0), (24, 360)))


def upadek(q, f):                                            # 2,0 s: wiatr cichnie, kamienie spadają na kupkę
    stos = {"Kamien1": (-0.9, 0.45, 0.5, 12, 0), "Kamien2": (1.0, 0.4, 0.3, 21, 6), "Kamien3": (0.0, 1.15, 0.0, 34, 0), "Kamien4": (-1.3, 0.42, -0.8, 27, -14), "Kamien5": (1.8, 0.32, -0.9, 30, 10)}
    for n, (x, y, z, kiedy, rz) in stos.items():
        sx, sy, sz = SPOCZ[n]
        pad = kr(f, (0, 0), (kiedy - 10, 0), (kiedy, 1, "we"), (60, 1))
        q.prz(n, x=(x - sx) * pad, y=(y - sy) * pad + drg(f, kiedy, 0.12, 6, 3) + 0.06 * fala(f / 20.0) * (1 - pad), z=(z - sz) * pad)
        q.obr(n, rz=rz * pad + drg(f, kiedy, 6, 6, 4), rx=(8 if n == "Kamien3" else 0) * pad)
        if n in KIER:
            q.obr(n, ry=KIER[n] * kr(f, (0, 0), (kiedy, 140, "wy"), (60, 140)))
    q.obr("Wiatr", ry=kr(f, (0, 0), (30, 200, "wy"), (60, 200)))
    q.prz("Wiatr", y=kr(f, (0, 0), (6, 0), (30, -5.5, "we"), (60, -5.5)))            # łuki opadają pod ziemię (w grze: znikają)


def wiwat(q, f):                                             # 2,0 s: kamienie kręcą się szybko jak karuzela
    sila = kr(f, (0, 0), (12, 1), (46, 1), (60, 0))
    kat = kr(f, (0, 0), (30, 540, "we"), (60, 1080, "wy"))
    for i, n in enumerate(("Kamien1", "Kamien2", "Kamien4", "Kamien5")):
        a = math.radians(kat * KIER[n] + 90 * i)
        r = (0.9 + 0.25 * (i % 2)) * sila
        q.prz(n, x=r * math.sin(a), z=r * math.cos(a), y=0.25 * sila * math.sin(a * 0.5 + i))
        q.obr(n, ry=KIER[n] * kat)
    q.prz("Kamien3", y=0.35 * sila + 0.08 * math.sin(2 * math.pi * f / 15.0))
    q.obr("Kamien3", rx=-10 * sila, rz=4 * math.sin(2 * math.pi * f / 20.0) * sila)
    q.obr("Wiatr", ry=kat * 1.0)


def dodaj(p):
    nagraj(p, "idle", 72, idle, True)
    nagraj(p, "ruch", 30, ruch, True)
    nagraj(p, "atak", 27, atak)
    nagraj(p, "umiejetnosc", 45, lodowy_pocisk)
    nagraj(p, "uscisk_korzeni", 48, zaspa)
    nagraj(p, "trafienie", 18, trafienie)
    nagraj(p, "unik", 24, unik)
    nagraj(p, "upadek", 60, upadek)
    nagraj(p, "wiwat", 60, wiwat)
