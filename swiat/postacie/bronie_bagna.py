# -*- coding: utf-8 -*-
"""BRONIE SETÓW BAGNA — 12 broni (po 4 na klasę: sety 1–3 zwykłe i set epicki), modele 3D według ikon z UI.
Status: propozycja (nazwy z notatki sejfu i zlecenia Pawła, ZLECENIE.md 2.12.2026; Karol 3.12.2026: „modelujemy
wszystko to co Paweł wypushował — wedle ikon UI”).

Wzór wyglądu: zwykłe — ikony z 29.11 (assets/processed/ZestawyIkony/Bron_Bagno{1,2,3}_<Klasa>.png, arkusz
bagno_6_bronie_29-11.jpg), epickie — arkusz 2.12 bagno_5_bronie.jpg, kolumna 4 (ikony wycięte do
Bron_BagnoEpicki_<Klasa>.png, bez podpisów modelu). Ikony z 29.11 kolumny 4 (Szabla Węgorza, Ościany Łuk, Kostur
Topieli) nie są budowane — epickie Bagna to bronie z 2.12 (pasują do epików z potworów: Kłodokłap, Rechotek,
Bulgotnik). Wspólna część (akcesorium, ekwipunek.json, plansze, lista do gry): bronie_setow.py.

    python -B swiat/postacie/bronie_bagna.py                 # lista: chwyt, rodzaj, bryły, wymiary
    python -B swiat/postacie/bronie_bagna.py --ruch          # broń vs ciało kota i ziemia, klatka po klatce
    python -B swiat/postacie/przebuduj.py bronie_bagna --bez-filmow   # GLB/FBX, ikony, plansze, ekwipunek.json
    python -B swiat/postacie/bronie_bagna.py --ekwipunek     # ekwipunek.json od nowa (bez Blendera)
"""
import math
import os
import sys
import types

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if __package__ in (None, ""):
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_setow as BS  # noqa: E402
from swiat.postacie.bronie_klas import _galaz, _grot, _kierunek, _pret  # noqa: E402

ID = "bronie_bagna"
KRAINA = "bagno"
FILMY = []
EKSPORT_MODELI = False             # koty z bronią: tylko plansze; eksport (GLB/FBX) mają same bronie (przedmioty/)
KOREKTY_CHWYTU = BS.KOREKTY_CHWYTU

# (id, nazwa, klasa, chwyt, rodzaj, klucz ikony z UI, rzadkość, set) — kolejność kolumn arkuszy Pawła
BRONIE = [
    ("bagno_miecz_z_wiosla", "Miecz z Wiosła", "wojownik", "miecz", "miecz", "Bron_Bagno1_Wojownik", "zwykly",
     "Flisak"),
    ("bagno_miecz_z_huby", "Miecz z Huby", "wojownik", "miecz", "miecz", "Bron_Bagno2_Wojownik", "zwykly",
     "Rycerz Muchomor"),
    ("bagno_komarza_szpada", "Komarza Szpada", "wojownik", "miecz", "dzida", "Bron_Bagno3_Wojownik", "zwykly",
     "Komarnik"),
    ("bagno_zebata_szabla", "Zębata Szabla Kłodokłapa", "wojownik", "miecz", "szabla", "Bron_BagnoEpicki_Wojownik",
     "epicki", "Pancerz Kłodokłapa"),
    ("bagno_proca_z_drewna", "Proca z Wyrzuconego Drewna", "zwiadowca", "proca", "proca", "Bron_Bagno1_Zwiadowca",
     "zwykly", "Szperacz"),
    ("bagno_trzcinowy_luk", "Trzcinowy Łuk", "zwiadowca", "luk", "luk", "Bron_Bagno2_Zwiadowca", "zwykly",
     "Trzcinowy Włóczęga"),
    ("bagno_luk_wazki", "Łuk Ważki", "zwiadowca", "luk", "luk", "Bron_Bagno3_Zwiadowca", "zwykly", "Łowca Ważek"),
    ("bagno_luk_rechotka", "Łuk Rechotka", "zwiadowca", "luk", "luk", "Bron_BagnoEpicki_Zwiadowca", "epicki",
     "Strój Rechotka"),
    ("bagno_wedka_czarodzieja", "Wędka Czarodzieja", "mag", "drzewce", "wedka", "Bron_Bagno1_Mag", "zwykly",
     "Czarodziej Wędkarz"),
    ("bagno_kostur_zarodnikow", "Kostur Zarodników", "mag", "drzewce", "kostur", "Bron_Bagno2_Mag", "zwykly",
     "Zarodnikarz"),
    ("bagno_kostur_swietlikow", "Kostur z Siatką na Świetliki", "mag", "drzewce", "kostur", "Bron_Bagno3_Mag",
     "zwykly", "Świetlikarz"),
    ("bagno_kostur_bulgotnika", "Kostur Bulgotnika", "mag", "drzewce", "kostur", "Bron_BagnoEpicki_Mag", "epicki",
     "Szaty Bulgotnika"),
]

PALETA = {
    # drewno i kora
    "drewno": "A0703F", "drewno_jasne": "C38D52", "drewno_ciemne": "6B4422", "sloj": "7A5030",
    "kora": "7A5A32", "kora_ciemna": "4E3A1E", "drewno_szare": "B4A48A", "sloj_szary": "857560",
    "wyblakle": "DDD5C6", "wyblakle_cien": "AFA493", "wyblakle_sloj": "8F8676",
    # wiosło
    "sznur": "3F63CC", "sznur_ciemny": "27449A",
    # huba i mech
    "huba": "8E5A3C", "huba_brzeg": "D9B48A", "huba_ciemna": "5E3A24", "mech": "6E9B3A", "mech_ciemny": "4C7428",
    # szpada
    "stal": "C2CAD6", "stal_jasna": "EEF2F8", "stal_cien": "8D97A8", "skora": "6E4426", "skora_ciemna": "45291A",
    "wiklina": "B07A3E", "wiklina_jasna": "CF9D5E", "wiklina_ciemna": "7A5026", "siatka": "ECEDEA",
    "siatka_cien": "8E959C",
    # kłodokłap
    "klody": "5A3A22", "klody_jasne": "7E5634", "klody_ciemne": "3A2414", "zab": "F2E9D2",
    "luska": "4E8A3A", "luska_jasna": "7DB34F", "luska_ciemna": "2F5E24", "oko": "E8D44A", "zrenica": "1A1A14",
    # proca i łuki
    "sznur_zielony": "3E9A4A", "sznur_zielony_ciemny": "276E33", "siatka_zielona": "4DBA5A",
    "trzcina": "7E9A3E", "trzcina_ciemna": "566E26", "trzcina_jasna": "A6BE5E", "sznurek": "A8784A",
    "sznurek_ciemny": "7A5232", "cieciwa_braz": "C8A878", "lisc": "5E8E2E", "lisc_jasny": "86B44A",
    "muchomor": "D8352A", "muchomor_kropka": "F6F2EA", "trzon": "EEE6D6",
    "wazka": "2BA89A", "wazka_ciemna": "1C7468", "wazka_jasna": "5CCDBD", "skrzydlo": "A8E6D8",
    "skrzydlo_zylka": "3E9C8E",
    "zaba": "62AA3C", "zaba_ciemna": "3E7A28", "zaba_brzuch": "C9DE7A", "jezyk": "E98AA5", "jezyk_ciemny": "C9637F",
    # wędka
    "wedzisko": "B07842", "wedzisko_ciemne": "7A4E26", "rekojesc": "8A3B22", "rekojesc_jasna": "B05A35",
    "kolowrotek": "C9A35A", "kolowrotek_ciemny": "8E6E30", "zylka": "E8E8E8", "splawik_czerwony": "E0412F",
    "splawik_bialy": "F7F4EC", "czarny": "2A2420",
    # zarodniki
    "kora_szara": "8E7458", "kora_szara_ciemna": "604C38", "grzyb_nieb": "3F8FE0", "grzyb_nieb_ciemny": "2A63B0",
    "grzyb_kropka": "A8DAFF", "blaszki": "C6E6F7", "trzon_nieb": "E2F2FA",
    # świetliki
    "obrecz": "8A5A2C", "owijka": "5E3E24", "owijka_jasna": "8A6440", "swietlik": "FFE04A", "swietlik_glowa": "3A3226",
    "swietlik_skrzydlo": "E8F0F4",
    # bulgotnik
    "kostur_ciemny": "5E3C22", "kostur_jasny": "93653A", "zloto": "E8B93A", "zloto_ciemne": "B98A22",
    "zloto_jasne": "F8DD7A", "eliksir": "5BC255", "eliksir_jasny": "A6E89A", "szklo": "CDEFE6", "szklo_jasne": "F2FFFB",
    "korek": "B98A55", "korek_ciemny": "8A6238",
}


