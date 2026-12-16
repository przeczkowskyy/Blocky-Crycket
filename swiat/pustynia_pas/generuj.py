#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator mapy „Pustynia jako wąski pas” (SZKIC, PROPOZYCJA, bez Studio) — składa Pustynię z klocków z planu
swiat/pustynia_pas/plan.py (plan krainy: B&C/Gra/Pustynia — plan krainy (propozycja).md).

    python -B swiat/pustynia_pas/generuj.py              # → plan_pustyni.json, czesci.json, znaczniki.json + raport
    python -B swiat/pustynia_pas/generuj.py --wyj X.json # części do innego pliku

Kontener w Studio: Workspace/PustyniaPas. Układ pasa jak w lesie-pasie, Bagnie i Dżungli: świat = (1100 + u; y; −700 + v),
bez obrotu; Pustynia zajmuje u 2816…3786 (za bramą do Pustyni Dżungli-pasa, u 2814) — dokładnie układ Dżungli przesunięty
o +940 (Bagna o +1880), żeby swiat/biomy/przycinarka.py mogła ją przyciąć tak samo. Wynik deterministyczny
(random.Random(ziarno), ziarno 15).

STYL: pierwsza kraina rysowana OD RAZU w Candy Sky (STYL_CANDY.md) — kule i walce, pastele `pu_*`, materiał gładki,
bez faktur starego lasu i bez ciemnych obwódek. Na koniec `wykoncz_candy`: wszystko poza Neonem dostaje SmoothPlastic,
a nieliczne rzeczy pożyczone z lasu (ławka) — kolory jasnego miasteczka (ta sama mapa co swiat/biomy/styl_candy.py).

