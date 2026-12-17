# -*- coding: utf-8 -*-
"""SANDSTONE SPHINX (Kamienny Sfinks) — rzadki potwór Pustyni, Wojownik / Mag, Sphinx Ruins 64. SZKIC, wersja 4.

W spoczynku siedzi jak posąg z piaskowca (łapy jak filary, nakrycie głowy w starte pasy złota i turkusu, ciężki łuk
brwiowy, wąskie turkusowe oczy, odłamane prawe ucho). W marszu i w walce to ciężki kamienny lew na czterech łapach.

Poza modelu (stawy kości) = STOI. Bryły widoczne w siadzie są zapisane we współrzędnych SIADU i przenoszone na stojące
kości przez tabelę `SIAD` (`z_siadu`), więc klip `idle` składa dokładnie tę samą sylwetkę co wersja 3.

Kości: Root > Cialo (zad i lędźwie) > {Piers > {Glowa > Szczeka, LapaPL > DlonPL, (P)}, LapaTL > PodudzieTL > StopaTL,
(P), Ogon1 > Ogon2}.
"""
from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz, razy_wektor
from swiat.pustynia_potwory.kamien import KAMIEN, belka, blok, brwi, pylon, romb, rysa, slepia, tafla
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "kamienny_sfinks", "Sandstone Sphinx", "Rare · wakes up angry"
PALETA = dict(KAMIEN, kamien="B86E30", kamien_jasny="DE9C50", kamien_ciemny="6A3A2C", swiatlo="16D8C8", swiatlo_rdzen="D8FFF8", turkus_ciemny="0F7A76")


KLATKA = 77                                                     # o tyle stopni tułów siada (pierś z poziomu do pionu)
# kość: (staw, gdy stoi; obrót całej kości w siadzie; staw w siadzie), strona lewa; osie modelu
STAWY = {
    "Cialo": ((0, 3.1, -1.9), (-56, 0, 0), (0, 1.28, -1.02)),
    "Piers": ((0, 3.0, -0.4), (-KLATKA, 0, 0), (0, 1.2, -0.3)),
    "Glowa": ((0, 3.7, 2.8), (0, 0, 0), (0, 4.1, 0.45)),
    "Szczeka": ((0, 3.95, 3.85), (0, 0, 0), (0, 4.35, 1.5)),
    "LapaP": ((0.68, 3.2, 1.55), (-11, 0, 0), (0.68, 3.14, 0.645)),
    "DlonP": ((0.75, 0.55, 1.6), (0, 0, 0), (0.75, 0.55, 1.2)),
    "LapaT": ((1.15, 3.2, -2.1), (-60, 0, 0), (1.4, 1.1, -1.35)),
    "PodudzieT": ((1.25, 1.85, -1.6), (-57, 0, 0), (1.5, 1.73, -0.66)),
    "StopaT": ((1.3, 0.4, -2.25), (0, 0, 0), (1.55, 0.4, 0.2)),
}
T3 = lambda R: tuple(zip(*R))  # noqa: E731


def _ogon():
    """Ogon zwinięty w siadzie wokół łap, a w staniu łuk w górę: płaszczyzna zwoju staje pionowo za zadem."""
    R1 = mnoz(macierz_obrotu(-10, 0, 0), ((0, -1, 0), (0, 0, 1), (-1, 0, 0)))       # siad -> stanie: w bok = w tył, w przód = w górę
    R2 = mnoz(macierz_obrotu(-30, 0, 0), R1)
    s1, s2 = (0.3, 0.8, -2.1), (2.8, 0.42, -0.6)
    st1 = (0.0, 3.45, -2.95)
    st2 = tuple(st1[i] + razy_wektor(R1, tuple(s2[k] - s1[k] for k in range(3)))[i] for i in range(3))
    return {"Ogon1": (st1, katy_z_macierzy(T3(R1)), s1), "Ogon2": (st2, katy_z_macierzy(T3(R2)), s2)}


