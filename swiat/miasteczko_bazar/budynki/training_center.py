# -*- coding: utf-8 -*-
"""Training Center — budynek z trenerem (E → okno sześciu stanowisk AFK) i OTWARTY PLAC TRENINGOWY obok (29.11.2026).

Miętowa bryła z różowym dachem (kod „koło” z palety). W środku trener (E → okno stanowisk AFK, src/client/
TreningAFKClient.client.luau), słomiany manekin, mata i worek. Szyld: wielka hantla przed piętrem i tarcza strzelnicza.

Plac treningowy (sesja główna Karola i Pawła 29.11.2026, 18:50–19:03): Karol — „zwiększmy sobie plac po prostu
i faktycznie nie róbmy tej ściany, bo gracz patrzy praktycznie w ścianę jak trenuje… wywalamy ściany”; Paweł — „żeby
ona była na otwartej przestrzeni, nie w budynku, żeby te maszyny sobie stały na placu”, „dużo większy, żeby było więcej
przestrzeni pomiędzy tymi treningami”. Dawna sala (40 × 33 st, ściany, szklany dach, 27–28.11.2026) zastąpiona placem
pod gołym niebem 46 × 42 st (+46% powierzchni) po lewej stronie budynku (patrząc z placyku, −x modułu):
  • ubity piasek z kamiennym krawężnikiem, pod każdym stanowiskiem gumowa strefa 10 × 10 st z białą linią;
  • dwa rzędy po trzy stanowiska, środki co 15 st (było 9), wszyscy gracze trenują TWARZĄ KU PLACYKOWI (południe) —
    kamera za plecami patrzy na miasto i fontannę, nie na ścianę; między rzędami pas ok. 13 st, w nim rzucający
    pomidorami (NPC Pancerza, 11 st przed graczem tylnego rzędu);
  • od placyku wejście 25 st szerokości pod bramą z wielką hantlą; tył i zachód zamyka niski płot (kolizja)
    i niewidzialne ściany (generuj.niewidzialne → sciany_placu()), więc kamera nie ma o co się zaczepić;
  • przy płocie: stojak z obciążnikami, worki na ramie, ławki dla widzów, beczki z wodą, stos opon, chorągwie,
    girlandy nad placem, latarnie w narożnikach;
  • zejście ze stanowiska: za plecami albo w bok (ławka i bieżnia leżą wzdłuż kierunku patrzenia) — zawsze na piasek.
Miejsca stanowisk: STANOWISKA → znaczniki.json „trening_afk” → src/shared/TreningAFKDane.luau (D.miejsca).
Wymiary rekwizytów: src/server/TreningAFK.server.luau (REKWIZYTY; zmierzone w kodzie 27.11.2026).
"""
import math
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.krzywe_miasteczko.paleta import cien  # noqa: E402
from swiat.miasteczko_bazar import postacie, styl, wspolne  # noqa: E402
from swiat.miasteczko_bazar.wspolne import Y_PODLOGI  # noqa: E402

NAZWA = "TrainingCenter"
OBRYS = (22, 20)
WYSOKOSC = 30
BUDZET = 700   # 29.11.2026: otwarty plac treningowy (płot, brama, strefy, rekwizyty) i drugie piętro budynku
SCIANA, DACH = "tynk_mieta", "dach_kolo"
ZB = -10.0 + 1.2
TRENER = (7.4, -5.6)
STATYSTYKI = ("sila", "kondycja", "inteligencja", "zrecznosc", "szczescie", "pancerz")
# plac treningowy (układ modułu: x od zachodniego płotu do linii lewej ściany budynku, z od tylnego płotu do frontu
# placu ku placykowi). Tył jak tył dawnej sali (−24,2: dalej kulisy), zachód 6,5 st dalej niż sala (−57,5), front
# 8,7 st dalej (17,5 — ku placykowi; przed fontanną zostaje ok. 9 st wolnego bruku).
PLAC_X = (-57.5, -11.6)
PLAC_Z = (-24.2, 17.5)
WEJSCIE_PLACU = (-36.5, -11.6)     # front placu bez płotu (x): wejście z placyku pod bramą z hantlą
STREFA = 10.0                       # gumowa strefa pod stanowiskiem (bok)
RZAD_TYL, RZAD_PRZOD = -13.5, 6.0
MATA_POL = 2.2
# stanowiska treningu AFK: (id z TreningAFKDane, x, z, obrót względem budynku w stopniach, zejście). Obrót 180 = gracz
# twarzą ku placykowi (+z modułu). Zejście = gdzie staje gracz po zakończeniu, w układzie stanowiska (x, z; gracz patrzy
# w −Z, +X po jego prawej): za plecami (0; 3,4), a przy ławce i bieżni (leżą wzdłuż Z) w bok (3,4; 0).
STANOWISKA = (("Sila", -20.0, RZAD_TYL, 180, (0.0, 3.4)), ("Inteligencja", -35.0, RZAD_TYL, 180, (0.0, 3.4)),
              ("Pancerz", -50.0, RZAD_TYL, 180, (0.0, 3.4)),
              ("Zrecznosc", -20.0, RZAD_PRZOD, 180, (3.4, 0.0)), ("Kondycja", -35.0, RZAD_PRZOD, 180, (3.4, 0.0)),
              ("Szczescie", -50.0, RZAD_PRZOD, 180, (0.0, 3.4)))
