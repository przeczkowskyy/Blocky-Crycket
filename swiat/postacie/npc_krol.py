# -*- coding: utf-8 -*-
"""KRÓL PRZY BRAMIE LEŚNEJ — NPC scenki „król daje klucz” (swiat/brama_klodka, polecenie Pawła 29.11.2026).
Dobroduszny stary król: czerwona tunika do pół uda (nogi widać — król robi krok przy rzucie), gronostajowy kołnierz
z czarnymi plamkami, fioletowa peleryna, złota korona z klejnotami, biała broda i podkręcone wąsy, pończochy, buty
z futrzanym wywinięciem; w lewej dłoni krótkie berło z kulą. Prawa dłoń w pięści — trzyma klucz (klucz jest osobnym
rekwizytem scenki, nie częścią rigu).

    python -B swiat/postacie/przebuduj.py npc_krol --filmy rzut      # plansze, ikona i film klipu rzutu (Blender)

Klipy: spoczynek (oddech), powitanie (macha prawą ręką — w scence: „GOOD LUCK!”), gest (ukłon), bieg (pętla; od
2.01.2027 król biegnie przed graczem w poradniku i peleryna powiewa — ma własną kość „Plaszcz”), rzut — sięga za
plecy po klucz (klatka ZDARZENIA["chwyt"]), pokazuje go, bierze zamach z przeniesieniem ciężaru na prawą nogę
i uniesioną lewą, robi krok lewą i rzuca nad głową (puszczenie: ZDARZENIA["puszczenie"]), przechodzi za rzut na
palcach prawej nogi i wraca do spoczynku. Klatki zdarzeń czyta swiat/brama_klodka/dane_krola.py (jedno źródło).
Status: propozycja (własny projekt, nie kanon). Ciało i klipy wspólne: npc_wspolne.py.
"""
from swiat.postacie import npc_wspolne as N

ID = "npc_krol"
FPS = 30
# klatki zdarzeń klipu „rzut” (30 kl./s): klucz pojawia się w dłoni za plecami, dymek przy pokazaniu, puszczenie
ZDARZENIA = {"chwyt": 11, "pokaz": 24, "puszczenie": 50, "koniec": 84}
PALETA = {"tunika": "C8343F", "tunika_cien": "922432", "gronostaj": "F6F2E8", "plamka": "1F1B24",
          "peleryna": "6B3FA0", "peleryna_cien": "4F2C7E", "zloto_k": "F2C230", "zloto_k_ciemne": "C38E1C",
          "rubin": "E0304A", "szafir": "3F8CFF", "szmaragd": "36C26A", "broda": "F4F0E6", "broda_cien": "D8D0C0",
          "ponczocha": "3E2F66", "but": "6A3E22", "kula_berla": "7FE3FF"}
# lewa ręka trzyma berło (przedramię do przodu, berło pionowo), prawa luźno
BAZA = {"LeftUpperArm": (-8, 0, 8), "LeftLowerArm": (-78, 0, 0), "RightUpperArm": (0, 0, -6), "RightLowerArm": (-12, 0, 0)}


