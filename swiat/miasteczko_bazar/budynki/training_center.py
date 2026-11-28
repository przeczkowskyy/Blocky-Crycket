# -*- coding: utf-8 -*-
"""Training Center — jeden budynek, jedno wejście, trener z oknem stanowisk AFK (D-063, D-141; w mieście wg D-085).

Miętowa bryła z różowym dachem (kod „koło” z palety — koła fortuny na bazarze nie ma, więc kolor jest wolny, a czerwień
zostaje dla karczmy). W środku trener (E → okno sześciu stanowisk AFK w sali obok; do 26.11.2026 na tylnej ścianie
wisiała tablica wyboru mini-gry z sześcioma medalionami — usunięta na polecenie Karola). Do tego słomiany manekin, mata
i worek. Szyld: wielka
hantla przed piętrem i tarcza strzelnicza.

Sala treningowa (25.11.2026, sesja główna Karola i Pawła): budynek rozszerzony „w lewo” (patrząc z uliczki, −x modułu)
o salę na sześć stanowisk treningu AFK Pawła (src/server/TreningAFK.server.luau buduje je w Workspace/TreningAFK;
miejsca: STANOWISKA niżej → znaczniki.json „trening_afk” → src/shared/TreningAFKDane.luau). Lewy bok budynku ma
przejście do sali pod podciągiem, a dach sali to szkło na krokwiach (przezroczystość 0,55 — kamera gracza Roblox,
Poppercam, przechodzi przez części przezroczyste ≥ 0,25, więc nie wjeżdża w sufit i widać przez niego stanowiska).

Duża sala (27.11.2026, polecenie Pawła z rysunkiem: „ta hala ze sprzętami powinna zajmować mniej więcej taki obszar,
żeby było tam dużo przestrzeni” — sala i dom na zachód od niej, do zachodniego brzegu miasta; Karol: „zastosuj się”):
sala sięga od lewej ściany budynku (x −11) do x −51 modułu (40 × 22 st, było 24,2 × 20); w jej miejscu stały dom
zachodni dom_zachod_pn, mur w rogu placyku i drzewo z kulis (uklad.json, generuj.py; opis w README pakietu).
Układ (patrząc z placyku, wschód po prawej):
  • przedsionek przy budynku (x −22,5 … −11): wejście z placyku 11,5 st w przednim boku sali i przejście z budynku —
    z przedsionka widać przez otwarty bok budynku trenera (E → okno ćwiczeń), a w lewo ciągnie się korytarz;
  • korytarz (przejście) wzdłuż sali do zachodniej ściany: 9,3 st między krawędziami mat, lampy nad osią, na końcu
    okno i wielka hantla na ścianie;
  • dwa rzędy po trzy (D-158) wzdłuż długich ścian, maty co 9 st (zasięg E 4,5 nie sięga sąsiada): tylny rząd Siła,
    Inteligencja (twarzą do tylnej ściany) i Szczęście (bokiem, stolik ku zachodniej ścianie); przedni rząd Pancerz
    (twarzą do okna w przednim boku — NPC z pomidorami 11 st przed graczem stoi na placyku), Kondycja i Zręczność
    (bokiem: ławka i bieżnia wzdłuż ściany). Każde stanowisko ma krawędź od strony korytarza wolną: żaden rekwizyt
    z kolizją nie wystaje za matę w stronę przejścia, więc gracz staje przy macie na równej podłodze (wcześniej
    bieżnia i ławka sięgały 0,8–1,2 st za matę i wypychały postać w górę). Krawędzie mat w rzędzie leżą na jednej linii.
  • zejście ze stanowiska w korytarz (ZEJSCIA → D.miejsca[id].zejscie), nie na sąsiednią matę.
Wymiary rekwizytów: src/server/TreningAFK.server.luau (REKWIZYTY; zmierzone w kodzie 27.11.2026 — tabela w README).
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
BUDZET = 460   # 28.11.2026: sala +50% i elewacja low poly (mur pruski, lukarny, okna od środka) — więcej części z założenia
SCIANA, DACH = "tynk_mieta", "dach_kolo"
ZB = -10.0 + 1.2
TRENER = (7.4, -5.6)
STATYSTYKI = ("sila", "kondycja", "inteligencja", "zrecznosc", "szczescie", "pancerz")
# sala treningowa po lewej (układ modułu): x od zachodniej ściany sali do lewego boku budynku, z od tyłu do frontu sali.
# 27.11.2026: x −35,2 → −51,0 (dom zachodni i róg placyku), front z 6,8 → 8,8 (szerszy korytarz; front budynku z = 10).
# Tył bez zmian (−13,2: 0,9 st dalej okap domu z kulis, za salą niewidzialna ściana pola gry).
SALA_X = (-51.0, -11.0)
SALA_Z = (-24.2, 8.8)
# 28.11.2026 (D-168, lista Pawła p. 1: „miejsce treningu większe o ok. 50%, żeby NPC rzucający pomidorami mieścił się
# razem z graczem”): sala głębsza o 11 st w tył (22 → 33 st, 40 × 33 = +50%); tylny rząd z nią (−8,7 → −19,7), korytarz
# 20,3 st. Pancerz przeszedł na zachodni koniec przedniego rzędu, twarzą w głąb sali: NPC 11 st przed graczem stoi
# w środku sali (z −6), z dala od drogi z przedsionka; Zręczność przeszła na jego dawne miejsce (−27).
H_SALI = (17.4, 14.4)           # wysokość ściany tylnej i belki frontu (dach szklany opada ku frontowi)
T_SALI = 1.2
WEJSCIE_SALI = (-22.5, -11.0)   # przedsionek: otwór w przednim boku sali od placyku (x), pod belką
OKNO_PANCERZA = (-30.0, -24.0, 3.0, 10.8)    # okno w przednim boku (do 27.11 przed Pancerzem, od 28.11 przed Zręcznością)
# rzędy: środek mat (z) i korytarz między krawędziami mat (mata z rantem 4,4 × 4,4)
RZAD_TYL, RZAD_PRZOD = -19.7, 5.0
MATA_POL = 2.2
PRZEJSCIE = (RZAD_TYL + MATA_POL, RZAD_PRZOD - MATA_POL)      # −6,5 … 2,8 → 9,3 st
# stanowiska treningu AFK: (id z TreningAFKDane, x, z, obrót względem budynku w stopniach, zejście). Obrót: 0 = twarzą do
# tylnej ściany, 90 = do zachodniej ściany (bokiem do korytarza), 180 = do frontu sali. Zejście = gdzie staje gracz po
# zakończeniu, w układzie stanowiska (x, z; gracz patrzy w −Z, +X po jego prawej) — zawsze w korytarz.
STANOWISKA = (("Sila", -27.0, RZAD_TYL, 0, (0.0, 3.4)), ("Inteligencja", -36.0, RZAD_TYL, 0, (0.0, 3.4)),
              ("Szczescie", -45.0, RZAD_TYL, 90, (-3.4, 0.0)),
              ("Zrecznosc", -27.0, RZAD_PRZOD, 90, (3.4, 0.0)), ("Kondycja", -36.0, RZAD_PRZOD, 90, (3.4, 0.0)),
              ("Pancerz", -45.0, RZAD_PRZOD, 0, (0.0, -3.4)))
# obwiednie rekwizytów z kolizją w układzie stanowiska (x0, x1, z0, z1) bez maty — przepisane z REKWIZYTY w
# src/server/TreningAFK.server.luau (27.11.2026); test pilnuje, żeby nic nie wystawało za matę w stronę korytarza
# i nie wchodziło w ściany ani w sąsiednie stanowiska. Pancerz: NPC (bez kolizji) stoi 11 st przed graczem — od 28.11.2026
# w sali, w korytarzu (wcześniej na placyku za oknem).
REKWIZYTY = {
    "Sila": (2.6, 4.2, -2.8, 1.6),
    "Kondycja": (-2.075, 2.075, -3.05, 3.05),
    "Zrecznosc": (-1.6, 1.6, -3.35, 3.4),
    "Inteligencja": (-4.0, 4.2, -2.7, 1.9),
    "Pancerz": (-3.55, -3.25, -0.15, 0.15),
    "Szczescie": (-1.9, 1.9, -3.9, -1.3),
}
LAMPY_SALI = ((PRZEJSCIE[0] + PRZEJSCIE[1]) / 2.0, (-17.0, -27.0, -36.0, -45.0))   # z osi korytarza i x lamp
OKNA_FRONTU = ((-47.5, 5, None),)                       # przedni bok (strona poza polem gry): x, przechył, okiennica
OKNA_ZACHOD = ((PRZEJSCIE[0] + PRZEJSCIE[1]) / 2.0, -6, DACH)       # zachodnia ściana: okno na osi korytarza
OBRYSY_DODATKOWE = (((SALA_X[0] + SALA_X[1]) / 2.0, (SALA_Z[0] + SALA_Z[1]) / 2.0, SALA_X[1] - SALA_X[0],
                     SALA_Z[1] - SALA_Z[0]),                  # dla bruku: sala to też obrys budynku
                    (SALA_X[1] + 0.6, (SALA_Z[0] - OBRYS[1] / 2.0) / 2.0, 1.2, -OBRYS[1] / 2.0 - SALA_Z[0]))  # prawy bok za budynkiem


def buduj(s, rnd):
    info = wspolne.skorupa(s, rnd, 22, 20, SCIANA, DACH, H0=14.0, otwor=14.0, otwor_x=1.0, H_otw=12.6, hp=5.5,
                           nawis=(2.2, 0.4, 1.0, 0.8), rz_p=-5.0, ry_p=4.0, dach_h=8.0, rz_d=9.0, okap=2.6, podzial=0.6,
                           markiza=(DACH, "biel"), okna_pietra=("prostokat",), duet="rycerz", na_pietrze=_szyld,
                           okna_boczne=(0, 1), otwarty_bok=(-1, ZB, SALA_Z[1]))  # przejście od tylnej ściany budynku
    _sala(s)
    # 26.11.2026 (Karol: „ma tu nie być żadnych tabliczek”, „usuń placeholdery”): tablica wyboru mini-gry z sześcioma
    # medalionami (_tablica_wyboru, _medalion) usunięta — E przy trenerze otwiera okno stanowisk AFK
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


def _sala(s):
    """Duża sala treningowa (27.11.2026) po lewej stronie budynku: posadzka, tylna i zachodnia ściana z cokołem,
    przedni bok z wejściem do przedsionka, oknem Pancerza i oknem nad Zręcznością, dach ze szkła na krokwiach, różowy
    okap i kalenica, lampy nad korytarzem, hantla-szyld nad wejściem i wielka hantla na końcu korytarza. Za tylną ścianą
    budynku prawy bok sali to ściana w linii lewej ściany budynku. Stanowiska stawia skrypt Pawła; tu tylko ich miejsca
    (STANOWISKA → wspolne.DODATKI["trening_afk"])."""
    x0, x1 = SALA_X
    z0, z1 = SALA_Z
    hT, hF = H_SALI
    T = T_SALI
    zb = -OBRYS[1] / 2.0                       # tylna ściana budynku (lico zewnętrzne)
    xr = x1 + T if z0 < zb - 0.05 else x1      # prawy skraj sali za budynkiem
    sx, sz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    dl = z1 - z0
    wa, wb = WEJSCIE_SALI
    oa, ob, oy0, oy1 = OKNO_PANCERZA

    def h_dachu(z):                            # spód szkła dachu nad punktem z (dach opada od tyłu ku frontowi)
        return hF + (hT - hF) * (z1 - z) / dl

    # posadzka na równi z posadzką budynku (ta kończy się na x −10,9)
    s.blok("Posadzka", (sx - 0.05, (Y_PODLOGI - 0.15) / 2.0, sz), (x1 - x0 + 0.1, Y_PODLOGI + 0.15, z1 - z0 - 0.2),
           "drewno_jasne", "WoodPlanks")
    s.blok("Próg", ((wa + wb) / 2.0 + 0.05, 0.125, z1 - 0.3), (wb - wa - 1.4, 0.35, 0.6), "kamien_cokol", "Cobblestone")
    # cokół, ściana tylna, ściana zachodnia (prosta do wysokości frontu + klin pod spadek dachu)
    s.blok("Cokół", ((x0 - 0.25 + xr + (0.25 if xr > x1 else 0.0)) / 2.0, 0.6, z0 + T / 2.0),
           (xr - x0 + 0.25 + (0.25 if xr > x1 else 0.0), 1.4, T + 0.5), "kamien_cokol", "Cobblestone")
    s.blok("Cokół", (x0 + T / 2.0, 0.6, sz), (T + 0.5, 1.4, z1 - z0 + 0.5), "kamien_cokol", "Cobblestone")
    s.blok("Ściana tył", ((x0 + T + xr) / 2.0, hT / 2.0, z0 + T / 2.0), (xr - x0 - T, hT, T), SCIANA)
    s.blok("Ściana bok", (x0 + T / 2.0, hF / 2.0, sz), (T, hF, z1 - z0), SCIANA)
    s.klin("Ściana szczyt", (x0 + T / 2.0, hF + (hT - hF) / 2.0, sz), (T, hT - hF, z1 - z0), SCIANA, rot=(0, 180, 0))
    # przedni bok: pełna ściana od zachodniej ściany do okna Pancerza, okno (parapet + nadproże), filar do wejścia,
    # wejście do przedsionka pod belką (bez słupów)
    zf = z1 - T / 2.0
    for a, b in ((x0 + T, oa), (ob, wa)):
        s.blok("Ściana front", ((a + b) / 2.0, hF / 2.0, zf), (b - a, hF, T), SCIANA)
        s.blok("Cokół", ((a + b) / 2.0, 0.6, zf), (b - a, 1.4, T + 0.5), "kamien_cokol", "Cobblestone")
    s.blok("Parapet", ((oa + ob) / 2.0, oy0 / 2.0, zf), (ob - oa, oy0, T), SCIANA)
    s.blok("Cokół", ((oa + ob) / 2.0, 0.6, zf), (ob - oa, 1.4, T + 0.5), "kamien_cokol", "Cobblestone")
    s.blok("Nadproże okna", ((oa + ob) / 2.0, (oy1 + hF) / 2.0, zf), (ob - oa, hF - oy1, T), SCIANA)
    s.blok("Nadproże", ((wa + x1) / 2.0, hF - 0.6, z1 - 0.5), (x1 - wa, 1.2, 1.0), SCIANA)
    if xr > x1:
        # prawy bok za budynkiem: od tylnej ściany sali do tylnej ściany budynku, w linii jego lewej ściany
        a, b = z0 + T, zb
        h = h_dachu(a)
        s.blok("Cokół", (x1 + T / 2.0, 0.6, (z0 + T + 0.25 + zb - 0.25) / 2.0), (T + 0.5, 1.4, zb - z0 - T - 0.5),
               "kamien_cokol", "Cobblestone")
        s.blok("Ściana bok", (x1 + T / 2.0, h / 2.0, (a + b) / 2.0), (T, h, b - a), SCIANA)
    # nad przejściem z budynku: ściana pod piętrem budynku (zakrywa szczelinę między podciągiem a piętrem) — tylko
    # w obrysie budynku (od jego tylnej ściany do 1,8 st przed frontem sali)
    with s.cechy(kolizja=False):
        s.blok("Kolanko", (x1 - 0.55, (14.0 + hT) / 2.0 + 0.3, (zb - 0.2 + z1 - 1.8) / 2.0),
               (1.1, hT - 14.0 + 0.6, z1 - 1.8 - zb + 0.2), SCIANA)
    with s.cechy(kolizja=False):
        s.blok("Rama otworu", ((wa + x1) / 2.0, hF - 1.35, z1 - 0.45), (x1 - wa, 0.35, 1.15), "tusz")
        s.blok("Rama okna", ((oa + ob) / 2.0, oy0 + 0.15, z1 + 0.05), (ob - oa + 0.6, 0.3, 0.3), "tusz")
        s.blok("Rama okna", ((oa + ob) / 2.0, oy1 - 0.15, z1 + 0.05), (ob - oa + 0.6, 0.3, 0.3), "tusz")
        for x in (oa - 0.15, ob + 0.15):
            s.blok("Rama okna", (x, (oy0 + oy1) / 2.0, z1 + 0.05), (0.3, oy1 - oy0, 0.3), "tusz")
        for x, z in ((x0 + 0.5, z0 + 0.5), (x0 + 0.5, z1 - 0.5), (wa - 0.5, z1 - 0.5)):
            s.blok("Narożnik", (x, (1.3 + hF) / 2.0, z), (1.3, hF - 1.0, 1.3), "tusz")
        s.blok("Narożnik", (x1 - 0.55, (1.3 + hF) / 2.0, z1 - 0.55), (1.1, hF - 1.0, 1.1), "tusz")
        if xr > x1:
            s.blok("Narożnik", (xr - 0.5, (1.3 + hF) / 2.0, z0 + 0.5), (1.3, hF - 1.0, 1.3), "tusz")
        with s.cechy(cien=False):
            s.blok("Pas cienia", (x0 - 0.1, hF - 0.6, sz), (0.2, 0.9, z1 - z0 - 2.0), cien(s, SCIANA))
            s.blok("Pas cienia", ((x0 + wa) / 2.0, hF - 0.6, z1 + 0.1), (wa - x0 - 2.0, 0.9, 0.2), cien(s, SCIANA))
    # okna: przedni bok nad Zręcznością (od strony poza polem gry) i zachodnia ściana na osi korytarza; od środka poświata.
    # Nad tylnym rzędem tylko poświata od środka (tylna ściana patrzy na kulisy — okno z zewnątrz byłoby niewidoczne)
    for x, k, okiennica in OKNA_FRONTU:
        styl.okno(s, (x, 7.5, z1), 3.0, 3.6, skrzynka=True)
    zw, kw, okw = OKNA_ZACHOD
    with s.uklad(pos=(x0, 0, zw), obrot=(0, -90, 0)):
        styl.okno(s, (0, 7.5, 0), 3.0, 3.6, skrzynka=True, okiennice=styl.OKIENNICE)
    # 28.11.2026: nad tylnym rzędem okna od środka z ramą i krzyżem (dotąd same świecące płytki na ścianie)
    for id_, x, z, _, _ in STANOWISKA:
        if z < 0:
            styl.okno(s, (x, 9.6, z0 + T), 2.6, 3.0)
    # 28.11.2026: dywan wzdłuż korytarza (bez kolizji) i półki nad tylnym rzędem (wysoko, bez kolizji)
    styl.dywan(s, ((x0 + x1) / 2.0 - 2.0, Y_PODLOGI, LAMPY_SALI[0]), x1 - x0 - 10.0, 6.0, kolor=DACH)
    for x in (-31.5, -40.5):
        styl.polka_scienna(s, (x, 11.2, z0 + T), 4.0, k=int(-x))
    styl.beczki(s, (x0 + T + 1.4, Y_PODLOGI, z0 + T + 1.4))
    with s.cechy(kolizja=False, cien=False):
        pass
    # etap 2 (28.11.2026): okna od środka z ramą i krzyżem zamiast świecących płytek
    for x, _, _ in OKNA_FRONTU:
        with s.uklad(pos=(x, 0, z1 - T), obrot=(0, 180, 0)):
            styl.okno(s, (0, 7.5, 0), 3.0, 3.6)
    with s.uklad(pos=(x0 + T, 0, zw), obrot=(0, 90, 0)):
        styl.okno(s, (0, 7.5, 0), 3.0, 3.6)

    # koniec korytarza: wielka hantla na zachodniej ścianie nad oknem (widać ją z przedsionka)
    with s.uklad(pos=(x0 + T + 1.7, 12.0, zw), obrot=(0, 90, -8), skala=0.7), s.cechy(kolizja=False):
        _hantla(s)
    # dach: szkło na krokwiach, spadek od tylnej ściany ku frontowi; prawy skraj w piętrze budynku (x1 + 0,3), a za
    # budynkiem nad prawą ścianą sali (xr + 0,3)
    kat = math.degrees(math.atan2(hT - hF, dl))
    L = math.hypot(dl, hT - hF)
    xp = xr + 0.3
    with s.uklad(pos=(sx, (hT + hF) / 2.0 + 0.1, sz), obrot=(kat, 0, 0)):
        s.blok("Szyba dachu", ((x0 + xp) / 2.0 - sx, 0, 0.3), (xp - x0, 0.2, L + 1.0), "D8F2EC", "SmoothPlastic", alfa=0.55)
        with s.cechy(kolizja=False):
            x = x0 + 0.3
            while x < x1 - 3.0:
                s.blok("Belka krokiew", (x - sx, 0.3, 0.3), (0.5, 0.4, L + 1.0), "tusz")
                x += 6.0
            s.blok("Belka krokiew", (x1 - 0.3 - sx, 0.3, 0.3), (0.5, 0.4, L + 1.0), "tusz")
            s.blok("Belka płatew", ((x0 + xp) / 2.0 - sx, 0.3, 0.3), (xp - x0, 0.35, 0.45), "tusz")
            # okap i kalenica od lica zachodniej ściany do xr + 0,6
            s.blok("Okap", ((x0 + xp + 0.3) / 2.0 - sx, 0.05, L / 2.0 + 0.95), (xp + 0.3 - x0, 0.8, 0.7), DACH)
            s.blok("Dach kalenica", ((x0 + xp + 0.3) / 2.0 - sx, 0.25, -L / 2.0 - 0.1), (xp + 0.3 - x0, 0.7, 1.4), DACH)
    # lampy nad osią korytarza (punkt zawieszenia tuż nad spodem szkła)
    zl, xs_l = LAMPY_SALI
    for x in xs_l:
        wspolne.lampa(s, (x, h_dachu(zl) + 0.2, zl), lancuch=1.2)
    # szyld nad wejściem do przedsionka: hantla jak na piętrze budynku (mniejsza)
    with s.uklad(pos=((wa + x1) / 2.0, hF + 1.9, z1 + 0.2), obrot=(0, 0, 6), skala=0.55), s.cechy(kolizja=False):
        _hantla(s)
    # miejsca stanowisk (świat Studio): środek maty na posadzce, obrót stanowiska w stopniach (jak D.obrot u Pawła),
    # kierunek patrzenia gracza, kierunek ku korytarzowi (od środka maty) i zejście w układzie stanowiska
    kx, _, kz = wspolne.kierunek(s, (0, 0, 1))
    ry_bud = math.degrees(math.atan2(kx, kz))
    lista = []
    for id_, x, z, o, zj in STANOWISKA:
        a = math.radians(o)
        # układ stanowiska obrócony o o wokół Y: lokalne (lx, lz) → budynek (lx cos + lz sin, −lx sin + lz cos)
        n = math.hypot(*zj)
        px, pz = zj[0] / n, zj[1] / n
        kor = (px * math.cos(a) + pz * math.sin(a), -px * math.sin(a) + pz * math.cos(a))
        lista.append({"id": id_, "pozycja": wspolne.swiat(s, (x, Y_PODLOGI, z)), "obrot": round(ry_bud + o, 2),
                      "przod": wspolne.kierunek(s, (round(-math.sin(a), 6), 0, round(-math.cos(a), 6))),
                      "korytarz": wspolne.kierunek(s, (round(kor[0], 6), 0, round(kor[1], 6))),
                      "zejscie": [zj[0], zj[1]], "rzad": "tylny" if z < 0 else "przedni"})
    wspolne.DODATKI["trening_afk"] = {
        "opis": "miejsca sześciu stanowisk treningu AFK w dużej sali Training Center (27.11.2026; środek maty na posadzce, "
                "świat Studio; obrot = stopnie obrotu stanowiska w Roblox, gracz patrzy w −Z stanowiska = „przod”; "
                "„korytarz” = kierunek od środka maty ku przejściu między rzędami; „zejscie” = gdzie staje gracz po "
                "treningu, w układzie stanowiska x, z). Wpisane do src/shared/TreningAFKDane.luau (D.miejsca).",
        "przejscie": {"szer": round(PRZEJSCIE[1] - PRZEJSCIE[0], 2), "os_z_modulu": round(LAMPY_SALI[0], 3),
                      "przedsionek": wspolne.swiat(s, ((WEJSCIE_SALI[0] + WEJSCIE_SALI[1]) / 2.0, Y_PODLOGI, z1)),
                      "koniec": wspolne.swiat(s, (x0 + T + 2.0, Y_PODLOGI, LAMPY_SALI[0]))},
        "stanowiska": lista}
