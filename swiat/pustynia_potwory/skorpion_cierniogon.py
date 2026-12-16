# -*- coding: utf-8 -*-
"""THORNTAIL SCORPION (Skorpion Cierniogon) — zwykły potwór Pustyni, Zwiadowca, Cactus Canyon 57–63. SZKIC, wersja 3.

Sylwetka: niski, szeroki skorpion w segmentach ciosanego kamienia, szczypce jak kamienne kleszcze z zębami, wąskie
bursztynowe oczy. Jego akcent: z kamienia wyrasta kaktusowy ogon z kolcami i kwiatem w przygaszonej czerwieni.

Kości (bez zmian): Root > Cialo > {Glowa, RamieL > DlonL > KciukL, (P), Ogon1 > Ogon2 > Ogon3 > Ogon4 > Kwiat, Noga1..3 + L/P}.
"""
import math

from swiat.pustynia_potwory.kamien import KAMIEN, belka, blok, brwi, odb, pylon, romb, rysa, slepia, tafla
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu, na_el

ID, NAZWA, ROLA = "skorpion_cierniogon", "Thorntail Scorpion", "Scout · poison and stun"
PALETA = dict(KAMIEN, kamien="8A4C33", kamien_jasny="BD7A4A", kamien_ciemny="4E2C2C", zielen="62803F", zielen_jasna="86A04F", zielen_ciemna="3D5732",
              kwiat="C0473C", kwiat_ciemny="8C2F30", krem="F3DDB0")