def _ja():
    """Ten moduł jako przestrzeń nazw dla bronie_setow (przebuduj.py ładuje go bez wpisu w sys.modules)."""
    return types.SimpleNamespace(**globals())


def _akc(id_):
    return BS.akc(_ja(), id_)


def _wzdluz(a, nazwa, p0, p1, szer, glab, kolor, mat="matowy", zapas=0.02, faza=0.0):
    """Płaski blok (szer w X po obrocie, glab w Z) od p0 do p1 w płaszczyźnie XY."""
    _pret(a, nazwa, p0, p1, szer, kolor, mat, ksztalt="blok", glab=glab, zapas=zapas, faza=faza)


def _obrot_z(d):
    """Kąt obrotu wokół Z (stopnie), który kładzie lokalne +Y wzdłuż kierunku d=(dx, dy) w płaszczyźnie XY."""
    return -math.degrees(math.atan2(d[0], d[1]))


# --------------------------------------------------------------------------- WOJOWNIK 1. Miecz z Wiosła
def miecz_z_wiosla():
    """Wiosło jako miecz: szerokie płaskie pióro z zaokrąglonym końcem i żeberkiem pośrodku (jasne drewno, słoje,
    pęknięcie), krótka szyjka, drewniany jelec, rączka owinięta niebieskim sznurem z luźnym końcem, okrągła gałka."""
    a = _akc("bagno_miecz_z_wiosla")
    a.kula("Galka", (0, -0.44, 0), (0.22, 0.17, 0.22), "drewno_ciemne", "matowy", segm=12)
    a.stozek("Galka szyjka", (0, -0.36, 0), (0.2, 0.08, 0.2), "drewno_ciemne", "matowy", gora=0.75, segm=12,
             faza=0.0)
    a.walec("Raczka", (0, -0.08, 0), (0.15, 0.62, 0.15), "drewno", "matowy", segm=12, faza=0.02)
    for i, (y, kat) in enumerate(((-0.29, 12), (-0.2, -12), (-0.11, 12), (-0.02, -12), (0.07, 12))):
        a.walec("Sznur %d" % i, (0, y, 0), (0.19, 0.05, 0.19), "sznur" if i % 2 else "sznur_ciemny", "matowy",
                rot=(0, 0, kat), segm=12, faza=0.01)
    _pret(a, "Sznur koniec 0", (0.08, -0.25, 0.07), (0.16, -0.46, 0.09), 0.045, "sznur", segm=8, staw=True)
    _pret(a, "Sznur koniec 1", (0.16, -0.46, 0.09), (0.11, -0.58, 0.08), 0.04, "sznur", segm=8, staw=True)
    _pret(a, "Sznur koniec 2", (0.11, -0.58, 0.08), (0.04, -0.55, 0.07), 0.035, "sznur", segm=8)
    a.blok("Jelec", (0, 0.27, 0), (0.56, 0.11, 0.18), "drewno_ciemne", "matowy", faza=0.045)
    for zn in (1, -1):
        a.walec("Jelec koniec", (zn * 0.28, 0.27, 0), (0.12, 0.13, 0.19), "drewno_ciemne", "matowy", segm=10,
                faza=0.02)
    a.walec("Szyjka", (0, 0.5, 0), (0.16, 0.36, 0.13), "drewno", "matowy", segm=12, faza=0.0)
    _grot(a, "Przejscie", (0, 0.86, 0), 0.44, 0.33, 0.09, "drewno_jasne", "matowy", w_dol=True)
    a.blok("Pioro", (0, 1.35, 0), (0.44, 1.0, 0.09), "drewno_jasne", "matowy", faza=0.04)
    a.walec("Pioro czubek", (0, 1.85, 0), (0.44, 0.09, 0.44), "drewno_jasne", "matowy", rot=(90, 0, 0), segm=16,
            faza=0.03)
    for zn in (1, -1):                                                 # żeberko, słoje i pęknięcie na obu płazach
        s = "p" if zn > 0 else "t"
        a.walec("Zeberko " + s, (0, 1.2, zn * 0.04), (0.08, 0.86, 0.06), "drewno", "matowy", segm=10, faza=0.0)
        a.kula("Zeberko koniec " + s, (0, 1.63, zn * 0.04), (0.08, 0.14, 0.06), "drewno", "matowy", segm=8)
        for i, (x, y, dl) in enumerate(((-0.13, 1.3, 0.74), (0.12, 1.24, 0.62), (-0.07, 1.62, 0.3))):
            a.blok("Sloj %d%s" % (i, s), (x, y, zn * 0.047), (0.022, dl, 0.02), "sloj", "matowy", faza=0.0)
        a.blok("Pekniecie " + s, (0.14, 1.72, zn * 0.047), (0.026, 0.2, 0.02), "drewno_ciemne", "matowy",
               rot=(0, 0, 28), faza=0.0)
        a.blok("Pekniecie odnoga " + s, (0.1, 1.6, zn * 0.047), (0.022, 0.1, 0.02), "drewno_ciemne", "matowy",
               rot=(0, 0, -20), faza=0.0)
    return a


# --------------------------------------------------------------------------- WOJOWNIK 2. Miecz z Huby
def miecz_z_huby():
    """Klinga z wyblakłego szarego drewna ze szpicem, na obu krawędziach półki brązowych hub z jasnym brzegiem
    i ciemnym pierścieniem; omszały pierścień zamiast jelca, rączka z kory z mchem i uciętym sękiem."""
    a = _akc("bagno_miecz_z_huby")
    a.walec("Raczka", (0, -0.1, 0), (0.17, 0.7, 0.17), "kora", "matowy", segm=10, faza=0.01)
    a.kula("Galka", (0.0, -0.47, 0), (0.22, 0.16, 0.22), "kora_ciemna", "matowy", segm=10)
    _pret(a, "Sek", (0.05, -0.22, 0.0), (0.16, -0.29, 0.0), 0.075, "kora", segm=8)
    a.walec("Sek ciecie", (0.165, -0.293, 0), (0.055, 0.02, 0.055), "drewno_jasne", "matowy", rot=(0, 0, 57), segm=8,
            faza=0.0)
    for i, p in enumerate(((0.06, -0.32, 0.06), (-0.06, 0.02, 0.065), (0.05, 0.12, -0.06), (-0.07, -0.22, -0.05))):
        a.kula("Mech raczki %d" % i, p, (0.12, 0.15, 0.08), "mech" if i % 2 else "mech_ciemny", "matowy", segm=8)
    a.walec("Mech", (0, 0.3, 0), (0.38, 0.16, 0.27), "mech", "matowy", segm=12, faza=0.03)
    for i in range(7):                                                 # kępki mchu na pierścieniu
        f = math.radians(i * 360 / 7 + 10)
        a.kula("Mech kepka %d" % i, (0.17 * math.cos(f), 0.33 + 0.02 * (i % 2), 0.12 * math.sin(f)),
               (0.13, 0.11, 0.11), "mech_ciemny" if i % 2 else "mech", "matowy", segm=8)
    for i, (x, dl) in enumerate(((-0.13, 0.12), (0.03, 0.08), (0.14, 0.15))):
        a.walec("Mech kapie %d" % i, (x, 0.22 - dl / 2, 0.1), (0.05, dl, 0.045), "mech", "matowy", segm=6, faza=0.0)
    a.blok("Klinga", (0, 0.95, 0), (0.34, 1.2, 0.13), "drewno_szare", "matowy", faza=0.05)
    _grot(a, "Sztych", (0, 1.55, 0), 0.34, 0.42, 0.13, "drewno_szare", "matowy")
    for zn in (1, -1):
        for i, (x, y, dl) in enumerate(((-0.08, 1.0, 0.9), (0.06, 1.1, 0.7), (0.0, 0.66, 0.36))):
            a.blok("Sloj %d%s" % (i, "p" if zn > 0 else "t"), (x, y, zn * 0.066), (0.02, dl, 0.02), "sloj_szary",
                   "matowy", faza=0.0)
    for i, (y, zn, w) in enumerate(((0.6, -1, 0.34), (0.8, 1, 0.32), (1.03, -1, 0.36), (1.24, 1, 0.3),
                                    (1.44, -1, 0.26), (1.02, 1, 0.22), (1.36, 0, 0.2))):
        x = zn * (0.17 + w * 0.22)
        z = 0.08 if zn == 0 else 0.0                                     # ostatnia huba na płazie
        a.kula("Huba brzeg %d" % i, (x, y - 0.03, z), (w + 0.04, 0.06, 0.3 if zn else 0.18), "huba_brzeg", "matowy",
               rot=(0, 0, -zn * 12), segm=12)
        a.kula("Huba %d" % i, (x, y, z), (w, 0.1, 0.26 if zn else 0.16), "huba", "matowy", rot=(0, 0, -zn * 12),
               segm=12)
        a.kula("Huba pierscien %d" % i, (x + zn * 0.02, y + 0.035, z), (w * 0.6, 0.04, 0.16 if zn else 0.1),
               "huba_ciemna", "matowy", rot=(0, 0, -zn * 12), segm=10)
    return a