# obwiednie rekwizytów z kolizją w układzie stanowiska (x0, x1, z0, z1) bez maty — przepisane z REKWIZYTY w
# src/server/TreningAFK.server.luau (27.11.2026). Pancerz: NPC (bez kolizji) stoi 11 st przed graczem — w pasie między
# rzędami.
REKWIZYTY = {
    "Sila": (2.6, 4.2, -2.8, 1.6),
    "Kondycja": (-2.075, 2.075, -3.05, 3.05),
    "Zrecznosc": (-1.6, 1.6, -3.35, 3.4),
    "Inteligencja": (-4.0, 4.2, -2.7, 1.9),
    "Pancerz": (-3.55, -3.25, -0.15, 0.15),
    "Szczescie": (-1.9, 1.9, -3.9, -1.3),
}
NPC_PANCERZA = 11.0                 # st przed graczem (skrypt Pawła)
# dla zielska i listy obrysów: plac to też obrys budynku
OBRYSY_DODATKOWE = (((PLAC_X[0] + PLAC_X[1]) / 2.0, (PLAC_Z[0] + PLAC_Z[1]) / 2.0, PLAC_X[1] - PLAC_X[0],
                     PLAC_Z[1] - PLAC_Z[0]),)
# zgodność z dawnymi nazwami (próby i narzędzia sprzed 29.11.2026 czytają SALA_* i WEJSCIE_SALI)
SALA_X, SALA_Z, WEJSCIE_SALI = PLAC_X, PLAC_Z, WEJSCIE_PLACU


def sciany_placu():
    """Niewidzialne ściany placu w układzie modułu: (x, z, dł. wzdłuż x, dł. wzdłuż z) — tył, zachód, front od
    zachodniego płotu do wejścia i wschód za budynkiem (od tylnego płotu do tylnej ściany budynku). Stawia je
    generuj.niewidzialne w układzie budynku (obrót jak budynek)."""
    x0, x1 = PLAC_X
    z0, z1 = PLAC_Z
    e = 1.2                                     # ściany 1,2 st za płotem (płot ma kolizję, ściana pilnuje skoku)
    zb = -OBRYS[1] / 2.0
    return (((x0 + x1) / 2.0, z0 - e, x1 - x0 + 2 * e + 2.0, 2.0),
            (x0 - e, (z0 + z1) / 2.0, 2.0, z1 - z0 + 2 * e + 2.0),
            ((x0 - e + WEJSCIE_PLACU[0]) / 2.0, z1 + e, WEJSCIE_PLACU[0] - (x0 - e) + 1.0, 2.0),
            (x1 + 0.4, (z0 - e + zb) / 2.0, 1.2, zb - (z0 - e) + 0.6))


