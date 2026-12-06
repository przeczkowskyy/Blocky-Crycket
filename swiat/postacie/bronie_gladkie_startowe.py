# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — BROŃ STARTOWA WOJOWNIKA „Kamień na Kijku” (Paweł 6.12.2026: „wojownik powinien na start mieć tylko
ten kamień na kijku jako broń… zrób nową broń dla wojownika na lvl 1”). Status: propozycja.

Według ikony UI `assets/processed/ItemStoneOnStick.png` (Higgsfield, nano_banana_2_1, 1 wariant, ref KeyArt +
ItemStickWand): szary otoczak przywiązany sznurkiem na krzyż do sękatego kija, kij przechodzi przez kamień i wystaje
ściętym końcem, owijka sznurka pod kamieniem i na rękojeści, dwa sęki w połowie kija.

Bryły w układzie danych (studa, Y w górę wzdłuż broni, przód +Z, (0, 0, 0) = środek pięści):
  kij     — loft wzdłuż lekko falującej linii, kora w 3 tonach, jasne ścięcia na końcach;
  kamien  — bryła obrotowa z profilu superelipsy spłaszczona do półosi (otoczak), jaśniejszy wierzch, ciemny spód;
  sznurek — dwa pierścienie na krzyż wokół kamienia (jak X na ikonie), owijka pod kamieniem, owijka rękojeści;
  seki    — dwa krótkie ścięte sęki w połowie kija.
Chwyt rodzaju „miecz” (pałka trzymana jak miecz, ruch ataku miecza — kot_bronie.RUCH).

    python -B swiat/postacie/bronie_gladkie_startowe.py wszystko    # Blender: GLB, rendery, kontrola, plansza
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

ID = "kot_rycerz_kamien_na_kijku"
IKONA = os.path.join(REPO, "assets", "processed", "ItemStoneOnStick").replace("\\", "/")


def _r(v, n=4):
    return round(float(v), n)


def _pierscien(c, e1, e2, rx, ry, n=36):
    """Zamknięta pętla wokół środka c w płaszczyźnie (e1, e2) o półosiach rx, ry."""
    return [[_r(c[k] + rx * math.cos(2 * math.pi * i / n) * e1[k] + ry * math.sin(2 * math.pi * i / n) * e2[k])
             for k in range(3)] for i in range(n + 1)]


def _owijka(nazwa, y0, y1, r, zwoje):
    """Owijka sznurka na kiju: walec z pasami (zwoje) w dwóch tonach."""
    pkt = [[0.0, _r(y0 + (y1 - y0) * i / 6.0), 0.0] for i in range(7)]
    tony = [{"ton": "sznurek_ciemny", "t": [_r((k + 0.78) / zwoje), _r((k + 1.0) / zwoje)]} for k in range(zwoje)]
    tony.append({"ton": "sznurek_jasny", "kat": [150, 210]})
    return {"typ": "loft", "nazwa": nazwa, "punkty": pkt, "a": r, "b": r, "n": 2.0, "segm": 14, "szer": (1, 0, 0),
            "konce": ["plaski", "plaski"], "ton": "sznurek", "tony": tony, "bez_decymacji": True}


