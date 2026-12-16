# -*- coding: utf-8 -*-
"""SANDWHIRL (Piaskowir) — zwykły potwór Pustyni, Mag, Whirl Flats 51–57. SZKIC do akceptacji.

Sylwetka: wir piasku jak lody z maszyny — wąski u ziemi, szeroki u góry, z zakręconym czubkiem; duże psotne oczy,
pyłowe ręce wiszące w powietrzu, w prawej kula rozgrzanego szkła; wokół krążą kryształki soli (róż i turkus).

Kości: Root > Cialo > {WirDol, WirGora, Krysztaly, Glowa > Czubek, RamieL > DlonL, RamieP > DlonP}. Wiry i kryształki
kręcą się wokół własnej osi Y (klip „idle” = sam obrót kości).
"""
import math

from swiat.pustynia_potwory.ksztalty import STRONY, TUSZ, Stwor, lu, na_el

ID, NAZWA, ROLA = "piaskowir", "Sandwhirl", "Mage · burning glass"
PALETA = {"bursztyn": "F0921E", "bursztyn_ciemny": "C9641A", "koral": "E84E4A", "krem": "FFD98A", "roz": "FF4F9A", "turkus": "18C2B4",
          "szklo": "FF6A14", "szklo_jasne": "FFD34A", "usta": "7A1E3A"}