def buduj(s, rnd):
    info = wspolne.skorupa(s, rnd, 22, 20, SCIANA, DACH, H0=14.0, otwor=14.0, otwor_x=1.0, H_otw=12.6, hp=5.5,
                           nawis=(2.2, 0.4, 1.0, 0.8), rz_p=-5.0, ry_p=4.0, dach_h=8.0, rz_d=9.0, okap=2.6, podzial=0.6,
                           markiza=(DACH, "biel"), okna_pietra=("prostokat",), duet="rycerz", na_pietrze=_szyld,
                           okna_boczne=(0, 1), otwarty_bok=(-1, ZB, -ZB))  # przejście z placu treningowego do trenera
    _plac(s)
    # 26.11.2026 (Karol: „ma tu nie być żadnych tabliczek”, „usuń placeholdery”): tablica wyboru mini-gry z sześcioma
    # medalionami usunięta — E przy trenerze otwiera okno stanowisk AFK
    postacie.postac(s, "trener", NAZWA + "/Trener", (TRENER[0], Y_PODLOGI, TRENER[1]), ry=-28)
    wspolne.punkt_e(s, NAZWA, "training_center", (2.6, -1.6), (TRENER[0] - 0.3, Y_PODLOGI + 4.6, TRENER[1] + 0.5),
                    typ="training_center", sklep="training_center", nazwa="Training Center — trener (okno stanowisk AFK)",
                    okno="Okno trenera: sześć stanowisk AFK (src/client/TreningAFKClient.client.luau, Paweł)", postac="trener", model=NAZWA + "/Trener", statystyki=list(STATYSTYKI),
                    kier=(0, 0, 1))
    wspolne.lampa(s, (-3.0, 13.45, -1.0), lancuch=1.6)
    wspolne.lampa(s, (4.5, 13.45, 1.5), lancuch=2.2)
    _sprzet(s)
    zf = info["front"]
    zestaw.lata(s, (11.0, 4.0, 1.5), 2.6, 2.2, "dach_twierdza", ry=90)
    zestaw.wypadniety_klocek(s, (-9.0, 2.3, zf), (-9.8, 0, zf + 1.3), SCIANA)
    zestaw.kwiaty(s, (7.4, 0, zf + 1.3), ry=-3, kolory=("czerwien", "biel"))


def _hantla(s):
    """Hantla 10 × 4 (szyld): drążek metal_ciemny i po dwa krążki w kolorze kodu z rantem tuszem."""
    s.walec("Hantla drążek", (0, 0, 0), 0.45, 9.0, "metal_ciemny", os="x")
    for sx in (-1, 1):
        s.walec("Hantla krążek", (sx * 3.0, 0, 0), 2.0, 1.0, DACH, os="x")
        s.walec("Hantla krążek", (sx * 4.0, 0, 0), 1.6, 0.9, cien(s, DACH, 0.85), os="x")
        s.walec("Hantla rant", (sx * 3.0, 0, 0), 2.2, 0.4, "tusz", os="x")
    s.walec("Hantla uchwyt", (0, 0, 0), 0.55, 3.0, "biel", os="x")


def _szyld(s, p):
    wspolne.szyld_na_pietrze(s, p, 0.2 * p["W1"], _hantla, skala=1.0, ry=24, rz=12, wysun=2.4)
    with s.uklad(pos=(-0.05 * p["W1"], p["hp"] * 0.48, p["D1"] / 2.0 + 0.2), obrot=(0, 0, 8)), s.cechy(kolizja=False):
        s.walec("Tarcza strzelnicza", (0, 0, 0.0), 2.5, 0.3, "tusz", os="z")
        s.walec("Tarcza strzelnicza", (0, 0, 0.15), 2.2, 0.3, "biel", os="z")
        s.walec("Tarcza strzelnicza", (0, 0, 0.3), 1.45, 0.3, DACH, os="z")
        s.walec("Tarcza strzelnicza", (0, 0, 0.45), 0.7, 0.3, "biel", os="z")
        with s.uklad(pos=(0.3, 0.2, 0.6), obrot=(-20, 25, 0)):
            s.blok("Strzała", (0, 0, 1.6), (0.35, 0.35, 3.2), "drewno_jasne")
            s.blok("Strzała lotka", (0, 0, 3.0), (0.25, 1.1, 1.0), "zloto")