def _rzut(p, start):
    """Rzut kluczem nad głową z krokiem (klatki ZDARZENIA). Konwencje biblioteki: rx < 0 unosi rękę albo nogę do
    przodu, rx > 0 w tył; ry > 0 skręca przód w stronę lewej ręki (+X); dla tułowia rx > 0 = pochylenie w przód."""
    Z = ZDARZENIA
    k = p.klip("rzut", Z["koniec"], petla=False)
    k.poza(0, start)
    # 1. sięga za plecy (prawa ręka w tył i w dół, skręt w prawo, głowa przez prawe ramię)
    za = {"RightUpperArm": (48, 0, -14), "RightLowerArm": (-64, 0, 0), "RightHand": (0, 0, 0),
          "UpperTorso": (4, -24, 0), "Head": (6, -34, 0), "LowerTorso": {"obrot": (0, -8, 0), "przes": (0, 0, 0)}}
    k.poza(Z["chwyt"] - 2, za)
    k.poza(Z["chwyt"] + 1, za)
    # 2. pokazuje klucz: ręka przed twarzą, lekki odchył, uśmiech do gracza
    pokaz = {"RightUpperArm": (-112, 0, -16), "RightLowerArm": (-38, 0, 0), "UpperTorso": (-5, 6, 0),
             "Head": (-6, 4, 0), "LowerTorso": {"obrot": (0, 0, 0), "przes": (0, 0.04, 0)}}
    k.poza(Z["pokaz"], pokaz)
    k.poza(Z["pokaz"] + 5, {"RightUpperArm": (-118, 0, -12), "RightLowerArm": (-30, 0, 0), "Head": (-4, 0, 3)})
    k.poza(Z["pokaz"] + 10, pokaz)
    # 3. zamach: ciężar na prawą (tylną) nogę, lewa noga unosi się do kroku, ręka za głowę, tułów w prawo i do tyłu
    t = Z["puszczenie"] - 12
    k.poza(t, {"RightUpperArm": (-196, 0, -22), "RightLowerArm": (-78, 0, 0), "RightHand": (20, 0, 0),
               "UpperTorso": (-12, -34, 0), "Head": (-4, 22, 0),
               "LowerTorso": {"obrot": (0, -22, 0), "przes": (0, -0.22, -0.3)},
               "RightUpperLeg": (-14, 0, -6), "RightLowerLeg": (28, 0, 0), "RightFoot": (-10, 0, 0),
               "LeftUpperLeg": (-46, 0, 6), "LeftLowerLeg": (52, 0, 0), "LeftFoot": (6, 0, 0),
               "LeftUpperArm": (-26, 0, 22), "LeftLowerArm": (-60, 0, 0)})
    # 4. krok lewą i rzut: biodra i tułów obracają się w lewo, ręka biczem nad głową przed siebie (szybko, liniowo)
    k.poza(Z["puszczenie"] - 4, {"RightUpperArm": (-176, 0, -14), "RightLowerArm": (-52, 0, 0), "RightHand": (10, 0, 0),
                                 "UpperTorso": (2, -10, 0), "Head": (-2, 8, 0),
                                 "LowerTorso": {"obrot": (0, 4, 0), "przes": (0, -0.3, 0.12)},
                                 "LeftUpperLeg": (-34, 0, 4), "LeftLowerLeg": (16, 0, 0), "LeftFoot": (8, 0, 0),
                                 "RightUpperLeg": (8, 0, -4), "RightLowerLeg": (22, 0, 0)}, wyg="liniowo")
    k.poza(Z["puszczenie"], {"RightUpperArm": (-128, 0, -8), "RightLowerArm": (-8, 0, 0), "RightHand": (-20, 0, 0),
                             "UpperTorso": (16, 18, 0), "Head": (2, -8, 0),
                             "LowerTorso": {"obrot": (0, 16, 0), "przes": (0, -0.3, 0.36)},
                             "LeftUpperLeg": (-30, 0, 4), "LeftLowerLeg": (8, 0, 0), "LeftFoot": (22, 0, 0),
                             "RightUpperLeg": (22, 0, -4), "RightLowerLeg": (30, 0, 0), "RightFoot": (-18, 0, 0),
                             "LeftUpperArm": (14, 0, 30), "LeftLowerArm": (-70, 0, 0)})
    # 5. przejście za rzut: ręka w dół przed siebie, pochylenie, prawa noga na palcach z tyłu
    po = {"RightUpperArm": (-46, 0, 10), "RightLowerArm": (-22, 0, 0), "RightHand": (-10, 0, 0),
          "UpperTorso": (26, 28, 0), "Head": (-14, -14, 0),
          "LowerTorso": {"obrot": (0, 18, 0), "przes": (0, -0.34, 0.42)},
          "LeftUpperLeg": (-32, 0, 4), "LeftLowerLeg": (14, 0, 0), "LeftFoot": (18, 0, 0),
          "RightUpperLeg": (30, 0, -4), "RightLowerLeg": (44, 0, 0), "RightFoot": (-34, 0, 0)}
    k.poza(Z["puszczenie"] + 9, po)
    k.poza(Z["puszczenie"] + 16, {"UpperTorso": (18, 20, 0), "Head": (-12, -10, 0)})
    # 6. powrót: dostawia prawą nogę, prostuje się
    k.poza(Z["koniec"] - 8, {"RightUpperLeg": (-12, 0, -4), "RightLowerLeg": (20, 0, 0), "RightFoot": (0, 0, 0),
                             "LowerTorso": {"obrot": (0, 6, 0), "przes": (0, -0.08, 0.1)},
                             "UpperTorso": (4, 6, 0), "RightUpperArm": (-8, 0, -6), "RightLowerArm": (-14, 0, 0)})
    koniec = dict(start)
    koniec.update({"LowerTorso": {"obrot": (0, 0, 0), "przes": (0, 0, 0)}, "RightHand": (0, 0, 0),
                   "LeftUpperLeg": (0, 0, 0), "LeftLowerLeg": (0, 0, 0), "LeftFoot": (0, 0, 0),
                   "RightUpperLeg": (0, 0, 0), "RightLowerLeg": (0, 0, 0), "RightFoot": (0, 0, 0)})
    k.poza(Z["koniec"], koniec)
    return k