# --------------------------------------------------------------------------- WOJOWNIK 3. Komarza Szpada
def komarza_szpada():
    """Szpada jak żądło komara: długa cienka stalowa igła, kosz z wikliny w kratkę (kopuła nad pięścią, otwarta ku
    rękojeści — jak kosz rapiera), z brzegu kosza do gałki zwisa biała siatka po stronie kabłąka (+X), skórzana
    rączka, mała stalowa gałka. Rodzaj „dzida” — szpadą się kłuje."""
    a = _akc("bagno_komarza_szpada")
    a.kula("Galka", (0, -0.41, 0), (0.15, 0.14, 0.15), "stal", "metal", segm=12)
    a.walec("Raczka", (0, -0.13, 0), (0.12, 0.46, 0.12), "skora", "matowy", segm=12, faza=0.02)
    for i, y in enumerate((-0.28, -0.18, -0.08, 0.02)):
        a.walec("Owijka %d" % i, (0, y, 0), (0.135, 0.035, 0.135), "skora_ciemna", "matowy", rot=(0, 0, 10), segm=12,
                faza=0.0)
    # kosz: listwy w kratkę od wąskiej kopuły przy klindze (y 0,42) rozchylone w dół do brzegu (y ok. 0,12)
    n = 12
    for i in range(n):
        with a.uklad(pos=(0, 0.42, 0), obrot=(0, i * 360.0 / n, 0)):
            a.blok("Kosz %d" % i, (0, -0.16, 0.2), (0.13, 0.36, 0.035), "wiklina" if i % 2 else "wiklina_jasna",
                   "matowy", rot=(-40, 0, 0), faza=0.012)
            for j, (yy, zz) in enumerate(((-0.06, 0.15), (-0.16, 0.235), (-0.26, 0.315))):
                a.blok("Kosz splot %d%d" % (i, j), (0, yy, zz + 0.01), (0.135 + 0.025 * j, 0.03, 0.04),
                       "wiklina_ciemna" if (i + j) % 2 else "wiklina_jasna", "matowy", rot=(-40, 0, 0), faza=0.0)
    a.kula("Kosz kopula", (0, 0.42, 0), (0.3, 0.13, 0.3), "wiklina_jasna", "matowy", segm=12)
    r, yb = 0.34, 0.12
    for k in range(16):                                                 # brzeg kosza: obręcz z odcinków
        f0, f1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        _pret(a, "Brzeg %d" % k, (r * math.cos(f0), yb, r * math.sin(f0)), (r * math.cos(f1), yb, r * math.sin(f1)),
              0.04, "wiklina_ciemna", segm=6, zapas=0.01)
    # siatka po stronie kabłąka (+X): białe pasy od brzegu kosza do gałki i szara kratka na nich
    katy = (-70, -35, 0, 35, 70)
    for i, kat in enumerate(katy):
        f = math.radians(kat)
        g = (r * 0.95 * math.cos(f), yb - 0.01, r * 0.95 * math.sin(f))
        d = (0.06 * math.cos(f), -0.37, 0.06 * math.sin(f))
        _pret(a, "Siatka %d" % i, g, d, 0.14, "siatka", ksztalt="blok", glab=0.025, zapas=0.0)
    for j, t in enumerate((0.3, 0.6)):
        pkt = []
        for kat in range(-80, 81, 20):
            f = math.radians(kat)
            rr = r * 0.95 + (0.06 - r * 0.95) * t + 0.015
            pkt.append((rr * math.cos(f), yb - 0.01 + (-0.37 - yb + 0.01) * t, rr * math.sin(f)))
        for k in range(len(pkt) - 1):
            _pret(a, "Oczko krag %d%d" % (j, k), pkt[k], pkt[k + 1], 0.02, "siatka_cien", segm=6)
    for i, kat in enumerate((-52, -17, 17, 52)):
        f = math.radians(kat)
        _pret(a, "Oczko pion %d" % i, (r * 0.97 * math.cos(f), yb - 0.01, r * 0.97 * math.sin(f)),
              (0.075 * math.cos(f), -0.37, 0.075 * math.sin(f)), 0.02, "siatka_cien", segm=6)
    a.walec("Nasada", (0, 0.5, 0), (0.1, 0.08, 0.1), "stal_cien", "metal", segm=10, faza=0.0)
    a.walec("Klinga", (0, 1.28, 0), (0.07, 1.54, 0.07), "stal", "metal", segm=10, faza=0.0)
    a.walec("Klinga grzbiet", (0, 1.2, 0.02), (0.03, 1.28, 0.03), "stal_jasna", "metal", segm=6, faza=0.0)
    a.stozek("Igla", (0, 2.18, 0), (0.07, 0.26, 0.07), "stal", "metal", gora=0.0, segm=10, faza=0.0)
    return a