def stawy():
    """{kość: (staw stojąc, obrót w siadzie, staw w siadzie)} dla obu stron."""
    out = {}
    for n, (a, r, b) in dict(STAWY, **_ogon()).items():
        if n[-1] in "PT":
            out[n + "L"], out[n + "P"] = (a, r, b), (lu(a, -1), r, lu(b, -1))
        else:
            out[n] = (a, r, b)
    return out


SIAD = stawy()
RODZICE = {"Cialo": "Root", "Piers": "Cialo", "Glowa": "Piers", "Szczeka": "Glowa", "Ogon1": "Cialo", "Ogon2": "Ogon1", "LapaP": "Piers", "DlonP": "LapaP",
           "LapaT": "Cialo", "PodudzieT": "LapaT", "StopaT": "PodudzieT"}


def z_siadu(p, kosc):
    """Układ, w którym bryły kości podaje się tam, gdzie są w SIADZIE (ziemia = y 0)."""
    a, r, b = SIAD[kosc]
    Rt = T3(macierz_obrotu(*r))
    o = razy_wektor(Rt, b)
    return p.model(kosc, obrot=katy_z_macierzy(Rt), pos=tuple(a[i] - o[i] for i in range(3)))


def _bok(p, nazwa, profil, warstwy, kolor, mat="matowy", pochyl=0.0):
    """Ciosana bryła widziana z boku: profil = [(z, y), …], warstwy = [(x, skala), …], pochyl = przesunięcie x na stud w górę."""
    oz, oy = sum(q[0] for q in profil) / len(profil), sum(q[1] for q in profil) / len(profil)
    p.loft(nazwa, [[(x - pochyl * (y - oy) * s, oy + (y - oy) * s, oz + (z - oz) * s) for z, y in profil] for x, s in warstwy], kolor, mat)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    for n, dl in (("Cialo", 0.9), ("Piers", 0.9), ("Glowa", 0.8), ("Szczeka", 0.3), ("Ogon1", 0.6), ("Ogon2", 0.6)):
        p.kosc(n, RODZICE[n], SIAD[n][0], dl=dl)
    for s, _zn in STRONY:
        for n, dl in (("LapaP", 0.5), ("DlonP", 0.3), ("LapaT", 0.5), ("PodudzieT", 0.4), ("StopaT", 0.3)):
            r = RODZICE[n]
            p.kosc(n + s, r if r in ("Cialo", "Piers") else r + s, SIAD[n + s][0], dl=dl)
    p.siad = SIAD
    _zad(p)
    _przod(p)
    _glowa(p)
    with z_siadu(p, "Ogon1"):
        for a, b in (((0.3, 0.8, -2.2), (1.55, 0.5, -2.4)), ((1.5, 0.5, -2.4), (2.6, 0.42, -1.7)), ((2.55, 0.42, -1.75), (2.8, 0.42, -0.55))):
            belka(p, "Ogon", a, b, 0.78, 0.74, "kamien", f=0.1)
    with z_siadu(p, "Ogon2"):
        belka(p, "Ogon", (2.8, 0.42, -0.6), (2.75, 0.42, 0.55), 0.74, 0.7, "kamien_jasny", f=0.1)
        belka(p, "Ogon obrecz", (2.77, 0.42, 0.5), (2.72, 0.42, 0.78), 0.86, 0.86, "zloto", f=0.06, mat="zwykly")
        belka(p, "Ogon kita", (2.72, 0.43, 0.75), (2.35, 0.5, 2.0), 0.84, 0.3, "kamien_ciemny", f=0.1)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Piers", (0, 3.2, 2.2))
    p.zaczep_w("OczyAttachment", "Glowa", (0, 4.7, 4.25))
    from swiat.pustynia_potwory.klipy import kamienny_sfinks as klipy
    klipy.dodaj(p)
    p.ustaw_poze_renderu("idle", 0)
    return p