def _sprzet(s):
    with s.cechy(kolizja=False, cien=False):
        s.blok("Mata", (-1.5, Y_PODLOGI + 0.06, 1.5), (9.0, 0.12, 7.0), cien(s, DACH, 0.9), "Fabric")
        s.blok("Mata pas", (-1.5, Y_PODLOGI + 0.1, 1.5), (9.4, 0.1, 0.6), "biel", "Fabric")
    # słomiany manekin z tarczą (prawa strona głównej izby, między trenerem a workiem, poza osią wejście → tablica).
    # 26.11.2026: z lewego przodu (−5,9; 5,0) przeniesiony tutaj — kamera gracza za plecami na stoisku E trenera
    # stała w głowie manekina (próba bazaru B06: zasłona „Manekin głowa”; części bez kolizji Poppercam nie omija)
    with s.uklad(pos=(7.6, Y_PODLOGI, 0.5), obrot=(0, -30, 0)):
        s.blok("Manekin podstawa", (0, 0.3, 0), (2.4, 0.6, 2.4), "drewno_ciemne", "Wood")
        with s.cechy(kolizja=False):
            s.blok("Manekin słup", (0, 2.5, 0), (0.5, 4.0, 0.5), "drewno", "Wood")
            s.blok("Manekin słoma", (0, 5.2, 0), (2.4, 3.0, 1.6), "dach_stajnia", rot=(0, 0, 6))
            s.blok("Manekin rzemień", (0, 5.2, 0), (2.5, 0.5, 1.7), "drewno_ciemne", rot=(0, 0, 32))
            s.blok("Manekin głowa", (0.2, 7.4, 0), (1.6, 1.6, 1.4), "biel", rot=(0, 0, -8))
            s.walec("Manekin cel", (0, 5.3, 0.85), 0.8, 0.2, DACH, os="z")
            s.blok("Manekin ramię", (0, 6.1, 0), (4.2, 0.5, 0.5), "drewno", "Wood", rot=(0, 0, -10))
    # worek treningowy (wisi ze stropu, spód nad głową gracza); stojak z hantlami spod lewej ściany zastąpiła sala
    with s.cechy(kolizja=False):
        s.blok("Worek lina", (6.8, 12.1, 5.0), (0.25, 2.4, 0.25), "tusz")
        s.walec("Worek", (6.8, 8.6, 5.0), 1.15, 4.6, "drewno_jasne", os="y")
        s.walec("Worek pas", (6.8, 9.6, 5.0), 1.22, 0.4, DACH, os="y")


# kolory stanowisk (TreningAFKDane.stanowiska[].kolor) — obwódka strefy w kolorze maty Pawła
KOLORY_STANOWISK = {"Sila": "EC6056", "Kondycja": "78D278", "Pancerz": "96A0B9", "Zrecznosc": "FFC05A",
                    "Inteligencja": "6EAAFF", "Szczescie": "BE78F0"}
# pas między rzędami (z modułu) — od przedniej krawędzi stref tylnego rzędu do tylnej krawędzi stref przedniego rzędu
PRZEJSCIE = (RZAD_TYL + STREFA / 2.0, RZAD_PRZOD - STREFA / 2.0)
PLOT_SLUPEK, PLOT_ZERDZ, PLOT_CZAPKA = "4A3328", "8A5A3A", "F2ECE0"