# --------------------------------------------------------------------------- WOJOWNIK 4. Zębata Szabla Kłodokłapa
def zebata_szabla():
    """Szabla z kłody kłodokłapa: zakrzywiona ciemnobrązowa klinga z kory (nieregularne grzbiety, sęki, postrzępiony
    grzbiet), rząd białych zębów na ostrzu (+X), zielony łuskowaty kabłąk i jelec z okiem krokodyla, ciemna rączka
    z zielonymi pierścieniami (przedmiot epicki)."""
    a = _akc("bagno_zebata_szabla")
    a.walec("Raczka", (0, -0.1, 0), (0.15, 0.6, 0.15), "klody_ciemne", "matowy", segm=12, faza=0.02)
    for i, y in enumerate((-0.28, -0.12, 0.04)):
        a.walec("Pierscien %d" % i, (0, y, 0), (0.17, 0.045, 0.17), "luska_ciemna", "matowy", segm=12, faza=0.01)
    a.kula("Galka", (0, -0.42, 0), (0.18, 0.16, 0.18), "luska", "matowy", segm=12)
    a.blok("Jelec", (0.04, 0.26, 0), (0.5, 0.12, 0.19), "luska", "matowy", rot=(0, 0, -6), faza=0.045)
    _galaz(a, "Kablak", [(0.26, 0.24, 0.0), (0.31, 0.06, 0.0), (0.28, -0.16, 0.0), (0.17, -0.34, 0.0),
                         (0.03, -0.43, 0.0)], 0.105, 0.085, "luska", segm=10)
    for i, p in enumerate(((0.315, 0.12), (0.31, -0.04), (0.28, -0.18), (0.21, -0.3), (0.11, -0.39),
                           (-0.12, 0.27), (0.16, 0.29), (0.02, 0.28))):
        for zn in (1, -1):
            a.kula("Luska %d%s" % (i, "p" if zn > 0 else "t"), (p[0], p[1], zn * 0.05), (0.075, 0.075, 0.05),
                   "luska_jasna", "matowy", segm=8)
    a.kula("Oko", (-0.17, 0.3, 0.07), (0.11, 0.1, 0.08), "oko", "polysk", segm=10)
    a.blok("Zrenica", (-0.17, 0.3, 0.11), (0.025, 0.075, 0.02), "zrenica", "polysk", faza=0.0)
    a.kula("Oko tyl", (-0.17, 0.3, -0.07), (0.11, 0.1, 0.08), "oko", "polysk", segm=10)
    # klinga: łuk z czterech płaskich odcinków (koniec odchyla się ku grzbietowi, −X), szpic
    pkt = [(0.0, 0.3, 0.0), (0.03, 0.7, 0.0), (0.03, 1.1, 0.0), (-0.03, 1.46, 0.0), (-0.14, 1.76, 0.0)]
    szer = (0.36, 0.4, 0.38, 0.32)
    for i in range(4):
        _wzdluz(a, "Klinga %d" % i, pkt[i], pkt[i + 1], szer[i], 0.09, "klody", zapas=0.03, faza=0.03)
        d = (pkt[i + 1][0] - pkt[i][0], pkt[i + 1][1] - pkt[i][1])
        dl = math.hypot(*d)
        nx, ny = -d[1] / dl, d[0] / dl                                 # ku grzbietowi (−X): grubsza część klingi
        q0 = (pkt[i][0] + nx * szer[i] * 0.18, pkt[i][1] + ny * szer[i] * 0.18, 0.0)
        q1 = (pkt[i + 1][0] + nx * szer[i] * 0.18, pkt[i + 1][1] + ny * szer[i] * 0.18, 0.0)
        _wzdluz(a, "Grzbiet %d" % i, q0, q1, szer[i] * 0.55, 0.13, "klody", zapas=0.02, faza=0.035)
    kat = _obrot_z((pkt[4][0] - pkt[3][0], pkt[4][1] - pkt[3][1]))
    with a.uklad(pos=pkt[4], obrot=(0, 0, kat)):
        _grot(a, "Sztych", (0, -0.02, 0), 0.3, 0.34, 0.11, "klody", "matowy")
    # kora: nieregularne grzbiety (krótkie, różne szerokości, lekko skośne) na obu płazach
    grzbiety = ((0, -0.07, 0.15, 0.85, 0.05), (0, 0.08, 0.05, 0.6, 0.035), (1, -0.1, 0.1, 0.9, 0.045),
                (1, 0.05, 0.3, 0.8, 0.04), (2, -0.06, 0.0, 0.7, 0.05), (2, 0.1, 0.35, 0.95, 0.03),
                (3, -0.04, 0.1, 0.8, 0.04), (3, 0.08, 0.2, 0.6, 0.03))
    for j, (i, dx, t0, t1, gr) in enumerate(grzbiety):
        d = (pkt[i + 1][0] - pkt[i][0], pkt[i + 1][1] - pkt[i][1])
        for zn in (1, -1):
            p0 = (pkt[i][0] + d[0] * t0 + dx, pkt[i][1] + d[1] * t0, zn * (0.07 if dx < 0 else 0.05))
            p1 = (pkt[i][0] + d[0] * t1 + dx * 0.8, pkt[i][1] + d[1] * t1, zn * (0.07 if dx < 0 else 0.05))
            _wzdluz(a, "Kora %d%s" % (j, "p" if zn > 0 else "t"), p0, p1, gr, 0.025,
                    "klody_jasne" if j % 3 else "klody_ciemne", zapas=0.0, faza=0.008)
    for i, (x, y, s) in enumerate(((-0.06, 0.55, 0.11), (0.05, 1.25, 0.09))):          # sęki na płazach
        for zn in (1, -1):
            a.kula("Sek %d%s" % (i, "p" if zn > 0 else "t"), (x, y, zn * 0.055), (s, s * 1.3, 0.06), "klody_jasne",
                   "matowy", segm=10)
            a.kula("Sek srodek %d%s" % (i, "p" if zn > 0 else "t"), (x, y, zn * 0.07), (s * 0.45, s * 0.6, 0.03),
                   "klody_ciemne", "matowy", segm=8)
    # postrzępiony grzbiet (−X): odłupane drzazgi kory skierowane ku końcowi
    for i, (t, h) in enumerate(((0.5, 0.12), (1.2, 0.1), (1.7, 0.14), (2.5, 0.11), (3.2, 0.09))):
        k = int(t)
        u = t - k
        d = (pkt[k + 1][0] - pkt[k][0], pkt[k + 1][1] - pkt[k][1])
        dl = math.hypot(*d)
        nx, ny = -d[1] / dl, d[0] / dl                                 # normalna ku −X (grzbiet)
        sx = pkt[k][0] + d[0] * u + nx * szer[k] / 2
        sy = pkt[k][1] + d[1] * u + ny * szer[k] / 2
        with a.uklad(pos=(sx, sy, 0), obrot=(0, 0, _obrot_z((nx * 0.5 + d[0] / dl, ny * 0.5 + d[1] / dl)))):
            _grot(a, "Drzazga %d" % i, (0, -0.02, 0), 0.09, h, 0.08, "klody_ciemne", "matowy")
    # zęby na ostrzu (+X): po trzy na odcinek, szpicem na zewnątrz łuku, na przemian dłuższe i krótsze
    n = 0
    for i in range(4):
        d = (pkt[i + 1][0] - pkt[i][0], pkt[i + 1][1] - pkt[i][1])
        dl = math.hypot(*d)
        nx, ny = d[1] / dl, -d[0] / dl                                  # normalna ku +X (ostrze)
        for t in ((0.2, 0.55, 0.88) if i < 3 else (0.25, 0.65)):
            sx = pkt[i][0] + d[0] * t + nx * szer[i] / 2
            sy = pkt[i][1] + d[1] * t + ny * szer[i] / 2
            h = 0.16 if n % 2 == 0 else 0.11
            with a.uklad(pos=(sx - nx * 0.015, sy - ny * 0.015, 0), obrot=(0, 0, _obrot_z((nx, ny)) - 12)):
                _grot(a, "Zab %d" % n, (0, 0, 0), 0.09, h, 0.065, "zab", "polysk")
            n += 1
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 1. Proca z Wyrzuconego Drewna
def proca_z_drewna():
    """Proca z wybielonej wodą gałęzi: gruby sękaty uchwyt z odrostem, wygięte ramiona rozwidlenia z jasnymi
    końcami, zielony sznur owinięty na końcach, zielone gumy do dużej zielonej siatkowej sakiewki z przodu."""
    a = _akc("bagno_proca_z_drewna")
    a.walec("Uchwyt", (0, 0.0, 0), (0.22, 0.88, 0.2), "wyblakle", "matowy", segm=10, faza=0.02)
    a.walec("Uchwyt ciecie", (0, -0.45, 0), (0.18, 0.03, 0.17), "wyblakle_cien", "matowy", segm=10, faza=0.0)
    a.kula("Uchwyt koniec", (0.02, -0.43, 0), (0.2, 0.1, 0.19), "wyblakle", "matowy", segm=10)
    for i, (y, x, kat) in enumerate(((-0.25, 0.01, 8), (0.1, -0.01, -8), (-0.05, 0.04, 4))):
        for zn in (1, -1):
            a.blok("Sloj %d%s" % (i, "p" if zn > 0 else "t"), (x, y, zn * 0.1), (0.03, 0.3, 0.02), "wyblakle_sloj",
                   "matowy", rot=(0, 0, kat), faza=0.0)
    a.kula("Sek", (-0.1, -0.12, 0.03), (0.11, 0.13, 0.11), "wyblakle_cien", "matowy", segm=8)
    a.kula("Sek srodek", (-0.15, -0.12, 0.04), (0.05, 0.07, 0.06), "wyblakle_sloj", "matowy", segm=8)
    _pret(a, "Odrost", (0.06, 0.18, 0.0), (0.21, 0.31, 0.02), 0.075, "wyblakle", segm=8)
    a.walec("Odrost ciecie", (0.22, 0.32, 0.02), (0.06, 0.02, 0.06), "wyblakle_cien", "matowy", rot=(0, 0, -50),
            segm=8, faza=0.0)
    a.kula("Rozwidlenie", (0, 0.47, 0), (0.28, 0.32, 0.25), "wyblakle", "matowy", segm=10)
    konce = []
    for zn, gr, sr, kon in ((1, 0.17, (0.26, 0.86, 0.0), (0.44, 1.24, 0.0)),
                            (-1, 0.19, (-0.2, 0.84, 0.0), (-0.42, 1.18, 0.0))):
        s = "l" if zn > 0 else "p"
        p0 = (zn * 0.05, 0.5, 0.0)
        _pret(a, "Ramie %s 0" % s, p0, sr, gr, "wyblakle", segm=10, staw=True, zapas=0.02)
        _pret(a, "Ramie %s 1" % s, sr, kon, gr - 0.02, "wyblakle", segm=10, zapas=0.02)
        dl, rot = _kierunek(sr, kon)
        u = [(kon[i] - sr[i]) / dl for i in range(3)]
        a.walec("Ramie ciecie " + s, [kon[i] + u[i] * 0.02 for i in range(3)], (gr - 0.05, 0.03, gr - 0.05),
                "wyblakle_cien", "matowy", rot=rot, segm=10, faza=0.0)
        for j, t in enumerate((0.42, 0.55, 0.68)):
            a.walec("Sznur %s%d" % (s, j), [sr[i] + (kon[i] - sr[i]) * t for i in range(3)],
                    (gr + 0.03, 0.05, gr + 0.03), "sznur_zielony" if j % 2 else "sznur_zielony_ciemny", "matowy",
                    rot=(rot[0], rot[1], rot[2] + (8 if j % 2 else -8)), segm=10, faza=0.0)
        konce.append([sr[i] + (kon[i] - sr[i]) * 0.55 for i in range(3)])
    sk = (0.0, 0.86, 0.34)
    for i, k in enumerate(konce):
        _pret(a, "Guma %d" % i, (k[0], k[1], 0.1), (sk[0] + (0.12 if k[0] > 0 else -0.12), sk[1], sk[2]), 0.05,
              "sznur_zielony", "matowy", ksztalt="blok", glab=0.04, faza=0.01)
    # siatkowa sakiewka: ciemnozielony worek i jasna kratka na przodzie
    a.kula("Sakiewka", sk, (0.4, 0.28, 0.16), "sznur_zielony_ciemny", "matowy", segm=12)
    for i, x in enumerate((-0.12, -0.04, 0.04, 0.12)):
        a.blok("Siatka pion %d" % i, (x, sk[1], sk[2] + 0.07), (0.022, 0.24 - abs(x) * 0.8, 0.022), "siatka_zielona",
               "matowy", faza=0.0)
    for i, y in enumerate((-0.07, 0.0, 0.07)):
        a.blok("Siatka poziom %d" % i, (0, sk[1] + y, sk[2] + 0.072), (0.36 - abs(y) * 1.4, 0.022, 0.022),
               "siatka_zielona", "matowy", faza=0.0)
    return a


