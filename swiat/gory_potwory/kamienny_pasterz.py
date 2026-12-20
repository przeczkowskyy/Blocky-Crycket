# -*- coding: utf-8 -*-
"""STONE SHEPHERD (Kamienny Pasterz) — strażnik krainy Góry, Shepherd's Ring 85. SZKIC, wersja 2 (własna bryła).

Paweł 20.12.2026: styl i atrybuty dobre, ale wersja 1 wyglądała jak przerobiony Strażnik Pustyni — bryła ma być nowa.

Sylwetka: GÓRA, nie klepsydra. Szeroki u dołu, wąski u góry: długi płaszcz z mchu ułożony w trzy piętra jak warstwy
skały (nóg nie widać, spod płaszcza wystają tylko stopy), na głowie kaptur, z którego wyrasta krzywy szczyt z czapą śniegu,
w cieniu kaptura duża twarz z ciężką brwią, lodowymi oczami i długą brodą z sopli. Ręce długie i chude: lewa niesie przed sobą
latarnię z błękitnym płomieniem, prawa trzyma krzywy kostur wyższy od niego, z hakiem na zewnątrz i wielkim dzwonem.
Na lewym barku mały szczyt, na prawym kopczyk z kamieni.

Kości: Root > Cialo > {Brzuch > Piers > {Glowa, RamieL > PrzedramieL > DlonL > Latarnia,
RamieP > PrzedramieP > DlonP > Kostur > Dzwon}, StopaL, StopaP}.
"""
from swiat.gory_potwory.granit import GRANIT, belka, blok, brwi, czapa, dzwon, pylon, rysa, slepia, sopel
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "kamienny_pasterz", "Stone Shepherd", "Realm guardian · tolls the bell"
PALETA = dict(GRANIT)
KX, KZ = -4.7, 3.6                                           # oś kostura (prawa ręka)
HAK = (KX - 2.35, 14.5, KZ)                                  # koniec haka: tu wisi dzwon
LX, LY, LZ = 4.2, 6.55, 3.75                                 # lewa dłoń z latarnią


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 0.4, 0), dl=1.5)
    p.kosc("Brzuch", "Cialo", (0, 3.5, 0.1), dl=1.5)
    p.kosc("Piers", "Brzuch", (0, 6.5, 0.3), dl=1.5)
    p.kosc("Glowa", "Piers", (0, 9.9, 1.2), dl=1.0)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Piers", lu((3.3, 9.5, 0.6), zn), dl=0.8)
        p.kosc("Stopa" + s, "Cialo", lu((1.7, 0.6, 2.7), zn), dl=0.6)
    p.kosc("PrzedramieL", "RamieL", (4.5, 7.4, 1.6), dl=0.8)
    p.kosc("DlonL", "PrzedramieL", (LX, LY, LZ - 0.4), dl=0.5)
    p.kosc("Latarnia", "DlonL", (LX, LY - 0.6, LZ), dl=0.6)
    p.kosc("PrzedramieP", "RamieP", (-4.75, 8.0, 1.5), dl=0.8)
    p.kosc("DlonP", "PrzedramieP", (KX, 8.9, KZ - 0.5), dl=0.5)
    p.kosc("Kostur", "DlonP", (KX, 8.9, KZ), dl=1.0)
    p.kosc("Dzwon", "Kostur", HAK, dl=0.6)
    _plaszcz(p)
    _piers(p)
    _glowa(p)
    _rece(p)
    _kostur(p)
    _latarnia(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Piers", (0, 8.4, 3.4))
    p.zaczep_w("DzwonAttachment", "Dzwon", (HAK[0], HAK[1] - 2.2, HAK[2]))
    p.zaczep_w("LatarniaAttachment", "Latarnia", (LX, LY - 2.0, LZ))
    return p


def _szczyt(p, nazwa, pos, szer, gl, wys, krzywy=(0.0, 0.0), snieg_od=0.55, jezory=True):
    """Skalny szczyt ze śnieżną czapą: pos = środek podstawy, krzywy = przesunięcie czubka (x, z)."""
    x, y, z = pos
    pylon(p, nazwa, (x, y + wys / 2, z), (szer, wys, gl), (szer * 0.14, gl * 0.15), "granit_jasny", przes=krzywy, f=0.12)
    pylon(p, nazwa + " cien", (x - 0.2 * szer, y + wys * 0.32, z - 0.16 * gl), (szer * 0.68, wys * 0.64, gl * 0.76), (szer * 0.12, gl * 0.14), "granit_ciemny",
          przes=(krzywy[0] * 0.6, krzywy[1] * 0.6), f=0.08)
    t = snieg_od
    sx, sz = szer * (1 - 0.86 * t), gl * (1 - 0.85 * t)
    pylon(p, nazwa + " czapa", (x + krzywy[0] * t, y + wys * (t + (1 - t) / 2), z + krzywy[1] * t), (sx * 1.14, wys * (1 - t) * 1.03, sz * 1.14),
          (szer * 0.19, gl * 0.2), "snieg", przes=(krzywy[0] * (1 - t), krzywy[1] * (1 - t)), f=0.12)
    if jezory:
        for dx, dz, dl in ((0.5, 0.62, 0.22), (-0.35, 0.7, 0.3), (0.0, -0.7, 0.18), (0.75, 0.1, 0.24), (-0.75, -0.1, 0.2)):
            sopel(p, nazwa + " jezor", (x + krzywy[0] * t + dx * sx * 0.5, y + wys * t + 0.1, z + krzywy[1] * t + dz * sz * 0.5), szer * 0.17, wys * dl, "snieg", "matowy")


def _plaszcz(p):
    """Trzy piętra płaszcza jak warstwy skały: mech po bokach i z tyłu, granitowe płyty z przodu."""
    with p.model("Cialo"):
        pylon(p, "Plaszcz dol", (0, 1.9, 0), (7.0, 3.2, 6.0), (5.6, 4.8), "mech_ciemny", f=0.25)
        blok(p, "Gzyms dol", (0, 3.5, 0.06), (5.95, 0.42, 5.15), "granit_ciemny", f=0.12)
        pylon(p, "Plyta dol", (0, 1.95, 2.86), (2.7, 2.9, 0.5), (2.3, 0.45), "granit", rot=(-10, 0, 0), f=0.1)
        rysa(p, [(-0.5, 3.0, 2.95), (-0.1, 2.4, 3.08), (-0.6, 1.8, 3.2), (-0.2, 1.1, 3.34)])
        for x, z, w, g in ((-3.3, 1.2, 1.5, 2.6), (3.3, 0.6, 1.5, 2.8), (-2.2, -2.9, 2.6, 1.3), (2.0, -2.9, 2.4, 1.3), (2.6, 2.7, 1.6, 1.1), (-2.7, 2.7, 1.4, 1.0)):
            czapa(p, "Zaspa", (x, 0.45, z), (w, 0.7, g), 0.35, "snieg" if (x + z) % 2 < 1 else "snieg_cien")
        for x, y, z, w, r in ((-3.05, 2.3, 0.6, 1.4, 12), (3.0, 1.6, -0.6, 1.6, -12), (-1.4, 2.0, -2.75, 1.7, 0), (1.6, 2.6, -2.6, 1.3, 0)):
            p.miekki("Mech lata", (x, y, z), (0.4 if abs(x) > 2.5 else w, w * 0.75, w if abs(x) > 2.5 else 0.4), "mech", rot=(0, 0, r), kw=0.4, segm=2)
    for s, zn in STRONY:
        with p.model("Stopa" + s):
            pylon(p, "Stopa", lu((1.7, 0.5, 3.2), zn), (2.2, 1.0, 1.9), (1.9, 1.4), "granit_ciemny", przes=(0, -0.15), f=0.14)
            for i, dx in enumerate((-0.68, 0.0, 0.68)):
                pylon(p, "Palec stopy", lu((1.7 + dx, 0.36, 4.2 - 0.12 * abs(i - 1)), zn), (0.62, 0.72, 0.8), (0.5, 0.5), "granit_jasny", przes=(0, -0.1), f=0.09)
    with p.model("Brzuch"):
        pylon(p, "Plaszcz srodek", (0, 5.0, 0.15), (5.6, 3.0, 4.8), (4.5, 3.9), "mech", f=0.22)
        blok(p, "Gzyms gora", (0, 6.5, 0.3), (4.85, 0.42, 4.25), "granit_ciemny", f=0.12)
        pylon(p, "Plyta srodek", (0, 5.0, 2.48), (2.3, 2.7, 0.46), (1.95, 0.4), "granit_jasny", rot=(-8, 0, 0), f=0.1)
        rysa(p, [(0.35, 6.1, 2.52), (0.0, 5.5, 2.64), (0.4, 4.9, 2.74), (0.1, 4.2, 2.86)], "lod", 0.12, "swiecacy")
        # sznur z trzema dzwonkami
        blok(p, "Sznur", (0, 6.5, 2.46), (2.9, 0.32, 0.36), "sznur", f=0.08)
        for x in (-0.85, 0.0, 0.85):
            p.rura("Sznurek", [(x, 6.4, 2.66), (x, 6.0, 2.82)], [0.06, 0.06], "sznur", "matowy", segm=4, gest=1)
            dzwon(p, "Dzwonek pasa", (x, 5.68, 2.86), 0.3)
        for x, y, z, w, r in ((-2.5, 5.2, 0.4, 1.3, 10), (2.45, 4.6, -0.2, 1.2, -10), (0.6, 5.3, -2.28, 1.5, 0), (-1.3, 4.4, -2.34, 1.1, 0)):
            p.miekki("Mech lata", (x, y, z), (0.36 if abs(x) > 2 else w, w * 0.75, w if abs(x) > 2 else 0.36), "mech_jasny", rot=(0, 0, r), kw=0.4, segm=2)


def _piers(p):
    with p.model("Piers"):
        pylon(p, "Tulow", (0, 8.0, 0.45), (4.5, 3.0, 3.9), (5.4, 3.7), "granit", f=0.2)
        for s, zn in STRONY:
            pylon(p, "Plyta piersi", lu((1.2, 8.1, 2.36), zn), (2.1, 2.3, 0.5), (2.5, 0.55), "granit_jasny", rot=(4, zn * 8, zn * 4), przes=(zn * 0.1, 0), f=0.1)
            pylon(p, "Pola plaszcza", lu((2.45, 8.0, 0.5), zn), (0.7, 3.1, 3.6), (0.9, 3.4), "mech", rot=(0, 0, zn * -7), f=0.14)
        pylon(p, "Plaszcz plecy", (0, 8.0, -1.6), (4.3, 3.1, 0.8), (5.3, 0.9), "mech", f=0.16)
        rysa(p, [(-0.9, 9.2, 2.66), (-0.3, 8.6, 2.74), (0.3, 8.9, 2.74)], "lod", 0.11, "swiecacy")
        # jarzmo barków z kołnierzem z mchu
        blok(p, "Jarzmo", (0, 9.75, 0.4), (7.6, 1.1, 4.0), "granit", f=0.2)
        for zn in (1, -1):
            pylon(p, "Naramiennik", (zn * 3.35, 9.0, 0.5), (1.5, 1.4, 3.6), (1.9, 4.0), "granit_ciemny", rot=(0, 0, zn * -8), f=0.14)
        p.miekki("Kolnierz mchu", (0, 10.3, -0.1), (6.2, 0.75, 3.5), "mech", kw=0.35, segm=3)
        czapa(p, "Snieg kark", (0, 10.72, -0.9), (3.4, 0.5, 1.7))
        # lewy bark: mały szczyt; prawy: kopczyk z płaskich kamieni
        _szczyt(p, "Szczyt barku", (3.35, 10.25, 0.0), 2.4, 2.5, 2.3, (0.4, 0.0), 0.5)
        for i, (w, h, r) in enumerate(((2.3, 0.62, 8), (1.8, 0.52, 26), (1.3, 0.46, -14))):
            p.miekki("Kopczyk", (-3.4 + 0.12 * (i % 2), 10.6 + 0.56 * i, 0.1), (w, h, w * 0.95), "granit_jasny" if i != 1 else "granit_ciemny", rot=(0, r, 0), kw=0.3, segm=2)
        czapa(p, "Snieg kopczyk", (-3.35, 12.05, 0.1), (1.0, 0.36, 0.95), 0.3)


def _glowa(p):
    with p.model("Glowa"):
        # kaptur z mchu: twarz w ciemnej wnęce, widać brew, oczy, nos i brodę
        pylon(p, "Kaptur", (0, 11.0, 1.55), (4.1, 3.0, 3.7), (3.3, 3.1), "mech_ciemny", f=0.24)
        blok(p, "Kaptur wneka", (0, 10.72, 3.32), (2.95, 2.15, 0.3), "szczelina", f=0.0)
        pylon(p, "Twarz", (0, 10.5, 3.12), (2.5, 1.85, 0.7), (2.2, 0.6), "granit_ciemny", f=0.12)
        pylon(p, "Nos", (0, 10.32, 3.62), (0.72, 1.25, 0.72), (0.44, 0.38), "granit_jasny", przes=(0, -0.08), f=0.08)
        slepia(p, 0.72, 10.92, 3.52, 1.05, kolor="lod", rdzen="lod_jasny")
        brwi(p, 0.8, 11.4, 3.36, (1.75, 0.62, 1.1), kolor="granit_jasny")
        for s, zn in STRONY:
            blok(p, "Policzek", lu((1.12, 10.2, 3.3), zn), (0.66, 0.66, 0.5), "granit_jasny", rot=(0, zn * 18, zn * 10), f=0.1)
            sopel(p, "Was", lu((0.66, 9.98, 3.62), zn), 0.46, 1.7, rot=(0, 0, zn * -36))
            pylon(p, "Kaptur pola", lu((1.85, 9.6, 2.3), zn), (0.7, 1.7, 2.0), (0.6, 1.6), "mech", rot=(0, 0, zn * -6), f=0.12)
        # broda: dwa rzędy sopli, najdłuższy pośrodku sięga pasa
        for x, dl, gr in ((-1.2, 1.6, 0.56), (-0.8, 2.6, 0.64), (-0.4, 3.5, 0.72), (0.0, 4.3, 0.8), (0.4, 3.4, 0.72), (0.8, 2.5, 0.64), (1.2, 1.5, 0.56)):
            sopel(p, "Broda sopel", (x, 9.82, 3.46 - 0.12 * abs(x)), gr, dl)
        for x, dl in ((-0.6, 1.8), (0.0, 2.5), (0.6, 1.9)):
            sopel(p, "Broda tyl", (x, 9.8, 3.05), 0.7, dl, "snieg_cien")
        # okap kaptura ocienia oczy, wiszą z niego sople
        pylon(p, "Okap", (0, 12.05, 2.95), (3.7, 0.62, 1.5), (3.1, 1.0), "mech", rot=(10, 0, 0), f=0.14)
        for x, dl in ((-1.5, 0.6), (-1.05, 0.9), (1.1, 0.75), (1.55, 0.55)):
            sopel(p, "Sopel okapu", (x, 11.78, 3.62), 0.26, dl)
        # szczyt wyrasta wprost z kaptura: krzywy czubek, czapa śniegu
        p.miekki("Mech szczytu", (0, 12.55, 1.2), (4.5, 0.7, 4.2), "mech", kw=0.35, segm=3)
        _szczyt(p, "Szczyt glowy", (0, 12.4, 1.2), 4.1, 3.8, 4.9, (1.25, -0.4), 0.5)


def _rece(p):
    # lewa: niesie latarnię przed sobą
    with p.model("RamieL"):
        belka(p, "Rekaw", (3.35, 9.6, 0.6), (4.5, 7.5, 1.55), 1.6, 2.0, "mech", f=0.14)
    with p.model("PrzedramieL"):
        belka(p, "Przedramie", (4.5, 7.4, 1.6), (LX + 0.05, LY + 0.12, LZ - 0.45), 1.35, 1.5, "granit", f=0.14)
        belka(p, "Obrecz", (4.35, 6.95, 2.75), (4.29, 6.8, 3.05), 1.72, 1.72, "braz", f=0.06, mat="zwykly")
    with p.model("DlonL"):
        blok(p, "Dlon", (LX, LY, LZ), (1.8, 1.5, 1.5), "granit_ciemny", rot=(12, 0, 0), f=0.16)
        for i in range(3):
            blok(p, "Palec", (LX - 0.56 + 0.56 * i, LY - 0.82, LZ + 0.25), (0.48, 0.55, 1.15), "granit_jasny", rot=(12, 0, 0), f=0.08)
    # prawa: trzyma kostur
    with p.model("RamieP"):
        belka(p, "Rekaw", (-3.35, 9.6, 0.6), (-4.75, 8.05, 1.5), 1.6, 2.0, "mech", f=0.14)
    with p.model("PrzedramieP"):
        belka(p, "Przedramie", (-4.75, 8.0, 1.5), (KX, 8.82, KZ - 0.55), 1.35, 1.5, "granit", f=0.14)
        belka(p, "Obrecz", (KX - 0.02, 8.6, 2.55), (KX - 0.01, 8.7, 2.85), 1.72, 1.72, "braz", f=0.06, mat="zwykly")
    with p.model("DlonP"):
        blok(p, "Dlon", (KX, 8.9, KZ - 0.05), (1.9, 1.7, 1.4), "granit_ciemny", f=0.16)
        for i in range(3):
            blok(p, "Palec", (KX, 9.42 - 0.5 * i, KZ + 0.68), (1.8, 0.42, 0.5), "granit_jasny", f=0.08)
        blok(p, "Kciuk", (KX + 0.72, 9.55, KZ + 0.1), (0.5, 0.5, 0.95), "granit_jasny", rot=(0, 0, 12), f=0.08)


def _kostur(p):
    with p.model("Kostur"):
        pkt = [(KX + 0.15, 0.5, KZ + 0.1), (KX - 0.1, 3.0, KZ), (KX + 0.12, 6.0, KZ - 0.05), (KX, 8.9, KZ), (KX - 0.12, 11.4, KZ + 0.05), (KX + 0.08, 13.6, KZ),
               (KX - 0.2, 15.0, KZ), (KX - 0.85, 15.95, KZ), (KX - 1.6, 16.1, KZ), (HAK[0] - 0.05, 15.5, KZ), HAK]
        p.rura("Kostur", pkt, [0.5, 0.47, 0.44, 0.42, 0.4, 0.38, 0.35, 0.32, 0.29, 0.25, 0.2], "drewno", "matowy", segm=7, gest=2)
        for y, a in ((4.2, 30), (11.9, -40), (13.9, 55)):                           # sęki
            p.miekki("Sek", (KX + 0.36, y, KZ + 0.2), (0.5, 0.42, 0.5), "drewno_jasne", rot=(0, a, 20), kw=0.5, segm=2)
        blok(p, "Korzen", (KX + 0.5, 0.25, KZ + 0.35), (0.9, 0.5, 0.6), "drewno_jasne", rot=(0, 30, 14), f=0.1)
        blok(p, "Korzen", (KX - 0.45, 0.22, KZ - 0.2), (0.8, 0.44, 0.55), "drewno_jasne", rot=(0, -40, -12), f=0.1)
        czapa(p, "Snieg hak", (KX - 1.25, 16.42, KZ), (1.7, 0.36, 0.7), 0.3)
    with p.model("Dzwon"):
        p.rura("Dzwon sznur", [HAK, (HAK[0], HAK[1] - 0.5, HAK[2])], [0.12, 0.12], "sznur", "matowy", segm=5, gest=1)
        s = (HAK[0], HAK[1] - 2.1, HAK[2])
        dzwon(p, "Dzwon", s, 1.36)
        blok(p, "Dzwon ucho", (HAK[0], HAK[1] - 0.6, HAK[2]), (0.5, 0.34, 0.5), "braz_ciemny", f=0.08, mat="zwykly")
        # pęknięcie świeci lodowym błękitem (sygnał przed ogłuszeniem)
        rysa(p, [(s[0] + 0.45, s[1] + 0.9, s[2] + 1.05), (s[0] + 0.2, s[1] + 0.3, s[2] + 1.26), (s[0] + 0.55, s[1] - 0.45, s[2] + 1.45), (s[0] + 0.25, s[1] - 1.2, s[2] + 1.8)],
             "lod", 0.13, "swiecacy")


def _latarnia(p):
    with p.model("Latarnia"):
        x, y, z = LX, LY - 0.95, LZ + 0.15
        p.toczony("Latarnia kolko", (x, y + 0.55, z), [(0.2, -0.08), (0.36, -0.08), (0.36, 0.08), (0.2, 0.08)], "braz_ciemny", "zwykly", rot=(90, 0, 0), segm=10)
        pylon(p, "Latarnia dach", (x, y, z), (1.6, 0.7, 1.6), (0.3, 0.3), "braz", f=0.05, mat="zwykly")
        blok(p, "Latarnia okap", (x, y - 0.36, z), (1.75, 0.16, 1.75), "braz_ciemny", f=0.04, mat="zwykly")
        blok(p, "Latarnia plomien", (x, y - 1.3, z), (1.05, 1.7, 1.05), "lod", f=0.12, mat="swiecacy")
        blok(p, "Latarnia rdzen", (x, y - 1.35, z), (0.5, 1.1, 0.5), "lod_jasny", f=0.06, mat="swiecacy")
        for dx, dz in ((0.62, 0.62), (-0.62, 0.62), (0.62, -0.62), (-0.62, -0.62)):
            blok(p, "Latarnia slupek", (x + dx, y - 1.3, z + dz), (0.16, 1.8, 0.16), "braz_ciemny", f=0.0, mat="zwykly")
        blok(p, "Latarnia dno", (x, y - 2.26, z), (1.6, 0.22, 1.6), "braz_ciemny", f=0.05, mat="zwykly")