Z poprzednich krain (import, bez kopiowania i bez zmian w ich plikach): Scena i kontrola biblioteki, `las_pas.kontekst.Pas`,
`las_pas.zasady` (Zasady, postaw), `las_pas.kulisy` (_losuj, bez_kolizji), prymitywy płaskie starego lasu, układ
znaczników Dżungli.
"""
import argparse
import colorsys
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import KULA, WALEC, Scena  # noqa: E402
from swiat.miasteczko_bazar import styl_jasny  # noqa: E402
from swiat.pustynia_pas import kontekst, kulisy, miejsca, plan as plan_pustyni, teren  # noqa: E402
from swiat.pustynia_pas.kontekst import D, KONTENER, PALETA, U_MAX, U_MIN, Pustynia, ZasadyPustyni  # noqa: E402

LIMIT = 12000
CEL = 9500
PRZEZROCZYSTE_MAX = 30
KULE_MAX = 4500          # Dżungla miała sufit 300 PRZED stylem; tu kule są stylem (korony, kaktusy, kamyki) — patrz README
NEON_MAX = 300
ODCINKI_RAPORTU = [
    (-1e9, 940.0 + D, "za bramą Dżungli (u 2816–2820)"),
    (940.0 + D, 1004.0 + D, "Arrival Oasis"),
    (1004.0 + D, 1016.0 + D, "Kanał Oazy"),
    (1016.0 + D, 1208.0 + D, "Rolling Dunes"),
    (1208.0 + D, 1228.0 + D, "Solny Bród"),
    (1228.0 + D, 1420.0 + D, "Whirl Flats"),
    (1420.0 + D, 1436.0 + D, "Skalny Łuk"),
    (1436.0 + D, 1628.0 + D, "Cactus Canyon"),
    (1628.0 + D, 1644.0 + D, "Schody Świątyni"),
    (1644.0 + D, 1744.0 + D, "Sphinx Ruins"),
    (1744.0 + D, 1760.0 + D, "Brama Kotów"),
    (1760.0 + D, 1848.0 + D, "Hourglass Ring"),
    (1848.0 + D, 1876.0 + D, "przedbramie i Gate to the Peaks"),
    (1876.0 + D, 1e9, "zapowiedź Gór (u 3756–3786)"),
]


SWIATLO_NASYCENIE = 1.9      # kolor_pod_swiatlo: wykładnik nasycenia (1 = bez zmian)
SWIATLO_JASNOSC = 0.86       # i mnożnik jasności kolorów nasyconych


def wykoncz_candy(s):
    """Wykończenie w stylu Candy Sky: każda część poza Neonem dostaje SmoothPlastic (styl „plaski”: czyste kolory, bez
    faktur); części w kolorach spoza palety Pustyni (rzeczy pożyczone z lasu i miasteczka) przechodzą na kolory jasnego
    miasteczka — mapa `styl_jasny.json` → kolory, reszta `styl_jasny.auto`. Zwraca (zmienione materiały, przemalowane)."""
    KJ = styl_jasny.wczytaj()
    mapa = {k.upper(): v.upper() for k, v in KJ.get("kolory", {}).items()}
    A = KJ.get("auto", {})
    gladki = s._idx(s.materialy, "SmoothPlastic")
    wlasne = {k.upper() for k in kontekst.WLASNE_KOLORY}
    nm = nk = 0
    for c in s.czesci:
        if s.materialy[c[12]] == "Neon":
            continue
        if c[12] != gladki:
            c[12] = gladki
            nm += 1
        h = c[11].upper()
        if h in wlasne or c[13] >= 0.98:
            continue
        c[11] = mapa.get(h) or styl_jasny.auto(h, A)
        nk += 1
    return nm, nk


def kolor_pod_swiatlo(h):
    """Kolor z projektu → kolor do gry. Oświetlenie miejsca mocno rozjaśnia pastele (zrzuty Studio 16.12.2026: Pustynia
    prawie biała; mediana nasycenia 0,37 i jasności 0,96 wobec ok. 0,6 i 0,75 w Lesie, Bagnie i Dżungli). Nasycenie w górę,
    jasność w dół, odcień bez zmian; biel (lukier, śnieg, chmurki) zostaje biała, żeby nic nie zszarzało."""
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    o, n, j = colorsys.rgb_to_hsv(r, g, b)
    zolty = max(0.0, 1.0 - abs(o * 360.0 - 46.0) / 16.0)              # żółcie i ochry: przyciemnione robią się musztardowe
    moc = SWIATLO_NASYCENIE - 0.35 * zolty
    jasnosc = SWIATLO_JASNOSC + 0.10 * zolty
    n2 = 1.0 - (1.0 - n) ** moc
    j2 = j * (jasnosc + (0.98 - jasnosc) * (1.0 - n2) ** 4)
    return "%02X%02X%02X" % tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(o, n2, j2))


def pod_swiatlo_gry(s):
    """Ostatni krok: kolor_pod_swiatlo na każdej widocznej części poza Neonem. Zwraca liczbę zmienionych."""
    n = 0
    for c in s.czesci:
        if s.materialy[c[12]] == "Neon" or c[13] >= 0.98:
            continue
        h = kolor_pod_swiatlo(c[11])
        n += h != c[11].upper()
        c[11] = h
    return n


def odcinek_raportu(u):
    for a, b, n in ODCINKI_RAPORTU:
        if a <= u < b:
            return n
    return ODCINKI_RAPORTU[-1][2]


def liczby(s):
    mats = s.materialy
    return {"neon": sum(1 for c in s.czesci if mats[c[12]] == "Neon"), "kule": sum(1 for c in s.czesci if c[0] == KULA),
            "walce": sum(1 for c in s.czesci if c[0] == WALEC), "przezr": sum(1 for c in s.czesci if 0 < c[13] < 0.98),
            "bez_kol": sum(1 for c in s.czesci if len(c) > 15 and c[15] & 1)}


def raport(s, K):
    pref = len(s.korzen) + 1
    gl, od = {}, {}
    for c in s.czesci:
        g = s.grupy[c[1]][pref:].split("/")[0]
        gl[g] = gl.get(g, 0) + 1
        n = odcinek_raportu(c[2] - K.X0)
        od[n] = od.get(n, 0) + 1
    print("CZĘŚCI: %d (cel ok. %d, twardy limit %d)" % (len(s.czesci), CEL, LIMIT))
    print("  na odcinek pasa (z kulisami i tłem; płyta liczy się do odcinka swojego środka):")
    for _, _, n in ODCINKI_RAPORTU:
        print("    %-34s %5d" % (n, od.get(n, 0)))
    print("  na grupę główną:")
    for g in sorted(gl, key=lambda k: -gl[k]):
        print("    %-34s %5d" % (g, gl[g]))
    L = liczby(s)
    n = float(len(s.czesci))
    print("SUFITY: Neon %d (≤%d), kule %d (≤%d — styl Candy), walce %d (≤3000), półprzezroczyste %d (≤%d), z kolizją %.0f%% (≤25%%)"
          % (L["neon"], NEON_MAX, L["kule"], KULE_MAX, L["walce"], L["przezr"], PRZEZROCZYSTE_MAX, 100 * (n - L["bez_kol"]) / n))
    return gl, od


# =========================================================================== znaczniki dla następnych etapów
def znaczniki(s, K, plik, statystyka):
    """znaczniki.json w tym samym układzie co las-pas, Bagno i Dżungla (punkty pasa [u, y, v] i od razu świat [X, Y, Z]
    w polach *_swiat). Brama na końcu to `brama_gor` (w Dżungli `brama_pustyni`)."""
    P = K.P
    X0, Z0 = K.X0, K.Z0

    def sw(u, y, v):
        return [round(X0 + u, 2), round(y, 2), round(Z0 + v, 2)]

    pref = len(KONTENER) + 1
    grupy = sorted({s.grupy[c[1]][pref:] for c in s.czesci})
    punkty_e = []
    for c in s.czesci:
        g = s.grupy[c[1]]
        if g.endswith("/_Interakcja"):
            punkty_e.append({"grupa": g[pref:].rsplit("/_Interakcja", 1)[0],
                             "punkt": [round(c[2] - X0, 2), round(c[3], 2), round(c[4] - Z0, 2)], "punkt_swiat": [c[2], c[3], c[4]]})
    stale = sorted({"/".join(g.split("/")[:2]) for g in grupy if g.startswith(("Punkty/", "BramaGor/", "Tlo/Piramida"))})
    niski = sorted({"/".join(g.split("/")[:3]) for g in grupy if g.startswith(("Kulisy/Lewa/", "Kulisy/Prawa/", "Tlo/Lewa/", "Tlo/Prawa/"))})
    m = K.miejsca
    pr = m["przybycie"]
    bg = m["brama_gor"]
    st_ = P["straznik"]
    d = {
        "opis": "Znaczniki Pustyni-pasa (SZKIC, PROPOZYCJA) dla następnych etapów: potwory w przegrodach, teleport, przelot "
                "kamery, brama do Gór, mgła, streaming. Generuje swiat/pustynia_pas/generuj.py z swiat/pustynia_pas/plan.py. "
                "Punkty w UKŁADZIE PASA [u, y, v] (ten sam co las-pas, Bagno i Dżungla); pola *_swiat = świat Studio [X, Y, Z]. "
                "Układ = Dżungla + 940 = Bagno + 1880. Potworów nie ma w częściach — ich modele jeszcze nie istnieją.",
        "kontener": {"nazwa": KONTENER, "uklad": "pas: u wzdłuż (od początku lasu), v w poprzek (v > 0 po prawej ręce idącego "
                                                 "do bramy), y w górę",
                     "wzor": "swiat = (%g + u; y; %g + v), bez obrotu" % (X0, Z0), "X0": X0, "Z0": Z0, "obrot_y": 0},
        "plan": "swiat/pustynia_pas/plan_pustyni.json",
        "styl": "Candy Sky od razu w generatorze (swiat/pustynia_pas/STYL_CANDY.md) — przycinarka nie powinna nakładać na "
                "Pustynię stylu „plaski” ani styl_candy (brak wpisu „pustynia” w styl_lowpoly.json i styl_candy.json)",
        "pas": {"szerokosc": P["pas"]["szerokosc"], "kulisy": P["pas"]["kulisy"], "u_od": P["pas"]["u_od"], "u_do": P["pas"]["u_do"],
                "niewidzialna_sciana_v": 38, "zakres_czesci_u": [U_MIN, U_MAX], "zakres_czesci_v": [-88, 88],
                "przesuniecie_wzgledem_bagna_u": D, "przesuniecie_wzgledem_dzungli_u": plan_pustyni.D_DZUNGLI},
        "sasiad_dzungla": {"kontener": "Workspace/DzunglaPas", "usun_przed_budowa": "Workspace/DzunglaPas/ZapowiedzPustyni",
                           "dlaczego": "zapowiedź Pustyni Dżungli-pasa (u 2816–2846, niewidzialna ściana u 2845) stoi tam, gdzie "
                                       "Oaza Przybycia; reszta Dżungli-pasa zostaje (kulisy i płyta do u 2846, Dróżka do u 2842, "
                                       "mur bramy u 2812–2817)"},
        "przegrody": [{"id": q["id"], "nazwa": q["nazwa"], "u": [q["u_od"], q["u_do"]],
                       "pod": [{"id": p["id"], "nazwa": p["nazwa"], "u": [p["u_od"], p["u_do"]]} for p in q.get("pod", [])]}
                      for q in P["przegrody"]],
        "przejscia": [{"id": t["id"], "nazwa": t["nazwa"], "u": [t["u_od"], t["u_do"]], "otwarcie_v": t["otwarcie"],
                       "wys_w_otwarciu": t["wys_w_otwarciu"]} for t in P["przejscia"]],
        "start": {"opis": "start biomu = punkt przybycia (teleport i wejście z Dżungli przez bramę)",
                  "punkt": [pr["u"], 0.0, pr["v"]], "punkt_swiat": sw(pr["u"], 0.0, pr["v"])},
        "przybycie": {"punkt": [pr["u"], 0.0, pr["v"]], "punkt_swiat": sw(pr["u"], 0.0, pr["v"]),
                      "patrz_na": [pr["patrz"][0], 0.0, pr["patrz"][1]], "patrz_na_swiat": sw(pr["patrz"][0], 0.0, pr["patrz"][1]),
                      "uwaga": "punkt stoi na kaflach przybycia (wierzch 0,5)"},
        "inkubator": {"opis": "stanowisko jajka (inkubator Pustyni, Desert Egg, D-060) — punkt E w grupie Punkty/StanowiskoJajka; "
                              "jajko Pustyni zrobi agent petów; podest 12 × 12 o wierzchu 0,5 jak w poprzednich krainach",
                      "punkt": [m["jajko"]["u"], 0.0, m["jajko"]["v"]], "punkt_swiat": sw(m["jajko"]["u"], 0.0, m["jajko"]["v"]),
                      "grupa": KONTENER + "/Punkty/StanowiskoJajka"},
        "miejsca": [dict(x, punkt=[x["u"], x.get("y", 0.0), x["v"]], punkt_swiat=sw(x["u"], x.get("y", 0.0), x["v"])) for x in P["miejsca"]],
        "punkty_przybycia": [dict(x, punkt_swiat=sw(x["u"], x.get("y", 0.0), x["v"])) if "u" in x else dict(x) for x in P["punkty_przybycia"]],
        "strefy_spokoju": [dict(z_, prostokat_swiat={"x": [X0 + z_["u"][0], X0 + z_["u"][1]], "z": [Z0 + z_["v"][0], Z0 + z_["v"][1]]})
                           for z_ in P["strefy_spokoju"]],
        "strefy": [{"id": st["id"], "podbiom": st["podbiom"], "pod": st["pod"], "potwor": st["potwor"], "klasa": st["klasa"],
                    "model": st.get("model"), "wariant": st.get("wariant"), "poziomy": st["poziomy"],
                    "poziomy_rowny": st["poziomy_rowny"], "poziomy_status": st.get("poziomy_status"), "naraz": st["naraz"],
                    "max": st["max"], "srodek": [st["srodek"][0], 0.0, st["srodek"][1]], "r": st["r"],
                    "wezly": [[u, 0.0, v] for u, v in st["trasa"]], "wezly_swiat": [sw(u, 0.0, v) for u, v in st["trasa"]],
                    "domy": [[u, 0.0, v] for u, v in st["dom"]["pts"]], "domy_swiat": [sw(u, 0.0, v) for u, v in st["dom"]["pts"]],
                    "dom_opis": st["dom"]["opis"], "odrodzenie_s": st["odrodzenie_s"], "odrodzenie_stale": st.get("odrodzenie_stale", False),
                    "grupa": st.get("grupa"), "zachowanie": st["zachowanie"], "pole": st["pole"]} for st in P["strefy"]],
        "straznik": dict(st_, miejsce_swiat=sw(st_["miejsce"][0], 0.3, st_["miejsce"][1]),
                         arena_srodek_swiat=sw(st_["arena"]["srodek"][0], 0.3, st_["arena"]["srodek"][1]),
                         uwaga="Strażnik stoi na okrągłej posadzce (wierzch 0,3)"),
        "zasady": P["zasady"], "rozmiary": P["rozmiary"],
        "przelot_kamery": dict(P["przelot_kamery"], punkty_swiat=[
            {"t": p["t"], "poz": sw(p["poz"][0], p["poz"][2], p["poz"][1]), "patrz": sw(p["patrz"][0], p["patrz"][2], p["patrz"][1])}
            for p in P["przelot_kamery"]["punkty"]],
            uwaga="w planie poz/patrz = [u, v, wysokość]; w punkty_swiat = [X, Y, Z]; krzywa: sprawdz_plan.krzywa_kamery"),
        "brama_gor": {"rodzaj": "brama do następnego biomu (w lesie-pasie brama_bagna, w Bagnie brama_dzungli, w Dżungli "
                                "brama_pustyni)",
                      "grupa_wrot": KONTENER + "/BramaGor/Wrota", "grupa_palisady": KONTENER + "/BramaGor/Palisada",
                      "u": bg["u"], "otwarcie_v": bg["otwarcie"],
                      "jak_otwierac": "jak poprzednie bramy: u klienta gracza, który pokonał Hourglass Guardiana, części grupy "
                                      "Wrota CanCollide = false i LocalTransparencyModifier = 1; serwer pilnuje atrybutu gracza",
                      "za_brama": "ZapowiedzGor (u 3756–3786) z niewidzialną ścianą na u 3785 — do usunięcia, gdy powstaną Góry; "
                                  "tabliczkę „GÓRY — WKRÓTCE” wypisuje gra"},
        "punkty_e": punkty_e,
        "punkty_orientacyjne": [dict(z_, punkt_swiat=sw(z_["u"], 0.0, z_["v"])) for z_ in P["punkty_orientacyjne"]],
        "tlo_punkty": [dict(z_, punkt_swiat=sw(z_["u"], 0.0, z_["v"])) for z_ in P["tlo_punkty"]],
        "niewidzialne_sciany": "Kulisy/Niewidzialne (|v| = 38 od u 2844 do 3784), ZapowiedzGor (u 3785); za plecami — mur "
                               "bramy do Pustyni Dżungli-pasa (u 2814)",
        "mgla": {"opis": "bez mgiełki z części; ciepła brzoskwiniowa mgła lokalna u gracza (skrypt klienta jak w poprzednich "
                         "krainach), wspólnego Lighting nie zmieniamy",
                 "prostokat_swiat": {"x": [X0 + 936 + D, X0 + 1880 + D], "z": [Z0 - 60, Z0 + 60]},
                 "propozycja": {"FogColor": "F7E2B8", "FogStart": 60, "FogEnd": 460, "przejscie_od_dzungli_st": 40,
                                "Atmosphere_jak_arena": {"Density": 0.26, "Offset": 0.2, "Haze": 1.2, "Glare": 0.1,
                                                         "Color": "F9E4CB", "Decay": "F2B8A0"}}},
        "grupy_stale_wczytane": {"ModelStreamingMode": "Persistent", "grupy": stale,
                                 "dlaczego": "punkty orientacyjne i piramidę widać z daleka; wrota bramy musi znaleźć skrypt gracza"},
        "grupy_niski_detal": {"LevelOfDetail": "StreamingMesh", "grupy": niski,
                              "dlaczego": "kulisy i tło widać z daleka jako uproszczoną bryłę poza promieniem streamingu"},
        "statystyka": statystyka,
    }
    with open(plik, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


# =========================================================================== całość
def generuj(ziarno=15):
    P = plan_pustyni.zbuduj()
    s = Scena(KONTENER, paleta=PALETA)
    K = Pustynia(ziarno, P)
    Z = ZasadyPustyni(K)
    stat = {}
    with s.uklad(pos=(K.X0, 0.0, K.Z0)):
        teren.plyta_i_plamy(s, K)
        teren.wody(s, K)
        teren.polanki(s, K)
        teren.tropy(s, K)
        miejsca.oaza_przybycia(s, K)
        miejsca.balon_karawany(s, K)
        miejsca.iglica_soli(s, K)
        miejsca.kaktus_olbrzym(s, K)
        miejsca.kapliczka_sfinksa(s, K)
        miejsca.krag_klepsydry(s, K)
        miejsca.wielka_klepsydra(s, K)
        miejsca.skalny_luk(s, K, Z)
        miejsca.schody_swiatyni(s, K)
        miejsca.brama_kotow(s, K)
        miejsca.brama_gor(s, K)
        stat["trakt_odcinkow"] = teren.trakt(s, K, Z)
        miejsca.kanal_i_brod(s, K, Z)
        stat["kojce"] = miejsca.kojce(s, K, Z)
        miejsca.domy(s, K, Z)
        stat["oddechy"] = miejsca.oddechy_soli(s, K, Z)
        stat["zagrody"] = miejsca.zagrody(s, K, Z)
        miejsca.przedbramie(s, K)
        miejsca.zapowiedz_gor(s, K, Z)
        kulisy.piramida(s, K)
        stat["sciany_wawozu"] = kulisy.sciany_wawozu(s, K, Z)
        stat["mosty"] = kulisy.mosty_linowe(s, K, Z)
        stat["ozdoby"] = miejsca.ozdoby(s, K, Z)
        stat["kulisy"] = kulisy.kulisy(s, K, Z)
        stat["tlo"] = kulisy.tlo(s, K, Z)
        stat["latawce"], stat["chmurki"] = kulisy.latawce_i_chmurki(s, K, Z)
        kulisy.niewidzialne_sciany(s, K)
        stat["detale_traktu"], stat["lampiony"] = kulisy.detale_traktu(s, K, Z)
        stat["drobiazgi"] = kulisy.drobiazgi(s, K, Z)
        stat["zmarszczki"] = teren.zmarszczki(s, K)
        stat["skorupa"] = teren.skorupa_soli(s, K)
    stat["wykonczenie"] = wykoncz_candy(s)
    stat["swiatlo"] = pod_swiatlo_gry(s)
    return s, K, Z, P, stat


def main():
    ap = argparse.ArgumentParser(description="Generator Pustyni-pasa (Workspace/PustyniaPas) — szkic offline")
    ap.add_argument("--ziarno", type=int, default=15)
    ap.add_argument("--wyj", default=os.path.join(TU, "czesci.json"))
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    s, K, Z, P, stat = generuj(a.ziarno)
    plan_pustyni.zapisz(P)
    s.zapisz(a.wyj)
    gl, od = raport(s, K)
    ks = stat["kulisy"]
    print("KULISY: przód %d (nie zmieściło się %d), skraj %d, drugi rząd %d, głąb %d; tło %d sylwetek; ściany wąwozu %d segmentów; "
          "mosty linowe %d, latawce %d, chmurki %d" % (ks["przod"], ks["przod_odrzucone"], ks["skraj"], ks["srodek"], ks["glab"],
                                                       stat["tlo"], stat["sciany_wawozu"], stat["mosty"], stat["latawce"], stat["chmurki"]))
    print("DETALE: Trakt %d odcinków, przy Trakcie %d, lampiony %d par, w polu gry %d, zmarszczki %d, przegródki kojców %d"
          % (stat["trakt_odcinkow"], stat["detale_traktu"], stat["lampiony"], stat["drobiazgi"], stat["zmarszczki"], stat["kojce"]))
    print("WARIANTY SKAŁ KULIS (lewa potem prawa strona, wzdłuż pasa): %s; wypełniacze przerw %d, bez miejsca %d"
          % (ks.get("warianty", ""), ks.get("wypelniacz", 0), ks.get("bez_miejsca", 0)))
    print("ZAGRODY: " + ", ".join("%s %d" % kv for kv in stat["zagrody"].items()) + "; skorupa soli %d krawędzi; oddechy soli %d (kandydatów %d); Skalny Łuk: wznios spodu %s; piramida %.1f"
          % (stat["skorupa"], stat["oddechy"], getattr(K, "oddechy_kand", 0), getattr(K, "luk_wznios", "?"), getattr(K, "piramida_wys", 0.0)))
    print("OZDOBY PRZEGRÓD: " + ", ".join("%s %d" % kv for kv in stat["ozdoby"].items()))
    print("STYL CANDY: materiał gładki nadany %d częściom, przemalowane na kolory jasnego miasteczka: %d" % stat["wykonczenie"])
    print("ŚWIATŁO GRY: kolory dosycone na %d częściach (nasycenie ^%.2f, jasność × %.2f)" % (stat["swiatlo"], SWIATLO_NASYCENIE, SWIATLO_JASNOSC))
    znaczniki(s, K, os.path.join(TU, "znaczniki.json"), {"czesci": len(s.czesci), "na_odcinek": od, "na_grupe": gl})
    uwagi = s.sprawdz(min_y=-4.0, limit_czesci=LIMIT)
    print("SPRAWDZ (biblioteka): %d ostrzeżeń" % len(uwagi))
    for u in uwagi[:30]:
        print("  UWAGA:", u)
    print("ZAPISANO:", os.path.relpath(a.wyj, REPO).replace(os.sep, "/"), "+ swiat/pustynia_pas/znaczniki.json, plan_pustyni.json")
    print("Kontrola: python -B swiat/pustynia_pas/sprawdz.py")
    return 1 if len(s.czesci) > LIMIT else 0


if __name__ == "__main__":
    sys.exit(main())
