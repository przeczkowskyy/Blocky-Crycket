# -*- coding: utf-8 -*-
"""STONE SHEPHERD (Kamienny Pasterz) — strażnik krainy Góry, Shepherd's Ring 85. SZKIC, wzór stylu dla potworów Gór.

Sylwetka: zgarbiony kolos z granitowych płyt. Barki to dwa szczyty ze śnieżnymi czapami (lewy wyższy i krzywy),
na plecach płaszcz z mchu, głowa w kapturze wysunięta do przodu: ciężka brew, wąskie lodowobłękitne oczy, broda z sopli.
Prawa ręka trzyma przed sobą krzywy kostur z pnia; na haku kostura wisi wielki pęknięty dzwon z brązu, niżej latarnia
z błękitnym płomieniem. Lewa ręka zwisa z pięścią przy ziemi.

Kości: Root > Cialo > {Piers > {Glowa, RamieL > PrzedramieL > DlonL, RamieP > PrzedramieP > DlonP > Kostur > {Dzwon,
Latarnia}}, NogaL > StopaL, NogaP > StopaP}. Dzwon i latarnia kołyszą się na własnych kościach.
"""
from swiat.gory_potwory.granit import GRANIT, belka, blok, brwi, czapa, dzwon, pylon, rysa, slepia, sopel
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "kamienny_pasterz", "Stone Shepherd", "Realm guardian · tolls the bell"
PALETA = dict(GRANIT)
KX, KZ = -4.6, 3.55                                          # oś kostura (prawa ręka trzyma go przed sobą)
HAK = (-2.25, 14.35, KZ)                                     # koniec haka: tu wisi dzwon


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 4.2, 0), dl=1.0)
    p.kosc("Piers", "Cialo", (0, 5.1, 0), dl=1.2)
    p.kosc("Glowa", "Piers", (0, 10.1, 0.9), dl=0.8)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Piers", lu((3.3, 9.3, 0), zn), dl=0.8)
        p.kosc("Noga" + s, "Cialo", lu((1.35, 3.9, 0), zn), dl=0.8)
        p.kosc("Stopa" + s, "Noga" + s, lu((1.75, 1.2, 0.1), zn), dl=0.6)
    p.kosc("PrzedramieL", "RamieL", (4.55, 6.75, 0.1), dl=0.8)
    p.kosc("DlonL", "PrzedramieL", (4.75, 3.95, 0.45), dl=0.6)
    p.kosc("PrzedramieP", "RamieP", (-4.6, 6.75, 0.1), dl=0.8)
    p.kosc("DlonP", "PrzedramieP", (KX, 7.0, 2.9), dl=0.6)
    p.kosc("Kostur", "DlonP", (KX, 7.0, KZ), dl=1.0)
    p.kosc("Dzwon", "Kostur", HAK, dl=0.6)
    p.kosc("Latarnia", "Kostur", (KX, 10.6, KZ + 0.9), dl=0.5)
    _nogi(p)
    _piers(p)
    _glowa(p)
    _barki(p)
    _reka_lewa(p)
    _reka_prawa(p)
    _kostur(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Piers", (0, 7.6, 2.5))
    p.zaczep_w("DzwonAttachment", "Dzwon", (HAK[0], HAK[1] - 2.2, HAK[2]))
    return p


def _nogi(p):
    with p.model("Cialo"):
        pylon(p, "Biodra", (0, 4.35, 0), (4.2, 1.35, 3.0), (3.0, 2.4), "granit")
        # poła płaszcza z przodu, sznur z trzema dzwonkami
        pylon(p, "Pola", (0, 3.3, 1.45), (2.0, 2.5, 0.5), (1.5, 0.42), "mech", rot=(-4, 0, 0), f=0.1)
        for x, dl in ((-0.6, 0.6), (0.0, 0.85), (0.6, 0.55)):
            sopel(p, "Pola strzep", (x, 2.15, 1.6), 0.6, dl, "mech_ciemny", "matowy")
        blok(p, "Sznur", (0, 4.5, 1.52), (2.3, 0.3, 0.6), "sznur", f=0.08)
        for x in (-0.75, 0.0, 0.75):
            dzwon(p, "Dzwonek pasa", (x, 3.9 - 0.08 * abs(x), 1.98), 0.3)
        for s, zn in STRONY:
            pylon(p, "Plyta biodra", lu((2.05, 3.85, 0.0), zn), (0.55, 1.7, 2.3), (0.5, 1.8), "granit_ciemny", rot=(0, 0, zn * 9))
    for s, zn in STRONY:
        with p.model("Noga" + s):
            pylon(p, "Udo", lu((1.42, 3.2, 0), zn), (1.95, 1.8, 2.15), (1.7, 1.9), "granit_ciemny", rot=(0, 0, zn * 6))
            pylon(p, "Golen", lu((1.72, 1.75, 0.05), zn), (2.3, 1.7, 2.4), (1.75, 1.85), "granit")
            blok(p, "Kolano", lu((1.6, 2.62, 1.0), zn), (1.35, 0.85, 0.6), "granit_jasny", rot=(-10, 0, zn * 4))
            p.miekki("Mech kolano", lu((1.6, 3.08, 0.95), zn), (1.2, 0.32, 0.7), "mech_jasny", kw=0.3, segm=2)
            rysa(p, [lu(v, zn) for v in ((2.07, 2.1, 1.08), (2.32, 1.75, 1.13), (2.02, 1.45, 1.17), (2.22, 1.1, 1.22))])
        with p.model("Stopa" + s):
            pylon(p, "Stopa", lu((1.85, 0.5, 0.3), zn), (2.75, 1.0, 3.3), (2.35, 2.7), "granit_ciemny", przes=(0, -0.15))
            for i, dx in enumerate((-0.86, 0.0, 0.86)):
                pylon(p, "Palec stopy", lu((1.85 + dx, 0.36, 1.95 - 0.14 * abs(i - 1)), zn), (0.78, 0.72, 0.9), (0.62, 0.55), "granit_jasny", przes=(0, -0.12), f=0.09)
            czapa(p, "Snieg stopa", lu((1.85, 1.06, 0.1), zn), (1.9, 0.36, 2.0), 0.3, "snieg")


def _piers(p):
    with p.model("Piers"):
        blok(p, "Pas", (0, 5.25, 0), (3.0, 0.9, 2.2), "bazalt")
        pylon(p, "Brzuch", (0, 6.55, 0.15), (3.3, 1.9, 2.7), (4.7, 3.0), "granit", f=0.16)
        pylon(p, "Tulow", (0, 8.35, 0.2), (4.7, 1.8, 3.0), (5.6, 3.2), "granit", f=0.18)
        blok(p, "Belka barkow", (0, 9.7, -0.2), (5.7, 1.0, 3.0), "granit", f=0.18)
        for s, zn in STRONY:
            pylon(p, "Plyta piersi", lu((1.35, 8.45, 1.72), zn), (2.4, 1.7, 0.6), (2.7, 0.7), "granit_jasny", rot=(6, zn * 9, zn * 5), przes=(zn * 0.12, 0))
            pylon(p, "Plyta brzucha", lu((0.95, 6.6, 1.5), zn), (1.5, 1.5, 0.5), (1.9, 0.55), "granit_jasny", rot=(-2, zn * 8, zn * 4))
            rysa(p, [(zn * 1.0, 9.3, -1.6), (zn * 1.6, 8.5, -1.58)])
        # świecące pęknięcie przez pierś: tu Pasterz „słyszy” dzwon
        rysa(p, [(-1.05, 9.15, 2.08), (-0.35, 8.6, 2.2), (0.25, 8.15, 2.2), (-0.1, 7.5, 2.02), (0.45, 6.9, 1.85), (0.2, 6.3, 1.72)], "lod", 0.13, "swiecacy")
        rysa(p, [(0.25, 8.15, 2.2), (0.9, 7.95, 2.16), (1.35, 7.5, 2.02)], "lod", 0.1, "swiecacy")
        # płaszcz z mchu na plecach: szeroki u barków, postrzępiony u dołu
        pylon(p, "Plaszcz", (0, 6.5, -1.85), (5.2, 7.8, 1.0), (6.5, 1.5), "mech", rot=(3, 0, 0), f=0.2)
        for x, dl, k in ((-2.1, 1.3, "mech_ciemny"), (-1.0, 1.9, "mech"), (0.1, 1.4, "mech_ciemny"), (1.2, 2.1, "mech"), (2.2, 1.2, "mech_ciemny")):
            sopel(p, "Plaszcz strzep", (x, 2.75, -2.05), 1.05, dl, k, "matowy")
        for x, y, w in ((-1.6, 7.9, 1.5), (1.3, 6.2, 1.8), (-0.6, 4.7, 1.4), (1.9, 8.9, 1.2)):
            p.miekki("Mech lata", (x, y, -2.42), (w, w * 0.8, 0.35), "mech_jasny", kw=0.4, segm=2)
        p.miekki("Kolnierz mchu", (0, 10.15, -0.75), (5.0, 0.7, 2.2), "mech", kw=0.35, segm=3)
        czapa(p, "Snieg kark", (0, 10.5, -0.95), (3.6, 0.5, 1.6))


def _glowa(p):
    with p.model("Glowa"):
        # kaptur: ciemny mech, wnęka na twarz
        pylon(p, "Kaptur", (0, 11.05, 1.0), (3.0, 2.4, 2.7), (1.5, 1.6), "mech_ciemny", przes=(0, 0.3), f=0.22)
        blok(p, "Kaptur wneka", (0, 10.72, 2.2), (2.0, 1.55, 0.36), "szczelina", f=0.0)
        pylon(p, "Twarz", (0, 10.55, 2.0), (1.7, 1.35, 0.9), (1.5, 0.8), "granit_ciemny", f=0.12)
        pylon(p, "Nos", (0, 10.38, 2.52), (0.46, 0.8, 0.44), (0.28, 0.24), "granit_jasny", przes=(0, -0.06), f=0.07)
        blok(p, "Usta", (0, 9.98, 2.42), (1.1, 0.14, 0.16), "szczelina", f=0.0)
        slepia(p, 0.46, 10.74, 2.46, 0.7, kolor="lod", rdzen="lod_jasny")
        brwi(p, 0.54, 11.12, 2.36, (1.3, 0.48, 0.9), kolor="granit_jasny")
        for s, zn in STRONY:
            blok(p, "Policzek", lu((0.8, 10.3, 2.22), zn), (0.48, 0.5, 0.46), "granit_jasny", rot=(0, zn * 20, zn * 12), f=0.09)
            pylon(p, "Kaptur bok", lu((1.3, 10.5, 1.75), zn), (0.55, 2.1, 1.2), (0.4, 0.8), "mech", rot=(0, zn * -8, zn * 10), f=0.1)
        # broda z sopli
        for x, dl, gr in ((-0.62, 1.2, 0.36), (-0.32, 1.9, 0.42), (0.0, 2.5, 0.5), (0.32, 1.8, 0.42), (0.62, 1.1, 0.36)):
            sopel(p, "Broda sopel", (x, 9.95, 2.5 - 0.1 * abs(x)), gr, dl)
        for zn in (1, -1):
            sopel(p, "Was sopel", (zn * 0.72, 10.12, 2.55), 0.26, 0.75, rot=(0, 0, zn * -28))
        czapa(p, "Snieg kaptur", (0, 12.2, 1.2), (1.9, 0.5, 1.9))
        czapa(p, "Snieg kaptur rant", (0, 11.62, 2.2), (1.6, 0.34, 0.6), 0.3, "snieg_cien")


def _szczyt(p, zn, wys, krzywy):
    """Bark jako góra: ciosana podstawa, szczyt ze śnieżną czapą. krzywy = przesunięcie czubka w bok."""
    pylon(p, "Bark", (0, 0, 0), (3.5, 1.5, 3.7), (3.0, 3.2), "granit", f=0.18)
    blok(p, "Bark listwa", (0, -0.68, 0), (3.7, 0.34, 3.9), "granit_jasny", f=0.1)
    pylon(p, "Szczyt", (0, 0.75 + wys / 2, 0), (2.8, wys, 3.0), (0.5, 0.55), "granit_jasny", przes=(krzywy, -0.1), f=0.1)
    pylon(p, "Szczyt cien", (-zn * 0.55, 0.75 + wys * 0.33, -0.5), (1.9, wys * 0.66, 2.3), (0.4, 0.5), "granit_ciemny", przes=(krzywy * 0.6, 0), f=0.08)
    t = 0.58                                                  # czapa śniegu od tej części wysokości w górę
    sx, sz = 2.8 + (0.5 - 2.8) * t, 3.0 + (0.55 - 3.0) * t
    pylon(p, "Czapa", (krzywy * t, 0.75 + wys * (t + (1 - t) / 2), -0.1 * t), (sx * 1.14, wys * (1 - t) * 1.03, sz * 1.14), (0.62, 0.66), "snieg",
          przes=(krzywy * (1 - t), -0.1 * (1 - t)), f=0.12)
    for dx, dz, dl in ((0.5, 0.62, 0.7), (-0.35, 0.7, 1.0), (0.0, -0.7, 0.6), (zn * 0.75, 0.1, 0.8)):
        sopel(p, "Jezor sniegu", (krzywy * t + dx * sx * 0.5, 0.75 + wys * t + 0.1, dz * sz * 0.5), 0.6, dl, "snieg", "matowy")
    p.miekki("Mech bark", (-zn * 0.9, 0.86, 0.9), (1.3, 0.36, 1.6), "mech_jasny", kw=0.3, segm=2)
    rysa(p, [(zn * 0.5, 0.5, 1.72), (zn * 0.15, 0.15, 1.8), (zn * 0.6, -0.2, 1.84), (zn * 0.3, -0.55, 1.88)])


def _barki(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            with p.uklad(pos=lu((4.2, 9.45, 0.0), zn), obrot=(0, 0, -zn * 8)):
                _szczyt(p, zn, 3.9 if zn > 0 else 2.7, 0.95 if zn > 0 else -0.3)
            pylon(p, "Ramie", lu((4.45, 7.6, 0.05), zn), (1.6, 1.9, 1.7), (1.8, 1.9), "bazalt", rot=(0, 0, zn * 5))


def _reka_lewa(p):
    zn = 1
    with p.model("PrzedramieL"):
        blok(p, "Lokiec", lu((4.6, 6.75, 0.0), zn), (1.85, 0.8, 1.95), "granit_ciemny", rot=(0, 0, zn * 4))
        pylon(p, "Przedramie", lu((4.72, 5.35, 0.3), zn), (2.75, 2.5, 2.85), (1.9, 2.0), "granit", rot=(-6, 0, zn * 3), f=0.18)
        blok(p, "Przedramie obrecz", lu((4.75, 4.3, 0.42), zn), (2.95, 0.36, 3.05), "braz", rot=(-6, 0, zn * 3), f=0.09, mat="zwykly")
        pylon(p, "Przedramie plyta", lu((4.72, 5.5, 1.55), zn), (1.5, 1.6, 0.4), (1.05, 0.36), "granit_jasny", rot=(-16, 0, zn * 3), f=0.1)
        rysa(p, [lu(v, zn) for v in ((4.6, 6.1, 1.62), (4.95, 5.7, 1.73), (4.5, 5.35, 1.83), (4.8, 4.9, 1.95))], "lod", 0.1, "swiecacy")
        p.miekki("Mech lokiec", lu((4.6, 7.2, -0.2), zn), (1.5, 0.34, 1.5), "mech_jasny", kw=0.3, segm=2)
    with p.model("DlonL"):
        pylon(p, "Piesc", lu((4.78, 2.95, 0.6), zn), (2.35, 2.0, 2.4), (2.6, 2.6), "granit_ciemny", rot=(-4, 0, zn * 3), f=0.2)
        for i, dx in enumerate((-0.87, -0.29, 0.29, 0.87)):
            pylon(p, "Knykiec", lu((4.8 + dx, 3.05 - 0.05 * abs(i - 1.5), 1.9), zn), (0.54, 1.15, 0.62), (0.52, 0.5), "granit_jasny", rot=(-6, 0, zn * 3), f=0.08)
            blok(p, "Palec", lu((4.78 + dx, 2.18, 1.55), zn), (0.52, 0.6, 1.0), "granit", rot=(6, 0, zn * 3), f=0.08)
        blok(p, "Kciuk", lu((3.5, 2.9, 1.2), zn), (0.6, 1.15, 0.85), "granit_jasny", rot=(-12, 0, zn * -10), f=0.1)


def _reka_prawa(p):
    with p.model("PrzedramieP"):
        blok(p, "Lokiec", (KX, 6.7, 0.0), (1.9, 1.1, 2.0), "granit_ciemny")
        belka(p, "Przedramie", (KX, 6.72, 0.5), (KX, 6.95, 2.75), 1.9, 2.4, "granit", f=0.16)
        belka(p, "Przedramie obrecz", (KX, 6.92, 2.2), (KX, 6.96, 2.6), 2.62, 2.62, "braz", f=0.08, mat="zwykly")
        rysa(p, [(KX - 0.3, 7.95, 0.9), (KX + 0.1, 8.0, 1.4), (KX - 0.2, 8.05, 1.9)], "lod", 0.1, "swiecacy")
    with p.model("DlonP"):
        blok(p, "Piesc", (KX, 7.0, KZ - 0.1), (2.4, 2.1, 1.9), "granit_ciemny", f=0.2)
        for i in range(4):
            blok(p, "Palec", (KX, 7.78 - 0.5 * i, KZ + 0.95), (2.3, 0.42, 0.5), "granit_jasny", f=0.08)
        blok(p, "Kciuk", (KX + 1.0, 8.15, KZ + 0.35), (0.7, 0.6, 1.2), "granit_jasny", rot=(0, 0, 12), f=0.1)


def _kostur(p):
    with p.model("Kostur"):
        # krzywy pień: od ziemi przez pięść do haka nad głową
        pkt = [(KX + 0.15, 0.5, KZ + 0.1), (KX - 0.1, 2.6, KZ), (KX + 0.12, 5.2, KZ - 0.05), (KX, 7.0, KZ), (KX - 0.14, 9.4, KZ + 0.05), (KX + 0.1, 11.8, KZ),
               (KX + 0.05, 13.6, KZ), (KX + 0.45, 14.9, KZ), (KX + 1.15, 15.6, KZ), (KX + 1.9, 15.55, KZ), (HAK[0] + 0.05, 15.0, KZ), HAK]
        p.rura("Kostur", pkt, [0.5, 0.46, 0.44, 0.42, 0.4, 0.38, 0.36, 0.34, 0.31, 0.28, 0.25, 0.2], "drewno", "matowy", segm=7, gest=2)
        for y, a in ((3.4, 30), (9.9, -40), (12.6, 55)):                           # sęki
            p.miekki("Sek", (KX + 0.36, y, KZ + 0.2), (0.5, 0.42, 0.5), "drewno_jasne", rot=(0, a, 20), kw=0.5, segm=2)
        blok(p, "Korzen", (KX + 0.5, 0.25, KZ + 0.35), (0.9, 0.5, 0.6), "drewno_jasne", rot=(0, 30, 14), f=0.1)
        blok(p, "Korzen", (KX - 0.45, 0.22, KZ - 0.2), (0.8, 0.44, 0.55), "drewno_jasne", rot=(0, -40, -12), f=0.1)
        czapa(p, "Snieg hak", (KX + 1.3, 15.95, KZ), (1.7, 0.36, 0.7), 0.3)
        # wspornik latarni
        belka(p, "Wspornik", (KX, 11.2, KZ + 0.2), (KX, 11.35, KZ + 1.05), 0.26, 0.2, "braz_ciemny", f=0.04, mat="zwykly")
    with p.model("Dzwon"):
        p.rura("Dzwon sznur", [HAK, (HAK[0], HAK[1] - 0.5, HAK[2])], [0.12, 0.12], "sznur", "matowy", segm=5, gest=1)
        srodek = (HAK[0], HAK[1] - 2.2, HAK[2])
        dzwon(p, "Dzwon", srodek, 1.5)
        blok(p, "Dzwon ucho", (HAK[0], HAK[1] - 0.52, HAK[2]), (0.5, 0.34, 0.5), "braz_ciemny", f=0.08, mat="zwykly")
        # pęknięcie świeci lodowym błękitem (sygnał przed ogłuszeniem)
        rysa(p, [(HAK[0] + 0.5, srodek[1] + 0.95, HAK[2] + 1.2), (HAK[0] + 0.25, srodek[1] + 0.3, HAK[2] + 1.42), (HAK[0] + 0.6, srodek[1] - 0.5, HAK[2] + 1.62),
                 (HAK[0] + 0.3, srodek[1] - 1.3, HAK[2] + 2.0)], "lod", 0.13, "swiecacy")
    with p.model("Latarnia"):
        lx, ly, lz = KX, 10.6, KZ + 1.05
        p.rura("Latarnia lancuch", [(lx, ly + 0.7, lz), (lx, ly + 0.15, lz)], [0.07, 0.07], "braz_ciemny", "zwykly", segm=4, gest=1)
        pylon(p, "Latarnia dach", (lx, ly, lz), (0.95, 0.42, 0.95), (0.2, 0.2), "braz_ciemny", f=0.04, mat="zwykly")
        blok(p, "Latarnia plomien", (lx, ly - 0.72, lz), (0.6, 0.95, 0.6), "lod", f=0.1, mat="swiecacy")
        blok(p, "Latarnia rdzen", (lx, ly - 0.75, lz), (0.3, 0.6, 0.3), "lod_jasny", f=0.05, mat="swiecacy")
        for dx, dz in ((0.36, 0.36), (-0.36, 0.36), (0.36, -0.36), (-0.36, -0.36)):
            blok(p, "Latarnia slupek", (lx + dx, ly - 0.72, lz + dz), (0.12, 1.0, 0.12), "braz_ciemny", f=0.0, mat="zwykly")
        blok(p, "Latarnia dno", (lx, ly - 1.28, lz), (0.9, 0.16, 0.9), "braz_ciemny", f=0.04, mat="zwykly")