KULE = (((0, 1.85, -2.05), 1.55), ((0, 3.0, -2.75), 1.4), ((0, 4.25, -2.6), 1.25), ((0, 5.2, -1.75), 1.1))
KWIAT = (0, 5.35, -0.6)
# szczypce w układzie nadgarstka: (bok, wzdłuż); cała dłoń uniesiona w gardzie, żeby rozwarcie było widać z przodu
NADG, GARDA = (2.65, 1.4, 1.9), -52
SZCZEKA = [(-0.45, -0.05), (0.3, -0.15), (1.1, 0.55), (1.12, 1.5), (0.5, 2.4), (0.3, 2.35), (0.46, 1.5), (0.2, 0.85), (-0.45, 0.65)]
KCIUK = [(-0.9, 0.35), (-0.3, 0.55), (-0.36, 1.1), (-0.12, 1.95), (-0.3, 2.05), (-0.85, 1.6), (-1.1, 0.9)]


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 1.35, 0), dl=0.8)
    p.kosc("Glowa", "Cialo", (0, 1.6, 0.8), dl=0.6)
    rodzic = "Cialo"
    for i, (c, d) in enumerate(KULE):
        st = (0, 1.6, -1.5) if i == 0 else tuple((KULE[i - 1][0][j] + c[j]) / 2 for j in range(3))
        p.kosc("Ogon%d" % (i + 1), rodzic, st, dl=0.6)
        rodzic = "Ogon%d" % (i + 1)
    p.kosc("Kwiat", rodzic, (0, 5.4, -1.2), dl=0.4)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Cialo", lu((1.1, 1.3, 1.1), zn), dl=0.5)
        p.kosc("Dlon" + s, "Ramie" + s, lu((2.65, 1.4, 1.9), zn), dl=0.5)
        p.kosc("Kciuk" + s, "Dlon" + s, lu((1.95, 1.85, 2.2), zn), dl=0.3)
        for i, z in enumerate((0.55, -0.3, -1.15)):
            p.kosc("Noga%d%s" % (i + 1, s), "Cialo", lu((1.1, 1.2, z), zn), dl=0.4)

    with p.model("Cialo"):
        p.el("Cialo kaktusa", ((0, 1.3, -0.5), (2.75, 1.6, 3.9)), "zielen", segm=12)      # zieleń widać w szczelinach
        for i, (z, w, g, y) in enumerate(((0.35, 1.62, 0.52, 0.0), (-0.75, 1.5, 0.48, -0.08), (-1.72, 1.18, 0.4, -0.2))):
            plan = [(w * 0.62, g), (w, g * 0.25), (w * 0.86, -g), (-w * 0.86, -g), (-w, g * 0.25), (-w * 0.62, g)]
            p.warstwy("Segment", (0, y, z), plan, [(0.95, 1.0), (1.12, 1.05), (1.72, 0.94), (2.12, 0.66)], "kamien", rot=(-5, 0, 0))
            p.warstwy("Segment stopien", (0, y, z), plan, [(2.08, 0.62), (2.26, 0.58), (2.32, 0.5)], "kamien_jasny", rot=(-5, 0, 0))
        rysa(p, [(1.1, 1.9, 0.72), (1.3, 1.6, 0.62), (1.22, 1.4, 0.75), (1.4, 1.15, 0.62)], "cien", 0.08)
    with p.model("Glowa"):
        p.warstwy("Glowa", (0, 1.75, 1.45), [(-1.15, -0.6), (1.15, -0.6), (1.35, 0.15), (0.8, 0.95), (-0.8, 0.95), (-1.35, 0.15)],
                  [(-0.7, 0.8), (-0.5, 0.97), (0.3, 1.0), (0.72, 0.8)], "kamien")
        p.warstwy("Glowa stopien", (0, 1.75, 1.35), [(-0.9, -0.5), (0.9, -0.5), (0.95, 0.1), (0.5, 0.6), (-0.5, 0.6), (-0.95, 0.1)], [(0.7, 0.95), (0.9, 0.9), (0.98, 0.78)], "kamien_jasny")
        blok(p, "Oczodol", (0, 1.82, 2.33), (1.5, 0.46, 0.24), "cien", f=0.0)
        slepia(p, 0.46, 1.8, 2.47, 0.66)
        brwi(p, 0.54, 2.2, 2.26, (1.2, 0.42, 0.95), "kamien_jasny", kat=18)
        romb(p, "Czolo znak", (0, 2.3, 2.6), 0.28, rot=(-10, 0, 0))
        for zn in (1, -1):
            blok(p, "Oko boczne", (zn * 1.16, 1.86, 2.0), (0.26, 0.18, 0.14), "zar", rot=(0, zn * 52, 0), f=0.0, mat="swiecacy")
            pylon(p, "Zuwaczka", (zn * 0.33, 1.26, 2.45), (0.5, 0.5, 0.55), (0.56, 0.6), "kamien_ciemny", rot=(0, 0, zn * 6), f=0.07)
            belka(p, "Kiel", (zn * 0.36, 1.14, 2.62), (zn * 0.2, 0.62, 2.8), 0.3, 0.04, "krem", f=0.0)
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            belka(p, "Ramie", lu((1.0, 1.25, 1.0), zn), lu((2.15, 1.05, 1.15), zn), 0.5, 0.58, "kamien_ciemny")
            p.kula("Staw", lu((2.2, 1.08, 1.2), zn), 0.72, "zielen", segm=8)
            belka(p, "Przedramie", lu((2.2, 1.05, 1.2), zn), lu((2.65, 1.4, 1.95), zn), 0.54, 0.7, "kamien")
        with p.model("Dlon" + s), p.uklad(pos=lu(NADG, zn), obrot=(GARDA, zn * 8, 0)):
            p.warstwy("Kleszcze", (0, 0, 0), odb(SZCZEKA, zn), [(-0.5, 0.85), (-0.36, 1.0), (0.3, 1.0), (0.46, 0.86)], "kamien", os=(zn * 0.45, 1.1))
            p.warstwy("Kleszcze plyta", (0, 0, 0), odb([(-0.2, 0.1), (0.28, 0.05), (0.88, 0.65), (0.9, 1.35), (0.7, 1.6), (0.42, 0.8), (-0.2, 0.5)], zn), [(-0.64, 0.84), (-0.57, 0.95), (-0.42, 1.0)], "kamien_jasny")
            for x, z in ((0.34, 1.05), (0.45, 1.45), (0.42, 1.85)):
                belka(p, "Zab", lu((x + 0.14, 0.0, z), zn), lu((x - 0.26, 0.0, z + 0.06), zn), 0.3, 0.06, "krem", f=0.0)
        with p.model("Kciuk" + s), p.uklad(pos=lu(NADG, zn), obrot=(GARDA, zn * 8, 0)):
            p.warstwy("Kciuk", (0, 0, 0), odb(KCIUK, zn), [(-0.4, 0.84), (-0.28, 1.0), (0.24, 1.0), (0.38, 0.84)], "kamien_jasny")
        for i, (z, zk) in enumerate(((0.55, 1.0), (-0.3, -0.35), (-1.15, -1.75))):
            k = (2.0, 1.75, (z + zk) / 2)
            with p.model("Noga%d%s" % (i + 1, s)):
                belka(p, "Udo", lu((1.0, 1.2, z), zn), lu(k, zn), 0.34, 0.42, "kamien_ciemny", f=0.05)
                belka(p, "Golen", lu((k[0], k[1] + 0.12, k[2]), zn), lu((2.45, 0.0, zk), zn), 0.46, 0.12, "kamien", f=0.05)
    _ogon(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 1.8, 1.6))
    p.zaczep_w("ZadloAttachment", "Kwiat", (0, 5.0, 0.1))
    for s, zn in STRONY:
        p.zaczep_w("Piesc%sAttachment" % s, "Dlon" + s, lu((2.75, 2.9, 2.9), zn))
    from swiat.pustynia_potwory.klipy import skorpion_cierniogon as klipy
    klipy.dodaj(p)
    p.ustaw_poze_renderu("idle", 0)
    return p


