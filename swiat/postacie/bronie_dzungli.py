# -*- coding: utf-8 -*-
"""BRONIE SETÓW DŻUNGLI — 12 broni (po 4 na klasę: sety 1–3 zwykłe i set epicki), modele 3D według ikon z UI.
Status: propozycja (nazwy z notatki sejfu i zlecenia Pawła, ZLECENIE.md 2.12.2026; Karol 3.12.2026: „modelujemy
wszystko to co Paweł wypushował — wedle ikon UI”).

Wzór wyglądu: ikony z 29.11 (assets/processed/ZestawyIkony/Bron_Dzungla{1..4}_<Klasa>.png, arkusz
dzungla_5_bronie.jpg). Epickie to nowe bronie z arkusza (Ostrze Słonecznego Kamienia, Łuk Jaguara, Kostur Złotego
Słońca) — dawne bronie Słońca z katalogu sklepu (Zębaty Miecz Słońca, Łuk Słońca z Kołczanem, Berło Słońca)
zostają w grze jako zwykłe przedmioty krainy. Wspólna część: bronie_setow.py, bryły pomocnicze: bronie_bagna.py.

    python -B swiat/postacie/bronie_dzungli.py                 # lista: chwyt, rodzaj, bryły, wymiary
    python -B swiat/postacie/bronie_dzungli.py --ruch          # broń vs ciało kota i ziemia, klatka po klatce
    python -B swiat/postacie/przebuduj.py bronie_dzungli --bez-filmow   # GLB/FBX, ikony, plansze, ekwipunek.json
    python -B swiat/postacie/bronie_setow_ujecia.py dzungla    # plansza ikona z UI | trzy ujęcia modelu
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
from swiat.postacie.bronie_bagna import _majdan, _obrot_z, _ramiona, _wzdluz  # noqa: E402
from swiat.postacie.bronie_klas import _galaz, _grot, _kierunek, _pret  # noqa: E402

ID = "bronie_dzungli"
KRAINA = "dzungla"
FILMY = []
EKSPORT_MODELI = False
KOREKTY_CHWYTU = BS.KOREKTY_CHWYTU

# (id, nazwa, klasa, chwyt, rodzaj, klucz ikony z UI, rzadkość, set) — kolejność kolumn arkusza Pawła
BRONIE = [
    ("dzungla_maczeta_turysty", "Maczeta Turysty", "wojownik", "miecz", "maczeta", "Bron_Dzungla1_Wojownik", "zwykly",
     "Turysta z Maczetą"),
    ("dzungla_ananasowy_miecz", "Ananasowy Miecz", "wojownik", "miecz", "miecz", "Bron_Dzungla2_Wojownik", "zwykly",
     "Ananasowy Rycerz"),
    ("dzungla_pierzasta_szabla", "Pierzasta Szabla", "wojownik", "miecz", "szabla", "Bron_Dzungla3_Wojownik", "zwykly",
     "Papuzi Pirat"),
    ("dzungla_ostrze_slonca", "Ostrze Słonecznego Kamienia", "wojownik", "miecz", "miecz", "Bron_Dzungla4_Wojownik",
     "epicki", "Słońce"),
    ("dzungla_luk_z_mapa", "Łuk z Mapą Skarbów", "zwiadowca", "luk", "luk", "Bron_Dzungla1_Zwiadowca", "zwykly",
     "Poszukiwacz Skarbów"),
    ("dzungla_bananowy_luk", "Bananowy Łuk", "zwiadowca", "luk", "luk", "Bron_Dzungla2_Zwiadowca", "zwykly",
     "Bananowy Łucznik"),
    ("dzungla_teczowy_luk", "Tęczowy Łuk", "zwiadowca", "luk", "luk", "Bron_Dzungla3_Zwiadowca", "zwykly",
     "Tęczowa Papuga"),
    ("dzungla_luk_jaguara", "Łuk Jaguara", "zwiadowca", "luk", "luk", "Bron_Dzungla4_Zwiadowca", "epicki", "Jaguar"),
    ("dzungla_kij_do_selfie", "Kij do Selfie", "mag", "drzewce", "kij_do_selfie", "Bron_Dzungla1_Mag", "zwykly",
     "Influencer Dżungli"),
    ("dzungla_kokosowa_laska", "Kokosowa Laska", "mag", "drzewce", "kostur", "Bron_Dzungla2_Mag", "zwykly",
     "Kokosowy Szaman"),
    ("dzungla_papuzi_kostur", "Papuzi Kostur", "mag", "drzewce", "kostur", "Bron_Dzungla3_Mag", "zwykly",
     "Papuzi Wróżbita"),
    ("dzungla_kostur_slonca", "Kostur Złotego Słońca", "mag", "drzewce", "kostur", "Bron_Dzungla4_Mag", "epicki",
     "Kapłan Słońca"),
]

PALETA = {
    "stal": "C4CCD8", "stal_jasna": "EEF2F8", "stal_cien": "8D97A8", "stal_ciemna": "6E7686",
    "drewno": "8A5A30", "drewno_jasne": "B07A44", "drewno_ciemne": "5A3A1E", "skora": "6E4426", "skora_ciemna": "45291A",
    "papier": "EAD9B0", "papier_cien": "C9B486", "sznurek": "C9A46A", "metal_kolko": "B8BEC8",
    "kwiat_r": "E8463C", "kwiat_z": "F2C53A", "kwiat_n": "3E7FE0", "kwiat_zi": "4DB84A", "kwiat_f": "A05AD8",
    "ananas": "E8A82E", "ananas_ciemny": "B9781C", "ananas_kratka": "8A5A14", "lisc": "3E9A3A", "lisc_jasny": "6CC24C",
    "lisc_ciemny": "276E2A", "braz": "A8743A", "braz_ciemny": "7A5226",
    "pioro_r": "E23B30", "pioro_z": "F2C232", "pioro_n": "2F6FD8", "pioro_zi": "3DAE48", "sznur_nieb": "2E6FC4",
    "zloto": "E8B93A", "zloto_ciemne": "B98A22", "zloto_jasne": "F8DD7A", "krysztal_zloty": "F6CF4A",
    "krysztal_jasny": "FFF0A8", "szmaragd": "2FA85A", "szmaragd_jasny": "8BE0A6", "szmaragd_ciemny": "1C7440",
    "bambus": "B6B254", "bambus_ciemny": "7E7A30", "bambus_jasny": "D6D27A", "mapa_plama": "A0522D",
    "mapa_kreska": "7A4A28", "cieciwa": "D8C49A",
    "banan": "F2D23A", "banan_cien": "D6AE22", "banan_jasny": "FFF08A", "banan_koniec": "6A4A22", "zielona": "4E9E3A",
    "teczowe_drewno": "8A5530", "owijka_nieb": "2F5FBF", "owijka_nieb_jasna": "5A8BE8",
    "jaguar": "E8A93A", "jaguar_jasny": "F6CC6A", "plamka": "3A2412", "jadeit": "3DAA6A", "jadeit_jasny": "86DCA6",
    "cieciwa_zlota": "F0C850",
    "kij": "B4BAC4", "kij_ciemny": "7E8592", "chwyt_czarny": "2E2E34", "nieb_kapsel": "3E8FE0", "telefon": "D8DCE2",
    "telefon_ekran": "6E7C92", "krysztal_nieb": "5FC0FF", "krysztal_nieb_jasny": "D2F2FF",
    "kokos": "6E4426", "kokos_jasny": "8E5A34", "kokos_wlos": "A8784A", "pekniecie": "BDF4FF", "twine": "B08A52",
    "obrecz": "8A5A2C", "jajo": "F2C232", "jajo_jasne": "FFF0A0", "kremowe": "F2E8D0",
}


def _ja():
    """Ten moduł jako przestrzeń nazw dla bronie_setow (przebuduj.py ładuje go bez wpisu w sys.modules)."""
    return types.SimpleNamespace(**globals())


def _akc(id_):
    return BS.akc(_ja(), id_)


def _pioro(a, nazwa, pos, kat, dl, szer, kolor, kolor_stosiny="kremowe", obrot_y=0):
    """Pióro: spłaszczona elipsa w płaszczyźnie XY obrócona o kat (0 = w górę, ujemny ku +X) i stosina."""
    with a.uklad(pos=pos, obrot=(0, obrot_y, kat)):
        a.kula(nazwa, (0, dl / 2, 0), (szer, dl, 0.035), kolor, "matowy", segm=10)
        a.blok(nazwa + " stosina", (0, dl * 0.45, 0.02), (0.02, dl * 0.9, 0.02), kolor_stosiny, "matowy", faza=0.0)


# --------------------------------------------------------------------------- WOJOWNIK 1. Maczeta Turysty
def maczeta_turysty():
    """Szeroka stalowa maczeta rozszerzająca się ku skośnemu końcowi (jaśniejszy szlif, wyszczerbienie na grzbiecie),
    drewniana rękojeść z owijką i hakiem głowicy, metka z ceną na sznurku i kółko na klucze z kolorowym kwiatkiem."""
    a = _akc("dzungla_maczeta_turysty")
    a.walec("Rekojesc", (0, -0.1, 0), (0.16, 0.6, 0.15), "drewno", "matowy", segm=12, faza=0.02)
    for i, y in enumerate((-0.28, -0.16, -0.04, 0.08)):
        a.walec("Owijka %d" % i, (0, y, 0), (0.175, 0.04, 0.165), "skora_ciemna", "matowy", rot=(0, 0, 10), segm=12,
                faza=0.0)
    _galaz(a, "Hak", [(0.0, -0.36, 0.0), (0.05, -0.47, 0.0), (0.13, -0.5, 0.0)], 0.15, 0.12, "drewno", segm=10)
    a.blok("Okucie", (0, 0.24, 0), (0.22, 0.08, 0.16), "stal_cien", "metal", faza=0.025)
    # klinga: rośnie ku końcowi, koniec ścięty skośnie, lekko zagięty ku ostrzu (+X)
    pkt = [(0.0, 0.26, 0.0), (0.02, 0.75, 0.0), (0.05, 1.2, 0.0), (0.1, 1.5, 0.0)]
    szer = (0.28, 0.35, 0.4)
    for i in range(3):
        _wzdluz(a, "Klinga %d" % i, pkt[i], pkt[i + 1], szer[i], 0.06, "stal", mat="metal", zapas=0.02, faza=0.02)
        _wzdluz(a, "Szlif %d" % i, (pkt[i][0] + 0.07, pkt[i][1], 0.0), (pkt[i + 1][0] + 0.08, pkt[i + 1][1], 0.0),
                szer[i] * 0.35, 0.064, "stal_jasna", mat="metal", zapas=0.0)
        _wzdluz(a, "Grzbiet %d" % i, (pkt[i][0] - szer[i] / 2 + 0.015, pkt[i][1], 0.0),
                (pkt[i + 1][0] - szer[i] / 2 + 0.015, pkt[i + 1][1], 0.0), 0.03, 0.064, "stal_cien", mat="metal",
                zapas=0.0)
    # koniec jak w maczecie z ikony: czubek przy grzbiecie, od ostrza skos w górę (klin: wysoka ściana po grzbiecie)
    W, h = szer[-1], 0.34
    xs = pkt[-1][0] - W / 2
    a.klin("Czubek", (xs + W / 2, pkt[-1][1] + h / 2 - 0.01, 0), (0.06, h, W), "stal", "metal", rot=(0, -90, 0),
           faza=0.0)
    a.klin("Czubek szlif", (xs + W * 0.72, pkt[-1][1] + h * 0.22, 0), (0.064, h * 0.44, W * 0.5), "stal_jasna",
           "metal", rot=(0, -90, 0), faza=0.0)
    a.blok("Wyszczerbienie", (-0.13, 1.05, 0), (0.06, 0.05, 0.08), "stal_ciemna", "metal", rot=(0, 0, 30), faza=0.0)
    # metka z ceną na sznurku od okucia
    _pret(a, "Sznurek metki", (-0.1, 0.24, 0.06), (-0.26, 0.08, 0.08), 0.022, "sznurek", segm=6)
    with a.uklad(pos=(-0.32, -0.02, 0.08), obrot=(0, 0, 25)):
        a.blok("Metka", (0, 0, 0), (0.17, 0.24, 0.025), "papier", "matowy", faza=0.02)
        a.walec("Metka otwor", (0, 0.09, 0), (0.035, 0.03, 0.035), "papier_cien", "matowy", rot=(90, 0, 0), segm=8,
                faza=0.0)
        a.blok("Metka kreska", (0, -0.03, 0.014), (0.1, 0.02, 0.01 + 0.01), "papier_cien", "matowy", faza=0.0)
    # kółko na klucze z łańcuszkiem i kwiatkiem pod głowicą
    sx, sy, r = 0.12, -0.6, 0.075
    for k in range(10):
        f0, f1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        _pret(a, "Kolko %d" % k, (sx + r * math.cos(f0), sy + r * math.sin(f0), 0.0),
              (sx + r * math.cos(f1), sy + r * math.sin(f1), 0.0), 0.025, "metal_kolko", "metal", segm=6)
    for i, (dx, dy) in enumerate(((0.07, -0.05), (0.12, -0.09))):
        a.walec("Ogniwo %d" % i, (sx + dx, sy + dy, 0), (0.05, 0.02, 0.05), "metal_kolko", "metal", rot=(90, 0, 0),
                segm=8, faza=0.0)
    kw = (sx + 0.2, sy - 0.13, 0.02)
    for i, kol in enumerate(("kwiat_r", "kwiat_z", "kwiat_n", "kwiat_zi", "kwiat_f")):
        f = 2 * math.pi * i / 5
        a.kula("Platek %d" % i, (kw[0] + 0.05 * math.cos(f), kw[1] + 0.05 * math.sin(f), kw[2]), (0.06, 0.06, 0.03),
               kol, "polysk", segm=8)
    a.kula("Kwiatek srodek", kw, (0.04, 0.04, 0.04), "kremowe", "matowy", segm=8)
    return a


# --------------------------------------------------------------------------- WOJOWNIK 2. Ananasowy Miecz
def ananasowy_miecz():
    """Prosta stalowa klinga z wyszczerbieniami wyrasta z korony liści ananasa; ananas jest rękojeścią i głowicą
    (pomarańczowo-żółty, ciemna kratka łusek)."""
    a = _akc("dzungla_ananasowy_miecz")
    a.kula("Ananas", (0, -0.1, 0), (0.32, 0.5, 0.32), "ananas", "polysk", segm=12)
    for w, (dy, rr, n) in enumerate(((-0.2, 0.12, 6), (-0.08, 0.155, 7), (0.04, 0.155, 7), (0.15, 0.12, 6))):
        for k in range(n):
            with a.uklad(pos=(0, -0.1 + dy, 0), obrot=(0, k * 360.0 / n + w * 25, 0)):
                a.blok("Luska %d%d" % (w, k), (0, 0, rr), (0.06, 0.06, 0.03), "ananas_kratka", "matowy",
                       rot=(0, 0, 45), faza=0.0)
    a.kula("Ananas spod", (0, -0.34, 0), (0.18, 0.08, 0.18), "ananas_ciemny", "matowy", segm=10)
    for i in range(9):                                                   # korona liści wokół nasady klingi
        f = i * 40
        dl = (0.36, 0.3, 0.42)[i % 3]
        with a.uklad(pos=(0, 0.12, 0), obrot=(0, f, 0)):
            with a.uklad(pos=(0, 0, 0.05), obrot=(28 + 10 * (i % 2), 0, 0)):
                a.kula("Lisc %d" % i, (0, dl / 2, 0), (0.09, dl, 0.03), ("lisc", "lisc_jasny", "lisc_ciemny")[i % 3],
                       "matowy", segm=8)
    a.walec("Nasada", (0, 0.22, 0), (0.12, 0.12, 0.1), "stal_cien", "metal", segm=10, faza=0.0)
    a.blok("Klinga", (0, 1.05, 0), (0.28, 1.5, 0.06), "stal", "metal", faza=0.02)
    a.blok("Grzbiet", (0, 1.02, 0), (0.07, 1.44, 0.08), "stal_jasna", "metal", faza=0.01)
    _grot(a, "Sztych", (0, 1.8, 0), 0.28, 0.3, 0.06, "stal", "metal")
    for i, (x, y) in enumerate(((0.13, 0.82), (-0.13, 1.3), (0.13, 1.55))):
        a.blok("Szczerba %d" % i, (x, y, 0), (0.05, 0.04, 0.07), "stal_ciemna", "metal", rot=(0, 0, 35), faza=0.0)
    return a


# --------------------------------------------------------------------------- WOJOWNIK 3. Pierzasta Szabla
def pierzasta_szabla():
    """Zakrzywiona stalowa szabla z jasnym szlifem, rękojeść z brązowym kabłąkiem, z głowicy na niebieskim sznurku
    zwisa pęk kolorowych piór (czerwone, żółte, zielone, niebieskie)."""
    a = _akc("dzungla_pierzasta_szabla")
    a.walec("Rekojesc", (0, -0.1, 0), (0.14, 0.58, 0.14), "drewno", "matowy", segm=12, faza=0.02)
    for i, y in enumerate((-0.26, -0.14, -0.02, 0.1)):
        a.walec("Owijka %d" % i, (0, y, 0), (0.155, 0.035, 0.155), "drewno_ciemne", "matowy", rot=(0, 0, 10), segm=12,
                faza=0.0)
    a.kula("Glowica", (0, -0.42, 0), (0.15, 0.13, 0.15), "braz", "metal", segm=12)
    a.blok("Jelec", (0.04, 0.24, 0), (0.42, 0.08, 0.15), "braz", "metal", faza=0.03)
    _galaz(a, "Kablak", [(0.24, 0.24, 0.0), (0.29, 0.06, 0.0), (0.26, -0.18, 0.0), (0.12, -0.38, 0.0),
                         (0.02, -0.42, 0.0)], 0.06, 0.055, "braz", mat="metal", segm=10)
    a.kula("Jelec koniec", (-0.17, 0.26, 0), (0.08, 0.08, 0.08), "braz_ciemny", "metal", segm=8)
    pkt = [(0.0, 0.26, 0.0), (0.04, 0.7, 0.0), (0.03, 1.12, 0.0), (-0.05, 1.48, 0.0), (-0.2, 1.76, 0.0)]
    szer = (0.24, 0.27, 0.26, 0.2)
    for i in range(4):
        _wzdluz(a, "Klinga %d" % i, pkt[i], pkt[i + 1], szer[i], 0.055, "stal", mat="metal", zapas=0.02, faza=0.015)
        d = (pkt[i + 1][0] - pkt[i][0], pkt[i + 1][1] - pkt[i][1])
        dl = math.hypot(*d)
        nx, ny = d[1] / dl, -d[0] / dl
        q0 = (pkt[i][0] + nx * szer[i] * 0.28, pkt[i][1] + ny * szer[i] * 0.28, 0)
        q1 = (pkt[i + 1][0] + nx * szer[i] * 0.28, pkt[i + 1][1] + ny * szer[i] * 0.28, 0)
        _wzdluz(a, "Szlif %d" % i, q0, q1, szer[i] * 0.3, 0.06, "stal_jasna", mat="metal", zapas=0.0)
    kat = _obrot_z((pkt[4][0] - pkt[3][0], pkt[4][1] - pkt[3][1]))
    with a.uklad(pos=pkt[4], obrot=(0, 0, kat)):
        _grot(a, "Sztych", (0.02, -0.02, 0), 0.2, 0.26, 0.055, "stal", "metal")
    _pret(a, "Sznurek", (0.02, -0.46, 0.0), (0.12, -0.62, 0.04), 0.03, "sznur_nieb", segm=6, staw=True)
    _pret(a, "Sznurek 2", (0.12, -0.62, 0.04), (0.24, -0.66, 0.05), 0.028, "sznur_nieb", segm=6)
    for i, (kol, kat_p, dl) in enumerate((("pioro_r", -62, 0.46), ("pioro_z", -86, 0.44), ("pioro_zi", -110, 0.42),
                                          ("pioro_n", -134, 0.38))):
        _pioro(a, "Pioro %d" % i, (0.24, -0.66, 0.05 + 0.014 * i), kat_p, dl, 0.13, kol)
    return a


# --------------------------------------------------------------------------- WOJOWNIK 4. Ostrze Słonecznego Kamienia
def ostrze_slonca():
    """Klinga z żółtego kryształu słonecznego kamienia (fasetowana, jaśniejszy grzbiet, szpic), złoty jelec w kształcie
    słońca z promieniami i szmaragdem, szmaragd u nasady klingi, rękojeść owinięta skórą, złota głowica z kamieniem
    (przedmiot epicki). Złota poświata z ikony to efekt."""
    a = _akc("dzungla_ostrze_slonca")
    a.walec("Rekojesc", (0, -0.1, 0), (0.14, 0.56, 0.14), "skora", "matowy", segm=12, faza=0.02)
    for i, y in enumerate((-0.26, -0.15, -0.04, 0.07)):
        a.walec("Owijka %d" % i, (0, y, 0), (0.155, 0.035, 0.155), "skora_ciemna", "matowy", rot=(0, 0, 12), segm=12,
                faza=0.0)
    a.walec("Szyjka glowicy", (0, -0.4, 0), (0.12, 0.06, 0.12), "zloto_ciemne", "metal", segm=12, faza=0.0)
    a.kula("Glowica", (0, -0.5, 0), (0.2, 0.2, 0.15), "zloto", "metal", segm=12)
    a.kula("Glowica kamien", (0, -0.5, 0.06), (0.1, 0.1, 0.06), "szmaragd", "polysk", segm=10)
    # jelec-słońce: dysk, pierścień i 10 promieni (dłuższe na boki), szmaragd w środku z obu stron
    a.walec("Slonce", (0, 0.25, 0), (0.34, 0.1, 0.34), "zloto", "metal", rot=(90, 0, 0), segm=16, faza=0.02)
    a.walec("Slonce brzeg", (0, 0.25, 0), (0.4, 0.06, 0.4), "zloto_ciemne", "metal", rot=(90, 0, 0), segm=16,
            faza=0.0)
    for k in range(10):
        f = math.radians(k * 36 + 18)
        dl = 0.22 if k in (2, 7) else (0.17 if k % 2 else 0.14)
        with a.uklad(pos=(0.2 * math.cos(f), 0.25 + 0.2 * math.sin(f), 0), obrot=(0, 0, math.degrees(f) - 90)):
            _grot(a, "Promien %d" % k, (0, -0.02, 0), 0.11, dl, 0.07, "zloto" if k % 2 else "zloto_jasne", "metal")
    for zn in (1, -1):
        a.kula("Szmaragd jelca", (0, 0.25, zn * 0.06), (0.14, 0.14, 0.07), "szmaragd", "polysk", segm=12)
        a.kula("Szmaragd blask", (-0.03, 0.28, zn * 0.09), (0.04, 0.04, 0.02), "szmaragd_jasny", "swiecacy", segm=6)
    # klinga z kryształu: korpus, fasety (jaśniejsza połowa), grzbiet, szpic
    a.blok("Klinga", (0, 1.1, 0), (0.28, 1.48, 0.08), "krysztal_zloty", "poswiata", faza=0.03)
    a.blok("Faseta", (-0.07, 1.1, 0), (0.12, 1.44, 0.085), "krysztal_jasny", "poswiata", faza=0.01)
    a.blok("Grzbiet", (0, 1.1, 0), (0.035, 1.46, 0.1), "zloto_jasne", "poswiata", faza=0.0)
    _grot(a, "Sztych", (0, 1.84, 0), 0.28, 0.36, 0.08, "krysztal_zloty", "poswiata")
    for zn in (1, -1):
        a.blok("Romb", (0, 0.55, zn * 0.045), (0.1, 0.1, 0.03), "szmaragd", "polysk", rot=(0, 0, 45), faza=0.0)
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 1. Łuk z Mapą Skarbów
def luk_z_mapa():
    """Bambusowy łuk z węzłami, owinięty wokół majdanu zwój mapy skarbów (pergamin z brązowymi plamami i kreskami,
    postrzępione brzegi), brązowy sznurek."""
    a = _akc("dzungla_luk_z_mapa")
    _majdan(a, "bambus_ciemny", "sznurek", n=3)
    k = _ramiona(a, ((0.28, 16, 0.1), (0.27, 22, 0.09), (0.2, 14, 0.08)), "bambus", "bambus_ciemny", segm=10)
    for s, zn in (("gora", 1), ("dol", -1)):
        y, z, kk = k[s]
        a.walec("Koniec " + s, (0, zn * (y - 0.02), z + 0.01), (0.1, 0.06, 0.1), "sznurek", "matowy", rot=(zn * -kk, 0, 0),
                segm=8, faza=0.0)
    yg, zg, _ = k["gora"]
    a.blok("Cieciwa", (0, 0, zg - 0.01), (0.022, 2 * yg - 0.04, 0.022), "cieciwa", "matowy", faza=0.0)
    # zwój mapy: owinięty walec na majdanie i odstający płat pergaminu na zewnątrz (+Z) z mapą
    a.walec("Zwoj", (0, 0.02, 0), (0.22, 0.34, 0.24), "papier", "matowy", segm=12, faza=0.02)
    for y in (-0.12, 0.15):
        a.walec("Zwoj brzeg", (0, y, 0), (0.235, 0.03, 0.255), "papier_cien", "matowy", segm=12, faza=0.0)
    with a.uklad(pos=(0.0, -0.02, 0.2), obrot=(0, 0, -8)):
        a.blok("Mapa", (0, 0, 0), (0.06, 0.5, 0.36), "papier", "matowy", faza=0.02)
        for i, (y, z, s) in enumerate(((0.1, 0.05, 0.12), (-0.1, -0.06, 0.09), (0.02, -0.12, 0.06))):
            a.kula("Mapa plama %d" % i, (0.03, y, z), (0.02, s, s * 1.2), "mapa_plama", "matowy", segm=8)
        for zn in (1, -1):
            a.blok("Mapa kreska", (zn * 0.032, -0.02, 0.06), (0.02, 0.22, 0.02), "mapa_kreska", "matowy",
                   rot=(30, 0, 0), faza=0.0)
            a.blok("Mapa krzyzyk", (zn * 0.032, -0.15, 0.1), (0.02, 0.08, 0.02), "kwiat_r", "matowy",
                   rot=(45, 0, 0), faza=0.0)
            a.blok("Mapa krzyzyk 2", (zn * 0.032, -0.15, 0.1), (0.02, 0.08, 0.02), "kwiat_r", "matowy",
                   rot=(-45, 0, 0), faza=0.0)
        for i, y in enumerate((-0.25, 0.25)):                          # postrzępione brzegi
            for j, z in enumerate((-0.12, 0.0, 0.12)):
                a.blok("Strzep %d%d" % (i, j), (0, y + (0.02 if (i + j) % 2 else -0.01) * (1 if y > 0 else -1), z),
                       (0.055, 0.05, 0.07), "papier_cien", "matowy", rot=(25 * (1 if j % 2 else -1), 0, 0), faza=0.0)
    for i, y in enumerate((-0.08, 0.1)):
        a.walec("Sznurek mapy %d" % i, (0, y, 0.05), (0.26, 0.03, 0.42), "sznurek", "matowy", segm=10, faza=0.0)
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 2. Bananowy Łuk
def bananowy_luk():
    """Banan jako łuk: gruby żółty łuk banana (najgrubszy przy majdanie, ku końcom cieńszy, ciemne końce), żółte
    ramiona z jaśniejszym połyskiem i cieniem, zielona cięciwa i zielone owijki na końcach."""
    a = _akc("dzungla_bananowy_luk")
    odc = ((0.26, 12, 0.26), (0.26, 18, 0.22), (0.24, 22, 0.17), (0.15, 18, 0.11))
    k = _ramiona(a, odc, "banan", gora=0.0, segm=12)
    a.kula("Srodek", (0, 0, 0.0), (0.25, 0.32, 0.29), "banan", "polysk", segm=12)
    for s, zn in (("gora", 1), ("dol", -1)):                            # połysk po zewnętrznej stronie i cień
        y, z, kat = 0.0, 0.0, 0.0
        for i, (dl, dk, gr) in enumerate(odc[:3]):
            kat += dk
            r = math.radians(kat)
            p0 = (0.0, zn * y, z + gr * 0.32)
            p1 = (0.0, zn * (y + math.cos(r) * dl), z - math.sin(r) * dl + gr * 0.3)
            _pret(a, "Polysk %s %d" % (s, i), p0, p1, gr * 0.35, "banan_jasny", "polysk", segm=8)
            y, z = y + math.cos(r) * dl, z - math.sin(r) * dl
        y, z, kk = k[s]
        a.kula("Koncowka " + s, (0, zn * y, z), (0.09, 0.1, 0.09), "banan_koniec", "matowy", segm=8)
        a.walec("Owijka " + s, (0, zn * (y - 0.05), z + 0.02), (0.1, 0.05, 0.1), "zielona", "matowy",
                rot=(-zn * kk, 0, 0), segm=8, faza=0.0)
    a.kula("Plamka 0", (0.07, 0.35, 0.02), (0.05, 0.08, 0.04), "banan_cien", "matowy", segm=6)
    a.kula("Plamka 1", (-0.06, -0.42, -0.05), (0.04, 0.06, 0.04), "banan_cien", "matowy", segm=6)
    yg, zg, _ = k["gora"]
    a.blok("Cieciwa", (0, 0, zg - 0.01), (0.025, 2 * yg - 0.06, 0.025), "zielona", "matowy", faza=0.0)
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 3. Tęczowy Łuk
def teczowy_luk():
    """Drewniany łuk z wygiętymi końcami, majdan owinięty niebieską tkaniną, przy majdanie pęk kolorowych piór
    (czerwone, żółte, niebieskie, zielone) — w górę i w dół na zewnątrz łuku."""
    a = _akc("dzungla_teczowy_luk")
    _majdan(a, "owijka_nieb", "owijka_nieb_jasna", n=4)
    k = _ramiona(a, ((0.28, 14, 0.1), (0.27, 24, 0.088), (0.17, -26, 0.07)), "teczowe_drewno", segm=10)
    for s, zn in (("gora", 1), ("dol", -1)):
        y, z, _k = k[s]
        _pret(a, "Lok %s" % s, (0, zn * y, z), (0, zn * (y + 0.05), z + 0.08), 0.06, "drewno_ciemne", segm=8, staw=True)
        a.walec("Wiazanie " + s, (0, zn * (y - 0.06), z - 0.02), (0.1, 0.05, 0.1), "drewno_ciemne", "matowy", segm=8,
                faza=0.0)
    yg, zg, _ = k["gora"]
    a.blok("Cieciwa", (0, 0, zg - 0.01), (0.022, 2 * yg - 0.04, 0.022), "cieciwa", "matowy", faza=0.0)
    a.kula("Wezel pior", (0, 0.02, 0.1), (0.1, 0.12, 0.08), "owijka_nieb", "matowy", segm=8)
    for i, (kol, kat, dl, obr) in enumerate((("pioro_r", 150, 0.44, -10), ("pioro_z", 168, 0.4, 10),
                                             ("pioro_n", 190, 0.42, 0), ("pioro_zi", 30, 0.36, 0),
                                             ("pioro_r", 12, 0.32, 15), ("pioro_n", 205, 0.34, -15))):
        with a.uklad(pos=(0.0, 0.02, 0.12), obrot=(kat, obr, 0)):
            a.kula("Pioro %d" % i, (0, dl / 2, 0), (0.035, dl, 0.11), kol, "matowy", segm=10)
            a.blok("Stosina %d" % i, (0.02, dl * 0.45, 0), (0.02, dl * 0.9, 0.02), "kremowe", "matowy", faza=0.0)
    return a


# --------------------------------------------------------------------------- ZWIADOWCA 4. Łuk Jaguara
def luk_jaguara():
    """Łuk w cętki jaguara: złoto-pomarańczowe ramiona z czarnymi plamkami, jadeitowe zakończenia i pierścienie,
    majdan owinięty brązową skórą, złota cięciwa (przedmiot epicki)."""
    a = _akc("dzungla_luk_jaguara")
    _majdan(a, "skora", "skora_ciemna", n=4)
    odc = ((0.28, 14, 0.12), (0.27, 22, 0.1), (0.18, 14, 0.085))
    k = _ramiona(a, odc, "jaguar", segm=10)
    for s, zn in (("gora", 1), ("dol", -1)):
        y, z, kat = 0.17, 0.0, 0.0
        for i, (dl, dk, gr) in enumerate(odc):
            kat += dk
            r = math.radians(kat)
            for j, (t, ob, rx) in enumerate(((0.25, 60, 0.04), (0.55, 200, 0.045), (0.8, 320, 0.038))):
                py, pz = y + math.cos(r) * dl * t, z - math.sin(r) * dl * t
                f = math.radians(ob + 40 * i)
                a.kula("Plamka %s %d%d" % (s, i, j), (gr * 0.48 * math.cos(f), zn * py, pz + gr * 0.48 * math.sin(f)),
                       (rx * 2, rx * 2.4, rx * 2), "plamka", "matowy", segm=6)
            if i < 2:
                a.walec("Pierscien %s %d" % (s, i), (0, zn * (y + math.cos(r) * dl), z - math.sin(r) * dl),
                        (gr + 0.04, 0.05, gr + 0.04), "jadeit", "polysk", rot=(-zn * kat, 0, 0), segm=10, faza=0.0)
            y, z = y + math.cos(r) * dl, z - math.sin(r) * dl
        yk, zk, kk = k[s]
        a.kula("Jadeit " + s, (0, zn * (yk + 0.03), zk - 0.01), (0.13, 0.17, 0.13), "jadeit", "polysk",
               rot=(-zn * kk, 0, 0), segm=10)
        a.kula("Jadeit blask " + s, (0.03, zn * (yk + 0.05), zk + 0.03), (0.04, 0.05, 0.03), "jadeit_jasny", "polysk",
               segm=6)
    for y in (-0.21, 0.21):
        a.walec("Jadeit majdanu", (0, y, 0), (0.17, 0.05, 0.2), "jadeit", "polysk", segm=12, faza=0.0)
    yg, zg, _ = k["gora"]
    a.blok("Cieciwa", (0, 0, zg - 0.01), (0.025, 2 * yg - 0.02, 0.025), "cieciwa_zlota", "metal", faza=0.0)
    return a


# --------------------------------------------------------------------------- MAG 1. Kij do Selfie
def kij_do_selfie():
    """Teleskopowy kij do selfie trzymany jak kostur: czarny gumowy chwyt z niebieskim kapslem, trzy srebrne
    segmenty z pierścieniami, na szczycie uchwyt na telefon (szary telefon w klamrach) i niebieski kryształ zamiast
    lampy. Rodzaj „kij do selfie” (czar jak kostur). Niebieska poświata z ikony to efekt."""
    a = _akc("dzungla_kij_do_selfie")
    a.kula("Kapsel", (0, -0.86, 0), (0.17, 0.12, 0.17), "nieb_kapsel", "polysk", segm=12)
    a.walec("Chwyt", (0, -0.42, 0), (0.16, 0.84, 0.16), "chwyt_czarny", "matowy", segm=12, faza=0.03)
    for i, y in enumerate((-0.7, -0.56, -0.42, -0.28, -0.14)):
        a.walec("Zebro %d" % i, (0, y, 0), (0.17, 0.03, 0.17), "chwyt_czarny", "matowy", segm=12, faza=0.0)
    a.walec("Kolnierz", (0, 0.02, 0), (0.15, 0.06, 0.15), "nieb_kapsel", "polysk", segm=12, faza=0.0)
    for i, (y0, y1, gr) in enumerate(((0.02, 0.8, 0.11), (0.8, 1.48, 0.09), (1.48, 2.06, 0.07))):
        a.walec("Segment %d" % i, (0, (y0 + y1) / 2, 0), (gr, y1 - y0, gr), "kij", "metal", segm=12, faza=0.0)
        a.walec("Pierscien %d" % i, (0, y1, 0), (gr + 0.03, 0.05, gr + 0.03), "kij_ciemny", "metal", segm=12,
                faza=0.01)
    # uchwyt: przegub, klamry i telefon (lekko przechylony), kryształ obok
    a.kula("Przegub", (0, 2.1, 0), (0.12, 0.12, 0.12), "kij_ciemny", "metal", segm=10)
    with a.uklad(pos=(-0.04, 2.4, 0.02), obrot=(0, 0, -18)):
        a.blok("Telefon", (0, 0, 0), (0.42, 0.58, 0.06), "telefon", "polysk", faza=0.05)
        a.blok("Ekran", (0, 0.01, 0.032), (0.35, 0.5, 0.02), "telefon_ekran", "polysk", faza=0.02)
        for zn in (1, -1):
            a.blok("Klamra", (0, zn * 0.28, 0), (0.16, 0.1, 0.11), "kij_ciemny", "metal", faza=0.03)
        a.walec("Obiektyw", (0.12, 0.2, -0.035), (0.07, 0.02, 0.07), "chwyt_czarny", "polysk", rot=(90, 0, 0), segm=10,
                faza=0.0)
    with a.uklad(pos=(0.2, 2.36, 0.06), obrot=(0, 0, -25)):
        _grot(a, "Krysztal gora", (0, 0, 0), 0.22, 0.46, 0.16, "krysztal_nieb", "poswiata")
        _grot(a, "Krysztal dol", (0, 0, 0), 0.22, 0.16, 0.16, "krysztal_nieb", "poswiata", w_dol=True)
        a.blok("Krysztal blask", (-0.03, 0.1, 0.085), (0.04, 0.2, 0.02), "krysztal_nieb_jasny", "swiecacy", faza=0.0)
    with a.uklad(pos=(0.04, 2.46, 0.08), obrot=(0, 0, 22)):
        _grot(a, "Krysztal maly", (0, 0, 0), 0.14, 0.3, 0.12, "krysztal_nieb", "poswiata")
    return a


# --------------------------------------------------------------------------- MAG 2. Kokosowa Laska
def kokosowa_laska():
    """Sękata drewniana laska, na szczycie kokos przywiązany sznurkiem (brązowy, jaśniejsza czapka u góry)
    z pęknięciem, z którego świeci błękitne światło. Złota poświata wokół z ikony to efekt."""
    a = _akc("dzungla_kokosowa_laska")
    pkt = [(0.0, -0.86, 0.0), (0.04, -0.3, 0.0), (-0.03, 0.3, 0.01), (0.04, 0.9, 0.0), (0.0, 1.45, 0.0),
           (0.02, 1.7, 0.0)]
    _galaz(a, "Laska", pkt, 0.17, 0.14, "drewno", segm=10)
    a.walec("Laska ciecie", (0, -0.87, 0), (0.15, 0.03, 0.15), "drewno_ciemne", "matowy", segm=10, faza=0.0)
    for i, (y, x) in enumerate(((-0.45, 0.02), (0.2, -0.01), (0.75, 0.03))):
        a.walec("Kora %d" % i, (x, y, 0), (0.18, 0.04, 0.18), "drewno_ciemne", "matowy", rot=(0, 30 * i, 8), segm=10,
                faza=0.0)
    a.kula("Sek", (0.08, 0.5, 0.02), (0.1, 0.14, 0.1), "drewno_ciemne", "matowy", segm=8)
    for i, y in enumerate((1.58, 1.66, 1.74)):
        a.walec("Wiazanie %d" % i, (0.02, y, 0), (0.2, 0.04, 0.2), "twine", "matowy", rot=(0, 0, 8 - 8 * i), segm=10,
                faza=0.0)
    for zn in (1, -1):
        _pret(a, "Wiazanie kokosa", (0.02, 1.72, zn * 0.06), (zn * 0.0, 1.95, zn * 0.27), 0.04, "twine", segm=6)
    c = (0.02, 2.06, 0.0)
    a.kula("Kokos", c, (0.56, 0.54, 0.56), "kokos", "matowy", segm=14)
    a.kula("Kokos czapka", (c[0], c[1] + 0.06, 0), (0.5, 0.44, 0.5), "kokos_jasny", "matowy", segm=14)
    for i, (x, y) in enumerate(((-0.06, 2.24), (0.08, 2.25), (0.0, 2.3))):   # oczka kokosa
        a.kula("Oczko %d" % i, (x + c[0], y, 0.08 + 0.04 * (i == 2)), (0.05, 0.04, 0.03), "drewno_ciemne", "matowy",
               segm=6)
    # pęknięcie z przodu (+Z): zygzak świecących odcinków
    zyg = [(-0.12, 2.18), (-0.04, 2.1), (-0.08, 2.0), (0.04, 1.94), (0.0, 1.86)]
    for i in range(len(zyg) - 1):
        p0 = (c[0] + zyg[i][0], zyg[i][1], 0.27)
        p1 = (c[0] + zyg[i + 1][0], zyg[i + 1][1], 0.27)
        _wzdluz(a, "Pekniecie %d" % i, p0, p1, 0.05, 0.03, "pekniecie", mat="swiecacy", zapas=0.015)
    return a


# --------------------------------------------------------------------------- MAG 3. Papuzi Kostur
def papuzi_kostur():
    """Sękaty drewniany kostur zakończony drewnianą obręczą ze złotym papuzim jajem w środku; pod obręczą pęk
    kolorowych piór (czerwone, żółte, niebieskie) na sznurku."""
    a = _akc("dzungla_papuzi_kostur")
    pkt = [(0.0, -0.86, 0.0), (0.03, -0.3, 0.0), (-0.03, 0.3, 0.01), (0.04, 0.9, 0.0), (-0.01, 1.4, 0.0),
           (0.0, 1.78, 0.0)]
    _galaz(a, "Kostur", pkt, 0.16, 0.13, "drewno_jasne", segm=10)
    a.kula("Sek", (-0.08, 0.6, 0.02), (0.1, 0.14, 0.1), "drewno", "matowy", segm=8)
    a.walec("Kostur ciecie", (0, -0.87, 0), (0.14, 0.03, 0.14), "drewno", "matowy", segm=10, faza=0.0)
    sx, sy, r = 0.0, 2.14, 0.34
    n = 16
    for k in range(n):
        f0, f1 = 2 * math.pi * k / n - math.pi / 2, 2 * math.pi * (k + 1) / n - math.pi / 2
        p0 = (sx + r * math.cos(f0), sy + r * math.sin(f0), 0.0)
        p1 = (sx + r * math.cos(f1), sy + r * math.sin(f1), 0.0)
        _pret(a, "Obrecz %d" % k, p0, p1, 0.1, "obrecz", segm=8, staw=True)
    a.walec("Tlo", (sx, sy, 0), (0.56, 0.03, 0.56), "kremowe", "matowy", rot=(90, 0, 0), segm=16, faza=0.0)
    a.kula("Jajo", (sx, sy - 0.02, 0.03), (0.24, 0.32, 0.2), "jajo", "metal", segm=14)
    a.kula("Jajo blask", (sx - 0.05, sy + 0.05, 0.12), (0.06, 0.09, 0.03), "jajo_jasne", "swiecacy", segm=8)
    for i, y in enumerate((1.74, 1.82)):
        a.walec("Wiazanie %d" % i, (0, y, 0), (0.19, 0.04, 0.19), "twine", "matowy", rot=(0, 0, 8 - 16 * i), segm=10,
                faza=0.0)
    for i, (kol, kat, dl, z) in enumerate((("pioro_r", 115, 0.42, 0.06), ("pioro_z", 140, 0.4, 0.07),
                                           ("pioro_n", 160, 0.44, 0.08), ("pioro_r", -120, 0.36, 0.06),
                                           ("pioro_n", -145, 0.38, 0.07), ("pioro_z", -165, 0.34, 0.08))):
        _pioro(a, "Pioro %d" % i, (0.0, 1.78, z), kat, dl, 0.11, kol)
    return a


# --------------------------------------------------------------------------- MAG 4. Kostur Złotego Słońca
def kostur_slonca():
    """Złote berło-kostur: smukłe złote drzewce z pierścieniami i owalną głowicą u dołu, na szczycie złote słońce
    (dysk z ośmioma trójkątnymi promieniami) z dużym szmaragdem pośrodku z obu stron (przedmiot epicki)."""
    a = _akc("dzungla_kostur_slonca")
    a.kula("Stopka", (0, -0.85, 0), (0.18, 0.16, 0.18), "zloto", "metal", segm=12)
    a.walec("Drzewce", (0, 0.42, 0), (0.12, 2.4, 0.12), "zloto", "metal", segm=12, faza=0.0)
    a.walec("Owijka", (0, -0.1, 0), (0.15, 0.44, 0.15), "zloto_ciemne", "metal", segm=12, faza=0.02)
    for i, y in enumerate((-0.7, -0.34, 0.14, 0.8, 1.42)):
        a.walec("Pierscien %d" % i, (0, y, 0), (0.17, 0.05, 0.17), "zloto_jasne", "metal", segm=12, faza=0.01)
    a.stozek("Kielich", (0, 1.69, 0), (0.3, 0.14, 0.3), "zloto_ciemne", "metal", gora=1.5, segm=12, faza=0.0)
    c = (0.0, 2.08, 0.0)
    a.walec("Slonce", c, (0.58, 0.14, 0.58), "zloto", "metal", rot=(90, 0, 0), segm=16, faza=0.03)
    a.walec("Slonce brzeg", c, (0.64, 0.08, 0.64), "zloto_ciemne", "metal", rot=(90, 0, 0), segm=16, faza=0.0)
    for k in range(8):
        f = math.radians(k * 45 + 22.5)
        with a.uklad(pos=(c[0] + 0.3 * math.cos(f), c[1] + 0.3 * math.sin(f), 0), obrot=(0, 0, math.degrees(f) - 90)):
            _grot(a, "Promien %d" % k, (0, -0.02, 0), 0.2, 0.2, 0.09, "zloto" if k % 2 else "zloto_jasne", "metal")
    for zn in (1, -1):
        a.kula("Szmaragd", (0, c[1], zn * 0.08), (0.36, 0.36, 0.12), "szmaragd", "polysk", segm=14)
        a.kula("Szmaragd faseta", (0, c[1], zn * 0.12), (0.22, 0.22, 0.06), "szmaragd_jasny", "polysk", segm=10)
        a.kula("Szmaragd blask", (-0.07, c[1] + 0.07, zn * 0.15), (0.06, 0.06, 0.02), "kremowe", "swiecacy", segm=6)
    return a


BUDOWNICZE = {"dzungla_maczeta_turysty": maczeta_turysty, "dzungla_ananasowy_miecz": ananasowy_miecz,
              "dzungla_pierzasta_szabla": pierzasta_szabla, "dzungla_ostrze_slonca": ostrze_slonca,
              "dzungla_luk_z_mapa": luk_z_mapa, "dzungla_bananowy_luk": bananowy_luk,
              "dzungla_teczowy_luk": teczowy_luk, "dzungla_luk_jaguara": luk_jaguara,
              "dzungla_kij_do_selfie": kij_do_selfie, "dzungla_kokosowa_laska": kokosowa_laska,
              "dzungla_papuzi_kostur": papuzi_kostur, "dzungla_kostur_slonca": kostur_slonca}

SLABOSCI = [
    "Propozycja: nazwy i sety z notatki sejfu i zlecenia Pawła (2.12.2026); wygląd według ikon z UI z 29.11 "
    "(arkusz dzungla_5_bronie.jpg).",
    "Epickie bronie z arkusza (Ostrze Słonecznego Kamienia, Łuk Jaguara, Kostur Złotego Słońca); dawne bronie Słońca "
    "z katalogu sklepu zostają w grze jako zwykłe przedmioty krainy.",
    "Poświaty z ikon (kryształ ostrza, kokos, kij do selfie) to efekty — świecą tylko bryły z materiałem świecącym.",
    "Kij do Selfie ma rodzaj „kij_do_selfie”, w walce gra czar kostura (osobny ruch nie jest tani).",
    "Łuki w slocie Weapon trzymane w LEWEJ łapie (jak łuki puli Lv 1–10 i Bagna).",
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