# --------------------------------------------------------------------------- łuki: wspólne ramiona
def _ramiona(a, odcinki, kolor, kolor_wezla=None, gora=0.17, segm=8):
    """Ramiona łuku (jak bronie_klas.luk_tropiciela): odcinki (długość, przyrost odgięcia ku −Z, grubość) od majdanu
    w górę i w dół; kolor_wezla — pierścienie na stykach (trzcina). Zwraca {strona: (y, z, kąt) końca}."""
    konce = {}
    for zn, s in ((1, "gora"), (-1, "dol")):
        y, z, kat = gora, 0.0, 0.0
        for i, (dl, dk, gr) in enumerate(odcinki):
            kat += dk
            r = math.radians(kat)
            p0, p1 = (0.0, zn * y, z), (0.0, zn * (y + math.cos(r) * dl), z - math.sin(r) * dl)
            _pret(a, "Ramie %s %d" % (s, i), p0, p1, gr, kolor, segm=segm, staw=i < len(odcinki) - 1, zapas=0.01)
            if kolor_wezla and i < len(odcinki) - 1:
                _dl, rot = _kierunek(p0, p1)
                a.walec("Wezel %s %d" % (s, i), p1, (gr + 0.03, 0.04, gr + 0.03), kolor_wezla, "matowy", rot=rot,
                        segm=segm, faza=0.0)
            y, z = y + math.cos(r) * dl, z - math.sin(r) * dl
        konce[s] = (y, z, kat)
    return konce


def _majdan(a, kolor, kolor_owijki, n=4):
    """Majdan z owijką (zaokrąglony walec spłaszczony w X)."""
    a.walec("Majdan", (0, 0, 0), (0.14, 0.38, 0.17), kolor, "matowy", segm=12, faza=0.03)
    for i in range(n):
        y = -0.14 + 0.28 * i / max(1, n - 1)
        a.walec("Owijka %d" % i, (0, y, 0), (0.16, 0.035, 0.19), kolor_owijki, "matowy", rot=(0, 0, 10), segm=12,
                faza=0.0)


# --------------------------------------------------------------------------- ZWIADOWCA 2. Trzcinowy Łuk
def trzcinowy_luk():
    """Łuk z trzciny: głęboko wygięte oliwkowe ramiona z węzłami, górny koniec zawinięty w brązowy haczyk, majdan
    owinięty sznurkiem, z majdanu w górę wyrastają dwa długie liście, na sznurku wisi czerwony muchomorek."""
    a = _akc("bagno_trzcinowy_luk")
    _majdan(a, "sznurek", "sznurek_ciemny")
    k = _ramiona(a, ((0.28, 16, 0.1), (0.26, 24, 0.088), (0.2, 16, 0.075)), "trzcina", "trzcina_ciemna", segm=10)
    yg, zg, kg = k["gora"]
    r = math.radians(kg)
    hak = [(0, yg, zg), (0, yg + 0.1 * math.cos(r), zg - 0.1 * math.sin(r) + 0.02),
           (0, yg + 0.16, zg + 0.04), (0, yg + 0.13, zg + 0.13)]
    for i in range(3):
        _pret(a, "Hak %d" % i, hak[i], hak[i + 1], 0.07 - 0.012 * i, "sznurek", segm=8, staw=i < 2)
    a.walec("Hak wiazanie", (0, yg - 0.05, zg + 0.03), (0.11, 0.06, 0.11), "sznurek_ciemny", "matowy",
            rot=(-kg, 0, 0), segm=8, faza=0.0)
    yd, zd, kd = k["dol"]
    a.walec("Owijka konca", (0, -yd + 0.06, zd + 0.03), (0.11, 0.07, 0.11), "sznurek_ciemny", "matowy",
            rot=(kd, 0, 0), segm=8, faza=0.0)
    a.blok("Cieciwa", (0, 0, zg - 0.01), (0.022, 2 * yg - 0.06, 0.022), "cieciwa_braz", "matowy", faza=0.0)
    for i, (x, z, kat, dl) in enumerate(((0.05, 0.08, -14, 0.62), (-0.04, 0.1, 10, 0.5))):   # liście z majdanu w górę
        with a.uklad(pos=(x, 0.1, z), obrot=(-18, 0, kat)):
            a.kula("Lisc %d" % i, (0, dl / 2, 0), (0.07, dl, 0.15), "lisc" if i else "lisc_jasny", "matowy", segm=10)
            a.blok("Lisc zylka %d" % i, (0, dl / 2, 0.04), (0.02, dl * 0.8, 0.02), "trzcina_ciemna", "matowy",
                   faza=0.0)
    _pret(a, "Sznurek grzyba", (0.06, -0.12, 0.08), (0.15, -0.34, 0.1), 0.022, "sznurek_ciemny", segm=6)
    g = (0.155, -0.43, 0.1)
    a.walec("Trzon grzyba", (g[0], g[1] - 0.05, g[2]), (0.08, 0.14, 0.08), "trzon", "matowy", segm=10, faza=0.0)
    a.kula("Kapelusz grzyba", (g[0], g[1] + 0.03, g[2]), (0.24, 0.13, 0.24), "muchomor", "polysk", segm=12)
    for i, (dx, dz) in enumerate(((0.06, 0.05), (-0.07, 0.03), (0.0, -0.08), (0.02, 0.09))):
        a.kula("Kropka %d" % i, (g[0] + dx, g[1] + 0.07, g[2] + dz), (0.045, 0.025, 0.045), "muchomor_kropka",
               "matowy", segm=8)
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 3. Łuk Ważki
def luk_wazki():
    """Smukły turkusowy łuk z zawiniętymi końcami, ciemny majdan z owijką, przy majdanie para dużych skrzydeł ważki
    z żyłkami (i mniejsza para za nimi), zwisających na zewnątrz łuku (+Z, jak na ikonie)."""
    a = _akc("bagno_luk_wazki")
    _majdan(a, "wazka_ciemna", "sznurek_ciemny", n=3)
    k = _ramiona(a, ((0.3, 15, 0.09), (0.27, 25, 0.078), (0.18, -16, 0.065)), "wazka", segm=10)
    for s, zn in (("gora", 1), ("dol", -1)):
        y, z, _k = k[s]
        pk = [(0, zn * y, z), (0, zn * (y + 0.07), z + 0.06), (0, zn * (y + 0.04), z + 0.13), (0, zn * (y - 0.01),
                                                                                              z + 0.11)]
        for i in range(3):
            _pret(a, "Lok %s %d" % (s, i), pk[i], pk[i + 1], 0.055 - 0.008 * i, "wazka_jasna", segm=8, staw=i < 2)
    yg, zg, _ = k["gora"]
    a.blok("Cieciwa", (0, 0, zg - 0.01), (0.022, 2 * yg, 0.022), "wazka_ciemna", "matowy", faza=0.0)
    w = (0.0, -0.04, 0.11)
    a.kula("Wezel skrzydel", w, (0.1, 0.13, 0.1), "wazka_ciemna", "matowy", segm=10)
    # skrzydła: obrót w płaszczyźnie YZ (zwisają w dół i do przodu), dwie warstwy na boki
    for i, (kat, dl, sz, x) in enumerate(((150, 0.62, 0.17, 0.05), (118, 0.56, 0.16, 0.05), (160, 0.48, 0.14, -0.05),
                                          (128, 0.44, 0.13, -0.05))):
        with a.uklad(pos=(w[0] + x, w[1], w[2]), obrot=(kat, 0, 0)):
            a.kula("Skrzydlo %d" % i, (0, dl / 2, 0), (0.03, dl, sz), "skrzydlo", "polysk", segm=10)
            a.blok("Zylka %d" % i, (x * 0.4, dl / 2, 0), (0.02, dl * 0.85, 0.02), "skrzydlo_zylka", "matowy", faza=0.0)
            a.blok("Zylka brzeg %d" % i, (x * 0.4, dl * 0.45, sz * 0.32), (0.02, dl * 0.6, 0.02), "skrzydlo_zylka",
                   "matowy", faza=0.0)
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 4. Łuk Rechotka
def luk_rechotka():
    """Łuk z zielonej żabiej łapy: grube, głęboko wygięte zielone ramiona, końce zwinięte w kółka, różowy język
    zamiast cięciwy, na dolnym ramieniu przy majdanie siedzi duża żabka z wywieszonym językiem (przedmiot epicki)."""
    a = _akc("bagno_luk_rechotka")
    _majdan(a, "zaba_ciemna", "zaba", n=3)
    k = _ramiona(a, ((0.28, 18, 0.12), (0.26, 26, 0.105), (0.17, 12, 0.09)), "zaba", segm=10)
    for s, zn in (("gora", 1), ("dol", -1)):
        y, z, kk = k[s]
        r = math.radians(kk)
        dy, dz = math.cos(r), -math.sin(r)                             # kierunek końca ramienia (y w górę, z ku −Z)
        pk = [(0, zn * y, z)]
        for j, (ka, rr) in enumerate(((0, 0.07), (60, 0.07), (130, 0.065), (200, 0.055), (270, 0.04))):
            f = math.radians(ka)
            pk.append((0, zn * (y + rr * (dy * math.cos(f) + dz * math.sin(f) * 0.0) + 0.05 * math.sin(f)),
                       z + rr * (dz * math.cos(f)) + 0.07 * (1 - math.cos(f))))
        for i in range(len(pk) - 1):
            _pret(a, "Kolko %s %d" % (s, i), pk[i], pk[i + 1], 0.085 - 0.01 * i, "zaba", segm=8, staw=True)
    yg, zg, _ = k["gora"]
    a.walec("Jezyk", (0, 0, zg - 0.02), (0.055, 2 * yg - 0.04, 0.05), "jezyk", "polysk", segm=8, faza=0.0)
    for s, zn in (("gora", 1), ("dol", -1)):
        a.kula("Jezyk koniec " + s, (0, zn * (yg - 0.03), zg - 0.02), (0.09, 0.09, 0.08), "jezyk_ciemny", "polysk",
               segm=10)
    # żabka na dolnym ramieniu, przodem na zewnątrz łuku (+Z)
    with a.uklad(pos=(0.0, -0.36, 0.0)):
        a.kula("Zabka", (0, 0, 0.1), (0.34, 0.27, 0.3), "zaba", "polysk", segm=12)
        a.kula("Zabka brzuch", (0, -0.04, 0.23), (0.22, 0.16, 0.08), "zaba_brzuch", "matowy", segm=12)
        for zn in (1, -1):
            a.kula("Zabka oko", (zn * 0.09, 0.13, 0.17), (0.12, 0.12, 0.1), "oko", "polysk", segm=12)
            a.kula("Zabka zrenica", (zn * 0.09, 0.14, 0.22), (0.05, 0.06, 0.02), "zrenica", "polysk", segm=8)
            a.kula("Zabka lapa", (zn * 0.13, -0.13, 0.2), (0.1, 0.05, 0.11), "zaba_ciemna", "matowy", segm=8)
            a.kula("Zabka udo", (zn * 0.16, -0.06, 0.04), (0.11, 0.14, 0.16), "zaba", "polysk", segm=10)
            a.kula("Zabka plamka", (zn * 0.1, 0.02, 0.0), (0.07, 0.06, 0.05), "zaba_ciemna", "matowy", segm=8)
        a.blok("Zabka usta", (0, 0.03, 0.245), (0.16, 0.02, 0.02), "zaba_ciemna", "matowy", faza=0.0)
        a.kula("Zabka jezyk", (0.04, -0.05, 0.26), (0.08, 0.16, 0.03), "jezyk", "polysk", rot=(0, 0, 15), segm=10)
    return a