def _zad(p):
    """Zad, lędźwie i tylne łapy. Stojąc: poziomy grzbiet i udo zwężone ku kolanu; w siadzie udo leży jak dawniej."""
    with p.model("Cialo"):
        _bok(p, "Zad", [(0.0, 2.15), (0.0, 4.0), (-2.5, 4.1), (-3.15, 3.5), (-3.05, 2.7), (-2.2, 2.25)], [(-1.2, 0.84), (-1.02, 1.0), (1.02, 1.0), (1.2, 0.84)], "kamien")
        pylon(p, "Grzbiet plyta", (0, 4.11, -1.95), (1.35, 0.34, 1.5), (1.0, 1.2), "kamien_jasny", f=0.08)
    for s, zn in STRONY:
        with z_siadu(p, "LapaT" + s):
            _bok(p, "Udo", [(-2.1, 0.15), (-2.15, 1.05), (-1.5, 2.2), (-0.15, 2.25), (0.42, 1.25), (0.45, 0.7), (-0.35, 0.15)],
                 [(zn * 0.92, 0.82), (zn * 1.06, 1.0), (zn * 1.92, 1.0), (zn * 2.1, 0.86)], "kamien", pochyl=zn * 0.1)
            pylon(p, "Udo plyta", lu((2.02, 1.3, -0.85), zn), (0.4, 1.25, 1.6), (0.3, 1.0), "kamien_jasny", rot=(0, 0, zn * 7), przes=(0, 0.08), f=0.1)
            x = 2.26
            rysa(p, [lu(v, zn) for v in ((x - 0.08, 1.95, -0.6), (x - 0.02, 1.6, -0.85), (x + 0.02, 1.4, -0.55), (x + 0.06, 1.0, -0.8))], "swiatlo", 0.09, "swiecacy")
        with p.model("PodudzieT" + s):
            belka(p, "Podudzie", lu((1.24, 2.2, -1.42), zn), lu((1.3, 0.45, -2.25), zn), 0.95, 0.84, "kamien", f=0.1)
        with z_siadu(p, "StopaT" + s):
            _lapa(p, lu((1.72, 0.32, 0.45), zn), (1.15, 0.64, 1.5), False)


def _lapa(p, c, s, szpony=True):
    pylon(p, "Lapa", c, s, (s[0] * 0.86, s[2] * 0.72), "kamien", przes=(0, -s[2] * 0.08), f=0.12)
    for dx in (-0.33, 0.0, 0.33):
        x, z = c[0] + dx * s[0], c[2] + s[2] * (0.47 if dx == 0 else 0.42)
        pylon(p, "Palec", (x, c[1] - 0.04, z), (s[0] * 0.31, s[1] * 0.86, 0.6), (s[0] * 0.27, 0.36), "kamien_jasny", przes=(0, -0.08), f=0.07)
        if szpony:
            belka(p, "Szpon", (x, 0.24, z + 0.24), (x, 0.03, z + 0.52), 0.2, 0.04, "bazalt", f=0.0)