def _plot(s, a, b, krok=3.6):
    """Płot placu od punktu a do b (x, z modułu): słupki co ok. krok z białą czapką, dwie żerdzie. Kolizja (gracz nie
    wychodzi poza plac; skok pilnuje niewidzialna ściana za płotem)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ry = math.degrees(math.atan2(dx, dz))
    n = max(1, int(round(L / krok)))
    with s.uklad(pos=((a[0] + b[0]) / 2.0, 0, (a[1] + b[1]) / 2.0), obrot=(0, ry, 0)):
        for i in range(n + 1):
            zz = -L / 2.0 + i * L / n
            s.blok("Płot słupek", (0, 1.7, zz), (0.7, 3.4, 0.7), PLOT_SLUPEK)
            with s.cechy(kolizja=False):
                s.blok("Czapka słupka", (0, 3.5, zz), (0.9, 0.25, 0.9), PLOT_CZAPKA)
        for y in (1.3, 2.6):
            s.blok("Płot żerdź", (0, y, 0), (0.3, 0.45, L), PLOT_ZERDZ, "WoodPlanks")


def _strefa(s, id_, x, z):
    """Gumowa strefa stanowiska 10 × 10 st (wierzch = posadzka, maty Pawła leżą na niej) z obwódką w kolorze stanowiska
    i trójkątami w narożnikach. Płasko, bez kolizji i cienia."""
    k = KOLORY_STANOWISK.get(id_, "F2ECE0")
    p = STREFA / 2.0
    with s.cechy(kolizja=False, cien=False):
        s.blok("Mata strefy", (x, Y_PODLOGI - 0.05, z), (STREFA, 0.1, STREFA), "4B505E", "Fabric")
        for sx, sz, w, d in ((0, -1, STREFA, 0.4), (0, 1, STREFA, 0.4), (-1, 0, 0.4, STREFA - 0.8), (1, 0, 0.4, STREFA - 0.8)):
            s.blok("Linia strefy", (x + sx * (p - 0.2), Y_PODLOGI - 0.02, z + sz * (p - 0.2)), (w, 0.08, d), k)
        for sx in (-1, 1):
            for sz in (-1, 1):
                s.blok("Linia strefy róg", (x + sx * (p - 1.0), Y_PODLOGI - 0.01, z + sz * (p - 1.0)), (1.2, 0.08, 1.2), k,
                       rot=(0, 45, 0))


def _stojak_obciaznikow(s, pos, ry=0.0):
    """Stojak z obciążnikami (talerze w kolorach stanowisk) — rekwizyt przy płocie, kolizja ma rama."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        s.blok("Stojak", (0, 1.6, 0), (5.2, 0.4, 1.4), "6B4630", "Wood")
        for x in (-2.4, 2.4):
            s.blok("Słupek stojaka", (x, 1.6, 0), (0.4, 3.2, 1.4), "3E2A22")
        with s.cechy(kolizja=False):
            for i, (x, r, k) in enumerate(((-1.7, 1.3, "EC6056"), (-0.6, 1.1, "6EAAFF"), (0.5, 0.95, "FFC05A"), (1.5, 0.8, "78D278"))):
                s.walec("Hantla krążek", (x, 1.8 + r, 0), r, 0.5, k, os="x")
                s.walec("Hantla rant", (x, 1.8 + r, 0), r * 0.35, 0.6, "3A3A44", os="x")
            for i, x in enumerate((-1.8, -0.6, 0.6, 1.8)):
                with s.uklad(pos=(x, 0.6, 0.0), obrot=(0, 90, 0)):
                    s.walec("Hantelka drążek", (0, 0, 0), 0.15, 1.2, "8E8A96", os="x")
                    for ex in (-0.5, 0.5):
                        s.walec("Hantelka krążek", (ex, 0, 0), 0.38, 0.3, "3A3A44", os="x")