def kamien_na_kijku():
    # ---- wymiary (studa): cała broń ok. 2,3 — krótsza niż miecze puli (2,6), kamień szeroki jak na ikonie
    y_dol, y_gora = -0.46, 1.86            # końce kija (dół pod pięścią, góra wystaje nad kamieniem)
    c_kam = (0.0, 1.40, 0.0)               # środek kamienia
    kx, ky, kz = 0.50, 0.40, 0.37          # półosie kamienia
    r_kij = 0.085
    czesci = []
    # ---- kij: lekko falujący (sęki, ręczna robota), cieńszy ku górze
    n = 12
    pkt, rr = [], []
    for i in range(n + 1):
        t = i / float(n)
        y = y_dol + (y_gora - y_dol) * t
        x = 0.018 * math.sin(t * 2.6 * math.pi)
        z = 0.012 * math.sin(t * 1.7 * math.pi + 0.8)
        pkt.append([_r(x), _r(y), _r(z)])
        rr.append(_r(r_kij * (1.08 - 0.16 * t) * (1.0 + 0.05 * math.sin(t * 9.0))))
    czesci.append({"typ": "loft", "nazwa": "kij", "punkty": pkt, "a": rr, "b": [_r(v * 0.95) for v in rr], "n": 2.0,
                   "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "kora",
                   "tony": [{"ton": "kora_ciemna", "kat": [300, 60]}, {"ton": "kora_jasna", "kat": [150, 210]},
                            {"ton": "ciecie", "koniec": True, "t": [0.0, 1.0]}],
                   "waga_budzetu": 1.0})
    # ---- sęki w połowie kija (ścięte, jasny koniec)
    for nazwa, y, kier, dl in (("sek prawy", 0.52, (1.0, 0.55, 0.15), 0.17), ("sek lewy", 0.30, (-1.0, 0.35, -0.2), 0.12)):
        d = math.sqrt(sum(v * v for v in kier))
        k = [v / d for v in kier]
        p0 = [0.0, y, 0.0]
        p1 = [_r(p0[i] + k[i] * (r_kij + dl)) for i in range(3)]
        pm = [_r(p0[i] + k[i] * (r_kij + dl) * 0.5) for i in range(3)]
        czesci.append({"typ": "loft", "nazwa": nazwa, "punkty": [p0, pm, p1], "a": [0.058, 0.05, 0.045],
                       "b": [0.055, 0.047, 0.042], "n": 2.0, "segm": 10, "szer": (0, 0, 1),
                       "konce": ["kopula", "plaski"], "ton": "kora",
                       "tony": [{"ton": "kora_ciemna", "kat": [300, 60]}, {"ton": "ciecie", "koniec": True, "t": [0.6, 1.0]}]})
    # ---- kamień: bryła obrotowa z profilu superelipsy (zaokrąglony „kanciasty” otoczak jak na ikonie), spłaszczona
    #      skalą do półosi kx, ky, kz; jasny wierzch, ciemny spód, odprysk z przodu (metaballe zmniejszały kamień
    #      względem półosi i sznurek odstawał — 6.12 pierwsza próba)
    prof = []
    for i in range(15):
        y = -1.0 + 2.0 * i / 14.0
        prof.append([_r((1.0 - abs(y) ** 3.2) ** (1 / 3.2)), _r(y)])
    czesci.append({"typ": "obrot", "nazwa": "kamien", "profil": prof, "srodek": [_r(v) for v in c_kam],
                   "skala": [kx, ky, kz], "rot": [0, 0, 6], "segm": 28, "ton": "kamien",
                   "tony": [{"ton": "kamien_jasny", "ny": [0.55, 1.0]}, {"ton": "kamien_ciemny", "ny": [-1.0, -0.5]}],
                   "kropki": [{"kier": [0.55, -0.35, 0.75], "r": 14, "ton": "kamien_ciemny"},
                              {"kier": [-0.5, 0.45, 0.75], "r": 9, "ton": "kamien_jasny"}],
                   "waga_budzetu": 1.2})
    # ---- sznurek na krzyż wokół kamienia (X z przodu, jak na ikonie)
    r_sz = 0.032
    for nazwa, a in (("sznurek krzyz 1", 38.0), ("sznurek krzyz 2", -38.0)):
        e1 = (math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0)
        e2 = (0.0, 0.0, 1.0)
        rx = 1.0 / math.hypot(e1[0] / kx, e1[1] / ky) + 0.025   # promień elipsy kamienia w kierunku e1
        pkt = _pierscien(c_kam, e1, e2, rx, kz + 0.025)
        normalna = (_r(e1[1]), _r(-e1[0]), 0.0)           # oś przekroju: normalna płaszczyzny pętli
        czesci.append({"typ": "loft", "nazwa": nazwa, "punkty": pkt, "a": r_sz, "b": r_sz, "n": 2.0, "segm": 8,
                       "szer": normalna, "konce": ["plaski", "plaski"], "ton": "sznurek",
                       "tony": [{"ton": "sznurek_jasny", "ny": [0.5, 1.0]}], "bez_decymacji": True})
    # ---- owijki: pod kamieniem (wiązanie) i na rękojeści (chwyt w środku owijki)
    czesci.append(_owijka("owijka pod kamieniem", c_kam[1] - ky - 0.17, c_kam[1] - ky + 0.06, r_kij + 0.028, 5))
    czesci.append(_owijka("owijka rekojesci", -0.30, 0.22, r_kij + 0.022, 9))
    paleta = {"kora": "8A5434", "kora_ciemna": "5C3620", "kora_jasna": "A86C44", "ciecie": "E8C28E",
              "kamien": "8E9BAD", "kamien_jasny": "B9C4D2", "kamien_ciemny": "62708A",
              "sznurek": "C9A46A", "sznurek_jasny": "E2C58F", "sznurek_ciemny": "8E6E3E"}
    return {"id": ID, "klucz": IKONA, "paleta": paleta, "budzet": 3400, "czesci": czesci,
            "zaczep": "RightGripAttachment", "skala_px": 1.0,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -40), "kamera": (0.0, 0.3, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 80, -40), "kamera": (0.0, 0.3, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-25, -40, -30), "kamera": (0.0, 0.25, 1.0)}]}