def _przod(p):
    with z_siadu(p, "Piers"):
        pylon(p, "Szyja", (0, 4.35, 0.3), (1.7, 1.1, 1.5), (1.5, 1.2), "kamien", f=0.12)      # w siadzie schowana w głowie
        pylon(p, "Tulow", (0, 2.55, -0.15), (2.4, 3.1, 2.3), (2.7, 1.9), "kamien", przes=(0, 0.3), f=0.2)
        pylon(p, "Mostek", (0, 2.45, 1.05), (1.0, 2.1, 0.5), (1.5, 0.55), "kamien_jasny", f=0.1)
        # szeroki kołnierz ze stopni: złoto, turkus, złoto
        K = [(-1.1, -1.15), (1.1, -1.15), (1.6, -0.2), (1.45, 0.95), (0.6, 1.45), (-0.6, 1.45), (-1.45, 0.95), (-1.6, -0.2)]
        for y, s, kol in ((3.5, 1.04, "zloto"), (3.68, 0.97, "turkus"), (3.94, 0.82, "zloto")):
            p.warstwy("Kolnierz", (0, y, 0.3), K, [(0, s * 0.97), (0.05, s), (0.2, s), (0.27, s * 0.95)], kol, "zwykly", rot=(7, 0, 0))
        pylon(p, "Pektoral", (0, 3.12, 1.62), (0.7, 0.72, 0.3), (1.15, 0.34), "turkus_ciemny", rot=(4, 0, 0), f=0.07)
        romb(p, "Pektoral znak", (0, 3.16, 1.8), 0.34, "zloto")
        for s, zn in STRONY:
            pylon(p, "Bark", lu((1.28, 2.95, 0.35), zn), (0.95, 1.5, 1.75), (0.8, 1.35), "kamien", rot=(0, 0, zn * 8), f=0.15)
        rysa(p, [(0.32, 2.95, 1.36), (0.1, 2.6, 1.36), (0.34, 2.3, 1.35), (0.12, 1.9, 1.34), (0.26, 1.6, 1.33)], "swiatlo", 0.09, "swiecacy")
    for s, zn in STRONY:
        with z_siadu(p, "LapaP" + s):
            belka(p, "Filar", lu((0.86, 3.2, 0.67), zn), lu((0.9, 0.7, 1.15), zn), 0.95, 1.1, "kamien", f=0.12)
            pylon(p, "Filar plyta", lu((0.9, 1.9, 1.4), zn), (0.72, 1.2, 0.3), (0.6, 0.3), "kamien_jasny", rot=(-11, 0, 0), f=0.07)
            blok(p, "Bransoleta", lu((0.9, 0.98, 1.12), zn), (1.3, 0.34, 1.3), "turkus", rot=(-11, 0, 0), f=0.07, mat="zwykly")
            blok(p, "Bransoleta zloto", lu((0.9, 1.2, 1.07), zn), (1.2, 0.14, 1.2), "zloto", rot=(-11, 0, 0), f=0.04, mat="zwykly")
            if zn < 0:
                rysa(p, [(-0.8, 2.4, 1.46), (-1.05, 2.1, 1.52), (-0.82, 1.85, 1.57), (-1.0, 1.5, 1.63)], "swiatlo", 0.08, "swiecacy")
        with z_siadu(p, "DlonP" + s):
            _lapa(p, lu((0.9, 0.38, 1.65), zn), (1.4, 0.76, 1.8))


def _glowa(p):
    with z_siadu(p, "Glowa"):
        pylon(p, "Czaszka", (0, 5.05, 0.85), (2.2, 1.9, 1.9), (2.0, 1.6), "kamien", f=0.16)
        blok(p, "Oczodol", (0, 5.2, 1.8), (1.95, 0.56, 0.22), "cien", f=0.0)
        slepia(p, 0.58, 5.2, 1.95, 0.82, "swiatlo", "swiatlo_rdzen", kat=16)
        brwi(p, 0.64, 5.62, 1.8, (1.4, 0.46, 1.0), "kamien_jasny", kat=18, f=0.1)
        pylon(p, "Grzbiet nosa", (0, 5.15, 2.0), (0.56, 0.9, 0.5), (0.36, 0.3), "kamien_jasny", przes=(0, -0.08), f=0.07)
        for zn in (1, -1):                                       # ciosany koci pysk
            pylon(p, "Pysk", (zn * 0.36, 4.58, 2.02), (0.72, 0.62, 0.8), (0.64, 0.6), "kamien_jasny", rot=(0, zn * 10, zn * 5), przes=(0, -0.06), f=0.1)
            blok(p, "Policzek", (zn * 0.92, 4.72, 1.6), (0.6, 0.62, 0.7), "kamien_jasny", rot=(0, zn * 22, zn * 10), f=0.1)
            belka(p, "Kiel", (zn * 0.4, 4.32, 2.3), (zn * 0.38, 3.98, 2.34), 0.2, 0.03, "nalot", f=0.0)
        pylon(p, "Nos", (0, 4.8, 2.38), (0.26, 0.26, 0.26), (0.46, 0.3), "bazalt", f=0.05)
        _nakrycie(p)
        # uszy: lewe całe, z prawego został ułamek
        for zn, plan in ((1, [(-0.58, 0), (0.58, 0), (0.5, 0.55), (0.18, 1.25), (-0.3, 0.75)]), (-1, [(-0.58, 0), (0.58, 0), (0.46, 0.6), (0.2, 0.38), (-0.05, 0.72), (-0.42, 0.5)])):
            r = (-6, 0, zn * -14)
            tafla(p, "Ucho", (zn * 0.98, 6.28, 0.55), plan, [(-0.26, 0.86), (-0.16, 1.0), (0.16, 1.0), (0.26, 0.84)], "kamien", rot=r)
            if zn > 0:
                tafla(p, "Ucho srodek", (0.98, 6.28, 0.6), plan, [(0.16, 0.62), (0.26, 0.58)], "kamien_ciemny", rot=r)
            else:
                blok(p, "Okruch ucha", (-1.18, 6.95, 0.5), (0.2, 0.2, 0.2), "kamien_ciemny", rot=(20, 30, 10), f=0.0)
    with z_siadu(p, "Szczeka"):
        pylon(p, "Broda", (0, 4.18, 1.72), (0.95, 0.42, 0.95), (1.2, 1.1), "kamien", f=0.1)
        pylon(p, "Brodka", (0, 3.72, 1.98), (0.42, 0.85, 0.42), (0.6, 0.52), "bazalt", rot=(-10, 0, 0), f=0.07)
        blok(p, "Brodka obrecz", (0, 3.86, 1.98), (0.66, 0.16, 0.6), "zloto", rot=(-10, 0, 0), f=0.04, mat="zwykly")