def _zwoje(p, od, do):
    """Wir = pochylone, coraz szersze pierścienie na zmianę bursztyn / koral (każdy lekko przesunięty, jakby się kręcił)."""
    for i in range(od, do):
        t = i / 5.0
        R, r, y, a = 0.34 + 0.98 * t, 0.36 + 0.14 * t, 0.5 + 2.12 * t, 2.2 * i
        dx, dz = 0.11 * math.sin(a), 0.11 * math.cos(a)
        p.rura("Zwoj %d" % i, [(dx + R * math.sin(q), y + 0.13 * math.sin(q + a), dz + R * math.cos(q)) for q in [2 * math.pi * k / 16 for k in range(16)]],
               r, "koral" if i % 2 else "bursztyn", segm=10, gest=1, zamk=True)
        p.toczony("Rdzen %d" % i, (dx, y, dz), [(0, -0.3), (R, -0.25), (R, 0.25), (0, 0.3)], "bursztyn_ciemny", segm=10)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 2.2, 0), dl=0.8)
    p.kosc("WirDol", "Cialo", (0, 1.0, 0), dl=0.6)
    p.kosc("WirGora", "Cialo", (0, 2.2, 0), dl=0.6)
    p.kosc("Krysztaly", "Cialo", (0, 2.0, 0), dl=0.5)
    p.kosc("Glowa", "Cialo", (0, 3.1, 0), dl=0.8)
    p.kosc("Czubek", "Glowa", (0, 4.8, 0), dl=0.6)
    reka = {"L": ((1.75, 3.15, 0.35), (2.75, 2.75, 1.05)), "P": ((1.75, 3.2, 0.35), (2.8, 3.75, 1.0))}
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Cialo", lu(reka[s][0], zn), dl=0.4)
        p.kosc("Dlon" + s, "Ramie" + s, lu(reka[s][1], zn), dl=0.3)

    O = (0, 0, 0)
    with p.model("WirDol"):
        _zwoje(p, 0, 3)
        for i in range(7):                                       # kopczyk piasku u podstawy
            a = 2 * math.pi * i / 7
            d = 0.95 if i % 2 else 0.7
            p.kula("Pyl", (1.0 * math.sin(a), 0.2, 1.0 * math.cos(a)), (d, d * 0.62, d), "krem" if i % 2 else "bursztyn", segm=10)
    with p.model("WirGora"):
        _zwoje(p, 3, 6)
    with p.model("Glowa"):
        el = ((0, 3.95, 0), (4.0, 2.5, 3.7))
        p.el("Glowa", el, "bursztyn", segm=20)
        p.rura("Kolnierz", [(1.62 * math.sin(2 * math.pi * i / 14), 2.86 + 0.1 * math.sin(6 * math.pi * i / 14), 1.5 * math.cos(2 * math.pi * i / 14))
                            for i in range(14)], 0.34, "krem", segm=8, gest=2, zamk=True)
        p.oczy(el, 23, 13, 0.54, "turkus", brew="bursztyn_ciemny", brew_kat=13, brew_wys=1.02)
        # psotny uśmiech z ząbkiem
        pt, rot = na_el(el, 0, -15, 0.02)
        with p.uklad(pos=pt, obrot=rot):
            p.miekki("Usta", (0, 0, 0), (1.0, 0.5, 0.26), "usta", kw=0.2)
            p.kula("Jezyk", (0.08, -0.12, 0.08), (0.55, 0.24, 0.16), "roz", segm=8)
            p.miekki("Zab", (-0.22, 0.15, 0.09), (0.2, 0.2, 0.14), "FFFFFF", segm=2)
    with p.model("Czubek"):
        p.toczony("Rdzen czubka", O, [(0, 4.6), (1.35, 4.75), (0.9, 5.3), (0.35, 5.8), (0, 5.9)], "bursztyn_ciemny", segm=14)
        p.spirala("Czubek krem", O, 4.85, 6.0, 1.2, 0.2, 0.46, 0.26, 2.3, "krem", faza=20, zwez=(True, False))
        p.rura("Czubek loczek", [(0.19, 5.95, 0.1), (0.12, 6.35, -0.05), (0.42, 6.65, 0.0), (0.72, 6.5, 0.05)], [0.26, 0.22, 0.15, 0.07], "krem", segm=8)
    for s, zn in STRONY:
        a, b = reka[s]
        with p.model("Ramie" + s):
            for t, d in ((0.0, 0.62), (0.42, 0.54), (0.78, 0.46)):
                c = tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
                p.kula("Pyl ramienia", lu((c[0] + 0.1, c[1], c[2]), zn), (d, d, d), "krem" if t else "bursztyn", segm=10)
        with p.model("Dlon" + s):
            p.kula("Dlon", lu(b, zn), (1.05, 0.95, 1.0), "bursztyn", segm=14)
            if s == "L":
                for dx, dy, dz in ((0.42, 0.35, 0.2), (0.52, -0.02, 0.35), (-0.3, 0.42, 0.3)):
                    p.kula("Palec", (b[0] + dx, b[1] + dy, b[2] + dz), (0.44, 0.44, 0.44), "krem", segm=10)
            else:
                for dx, dz in ((-0.42, 0.1), (0.38, 0.2), (0.0, 0.48)):
                    p.kula("Palec", (-b[0] + dx, b[1] + 0.35, b[2] + dz), (0.4, 0.44, 0.4), "krem", segm=10)
                k = (-b[0], b[1] + 1.12, b[2] + 0.02)
                p.kula("Szklo", k, (1.2, 1.2, 1.2), "szklo", "poswiata", segm=14)
                p.rura("Szklo wstega", [(k[0] + 0.6 * math.cos(t) * math.cos(0.5), k[1] + 0.6 * math.sin(t * 1.0) * 0.55, k[2] + 0.6 * math.sin(t + 0.6))
                                        for t in (0.0, 0.7, 1.4, 2.1, 2.8)], [0.05, 0.11, 0.13, 0.11, 0.05], "szklo_jasne", "swiecacy", segm=6)
                p.rura("Plomyk", [(k[0], k[1] + 0.45, k[2]), (k[0] + 0.1, k[1] + 0.85, k[2]), (k[0] - 0.05, k[1] + 1.2, k[2])], [0.34, 0.2, 0.05], "szklo_jasne", "swiecacy", segm=8)
    with p.model("Krysztaly"):
        for i, (az, y, R, d, kol) in enumerate(((35, 1.5, 1.95, 0.42, "roz"), (-30, 0.95, 1.7, 0.36, "turkus"), (100, 2.2, 2.35, 0.36, "turkus"),
                                                (-75, 1.9, 2.15, 0.44, "roz"), (165, 1.4, 2.0, 0.4, "roz"), (230, 2.3, 2.3, 0.36, "turkus"))):
            a = math.radians(az)
            p.toczony("Krysztal", (R * math.sin(a), y, R * math.cos(a)), [(0, -d), (d * 0.62, 0.0), (0, d)], kol, "poswiata", rot=(12 * i, 0, 18), segm=6)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 3.9, 1.6))
    p.zaczep_w("PociskAttachment", "DlonP", (-2.8, 4.9, 1.0))
    return p