# --------------------------------------------------------------------------- MAG 1. Wędka Czarodzieja
def wedka_czarodzieja():
    """Wędka trzymana jak kostur: rękojeść owinięta skórą, kołowrotek z czerwoną korbką, smukłe wędzisko
    z przelotkami, żyłka od szczytówki do czerwono-białego spławika na zewnątrz (+X). Rodzaj „wedka” (Mag rzuca
    czar). Złota poświata spławika z ikony to efekt."""
    a = _akc("bagno_wedka_czarodzieja")
    a.kula("Stopka", (0, -0.78, 0), (0.19, 0.13, 0.19), "czarny", "matowy", segm=12)
    a.walec("Rekojesc", (0, -0.27, 0), (0.17, 1.0, 0.17), "rekojesc", "matowy", segm=12, faza=0.02)
    for i, y in enumerate((-0.64, -0.5, -0.36, -0.22, -0.08, 0.06)):
        a.walec("Owijka %d" % i, (0, y, 0), (0.185, 0.045, 0.185), "rekojesc_jasna", "matowy", rot=(0, 0, 8),
                segm=12, faza=0.01)
    a.walec("Kolnierz", (0, 0.25, 0), (0.15, 0.06, 0.15), "kolowrotek_ciemny", "metal", segm=12, faza=0.0)
    a.blok("Stopka kolowrotka", (0, -0.42, 0.12), (0.05, 0.14, 0.09), "kolowrotek_ciemny", "metal", faza=0.015)
    a.walec("Kolowrotek", (0, -0.42, 0.23), (0.26, 0.12, 0.26), "kolowrotek", "metal", rot=(0, 0, 90), segm=16,
            faza=0.02)
    a.walec("Kolowrotek bok", (-0.065, -0.42, 0.23), (0.2, 0.02, 0.2), "kolowrotek_ciemny", "metal", rot=(0, 0, 90),
            segm=16, faza=0.0)
    a.walec("Kolowrotek os", (0.07, -0.42, 0.23), (0.08, 0.04, 0.08), "kolowrotek_ciemny", "metal", rot=(0, 0, 90),
            segm=10, faza=0.0)
    a.blok("Korbka", (0.095, -0.48, 0.23), (0.03, 0.13, 0.03), "kolowrotek_ciemny", "metal", faza=0.0)
    a.walec("Korbka galka", (0.12, -0.55, 0.23), (0.06, 0.06, 0.06), "splawik_czerwony", "polysk", rot=(0, 0, 90),
            segm=10, faza=0.01)
    for i, (y0, y1, gr) in enumerate(((0.25, 1.05, 0.11), (1.05, 1.85, 0.085), (1.85, 2.55, 0.06))):
        a.walec("Wedzisko %d" % i, (0, (y0 + y1) / 2, 0), (gr, y1 - y0 + 0.02, gr), "wedzisko", "matowy", segm=10,
                faza=0.0)
        if i:
            a.walec("Wiazanie %d" % i, (0, y0, 0), (gr + 0.04, 0.06, gr + 0.04), "wedzisko_ciemne", "matowy", segm=10,
                    faza=0.01)
    for i, y in enumerate((0.85, 1.55, 2.15, 2.5)):
        a.blok("Noga przelotki %d" % i, (0, y, 0.06), (0.02, 0.05, 0.05), "kolowrotek_ciemny", "metal", faza=0.0)
        a.walec("Przelotka %d" % i, (0, y, 0.1), (0.09, 0.025, 0.09), "kolowrotek", "metal", rot=(90, 0, 0), segm=10,
                faza=0.0)
    a.kula("Szczytowka", (0, 2.57, 0), (0.07, 0.07, 0.07), "splawik_czerwony", "polysk", segm=8)
    sp = (0.36, 1.32, 0.1)
    _pret(a, "Zylka", (0, 2.55, 0.08), (sp[0], sp[1] + 0.2, sp[2]), 0.022, "zylka", segm=6)
    a.walec("Splawik patyczek", (sp[0], sp[1] + 0.17, sp[2]), (0.035, 0.09, 0.035), "czarny", "matowy", segm=8,
            faza=0.0)
    a.kula("Splawik", sp, (0.22, 0.28, 0.22), "splawik_bialy", "polysk", segm=12)
    a.kula("Splawik gora", (sp[0], sp[1] + 0.055, sp[2]), (0.225, 0.16, 0.225), "splawik_czerwony", "polysk", segm=12)
    a.walec("Splawik pasek", (sp[0], sp[1] - 0.05, sp[2]), (0.205, 0.035, 0.205), "splawik_czerwony", "polysk",
            segm=12, faza=0.0)
    a.stozek("Splawik dol", (sp[0], sp[1] - 0.17, sp[2]), (0.08, 0.08, 0.08), "splawik_czerwony", "polysk",
             rot=(180, 0, 0), gora=0.0, segm=8, faza=0.0)
    return a