def _nakrycie(p):
    # kopuła ze stopni i opaska
    for y, s, h, kol in ((5.95, (2.75, 2.35), 0.34, "zloto"), (6.2, (2.5, 2.1), 0.3, "turkus"), (6.42, (2.05, 1.7), 0.24, "zloto"), (6.6, (1.5, 1.2), 0.2, "turkus")):
        pylon(p, "Nakrycie", (0, y, 0.6), (s[0], h, s[1]), (s[0] * 0.93, s[1] * 0.93), kol, f=0.07, mat="zwykly")
    pylon(p, "Ureusz", (0, 6.15, 1.82), (0.36, 0.72, 0.34), (0.6, 0.3), "zloto", rot=(-8, 0, 0), f=0.06, mat="zwykly")
    romb(p, "Ureusz znak", (0, 6.28, 2.02), 0.24, "swiatlo", rot=(-8, 0, 0))
    # płaty po bokach: pasy na zmianę, szersze ku dołowi; starte miejsca pokazują goły kamień
    for s, zn in STRONY:
        for i in range(6):
            y, zl, sz = 5.62 - 0.36 * i, i % 2 == 1, 0.62 + 0.075 * i
            x, z = 1.32 + 0.065 * i, 0.62
            if (zn > 0 and i == 3) or (zn < 0 and i == 1):
                blok(p, "Plat", lu((x, y, z - 0.45), zn), (sz, 0.36, 0.8), "zloto", rot=(0, 0, zn * 8), f=0.06, mat="zwykly")
                blok(p, "Plat starty", lu((x - 0.04, y, z + 0.28), zn), (sz - 0.1, 0.32, 0.74), "kamien_ciemny", rot=(0, zn * 6, zn * 8), f=0.06)
            else:
                blok(p, "Plat", lu((x, y, z), zn), (sz + (0.07 if zl else 0), 0.36, 1.62 + (0.1 if zl else 0)), "zloto" if zl else "turkus", rot=(0, 0, zn * 8), f=0.06, mat="zwykly")
    pylon(p, "Nakrycie tyl", (0, 4.85, -0.35), (2.9, 2.4, 0.6), (2.3, 0.7), "turkus_ciemny", f=0.1)
    for y in (5.5, 4.8, 4.1):
        blok(p, "Nakrycie tyl pas", (0, y, -0.4), (2.6 + (5.5 - y) * 0.22, 0.26, 0.78), "zloto", f=0.06, mat="zwykly")