def _ogon(p):
    for i, (c, d) in enumerate(KULE):
        r, kat = d / 2, (-25, -8, 25, 62)[i]                      # żebra ustawione wzdłuż łuku ogona
        with p.model("Ogon%d" % (i + 1)):
            prof = [(0, -r)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (-55, -22, 12, 48)] + [(0, r)]
            p.toczony("Kula kaktusa", c, prof, "zielen" if i % 2 else "zielen_jasna", rot=(kat, 0, 0), segm=16, zebra=(8, 0.16))
            for az, w in ((90, 8), (-90, 8), (48, 38), (-48, 38), (130, 30), (-130, 30), (180, 0), (25, -12), (-25, -12)):
                pt, rot = na_el((c, (d, d, d)), az, w, -0.03)
                p.toczony("Kolec", pt, [(0.1, 0.0), (0, 0.36)], "krem", rot=(rot[0] + 90, rot[1], 0), segm=4)
            if i == 0:                                            # kamienny kołnierz, z którego wyrasta kaktus
                for q in (-58, 0, 58):
                    with p.uklad(pos=(0, 1.62, -1.75), obrot=(-18, 0, q)):
                        blok(p, "Kolnierz ogona", (0, 0.82, 0), (0.85, 0.34, 0.62), "kamien_jasny" if q == 0 else "kamien", f=0.07)
    with p.model("Kwiat"):
        with p.uklad(pos=KWIAT, obrot=(20, 0, 0)):
            for n, dl, sz, t, kol in ((7, 1.1, 0.78, 62, "kwiat_ciemny"), (6, 0.88, 0.62, 36, "kwiat")):
                for i in range(n):
                    with p.uklad(obrot=(0, 0, 360.0 * i / n + (0 if n == 7 else 30))), p.uklad(pos=(0, 0.12, 0), obrot=(90 - t, 0, 0)):
                        tafla(p, "Platek", (0, 0, 0), [(-0.12, 0), (0.12, 0), (sz / 2, dl * 0.6), (0, dl), (-sz / 2, dl * 0.6)], [(-0.09, 0.82), (0.0, 1.0), (0.09, 0.82)], kol)
            p.kula("Slupek", (0, 0, 0.2), (0.58, 0.58, 0.46), "zloto", segm=8)
            p.toczony("Zadlo", (0, 0, 0.36), [(0.19, 0), (0.13, 0.28), (0, 0.8)], "krem", "polysk", rot=(90, 0, 0), segm=6)
        p.kula("Kielich", (0, 5.42, -0.95), (0.75, 0.75, 0.75), "zielen_ciemna", segm=8)