def _rama_workow(s, pos, ry=0.0):
    """Drewniana rama z dwoma wiszącymi workami treningowymi (kolizja: słupy ramy)."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        for x in (-3.0, 3.0):
            s.blok("Słup ramy", (x, 4.0, 0), (0.7, 8.0, 0.7), "3E2A22")
        with s.cechy(kolizja=False):
            s.blok("Belka ramy", (0, 8.2, 0), (7.2, 0.7, 0.8), "3E2A22")
            for x, k in ((-1.5, "EC6056"), (1.5, "FFC05A")):
                s.blok("Worek lina", (x, 7.0, 0), (0.2, 1.8, 0.2), "2E2022")
                s.walec("Worek", (x, 4.4, 0), 0.95, 3.6, "D9C9A3", os="y")
                s.walec("Worek pas", (x, 5.6, 0), 1.0, 0.35, k, os="y")
                s.walec("Worek pas", (x, 3.2, 0), 1.0, 0.35, k, os="y")


def _opony(s, pos):
    """Stos opon (trening siłowy) — bez kolizji poza dolną oponą."""
    x, y, z = pos
    s.walec("Opona", (x, y + 0.45, z), 1.6, 0.9, "2E2E34", os="y")
    with s.cechy(kolizja=False):
        s.walec("Opona", (x + 0.3, y + 1.35, z - 0.2), 1.5, 0.9, "34343C", os="y", rot=(4, 0, 6))
        s.walec("Opona środek", (x, y + 0.92, z), 0.8, 0.06, "1A1A1E", os="y")
        s.walec("Opona", (x + 2.9, y + 0.45, z + 1.2), 1.4, 0.9, "2E2E34", os="y", rot=(0, 0, 3))


def _brama(s, xa, xb, z):
    """Brama wejścia z placyku: dwa słupy z kolizją, belka bez kolizji (kamera przechodzi), wielka hantla na środku
    i chorągiewki w kolorach stanowisk."""
    h = 12.5
    for x in (xa, xb):
        s.blok("Słup bramy", (x, h / 2.0, z), (1.4, h, 1.4), "3E2A22")
        s.blok("Cokół kamienny bramy", (x, 0.9, z), (2.2, 1.8, 2.2), "B4AEBE")
        with s.cechy(kolizja=False):
            s.blok("Czapka słupka", (x, h + 0.25, z), (1.8, 0.5, 1.8), PLOT_CZAPKA)
            s.kula("Kula słupka", (x, h + 1.1, z), 1.3, "zloto")
    with s.cechy(kolizja=False):
        s.blok("Belka bramy", ((xa + xb) / 2.0, h - 0.9, z), (xb - xa + 1.0, 1.2, 1.0), "8A5A3A")
        s.blok("Belka bramy", ((xa + xb) / 2.0, h - 2.2, z), (xb - xa - 0.6, 0.5, 0.6), "3E2A22")
        n = 9
        for i in range(n):
            x = xa + (i + 0.5) * (xb - xa) / n
            k = tuple(KOLORY_STANOWISK.values())[i % 6]
            s.klin("Chorągiewka", (x, h - 3.0, z), (0.25, 1.8, 1.5), k, "Fabric", rot=(180, 90, 0))
        with s.uklad(pos=((xa + xb) / 2.0, h + 1.9, z), obrot=(0, 0, 0), skala=0.9):
            _hantla(s)


def _plac(s):
    """Otwarty plac treningowy (29.11.2026) po lewej stronie budynku: ubity piasek, strefy stanowisk, płot z tyłu,
    od zachodu i na zachodniej części frontu, brama z hantlą nad wejściem z placyku, rekwizyty przy płocie, girlandy.
    Stanowiska stawia skrypt Pawła; tu tylko ich miejsca (STANOWISKA → wspolne.DODATKI["trening_afk"])."""
    x0, x1 = PLAC_X
    z0, z1 = PLAC_Z
    sx, sz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    wa, wb = WEJSCIE_PLACU
    yp = Y_PODLOGI
    # nawierzchnia: ubity piasek (nazwa „Wybieg” → tekstura piasku), wierzch tuż pod strefami stanowisk
    s.blok("Wybieg", (sx, (yp - 0.03) / 2.0, sz), (x1 - x0, yp - 0.03, z1 - z0), "D8C49A")
    # kamienny krawężnik pod płotem (tył, zachód, zachodnia część frontu) — niski, bez kolizji
    with s.cechy(kolizja=False):
        for (a, b) in (((x0, z0), (x1, z0)), ((x0, z0), (x0, z1)), ((x0, z1), (wa, z1))):
            dl = math.hypot(b[0] - a[0], b[1] - a[1]) + 0.9
            ry = 0 if a[1] == b[1] else 90
            s.blok("Cokół kamienny krawężnik", ((a[0] + b[0]) / 2.0, 0.25, (a[1] + b[1]) / 2.0), (dl, 0.5, 0.9), "B4AEBE",
                   rot=(0, ry, 0))
    # płot: tył, wschód za budynkiem (do tylnej ściany budynku), zachód, front od zachodu do wejścia
    zb = -OBRYS[1] / 2.0
    _plot(s, (x0, z0), (x1, z0))
    _plot(s, (x1, z0), (x1, zb), krok=3.4)
    _plot(s, (x0, z0), (x0, z1))
    _plot(s, (x0, z1), (wa, z1))
    _brama(s, wa + 0.7, x1 - 0.7, z1)
    # strefy stanowisk
    for id_, x, z, _, _ in STANOWISKA:
        _strefa(s, id_, x, z)
    # rekwizyty przy płocie (poza strefami i pasem między rzędami)
    _stojak_obciaznikow(s, ((STANOWISKA[0][1] + STANOWISKA[1][1]) / 2.0, yp, z0 + 1.6))
    _rama_workow(s, ((STANOWISKA[1][1] + STANOWISKA[2][1]) / 2.0, yp, z0 + 1.8))
    zestaw.lawka(s, (x0 + 1.6, yp, (PRZEJSCIE[0] + PRZEJSCIE[1]) / 2.0), ry=90)    # zachodni koniec pasa, ku placowi
    zestaw.lawka(s, (-44.0, yp, z1 - 2.2), ry=180)                              # przy froncie, twarzą do stanowisk
    styl.beczki(s, (x1 - 2.4, yp, z0 + 2.4))
    _opony(s, (x0 + 2.6, yp, z1 - 3.4))
    for (x, z, k, w, r) in ((x0 + 0.6, z0 + 0.6, "dach_kolo", 13.0, 45), (x1 - 0.8, z0 + 0.6, "dach_twierdza", 12.0, 135),
                            (x0 + 0.6, z1 - 0.6, "dach_twierdza", 12.5, -45)):
        zestaw.choragiew(s, (x, 0, z), kolor=k, wys=w, ry=r)
    styl.latarnia(s, (x0 + 1.2, 0, z0 + 4.0), ry=90)
    styl.latarnia(s, (STANOWISKA[1][1], 0, z0 + 1.0), ry=180)
    # girlandy chorągiewek nad placem (na krzyż, od masztów chorągwi; wysoko, bez kolizji)
    wspolne.girlanda(s, (x0 + 0.9, 11.8, z0 + 0.9), (x1 - 1.6, 10.8, z1 - 2.6),
                     ("EC6056", "FFC05A", "6EAAFF"), ugiecie=2.2, n=13)
    wspolne.girlanda(s, (x0 + 0.9, 11.4, z1 - 0.9), (x1 - 1.1, 11.0, z0 + 0.9),
                     ("78D278", "BE78F0", "96A0B9"), ugiecie=2.2, n=13)
    # miejsca stanowisk (świat Studio): środek maty na posadzce, obrót stanowiska w stopniach (jak D.obrot u Pawła),
    # kierunek patrzenia gracza, kierunek ku zejściu (od środka maty) i zejście w układzie stanowiska
    kx, _, kz = wspolne.kierunek(s, (0, 0, 1))
    ry_bud = math.degrees(math.atan2(kx, kz))
    lista = []
    for id_, x, z, o, zj in STANOWISKA:
        a = math.radians(o)
        n = math.hypot(*zj)
        px, pz = zj[0] / n, zj[1] / n
        kor = (px * math.cos(a) + pz * math.sin(a), -px * math.sin(a) + pz * math.cos(a))
        lista.append({"id": id_, "pozycja": wspolne.swiat(s, (x, Y_PODLOGI, z)), "obrot": round((ry_bud + o + 180) % 360 - 180, 2),
                      "przod": wspolne.kierunek(s, (round(-math.sin(a), 6), 0, round(-math.cos(a), 6))),
                      "korytarz": wspolne.kierunek(s, (round(kor[0], 6), 0, round(kor[1], 6))),
                      "zejscie": [zj[0], zj[1]], "rzad": "tylny" if z < 0 else "przedni"})
    wspolne.DODATKI["trening_afk"] = {
        "opis": "miejsca sześciu stanowisk treningu AFK na otwartym placu treningowym przy Training Center (29.11.2026; "
                "środek maty na posadzce, świat Studio; obrot = stopnie obrotu stanowiska w Roblox, gracz patrzy w −Z "
                "stanowiska = „przod” — ku placykowi; „korytarz” = kierunek od środka maty ku miejscu zejścia; „zejscie” = "
                "gdzie staje gracz po treningu, w układzie stanowiska x, z). Wpisane do src/shared/TreningAFKDane.luau (D.miejsca).",
        "przejscie": {"szer": round(PRZEJSCIE[1] - PRZEJSCIE[0], 2), "os_z_modulu": round((PRZEJSCIE[0] + PRZEJSCIE[1]) / 2.0, 3),
                      "przedsionek": wspolne.swiat(s, ((wa + wb) / 2.0, Y_PODLOGI, z1)),
                      "koniec": wspolne.swiat(s, (x0 + 3.0, Y_PODLOGI, (PRZEJSCIE[0] + PRZEJSCIE[1]) / 2.0)),
                      "opis": "przedsionek = środek wejścia z placyku (pod bramą), koniec = zachodni koniec pasa między rzędami"},
        "plac": {"x_modulu": list(PLAC_X), "z_modulu": list(PLAC_Z), "wejscie_x_modulu": list(WEJSCIE_PLACU),
                 "naroza": [wspolne.swiat(s, (x, 0.0, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]},
        "stanowiska": lista}
