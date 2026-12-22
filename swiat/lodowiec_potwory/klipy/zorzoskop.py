# -*- coding: utf-8 -*-
"""AUROSCOPE — klipy ruchu i walki (30 kl./s). Charakter: ciekawski przyrząd; wszystko ogląda z bliska, porusza się jak cyrkiel.

CHÓD CYRKLA: ciało obraca się o 120° wokół jednej postawionej stopy, potem rolę nóżki cyrkla przejmuje następna. Trzy kroki
dają pełny obrót i powrót do tej samej pozy. Głowa kontruje obrót i cały czas patrzy przed siebie.
CHWILE = klatka trafienia; Cold Flash i Aurora Veil grają „z miejsca” (wypuszczenie w klatce 13).
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

R_STOPY = 2.75
KROK_STUDY = 3 * R_STOPY * math.sqrt(3)                       # 14,3 studa na cykl (trzy kroki cyrkla)
CHWILE = {"atak": 12, "umiejetnosc": 13, "bariera": 13, "trafienie": 4, "unik": 7}
NOGI = (("Noga1", 28), ("Noga2", 152), ("Noga3", 270))
DL_NOGI = 4.0


def _rozkrok(q, kat, ktore=None, opusc=True):
    """Nogi na zewnątrz o `kat` stopni (symetrycznie); ciało opada tyle, żeby stopy zostały na ziemi."""
    for n, az in NOGI:
        if ktore is None or n in ktore:
            a = math.radians(az)
            q.obr(n, rx=-kat * math.cos(a), rz=kat * math.sin(a))
    if opusc:
        a0 = math.atan2(2.3, DL_NOGI)                          # stopa jest już odchylona od biodra o ok. 30°
        r = math.hypot(2.3, DL_NOGI)
        q.prz("Cialo", y=-r * (math.cos(a0) - math.cos(a0 + math.radians(kat))))


def _film(q, f, sila=1.0, szyb=22.0):
    q.obr("Film", rx=5 * sila * math.sin(2 * math.pi * f / szyb), ry=9 * sila * math.sin(2 * math.pi * f / szyb + 1.1))


def idle(q, f):                                              # 3,0 s: rozgląda się skokami jak kamera, robi zbliżenie, przekrzywia głowę
    t = f / 90.0
    q.prz("Cialo", y=0.06 * fala(t, 2))
    q.obr("Glowa", ry=kr(f, (0, 0), (10, 0), (15, 26, "wy3"), (34, 26), (40, -24, "wy3"), (62, -24), (68, 0, "wy3"), (90, 0)),
          rz=kr(f, (0, 0), (44, 0), (49, 14, "ow"), (58, 14), (64, 0), (90, 0)), rx=kr(f, (0, 0), (15, 6), (34, 6), (40, -4), (62, -4), (68, 0), (90, 0)))
    q.prz("Obiektyw", z=kr(f, (0, 0), (18, 0), (23, 0.42, "wy3"), (30, 0.42), (34, 0), (72, 0), (75, 0.25), (78, -0.1), (81, 0.18), (85, 0), (90, 0)))
    q.obr("Film", rx=5 * fala(t, 4), ry=9 * fala(t, 4, 0.18))


def ruch(q, f):                                              # 2,0 s: trzy kroki cyrkla
    n, d = 60, 20
    k = min(f // d, 2)
    u = (f - k * d) / float(d)
    e = kr(u * 100, (0, 0), (12, 0), (88, 1), (100, 1))
    kat = 120 * (k + e)
    # środek ciała: obrót wokół stopy postawionej w azymucie 30° minus równy marsz postaci
    fx, fz = R_STOPY * math.sin(math.radians(30)), R_STOPY * math.cos(math.radians(30))
    b = math.radians(120 * e)
    x = fx - (fx * math.cos(b) + fz * math.sin(b))
    z = fz - (-fx * math.sin(b) + fz * math.cos(b))
    q.prz("Cialo", x=x, z=z - KROK_STUDY / 3 * (u), y=0.28 * math.sin(math.pi * e))
    q.obr("Cialo", ry=kat)
    q.obr("Glowa", ry=-kat, rx=4 * math.sin(math.pi * e), rz=-7 * math.sin(math.pi * e))
    stoi = ("Noga1", "Noga3", "Noga2")[k]
    for nn, az in NOGI:
        if nn == stoi:
            q.prz(nn, y=-0.28 * math.sin(math.pi * e))         # nóżka cyrkla zostaje na ziemi
        else:
            q.prz(nn, y=0.55 * math.sin(math.pi * e))          # pozostałe chowają się teleskopowo
            a = math.radians(az)
            q.obr(nn, rx=-9 * math.sin(math.pi * e) * math.cos(a), rz=9 * math.sin(math.pi * e) * math.sin(a))
    q.obr("Film", ry=-24 * math.sin(math.pi * e), rx=8 * fala(f / float(n), 3))


def atak(q, f):                                              # 0,9 s: odchyla się na dwóch nogach i kopie trzecią (klatka 12)
    q.prz("Cialo", z=kr(f, (0, 0), (7, -0.8, "wy"), (12, 1.3, "we3"), (15, 1.2), (27, 0)), y=kr(f, (0, 0), (7, -0.15), (12, 0.25), (27, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (7, 8, "wy"), (12, -20, "we3"), (15, -17), (27, 0)), ry=kr(f, (0, 0), (7, 12), (12, -26, "we3"), (27, 0)))
    q.obr("Noga1", rx=kr(f, (0, 0), (7, 30, "wy"), (12, -62, "we3"), (15, -56), (22, 6), (27, 0)))
    q.prz("Noga1", y=kr(f, (0, 0), (4, 0.8), (8, 1.0), (12, 0), (27, 0)))
    for n in ("Noga2", "Noga3"):
        q.obr(n, rx=kr(f, (0, 0), (7, -8), (12, 19, "we3"), (15, 16), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (7, -10), (12, 16, "we3"), (18, 4), (27, 0)), ry=kr(f, (0, 0), (7, -12), (12, 26), (27, 0)))
    q.obr("Film", rx=kr(f, (0, 0), (12, -26, "we"), (18, 14), (27, 0)))


def blysk(q, f):                                             # 1,4 s: ustawia się, zbliżenie, cisza, FLESZ (klatka 13) i odrzut
    _rozkrok(q, kr(f, (0, 0), (8, 9, "wy"), (12, 10), (14, 15, "we3"), (30, 6), (42, 0)))
    q.prz("Cialo", z=kr(f, (0, 0), (9, 0.35, "wy"), (12, 0.35), (15, -0.9, "wy3"), (28, -0.6), (42, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (9, 9, "wy"), (12, 9), (15, -22, "wy3"), (24, -10), (42, 0)), rz=kr(f, (0, 0), (4, -9), (9, 0), (42, 0)))
    q.prz("Obiektyw", z=kr(f, (0, 0), (3, 0.3), (5, 0.1), (9, 0.85, "wy"), (12, 0.9), (14, -0.35, "we3"), (19, 0.2), (26, 0)))
    q.obr("Film", rx=kr(f, (0, 0), (9, 14), (15, -34, "wy3"), (24, 16), (32, -7), (42, 0)), ry=8 * math.sin(f / 3.0) * kr(f, (0, 0), (15, 1), (42, 0)))


def zaslona(q, f):                                           # 1,8 s: głowa kręci się i rozwija wstęgę zorzy wokół siebie (od klatki 13)
    ob = kr(f, (0, 0), (8, -30, "wy"), (34, 720, "s"), (54, 720))
    q.obr("Glowa", ry=ob, rx=kr(f, (0, 0), (8, 6), (16, -14), (34, -14), (46, 0)))
    q.obr("Film", rx=kr(f, (0, 0), (8, 0), (16, 38, "wy"), (32, 38), (44, -8), (54, 0)), ry=kr(f, (8, 0), (16, -30), (32, -30), (44, 14), (54, 0)))
    _rozkrok(q, kr(f, (0, 0), (8, 11, "wy"), (16, -3, "wy"), (34, -3), (44, 4), (54, 0)))
    q.prz("Obiektyw", z=kr(f, (0, 0), (10, -0.3), (36, -0.3), (42, 0.3), (48, 0)))


def trafienie(q, f):                                         # 0,7 s: chwieje się na sztywnych nogach jak taboret, przysłona mruga
    chw = drg(f, 1, 13, 9, 8)
    q.obr("Cialo", rz=chw, rx=kr(f, (0, 0), (4, -12, "wy"), (11, 5), (21, 0)))
    q.prz("Cialo", z=kr(f, (0, 0), (4, -0.7, "wy"), (21, 0)), y=0.03 * abs(chw))
    q.obr("Glowa", ry=kr(f, (0, 0), (3, 34, "wy"), (8, -24), (14, 8), (21, 0)), rz=-chw)
    q.prz("Obiektyw", z=kr(f, (0, 0), (3, -0.4), (8, 0.35), (12, -0.15), (21, 0)))
    q.obr("Film", rx=kr(f, (0, 0), (4, 26, "wy"), (10, -14), (21, 0)))


def unik(q, f):                                              # 0,9 s: nogi rozjeżdżają się w szpagat, cios przelatuje nad głową (klatka 7)
    _rozkrok(q, kr(f, (0, 0), (7, 44, "wy3"), (14, 44), (21, -4), (24, 2), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (7, -16, "wy"), (14, -20), (22, 6), (27, 0)), ry=kr(f, (7, 0), (10, 18), (14, -10), (20, 0)))
    q.prz("Obiektyw", z=kr(f, (0, 0), (7, -0.4), (14, -0.4), (20, 0.3), (27, 0)))
    q.obr("Film", rx=kr(f, (0, 0), (7, -36, "wy"), (14, -20), (22, 16), (27, 0)))


def upadek(q, f):                                            # 2,2 s: nogi po kolei tracą oparcie, głowa siada na lodzie, obiektyw opada
    for n, az, a in (("Noga1", 28, 6), ("Noga2", 152, 14), ("Noga3", 270, 22)):
        k = kr(f, (a, 0), (a + 6, 13, "wy"), (30, 13), (40, 57, "we"), (43, 54), (46, 57), (66, 57))
        r = math.radians(az)
        q.obr(n, rx=-k * math.cos(r), rz=k * math.sin(r))
    q.prz("Cialo", y=kr(f, (0, 0), (10, -0.15), (22, -0.5), (30, -0.7), (40, -3.35, "we"), (43, -3.15), (46, -3.35), (66, -3.35)))
    q.obr("Cialo", rz=kr(f, (0, 0), (9, 7), (17, -8), (25, 6), (34, 0), (66, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (9, -18), (17, 20), (25, -14), (36, 0), (66, 0)), rx=kr(f, (30, 0), (40, -14), (48, 24, "we"), (52, 19), (56, 22), (66, 22)),
          rz=kr(f, (40, 0), (50, -11, "we"), (66, -11)))
    q.prz("Obiektyw", z=kr(f, (0, 0), (44, 0), (48, 0.6, "we"), (52, 0.5), (66, 0.55)))
    q.obr("Film", rx=kr(f, (0, 0), (38, 0), (44, 42, "wy"), (62, -38), (66, -38)), ry=8 * math.sin(f / 4.0) * kr(f, (0, 1), (50, 1), (60, 0)))


def wiwat(q, f):                                             # 2,0 s: robi sobie zdjęcie: przysiad, podskok z obrotem, zbliżenie i flesz (klatka 44)
    _rozkrok(q, kr(f, (0, 0), (6, 16, "wy"), (10, -4, "we"), (20, -4), (24, 13, "we"), (30, 0), (38, 6), (52, 6), (60, 0)))
    q.prz("Cialo", y=luk(f, 9, 22, 1.8))
    q.obr("Cialo", ry=kr(f, (8, 0), (22, 360, "s"), (60, 360)))
    q.obr("Glowa", rx=kr(f, (0, 0), (6, 10), (14, -16), (24, 8), (34, -6), (52, -6), (60, 0)), rz=kr(f, (28, 0), (34, 16, "ow"), (50, 16), (57, 0)))
    q.prz("Obiektyw", z=kr(f, (30, 0), (38, 0.7), (43, 0.7), (45, -0.3, "we3"), (50, 0.1), (56, 0)))
    _film(q, f, 1.4 * kr(f, (0, 0), (8, 1), (50, 1), (60, 0)), 14.0)


def dodaj(p):
    nagraj(p, "idle", 90, idle, True)
    nagraj(p, "ruch", 60, ruch, True)
    nagraj(p, "atak", 27, atak)
    nagraj(p, "umiejetnosc", 42, blysk)
    nagraj(p, "bariera", 54, zaslona)
    nagraj(p, "trafienie", 21, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 66, upadek)
    nagraj(p, "wiwat", 60, wiwat)