# --------------------------------------------------------------------------- MAG 2. Kostur Zarodników
def kostur_zarodnikow():
    """Sękaty szarobrązowy kostur z wielkim niebieskim grzybem na szczycie (spłaszczony kapelusz z jaśniejszym
    brzegiem i płaskimi kropkami, jasne blaszki, biały trzon z pierścieniem) i trzema małymi niebieskimi grzybkami
    z boku. Iskry, pył i niebieska poświata z ikony to efekty."""
    a = _akc("bagno_kostur_zarodnikow")
    pkt = [(0.0, -0.86, 0.0), (0.04, -0.3, 0.0), (-0.03, 0.3, 0.01), (0.05, 0.9, 0.0), (-0.02, 1.4, 0.0),
           (0.02, 1.66, 0.0)]
    _galaz(a, "Kostur", pkt, 0.17, 0.14, "kora_szara", segm=10)
    a.walec("Kostur ciecie", (0.0, -0.87, 0.0), (0.15, 0.03, 0.15), "kora_szara_ciemna", "matowy", segm=10, faza=0.0)
    for i, (y, x) in enumerate(((-0.5, 0.03), (0.1, 0.0), (0.62, 0.02), (1.15, 0.01))):
        a.walec("Kora %d" % i, (x, y, 0), (0.18, 0.04, 0.18), "kora_szara_ciemna", "matowy", rot=(0, 30 * i, 8),
                segm=10, faza=0.0)
    a.kula("Sek", (-0.08, 0.5, 0.03), (0.11, 0.15, 0.11), "kora_szara_ciemna", "matowy", segm=8)
    a.kula("Sek 2", (0.09, -0.05, -0.02), (0.1, 0.13, 0.1), "kora_szara_ciemna", "matowy", segm=8)
    # wielki grzyb: trzon z pierścieniem, blaszki, kapelusz (ścięty stożek + spłaszczona kopuła), płaskie kropki
    g = (0.02, 0.0, 0.0)
    a.walec("Trzon", (g[0], 1.83, 0), (0.2, 0.36, 0.2), "trzon_nieb", "matowy", segm=12, faza=0.03)
    a.stozek("Trzon szczyt", (g[0], 2.03, 0), (0.24, 0.06, 0.24), "trzon_nieb", "matowy", gora=1.6, segm=12, faza=0.0)
    a.stozek("Pierscien trzonu", (g[0], 1.85, 0), (0.3, 0.06, 0.3), "blaszki", "matowy", rot=(180, 0, 0), gora=0.6,
             segm=12, faza=0.0)
    a.walec("Blaszki", (g[0], 2.07, 0), (0.78, 0.03, 0.78), "blaszki", "matowy", segm=16, faza=0.0)
    a.stozek("Kapelusz brzeg", (g[0], 2.11, 0), (0.9, 0.07, 0.9), "grzyb_nieb_ciemny", "polysk", gora=0.9,
             segm=16, faza=0.0)
    a.kula("Kapelusz", (g[0], 2.14, 0), (0.88, 0.36, 0.88), "grzyb_nieb", "polysk", segm=16)
    a.walec("Kapelusz spod", (g[0], 2.1, 0), (0.89, 0.06, 0.89), "grzyb_nieb_ciemny", "polysk", segm=16, faza=0.0)
    rx, ry = 0.44, 0.18
    for i, (fi, th, r) in enumerate(((42, 0, 0.13), (48, 72, 0.11), (38, 144, 0.12), (52, 216, 0.1), (44, 288, 0.11),
                                     (12, 40, 0.1), (68, 110, 0.08), (66, 250, 0.08))):
        f, t = math.radians(fi), math.radians(th)
        n = (math.sin(f) * math.cos(t) / rx, math.cos(f) / ry, math.sin(f) * math.sin(t) / rx)
        p = (g[0] + rx * math.sin(f) * math.cos(t), 2.14 + ry * math.cos(f), rx * math.sin(f) * math.sin(t))
        a_ob = math.degrees(math.atan2(math.hypot(n[0], n[2]), n[1]))     # pochylenie kropki wzdłuż powierzchni
        b_ob = math.degrees(math.atan2(n[0], n[2]))
        a.kula("Kropka %d" % i, p, (r, 0.03, r), "grzyb_kropka", "matowy", rot=(a_ob, b_ob, 0), segm=10)
    for i, (p0, p1, sk) in enumerate((((-0.04, 1.45, 0.0), (-0.22, 1.57, 0.02), 0.22),
                                      ((0.05, 1.2, 0.0), (0.21, 1.29, 0.04), 0.17),
                                      ((0.03, 1.56, 0.03), (0.15, 1.66, 0.09), 0.14))):
        _pret(a, "Grzybek trzon %d" % i, p0, p1, 0.055, "trzon_nieb", segm=8)
        _dl, rot = _kierunek(p0, p1)
        a.kula("Grzybek %d" % i, p1, (sk, sk * 0.55, sk), "grzyb_nieb", "polysk", rot=rot, segm=12)
        a.kula("Grzybek kropka %d" % i, [p1[j] + (0, sk * 0.2, 0)[j] for j in range(3)], (sk * 0.3, sk * 0.15,
                                                                                          sk * 0.3),
               "grzyb_kropka", "matowy", rot=rot, segm=8)
    return a


# --------------------------------------------------------------------------- MAG 3. Kostur z Siatką na Świetliki
def kostur_swietlikow():
    """Prosty drewniany drąg z owiniętym chwytem, na szczycie duża okrągła obręcz (bokiem do patrzącego z przodu),
    z niej zwisający na zewnątrz worek siatki (jasny, w ciemną kratkę) i żółty świetlik w wylocie. Złota poświata z ikony to efekt —
    świeci sam świetlik."""
    a = _akc("bagno_kostur_swietlikow")
    a.walec("Drag", (0, 0.5, 0), (0.12, 2.72, 0.12), "drewno", "matowy", segm=10, faza=0.02)
    a.kula("Okucie", (0, -0.86, 0), (0.15, 0.1, 0.15), "drewno_ciemne", "matowy", segm=10)
    a.walec("Owijka", (0, -0.3, 0), (0.15, 0.5, 0.15), "owijka", "matowy", segm=10, faza=0.02)
    for i, y in enumerate((-0.5, -0.38, -0.26, -0.14)):
        a.walec("Owijka pasek %d" % i, (0, y, 0), (0.165, 0.035, 0.165), "owijka_jasna", "matowy", rot=(0, 0, 8),
                segm=10, faza=0.0)
    a.walec("Pierscien", (0, 1.82, 0), (0.15, 0.06, 0.15), "obrecz", "matowy", segm=10, faza=0.0)
    r = 0.38
    # obręcz bokiem do patrzącego z przodu (jak na ikonie: widać zwisający worek), worek na zewnątrz łapy (−X)
    with a.uklad(pos=(0, 1.86 + r, 0), obrot=(0, 90, 0)), a.uklad(obrot=(-20, 0, 0)):
        n = 16
        for k in range(n):
            f0, f1 = 2 * math.pi * k / n - math.pi / 2, 2 * math.pi * (k + 1) / n - math.pi / 2
            _pret(a, "Obrecz %d" % k, (r * math.cos(f0), r * math.sin(f0), 0.0),
                  (r * math.cos(f1), r * math.sin(f1), 0.0), 0.075, "obrecz", segm=8, staw=True)
        # worek: przekroje (środek, promień) od obręczy w tył i w dół; między nimi ścięte stożki i kratka
        krzywa = [((0.0, 0.0, -0.01), r * 0.97), ((0.0, -0.1, -0.24), r * 0.8), ((0.0, -0.4, -0.36), r * 0.54),
                  ((0.0, -0.72, -0.33), r * 0.22)]
        for i in range(len(krzywa) - 1):
            (c0, r0), (c1, r1) = krzywa[i], krzywa[i + 1]
            dl, rot = _kierunek(c0, c1)
            a.stozek("Worek %d" % i, [(c0[j] + c1[j]) / 2 for j in range(3)], (2 * r0, dl, 2 * r0), "siatka",
                     "matowy", rot=rot, gora=r1 / r0, segm=16, faza=0.0)
            if i:
                a.kula("Worek staw %d" % i, c0, (2 * r0, 2 * r0, 2 * r0), "siatka", "matowy", segm=12)
        a.kula("Worek dno", krzywa[-1][0], (2 * krzywa[-1][1],) * 3, "siatka", "matowy", segm=10)
        for k in range(0, n, 2):                                        # kratka: południki po przekrojach
            f = 2 * math.pi * k / n - math.pi / 2
            pop = None
            for i, (c, rr) in enumerate(krzywa):
                # przekrój prostopadły do kierunku worku — przybliżenie: okrąg w płaszczyźnie XY przesunięty do c,
                # a dla dalszych przekrojów (worek zwisa) okrąg w płaszczyźnie XZ
                if i < 2:
                    p = (c[0] + rr * 1.04 * math.cos(f), c[1] + rr * 1.04 * math.sin(f), c[2])
                else:
                    p = (c[0] + rr * 1.06 * math.cos(f), c[1], c[2] + rr * 1.06 * math.sin(f))
                if pop:
                    _pret(a, "Oczko %d %d" % (k, i), pop, p, 0.022, "siatka_cien", segm=6)
                pop = p
        a.kula("Swietlik", (0.02, -0.04, 0.05), (0.11, 0.1, 0.16), "swietlik", "swiecacy", segm=10)
        a.kula("Swietlik glowa", (0.02, -0.02, 0.15), (0.07, 0.07, 0.07), "swietlik_glowa", "matowy", segm=8)
        for zn in (1, -1):
            a.kula("Swietlik skrzydlo", (zn * 0.07, 0.03, 0.07), (0.1, 0.03, 0.08), "swietlik_skrzydlo", "polysk",
                   rot=(0, 0, zn * 25), segm=8)
    return a