# =========================================================================== katalog (dopisywany do bronie_gladkie)
BRONIE = {ID: kamien_na_kijku}
# rodzaj broni w walce = „mlot” (kot_bronie.py: uderzenie z góry — młot, maczuga, kij z kamieniem), więc kontrola
# liczy też klip atak_mlot; „atak” zostaje, bo grają go umiejętności wspólne klasy
AKTORZY = {ID: {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": ("idle_miecz", "chod", "atak", "atak_mlot"),
                "atak": ("atak_mlot", 12),
                "spoczynek": ("idle_miecz", 0), "kamera": (-0.85, 0.24, 0.62)}}
NAZWY = {ID: "Kamień na Kijku"}
KLUCZE = {ID: IKONA}
# pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny): rodzajowy „miecz” wbijał kamień w głowę kota (chód −0,12,
# atak −0,16); przeszukanie siatki pochyleń 6.12.2026 (każda klatka spoczynku, chodu i ataku Kota-Wojownika):
# chód +0,13, spoczynek +0,11, atak +0,11, ziemia +0,11 studa.
POCHYLENIE = {ID: (0.0, 15.0, -10.0, 0.0)}


# =========================================================================== gra (D-240, Paweł 6.12.2026)
# Broń TYLKO NA START: jest w zestawie podstawowym Wojownika (swiat/kowal_proba/ustawienia.json → podstawowe) zamiast
# Miecza ze Sztachety, nie wypada z walk ani z kuźni i stoi poza drabinką „poziom, cena i moc rosną” (znacznik
# tylko_start w katalogu). Liczby jak dotychczasowa broń startowa (Miecz ze Sztachety: Lv 1, Broń +1) — wzór postaci
# i pierwsze walki bez zmian; cena symboliczna (przedmiotu nie da się kupić w oknach, pole musi być ≥ 1).
GRA = {"klasa": "wojownik", "chwyt": "miecz", "rodzaj": "mlot", "poziom": 1, "cena": 20,
       "baza": {"bron": 1}, "krok": {"bron": 1}, "stopien": "las", "pula": "Lv 1-10",
       "ikona": "assets/processed/ItemStoneOnStick.png", "ikona_manifest": "ItemStoneOnStick"}


def _ikona_roblox():
    """rbxassetid ikony z assets/manifest.json (None, póki ikona nie jest wgrana — okna rysują kafelek z nazwą)."""
    import json
    try:
        with open(os.path.join(REPO, "assets", "manifest.json"), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    wpisy = m.get("assets", m) if isinstance(m, dict) else m
    if isinstance(wpisy, dict):
        w = wpisy.get(GRA["ikona_manifest"])
    else:
        w = next((x for x in wpisy if x.get("name") == GRA["ikona_manifest"]), None)
    obraz = (w or {}).get("roblox_image")
    return ("rbxassetid://%s" % obraz) if obraz else None


def bronie_do_gry():
    """Broń startowa w grze: lista słowników jak bronie_setow.bronie_do_gry (id, nazwa, klasa, chwyt, rodzaj, glb…)
    plus liczby i korekta chwytu kota. Czytają: bronie_klas_sklep.py (katalog kowala, znacznik tylko_start),
    bronie_klas_roblox.py (wgranie modelu, akcesorium w BronieKlas). Wpis NIE zależy od tego, czy GLB leży na dysku
    (wynik/**/*.glb nie jest w repozytorium) — katalog ma wyjść taki sam na obu komputerach."""
    from swiat.postacie import bronie_gladkie as bg
    if ID not in bg.BRONIE:
        zarejestruj(bg)
    zaczep, pos, rot = bg.korekta(ID)
    return [dict(GRA, id=ID, nazwa=NAZWY[ID], glb=os.path.join(bg.WYNIK, ID + ".glb"), ikona_roblox=_ikona_roblox(),
                 kot={"zaczep": zaczep, "pos": [round(float(v), 4) for v in pos],
                      "rot": [round(float(v), 4) for v in rot]})]


def zarejestruj(bg):
    """Wpis w katalogu bronie_gladkie (wywołuje bronie_gladkie._dolacz_krainy przy imporcie)."""
    bg.BRONIE.update(BRONIE)
    bg.AKTORZY.update(AKTORZY)
    bg.NAZWY.update(NAZWY)
    bg.POCHYLENIE.update(POCHYLENIE)
    if hasattr(bg, "KLUCZE"):
        bg.KLUCZE.update(KLUCZE)


if __name__ == "__main__":
    from swiat.postacie import bronie_gladkie as _bg
    zarejestruj(_bg)
    argv = sys.argv[1:] or ["wszystko"]
    if "--tylko" not in argv:
        argv += ["--tylko", ID]
    sys.exit(_bg.main(argv))