def _bieg(p, start):
    """Bieg przed graczem w poradniku (pętla 0,4 s przy ok. 21 st/s; tempo skaluje gra). Drobne, szybkie kroki
    starszego pana: uda pracują ±32°, kolano zgina się, gdy noga wraca do przodu (rx > 0 zgina kolano), tułów
    pochylony, prawa ręka macha w rytm lewej nogi, lewa niesie berło przed sobą, peleryna powiewa za nogami."""
    k = p.klip("bieg", 12, petla=True, probki=12)
    k.poza(0, start)
    for strona, f in (("Left", 0.0), ("Right", 0.5)):
        k.cykl(strona + "UpperLeg", "obrot", (32, 0, 0), faza=f, srodek=(-7, 0, 0))
        k.cykl(strona + "LowerLeg", "obrot", (31, 0, 0), faza=f + 0.8, srodek=(34, 0, 0))
        k.cykl(strona + "Foot", "obrot", (-15, 0, 0), faza=f + 0.1)
    k.cykl("LowerTorso", "przes", (0, 0.09, 0), czestosc=2, faza=0.75, srodek=(0, 0.09, 0))
    k.cykl("LowerTorso", "obrot", (0, 6, 3))
    k.cykl("UpperTorso", "obrot", (0, -9, -4), srodek=(11, 0, 0))
    k.cykl("UpperTorso", "obrot", (2.5, 0, 0), czestosc=2, faza=0.1)
    k.cykl("Head", "obrot", (3, 0, 0), czestosc=2, faza=0.4, srodek=(-8, 0, 0))
    k.cykl("Head", "obrot", (0, 4, 4), faza=0.5)
    k.cykl("RightUpperArm", "obrot", (42, 0, 0), srodek=(4, 0, -6))
    k.cykl("RightLowerArm", "obrot", (-14, 0, 0), faza=0.1, srodek=(-52, 0, 0))
    k.cykl("LeftUpperArm", "obrot", (9, 0, 0), faza=0.5, srodek=(-10, 0, 2))
    k.cykl("LeftLowerArm", "obrot", (5, 0, 0), czestosc=2, faza=0.3)
    k.cykl("Plaszcz", "obrot", (6, 0, 0), czestosc=2, faza=0.35, srodek=(32, 0, 0))
    k.cykl("Plaszcz", "obrot", (0, 5, 4), faza=0.3)
    return k


def _plamki(p, nazwa, punkty, z, kat=0):
    for i, (x, y) in enumerate(punkty):
        p.blok("%s %d" % (nazwa, i), (x, y, z), (0.12, 0.2, 0.05), "plamka", "matowy", rot=(0, 0, kat), faza=0.0)