# --------------------------------------------------------------------------- MAG 4. Kostur Bulgotnika
def kostur_bulgotnika():
    """Skręcony ciemnobrązowy kostur (dwa jaśniejsze pasma spirali), złota obejma z czaszą i sierpem księżyca, na
    szczycie okrągła butla z zielonym bulgocącym eliksirem (szklana góra, falujące lustro, bąbelki), szyjka z brzegiem
    i korek (przedmiot epicki). Bąbelki w powietrzu z ikony to efekty."""
    a = _akc("bagno_kostur_bulgotnika")
    a.walec("Kostur", (0, 0.38, 0), (0.12, 2.48, 0.12), "kostur_ciemny", "matowy", segm=10, faza=0.02)
    for pasmo in range(2):
        pop = None
        for k in range(23):
            y = -0.82 + k * 0.105
            f = math.radians(k * 38 + pasmo * 180)
            p = (0.062 * math.cos(f), y, 0.062 * math.sin(f))
            if pop:
                _pret(a, "Spirala %d %d" % (pasmo, k), pop, p, 0.075, "kostur_jasny" if pasmo else "kostur_ciemny",
                      segm=6, staw=True)
            pop = p
    a.kula("Stopka", (0, -0.85, 0), (0.15, 0.1, 0.15), "kostur_ciemny", "matowy", segm=8)
    a.walec("Obejma", (0, 1.62, 0), (0.2, 0.12, 0.2), "zloto", "metal", segm=12, faza=0.02)
    a.walec("Obejma pasek", (0, 1.62, 0), (0.22, 0.04, 0.22), "zloto_ciemne", "metal", segm=12, faza=0.0)
    a.stozek("Czasza", (0, 1.73, 0), (0.42, 0.1, 0.42), "zloto", "metal", gora=1.25, segm=16, faza=0.0)
    a.walec("Czasza brzeg", (0, 1.79, 0), (0.54, 0.035, 0.54), "zloto_jasne", "metal", segm=16, faza=0.0)
    sx, sy, r = 0.0, 2.0, 0.39                                          # sierp księżyca z lewej strony butli, z przodu
    for k in range(7):
        f0, f1 = math.radians(160 + 15 * k), math.radians(160 + 15 * (k + 1))
        p0 = (sx + r * math.cos(f0), sy + r * math.sin(f0), 0.1)
        p1 = (sx + r * math.cos(f1), sy + r * math.sin(f1), 0.1)
        gr = 0.05 + 0.1 * math.sin(math.pi * (k + 0.5) / 7)
        _wzdluz(a, "Sierp %d" % k, p0, p1, gr, 0.09, "zloto", mat="metal", zapas=0.02, faza=0.015)
    a.kula("Eliksir", (0, 2.02, 0), (0.66, 0.6, 0.66), "eliksir", "poswiata", segm=16)
    a.kula("Szklo gora", (0, 2.15, 0), (0.56, 0.34, 0.56), "szklo", "polysk", segm=16)
    a.walec("Lustro", (0, 2.08, 0), (0.62, 0.035, 0.62), "eliksir_jasny", "poswiata", segm=16, faza=0.0)
    for i, (fi, ah) in enumerate(((20, 0.03), (110, -0.02), (200, 0.025), (290, -0.015))):    # fale lustra
        f = math.radians(fi)
        a.kula("Fala %d" % i, (0.27 * math.cos(f), 2.09 + ah, 0.27 * math.sin(f)), (0.14, 0.05, 0.14),
               "eliksir_jasny", "poswiata", segm=8)
    for i, (x, z, s) in enumerate(((0.1, 0.12, 0.09), (-0.12, 0.06, 0.07), (0.02, -0.14, 0.08), (0.16, -0.05, 0.06),
                                   (-0.05, 0.2, 0.05))):
        a.kula("Babelek %d" % i, (x, 2.1 + 0.02 * (i % 2), z), (s, s, s), "eliksir_jasny", "poswiata", segm=8)
    for i, (x, y, z, s) in enumerate(((-0.14, 1.9, 0.26, 0.07), (0.12, 1.84, 0.27, 0.05))):   # bąbelki w cieczy
        a.kula("Babelek w %d" % i, (x, y, z), (s, s, s * 0.6), "eliksir_jasny", "poswiata", segm=8)
    a.blok("Blysk", (-0.15, 2.17, 0.22), (0.05, 0.13, 0.02), "szklo_jasne", "swiecacy", rot=(0, 0, 20), faza=0.0)
    a.walec("Szyjka", (0, 2.37, 0), (0.18, 0.22, 0.18), "szklo", "polysk", segm=12, faza=0.0)
    a.walec("Szyjka brzeg", (0, 2.49, 0), (0.24, 0.045, 0.24), "szklo_jasne", "polysk", segm=12, faza=0.01)
    a.walec("Korek", (0, 2.56, 0), (0.16, 0.13, 0.16), "korek", "matowy", segm=10, faza=0.025)
    a.walec("Korek wierzch", (0, 2.63, 0), (0.13, 0.02, 0.13), "korek_ciemny", "matowy", segm=10, faza=0.0)
    return a


BUDOWNICZE = {"bagno_miecz_z_wiosla": miecz_z_wiosla, "bagno_miecz_z_huby": miecz_z_huby,
              "bagno_komarza_szpada": komarza_szpada, "bagno_zebata_szabla": zebata_szabla,
              "bagno_proca_z_drewna": proca_z_drewna, "bagno_trzcinowy_luk": trzcinowy_luk,
              "bagno_luk_wazki": luk_wazki, "bagno_luk_rechotka": luk_rechotka,
              "bagno_wedka_czarodzieja": wedka_czarodzieja, "bagno_kostur_zarodnikow": kostur_zarodnikow,
              "bagno_kostur_swietlikow": kostur_swietlikow, "bagno_kostur_bulgotnika": kostur_bulgotnika}

SLABOSCI = [
    "Propozycja: nazwy i sety z notatki sejfu i zlecenia Pawła (2.12.2026); wygląd według ikon z UI — zwykłe z 29.11, "
    "epickie z arkusza 2.12 (bagno_5_bronie.jpg, podpisy modelu pominięte).",
    "Efekty z ikon (iskry i pył zarodników, poświata świetlika i spławika, bąbelki eliksiru w powietrzu) nie są "
    "geometrią; świecą tylko bryły z materiałem świecącym (świetlik, eliksir).",
    "Komarza Szpada ma rodzaj „dzida” (pchnięcie), choć to szpada — szpadą się kłuje, jak Pogrzebaczem z Kominka.",
    "Łuki w slocie Weapon trzymane w LEWEJ łapie (jak Łuk z Wieszaka i Łuk Tropiciela z puli Lv 1–10).",
    "Siatka szpady, świetlików i procy to kratka z cienkich prętów (bez przezroczystości), skrzydła ważki — "
    "płaskie elipsy w jasnym kolorze.",
]


# --------------------------------------------------------------------------- API (przebuduj.py, gra)
def akcesoria():
    return BS.akcesoria(_ja())


def przedmiot(id_, akc=None):
    return BS.przedmiot(_ja(), id_, akc)


def postac(id_, akc=None, klipy=("idle",)):
    return BS.postac(_ja(), id_, akc, klipy)


def zbuduj():
    return BS.zbuduj(_ja())


def po_przebudowie(cel):
    return BS.po_przebudowie(_ja(), cel)


if __name__ == "__main__":
    sys.exit(BS.cli(_ja(), sys.argv[1:]))
