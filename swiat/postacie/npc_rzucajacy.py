# -*- coding: utf-8 -*-
"""RZUCAJĄCY POMIDORAMI — NPC przy stanowisku Pancerza na placu treningowym Training Center (D-109, 29.11.2026).

Sesja główna Karola i Pawła 29.11.2026: „gość, który rzuca” (dotąd manekin z klocków ze skryptu stanowisk AFK) ma być
prawdziwą postacią NPC. Własny projekt: krępy straganiarz-warzywniak z sumiastym rudym wąsem i bokobrodami, zielona
chusta zawiązana na głowie (czerwień i biel ma karczmarz), koszula w kolorze musztardy z podwiniętymi rękawami, zielony
fartuch z kieszenią, brązowe spodnie i buty; w prawej dłoni pomidor (kosz z pomidorami stoi obok — część stanowiska).

    python -B swiat/postacie/przebuduj.py npc_rzucajacy --bez-filmow

Klipy: spoczynek, powitanie (macha lewą ręką), gest (podrzuca pomidor i łapie), akcja (jeden rzut prawą ręką
z zamachem — w grze 0,6 s, wołany przez src/client/TreningAFKClient.client.luau przy każdym powtórzeniu Pancerza).
Status: propozycja (własny projekt, nie kanon). Ciało i klipy wspólne: npc_wspolne.py.
"""
from swiat.postacie import npc_wspolne as N

ID = "npc_rzucajacy"
PALETA = {"wasy": "B8542A", "chusta": "3F8F4A", "chusta_cien": "2E6B37", "koszula": "D9A53A", "koszula_cien": "B8862A",
          "fartuch": "4E9A5A", "fartuch_cien": "3A7A45", "spodnie": "6B4A34", "but": "3A2A20", "pomidor": "D6402E",
          "szypulka": "3F8A3A"}
BAZA = {"RightUpperArm": (-10, 0, -10), "RightLowerArm": (-34, 0, 0), "RightHand": (0, 0, 0),
        "LeftUpperArm": (4, 0, 10), "LeftLowerArm": (-10, 0, 0)}


def _gest(p, start):
    """Podrzuca pomidor prawą ręką i łapie go (dwa razy)."""
    k = p.klip("gest", 54, petla=False)
    k.poza(0, start)
    dol = {"RightUpperArm": (-30, 0, -8), "RightLowerArm": (-60, 0, 0), "Head": (6, 0, 0)}
    gora = {"RightUpperArm": (-52, 0, -8), "RightLowerArm": (-30, 0, 0), "Head": (-12, 0, 0), "UpperTorso": (-2, 0, 0)}
    k.poza(8, dol)
    k.poza(16, gora)
    k.poza(26, dol)
    k.poza(34, gora)
    k.poza(44, dol)
    k.poza(54, start)


def _akcja(p, start):
    """Jeden rzut prawą ręką: zamach w tył ze skrętem tułowia, wyrzut przed siebie, powrót (18 klatek; czas w grze
    ustawia swiat/npc_gra — trenerzy.akcja_s)."""
    k = p.klip("akcja", 18, petla=False)
    k.poza(0, start)
    k.poza(5, {"RightUpperArm": (46, 0, -20), "RightLowerArm": (-70, 0, 0), "UpperTorso": (-3, -16, 0), "Head": (0, 12, 0),
               "LeftUpperArm": (-30, 0, 18)})
    k.poza(9, {"RightUpperArm": (-100, 0, -4), "RightLowerArm": (-8, 0, 0), "UpperTorso": (8, 14, 0), "Head": (2, -8, 0),
               "LeftUpperArm": (14, 0, 12)}, wyg="liniowo")
    k.poza(12, {"RightUpperArm": (-76, 0, 4), "RightLowerArm": (-16, 0, 0), "UpperTorso": (6, 9, 0), "Head": (2, -5, 0)})
    k.poza(18, start)


def zbuduj():
    p = N.ludzik(ID, "Rzucający pomidorami", PALETA,
                 {"glowa": "skora", "tulow": "koszula", "pas": "spodnie", "ramiona": "koszula", "dlonie": "skora",
                  "LeftUpperLeg": "spodnie", "RightUpperLeg": "spodnie", "LeftLowerLeg": "spodnie",
                  "RightLowerLeg": "spodnie", "stopy": "but"})
    N.twarz(p, oczy="duze", brew="wasy", brew_kat=6, usta="usmiech", nos=0.36)
    N.wasy(p, "wasy")
    with p.na("Head", od="srodek"):
        w, h, d = p.wymiary("Head")
        z = d / 2
        # chusta zawiązana na głowie (węzeł i dwa końce z tyłu)
        p.blok("Chusta", (0, h / 2 + 0.08, -0.02), (w + 0.12, 0.34, d + 0.1), "chusta", "matowy", faza=0.08)
        p.blok("Chusta opaska", (0, h / 2 - 0.12, 0), (w + 0.16, 0.16, d + 0.14), "chusta_cien", "matowy", faza=0.02)
        p.blok("Chusta wezel", (0, h / 2 - 0.05, -z - 0.14), (0.32, 0.3, 0.2), "chusta_cien", "matowy", faza=0.06)
        for zn in (1, -1):
            p.blok("Chusta koniec %d" % zn, (zn * 0.16, h / 2 - 0.4, -z - 0.22), (0.2, 0.5, 0.08), "chusta", "matowy",
                   rot=(12, 0, zn * 16), faza=0.03)
            # bokobrody
            p.blok("Bokobrod %d" % zn, (zn * (w / 2 + 0.02), -0.12, 0.3), (0.08, 0.36, 0.28), "wasy", "matowy", faza=0.02)
    with p.na("UpperTorso", od="srodek"):
        w, h, d = p.wymiary("UpperTorso")
        z = d / 2
        p.blok("Kolnierz", (0, h / 2 - 0.12, z - 0.05), (1.3, 0.24, 0.2), "koszula_cien", "matowy", faza=0.03)
    N.fartuch(p, "fartuch", cien="fartuch_cien", szelki="fartuch_cien", kieszen=True, dol=1.2)
    for s in ("Left", "Right"):
        with p.na(s + "LowerArm", od="srodek"):
            w, h, d = p.wymiary(s + "LowerArm")
            # podwinięte rękawy: mankiet przy łokciu, niżej goła skóra
            p.blok("Rekaw podwiniety", (0, h / 2 - 0.15, 0), (w + 0.14, 0.3, d + 0.14), "koszula_cien", "matowy", faza=0.04)
            p.blok("Przedramie", (0, -0.15, 0), (w + 0.02, h - 0.4, d + 0.02), "skora", faza=0.08)
    N.buty(p, "but", cholewa=0.25)
    N.pas(p, "but", klamra="zloto")
    with p.na("RightHand", od="srodek"):
        p.kula("Pomidor", (0, -0.2, 0.18), (0.62, 0.56, 0.62), "pomidor", "polysk")
        p.blok("Szypulka", (0, 0.1, 0.18), (0.22, 0.08, 0.22), "szypulka", "matowy", rot=(0, 45, 0), faza=0.0)
    _akcja(p, N.klipy(p, BAZA, wolna="Left", gest=_gest))
    p.ustaw_poze_renderu("akcja", 5)
    return [p]


SLABOSCI = N.SLABOSCI + [
    "Pomidor jest bryłą dłoni — w locie widać pomidor z gry (część stanowiska), a w dłoni od razu następny.",
]