def zbuduj():
    p = N.ludzik(ID, "Król", PALETA,
                 {"glowa": "skora", "tulow": "tunika", "pas": "tunika", "ramiona": "tunika", "dlonie": "skora",
                  "nogi": "ponczocha", "stopy": "but"})
    N.twarz(p, oczy="duze", brew=None, usta=None, rumieniec=True, nos=0.34)
    N.broda(p, "broda", dl=0.85, cien="broda_cien")
    N.wasy(p, "broda", podkrecone=True)
    with p.na("Head", od="srodek"):
        w, h, d = p.wymiary("Head")
        z = d / 2
        for zn in (1, -1):
            s = "L" if zn > 0 else "P"
            p.blok("Brew krzak " + s, (zn * 0.36, 0.42, z + 0.06), (0.5, 0.17, 0.14), "broda", "matowy",
                   rot=(0, 0, -zn * 10), faza=0.04)
            p.blok("Wlosy bok " + s, (zn * (w / 2 + 0.05), 0.02, -0.18), (0.14, 0.95, d - 0.25), "broda", "matowy")  # 0.02 za bokiem ucha, inaczej migają
        p.blok("Wlosy tyl", (0, -0.05, -z - 0.07), (w + 0.12, h - 0.15, 0.18), "broda", "matowy", faza=0.05)
        # korona: obręcz, pięć zębów z kulkami, klejnoty z przodu, aksamit w środku
        with p.uklad(pos=(0, h / 2 + 0.02, 0)):
            p.walec("Korona aksamit", (0, 0.22, 0), (1.2, 0.34, 1.2), "tunika", "matowy", segm=8)
            p.walec("Korona obrecz", (0, 0.12, 0), (1.62, 0.3, 1.62), "zloto_k", "metal", segm=8, faza=0.03)
            p.walec("Korona rant", (0, -0.03, 0), (1.7, 0.08, 1.7), "zloto_k_ciemne", "metal", segm=8, faza=0.0)
            for i in range(8):
                with p.uklad(obrot=(0, i * 45, 0)):
                    p.klin("Korona zab %d" % i, (0, 0.42, 0.74), (0.34, 0.36, 0.12), "zloto_k", "metal",
                           rot=(0, 180, 0) if i % 2 else (0, 0, 0), faza=0.0)
                    if i % 2 == 0:
                        p.kula("Korona kulka %d" % i, (0, 0.66, 0.74), (0.16, 0.16, 0.16), "zloto_k", "metal", segm=6)
            p.blok("Korona rubin", (0, 0.13, 0.82), (0.24, 0.24, 0.08), "rubin", "polysk", rot=(0, 0, 45), faza=0.0)
            for zn in (1, -1):
                p.blok("Korona szafir %d" % zn, (zn * 0.42, 0.13, 0.7), (0.16, 0.16, 0.07), "szafir", "polysk",
                       rot=(0, zn * 30, 45), faza=0.0)
            p.kula("Korona krzyz kula", (0, 0.5, 0), (0.24, 0.24, 0.24), "zloto_k", "metal", segm=6)
    # tunika: plisa, złote obszycie, kołnierz z gronostaja z plamkami, peleryna na plecach
    with p.na("UpperTorso", od="srodek"):
        w, h, d = p.wymiary("UpperTorso")
        z = d / 2
        p.blok("Tunika plisa", (0, -0.1, z + 0.03), (0.28, h - 0.2, 0.06), "zloto_k", "matowy", faza=0.0)
        for i, y in enumerate((0.2, -0.15)):
            p.kula("Guzik %d" % i, (0, y, z + 0.08), (0.14, 0.14, 0.08), "zloto_k_ciemne", "metal", segm=6)
        p.blok("Gronostaj kolnierz", (0, h / 2 - 0.08, 0), (w + 0.5, 0.42, d + 0.42), "gronostaj", "matowy", faza=0.12)
        p.blok("Gronostaj przod", (0, h / 2 - 0.32, z + 0.16), (w - 0.2, 0.34, 0.14), "gronostaj", "matowy", faza=0.06)
        _plamki(p, "Plamka przod", ((-0.7, h / 2 - 0.12), (-0.2, h / 2 - 0.3), (0.3, h / 2 - 0.12), (0.78, h / 2 - 0.3)),
                z + 0.24)
        _plamki(p, "Plamka tyl", ((-0.6, h / 2 - 0.1), (0.1, h / 2 - 0.12), (0.7, h / 2 - 0.1)), -z - 0.23)
    # peleryna: od barków do łydek, lekko odstaje od pleców, z gronostajowym brzegiem; wisi na własnej kości pod
    # kołnierzem (układ niżej = środek tułowia, więc w spoczynku stoi tam, gdzie dawniej), żeby w biegu powiewała
    tx, ty, tz = p.staw("UpperTorso")
    sx, sy, sz = p.srodek("UpperTorso")
    gora = (0.0, h / 2 - 0.15, -z - 0.15)
    p.kosc("Plaszcz", "UpperTorso", (tx + sx + gora[0], ty + sy + gora[1], tz + sz + gora[2]), czesc=(w + 0.4, 2.9, 0.2),
           srodek=(0.0, -1.35, -0.05))
    with p.na("Plaszcz", pos=(-gora[0], -gora[1], -gora[2])):
        p.blok("Peleryna", (0, -0.75, -z - 0.2), (w + 0.4, 2.9, 0.14), "peleryna", "matowy", rot=(-5, 0, 0), faza=0.04)
        p.blok("Peleryna podszewka", (0, -0.75, -z - 0.12), (w + 0.3, 2.85, 0.04), "peleryna_cien", "matowy",
               rot=(-5, 0, 0), faza=0.0)
        p.blok("Peleryna brzeg", (0, -2.16, -z - 0.33), (w + 0.5, 0.26, 0.24), "gronostaj", "matowy", rot=(-5, 0, 0),
               faza=0.05)
        _plamki(p, "Plamka peleryny", ((-0.8, -2.15), (0.0, -2.17), (0.8, -2.15)), -z - 0.46, kat=0)
    N.rekawy(p, "tunika", mankiet="gronostaj", dlugie=True)
    N.pas(p, "zloto_k", klamra="rubin")
    N.spodnica(p, "tunika", brzeg="zloto_k", dl=0.72, szer=0.3)
    N.buty(p, "but", jasny="gronostaj", cholewa=0.26)
    N.piesc(p, "Right")
    N.piesc(p, "Left")
    with p.na("LeftHand", od="srodek"):
        # berło wzdłuż osi Z dłoni (przy przedramieniu do przodu stoi pionowo): krótka laska, pierścienie, kula
        p.blok("Berlo", (0, 0, 0.5), (0.18, 0.18, 2.3), "zloto_k", "metal", faza=0.04)
        p.blok("Berlo okucie", (0, 0, -0.62), (0.26, 0.26, 0.2), "zloto_k_ciemne", "metal", faza=0.03)
        for i, zz in enumerate((0.25, 1.35)):
            p.blok("Berlo pierscien %d" % i, (0, 0, zz), (0.28, 0.28, 0.1), "zloto_k_ciemne", "metal", faza=0.02)
        p.kula("Berlo kula", (0, 0, 1.82), (0.6, 0.6, 0.6), "kula_berla", "swiecacy", segm=8)
        p.walec("Berlo korona", (0, 0, 1.55), (0.42, 0.14, 0.42), "zloto_k", "metal", rot=(90, 0, 0), segm=8, faza=0.0)
        p.blok("Berlo blysk", (0.12, 0.14, 1.96), (0.12, 0.12, 0.05), "bialy", "swiecacy", faza=0.0)
    start = N.klipy(p, BAZA, wolna="Right")
    _rzut(p, start)
    _bieg(p, start)
    p.ustaw_poze_renderu("rzut", ZDARZENIA["puszczenie"] - 12)
    return [p]


SLABOSCI = N.SLABOSCI + [
    "Klucz nie jest częścią rigu: scenka bramy (swiat/brama_klodka) trzyma go przy prawej dłoni od klatki „chwyt” "
    "do „puszczenie” klipu rzutu — w filmie z Blendera dłoń jest pusta.",
    "Peleryna i tunika są sztywne: przy pochyleniu w rzucie peleryna odchyla się razem z tułowiem.",
    "Krok w rzucie to przesunięcie bioder (LowerTorso) — stopy nie są przypięte do ziemi (bez IK), więc lewa stopa "
    "lekko się ślizga przy lądowaniu kroku.",
]
