#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator mapy „Góry jako wąski pas” (SZKIC 2, PROPOZYCJA).

    python -B swiat/gory_pas/generuj.py              # → plan_gor.json, czesci.json, znaczniki.json + raport i kontrola
    python -B swiat/gory_pas/generuj.py --wyj X.json # części do innego pliku
    python -B swiat/gory_pas/generuj.py --bez-swiatla --wyj X.json   # kolory projektu (bez dosycenia pod światło gry) — do renderów

Kontener w Studio (kiedyś): Workspace/GoryPas. Układ pasa jak wszystkie krainy: świat = (1100 + u; y; −700 + v);
Góry zajmują u 3757…4726 (za bramą do Gór Pustyni-pasa, u 3754) — szkielet Pustyni przesunięty o +940.
Wynik deterministyczny (ziarno 21).

Z poprzednich krain bierzemy tylko technikę: `swiat/biblioteka/scena.py`, format czesci.json / znaczniki.json, wymiary
pasa i odcinki cięcia. Kompozycja, bryły i kulisy są własne (swiat/gory_pas/bryly.py, kulisy.py, miejsca.py).
"""
import argparse
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import KULA, WALEC, Scena, macierz_obrotu  # noqa: E402
from swiat.gory_pas import kulisy, miejsca, plan as plan_gor, swiatlo, teren  # noqa: E402
from swiat.gory_pas.kontekst import (KONTENER, PALETA, PLAC_R, PLAC_WYS, SZLAK_SZER, U0, URWISKO_Y, U_MAX, U_MIN, Y_MIN, Gory)  # noqa: E402

LIMIT = 12000
CEL = 9000
NEON_MAX = 300
KULE_MAX = 1500           # Góry to skała z bloków i klinów; kule tylko na chmury, kosodrzewinę, wrzos i zaspy
ODCINKI = [(o_od, o_do, nazwa) for _, nazwa, _, o_od, o_do, _ in plan_gor.STREFY] + \
          [(a, b, "przejście: " + r) for _, _, r, a, b, _, _, _ in plan_gor.PRZEJSCIA]


def aabb(c):
    """Skrzynka części w układzie świata: (min xyz, max xyz). Kula — po średnicy."""
    if c[0] == KULA:
        d = min(c[8], c[9], c[10]) / 2.0
        return (c[2] - d, c[3] - d, c[4] - d), (c[2] + d, c[3] + d, c[4] + d)
    R = macierz_obrotu(math.degrees(c[5]), math.degrees(c[6]), math.degrees(c[7]))
    pol = [(abs(R[i][0]) * c[8] + abs(R[i][1]) * c[9] + abs(R[i][2]) * c[10]) / 2.0 for i in range(3)]
    return tuple(c[2 + i] - pol[i] for i in range(3)), tuple(c[2 + i] + pol[i] for i in range(3))


def kontrola(s, K):
    """Zasady pasa policzone na gotowych częściach (skrzynki osiowe — ostrożnie, obrócone bryły wychodzą większe).
    Zwraca {zasada: [opisy]}; puste listy = dobrze."""
    X0, Z0 = K.X0, K.Z0
    pref = len(s.korzen) + 1
    bledy = {"zakres": [], "plac_walki": [], "szlak": [], "sznury_nad_szlakiem": []}
    for c in s.czesci:
        g = s.grupy[c[1]][pref:]
        if c[13] >= 0.98:
            continue
        mn, mx = aabb(c)
        u1, u2, v1, v2 = mn[0] - X0, mx[0] - X0, mn[2] - Z0, mx[2] - Z0
        opis = "%s (%s) u %.0f v %.0f" % (c[14], g, c[2] - X0, c[4] - Z0)
        if u1 < U_MIN - 0.05 or u2 > U_MAX + 0.05 or v1 < -90.05 or v2 > 90.05 or mn[1] < Y_MIN or mx[1] > 120:
            bledy["zakres"].append(opis + " [u %.1f…%.1f, v %.1f…%.1f, y %.1f…%.1f]" % (u1, u2, v1, v2, mn[1], mx[1]))
        if mx[1] > PLAC_WYS + 0.02 and mn[1] < 18.0:
            for a, b in K.wezly:
                du = max(u1 - a, 0.0, a - u2)
                dv = max(v1 - b, 0.0, b - v2)
                if math.hypot(du, dv) < PLAC_R - 0.05:
                    bledy["plac_walki"].append(opis + " [wierzch %.1f, %.1f st od węzła]" % (mx[1], math.hypot(du, dv)))
                    break
        if g.startswith(("Teren/Szlak", "Przejscia/Potok/Kladka", "Przejscia/Szczelina/Most", "BramaLodowca/Wrota", "ZapowiedzLodowca")) \
                or mx[1] <= 0.6 or c[14] == "Kolejka lina":     # lina kolejki: ukośna belka, skrzynka osiowa kłamie (nad Szlakiem ok. 12,5)
            continue
        u = max(u1, U_MIN)
        while u <= min(u2, U_MAX):
            os_ = K.os(u)
            if v1 < os_ + SZLAK_SZER / 2.0 - 0.15 and v2 > os_ - SZLAK_SZER / 2.0 + 0.15:
                if mn[1] < 7.0:
                    bledy["szlak"].append(opis + " [y %.1f…%.1f]" % (mn[1], mx[1]))
                elif mn[1] < 12.0:
                    bledy["sznury_nad_szlakiem"].append(opis + " [spód %.1f]" % mn[1])
                break
            u += 1.0
    return bledy


def odcinek(o):
    for a, b, n in ODCINKI:
        if a <= o < b:
            return n
    return "poza strefami"


def liczby(s):
    mats = s.materialy
    n = float(len(s.czesci))
    return {"czesci": len(s.czesci), "neon": sum(1 for c in s.czesci if mats[c[12]] == "Neon"),
            "kule": sum(1 for c in s.czesci if c[0] == KULA), "walce": sum(1 for c in s.czesci if c[0] == WALEC),
            "kliny": sum(1 for c in s.czesci if c[0] in (3, 4)), "bloki": sum(1 for c in s.czesci if c[0] == 0),
            "przezroczyste": sum(1 for c in s.czesci if 0 < c[13] < 0.98),
            "z_kolizja_proc": round(100.0 * sum(1 for c in s.czesci if not (len(c) > 15 and c[15] & 1)) / n, 1)}


def raport(s, K):
    pref = len(s.korzen) + 1
    gl, od = {}, {}
    for c in s.czesci:
        g = s.grupy[c[1]][pref:].split("/")[0]
        gl[g] = gl.get(g, 0) + 1
        n = odcinek(c[2] - K.X0 - U0)
        od[n] = od.get(n, 0) + 1
    L = liczby(s)
    print("CZĘŚCI: %d (cel ok. %d, twardy limit %d)" % (L["czesci"], CEL, LIMIT))
    print("  na odcinek pasa (z kulisami; płyta liczy się do odcinka swojego środka):")
    for a, b, n in sorted(ODCINKI):
        print("    o %3d–%3d  %-44s %5d" % (a, b, n, od.get(n, 0)))
    print("  na grupę główną:")
    for g in sorted(gl, key=lambda k: -gl[k]):
        print("    %-34s %5d" % (g, gl[g]))
    print("KSZTAŁTY: bloki %d, kliny i kliny narożne %d, walce %d, kule %d (sufit własny %d); Neon %d (≤ %d); półprzezroczyste %d; "
          "z kolizją %.0f%%" % (L["bloki"], L["kliny"], L["walce"], L["kule"], KULE_MAX, L["neon"], NEON_MAX, L["przezroczyste"], L["z_kolizja_proc"]))
    return gl, od, L


def znaczniki(s, K, plik, statystyka):
    """znaczniki.json w układzie poprzednich pasów: punkty pasa [u, y, v] i od razu świat [X, Y, Z] w polach *_swiat."""
    P = K.P
    X0, Z0 = K.X0, K.Z0

    def sw(u, y, v):
        return [round(X0 + u, 2), round(y, 2), round(Z0 + v, 2)]

    pref = len(KONTENER) + 1
    grupy = sorted({s.grupy[c[1]][pref:] for c in s.czesci})
    m = {x["id"]: x for x in P["miejsca"]}
    pr, st_ = m["przybycie"], P["straznik"]
    d = {
        "opis": "Znaczniki Gór-pasa (od 23.12.2026 mapa gry) dla następnych etapów: potwory, teleport, przelot, brama do Lodowca, "
                "mgła, streaming. Generuje swiat/gory_pas/generuj.py z swiat/gory_pas/plan.py. Punkty w UKŁADZIE PASA [u, y, v]; "
                "pola *_swiat = świat Studio [X, Y, Z]. Szkielet = Pustynia + 940. Potworów nie ma w częściach.",
        "kontener": {"nazwa": KONTENER, "wzor": "swiat = (%g + u; y; %g + v), bez obrotu" % (X0, Z0), "X0": X0, "Z0": Z0, "obrot_y": 0},
        "plan": "swiat/gory_pas/plan_gor.json",
        "styl": "język Gór od razu w generatorze (skała z bloków i klinów); ostatni krok: swiatlo.pod_swiatlo_gry (nasycenie w górę, jasność w dół) — bez styl_lowpoly i styl_candy",
        "pas": dict(P["pas"]),
        "sasiad_pustynia": P["swiat"]["sasiad_pustynia"],
        "przegrody": [{"id": q["id"], "nazwa": q["nazwa"], "u": [q["u_od"], q["u_do"]], "strefy": q["strefy"]} for q in P["przegrody"]],
        "przejscia": [{"id": t["id"], "nazwa": t["nazwa"], "u": [t["u_od"], t["u_do"]], "otwarcie_v": t["otwarcie"], "blokuje": t["blokuje"]}
                      for t in P["przejscia"]],
        "start": {"punkt": [pr["u"], 0.0, pr["v"]], "punkt_swiat": sw(pr["u"], 0.0, pr["v"])},
        "przybycie": {"punkt": [pr["u"], 0.0, pr["v"]], "punkt_swiat": sw(pr["u"], 0.0, pr["v"]),
                      "patrz_na": [pr["patrz"][0], 0.0, pr["patrz"][1]], "patrz_na_swiat": sw(pr["patrz"][0], 0.0, pr["patrz"][1])},
        "inkubator": {"opis": "stanowisko jajka (Peak Egg): podest 12 × 12 o wierzchu 0,5 i gniazdo z kopczyka; jajko zrobi agent petów",
                      "punkt": [m["jajko"]["u"], 0.0, m["jajko"]["v"]], "punkt_swiat": sw(m["jajko"]["u"], 0.0, m["jajko"]["v"]),
                      "grupa": KONTENER + "/Punkty/StanowiskoJajka"},
        "kamien_powrotu": {"punkt": [m["kamien_powrotu"]["u"], 0.0, m["kamien_powrotu"]["v"]],
                           "punkt_swiat": sw(m["kamien_powrotu"]["u"], 0.0, m["kamien_powrotu"]["v"]), "grupa": KONTENER + "/Punkty/KamienPowrotu"},
        "miejsca": [dict(x, punkt_swiat=sw(x["u"], x.get("y", 0.0), x["v"])) for x in P["miejsca"]],
        "strefy_spokoju": [dict(z_, prostokat_swiat={"x": [X0 + z_["u"][0], X0 + z_["u"][1]], "z": [Z0 + z_["v"][0], Z0 + z_["v"][1]]})
                           for z_ in P["strefy_spokoju"]],
        "strefy": [dict(st, srodek=[st["srodek"][0], 0.0, st["srodek"][1]], wezly=[[u, 0.0, v] for u, v in st["trasa"]],
                        wezly_swiat=[sw(u, 0.0, v) for u, v in st["trasa"]], domy=[[u, 0.0, v] for u, v in st["dom"]["pts"]],
                        domy_swiat=[sw(u, 0.0, v) for u, v in st["dom"]["pts"]]) for st in P["strefy"]],
        "straznik": dict(st_, miejsce_swiat=sw(st_["miejsce"][0], 0.3, st_["miejsce"][1]),
                         arena_srodek_swiat=sw(st_["arena"]["srodek"][0], 0.3, st_["arena"]["srodek"][1])),
        "rozmiary": P["rozmiary"], "zasady": P["zasady"],
        "brama_lodowca": {"grupa_wrot": KONTENER + "/BramaLodowca/Wrota", "grupa_palisady": KONTENER + "/BramaLodowca/Palisada",
                          "u": plan_gor.BRAMA_U, "otwarcie_v": [-7, 7],
                          "za_brama": "ZapowiedzLodowca (u 4696–4726) z niewidzialną ścianą na u 4725 — do usunięcia, gdy powstanie Lodowiec"},
        "punkty_orientacyjne": [dict(z_, punkt_swiat=sw(z_["u"], 0.0, z_["v"])) for z_ in P["punkty_orientacyjne"]],
        "kolejka": {"grupa_wagonika": KONTENER + "/Punkty/Kolejka/Lina", "uwaga": "części „Wagonik*” — w grze ruch po stronie klienta wzdłuż liny"},
        "niewidzialne_sciany": "Kulisy/Niewidzialne: |v| = 38 od u 3757 do 4725, koniec zapowiedzi Lodowca (u 4725), brzegi szczeliny "
                               "(u 4451 i 4461, poza mostem) i boki mostu linowego",
        "mgla": {"opis": "bez mgły z części; chłodna mgła lokalna u gracza (skrypt klienta jak w poprzednich krainach)",
                 "prostokat_swiat": {"x": [X0 + U0 + 2, X0 + plan_gor.BRAMA_U + 6], "z": [Z0 - 60, Z0 + 60]},
                 "propozycja": {"FogColor": "DDEBFA", "FogEnd": 550}},
        "grupy_stale_wczytane": {"ModelStreamingMode": "Persistent",
                                 "grupy": sorted({"/".join(g.split("/")[:2]) for g in grupy if g.startswith(("Punkty/", "BramaLodowca/"))}),
                                 "dlaczego": "punkty orientacyjne widać z daleka; wrota bramy musi znaleźć skrypt gracza"},
        "grupy_niski_detal": {"LevelOfDetail": "StreamingMesh",
                              "grupy": sorted({"/".join(g.split("/")[:3]) for g in grupy if g.startswith(("Kulisy/Lewa/", "Kulisy/Prawa/"))}),
                              "dlaczego": "kulisy widać z daleka jako uproszczoną bryłę poza promieniem streamingu"},
        "przelot_kamery": dict(P["przelot_kamery"], punkty_swiat=[
            {"t": p["t"], "poz": sw(p["poz"][0], p["poz"][2], p["poz"][1]), "patrz": sw(p["patrz"][0], p["patrz"][2], p["patrz"][1])}
            for p in P["przelot_kamery"]["punkty"]],
            uwaga="w planie poz/patrz = [u, v, wysokość]; w punkty_swiat = [X, Y, Z]; krzywa: sprawdz_plan.krzywa_kamery"),
        "punkty_e": [{"grupa": "Punkty/KamienPowrotu", "punkt": [m["kamien_powrotu"]["u"], 0.1, m["kamien_powrotu"]["v"]],
                      "punkt_swiat": sw(m["kamien_powrotu"]["u"], 0.1, m["kamien_powrotu"]["v"])},
                     {"grupa": "Punkty/StanowiskoJajka", "punkt": [m["jajko"]["u"], 0.5, m["jajko"]["v"]],
                      "punkt_swiat": sw(m["jajko"]["u"], 0.5, m["jajko"]["v"])}],
        "przycinarka_propozycja_wpisu": P["przycinarka_propozycja_wpisu"],
        "statystyka": statystyka,
    }
    with open(plik, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


def generuj(ziarno=21):
    P = plan_gor.zbuduj()
    s = Scena(KONTENER, paleta=PALETA)
    K = Gory(ziarno, P)
    stat = {}
    with s.uklad(pos=(K.X0, 0.0, K.Z0)):
        teren.plyty(s, K)
        teren.potok(s, K)
        teren.szczelina(s, K)
        stat["szlak"] = teren.szlak(s, K)
        miejsca.oboz(s, K)
        miejsca.furtka_hali(s, K)
        miejsca.drzewo_dzwonkow(s, K)
        miejsca.zebata_skala(s, K)
        miejsca.skalne_wrota(s, K)
        stat["kule_sniegu"] = miejsca.polka_lawin(s, K)
        miejsca.brama_kopczykow(s, K)
        miejsca.krag_pasterza(s, K)
        miejsca.brama_lodowca(s, K)
        stat["zagrody"] = miejsca.zagrody(s, K)
        stat["lewa"] = kulisy.lewa_sciana(s, K)
        stat["gran"] = kulisy.gran(s, K)
        stat["prawa"] = kulisy.prawa_strona(s, K)
        kulisy.krzywy_rog(s, K)
        stat["kolejka_slupy"] = kulisy.kolejka(s, K)
        stat["urwisko"] = teren.urwisko(s, K)
        stat["okruszki"] = kulisy.okruszki(s, K)
        stat["drobiazgi"] = kulisy.drobiazgi(s, K)
        stat["laty"] = teren.laty(s, K)
        stat["smugi"] = teren.smugi_wiatru(s, K)
        kulisy.niewidzialne(s, K)
    return s, K, P, stat


def main():
    ap = argparse.ArgumentParser(description="Generator Gór-pasa (Workspace/GoryPas) — szkic offline")
    ap.add_argument("--ziarno", type=int, default=21)
    ap.add_argument("--wyj", default=os.path.join(TU, "czesci.json"))
    ap.add_argument("--bez-swiatla", action="store_true", help="zostaw kolory projektu (do renderów w Blenderze); wymaga --wyj")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.bez_swiatla and os.path.abspath(a.wyj) == os.path.join(TU, "czesci.json"):
        sys.exit("--bez-swiatla tylko z --wyj: czesci.json w repozytorium ma mieć kolory do gry")
    s, K, P, stat = generuj(a.ziarno)
    m0 = swiatlo.mediany(s)
    zmienione = 0 if a.bez_swiatla else swiatlo.pod_swiatlo_gry(s)
    m1 = swiatlo.mediany(s)
    if not a.bez_swiatla:
        plan_gor.zapisz(P)
    s.zapisz(a.wyj)
    print("KOLORY: projekt — mediana nasycenia %.2f, jasności %.2f; %s" % (m0[0], m0[1], "bez dosycenia (kolory projektu)" if a.bez_swiatla else
          "pod światło gry — %.2f i %.2f (przemalowane części: %d)" % (m1[0], m1[1], zmienione)))
    gl, od, L = raport(s, K)
    print("GRAŃ: %(grupy)d grup, %(szczyty)d szczytów pierwszego planu (w tym %(dominanty)d dominujące), %(drugi_plan)d drugiego planu, "
          "%(przelaczki)d przełączek" % stat["gran"])
    print("ZAGRODY: %s; smugi śniegu na przełęczy: %d" % (stat["zagrody"], stat["smugi"]))
    print("KULISY: lewa ściana %(czlony)d członów × 3 tarasy, turnie na 2. tarasie %(turnie)d, świerki %(swierki)d, szałasy %(szalasy)d" % stat["lewa"]
          + "; prawa: barierka %(barierka)d słupków, szczyty w chmurach %(szczyty)d, ściana przełęczy %(sciana_przeleczy)d członów" % stat["prawa"])
    print("SZLAK: %d odcinków; okruszki: %s; drobiazgi: %s" % (stat["szlak"], stat["okruszki"], stat["drobiazgi"]))
    B = kontrola(s, K)
    for k, lista in B.items():
        print("KONTROLA %-20s %d" % (k + ":", len(lista)))
        for x in lista[:12]:
            print("    ", x)
    uwagi = s.sprawdz(min_y=URWISKO_Y - 2.0, limit_czesci=LIMIT)
    print("SPRAWDZ (biblioteka: duplikaty, migotanie, budżet): %d ostrzeżeń" % len(uwagi))
    for u in uwagi[:14]:
        print("   UWAGA:", u)
    if not a.bez_swiatla:
        znaczniki(s, K, os.path.join(TU, "znaczniki.json"),
              {"liczby": L, "na_odcinek": od, "na_grupe": gl, "kontrola": {k: len(v) for k, v in B.items()}, "ostrzezenia_biblioteki": len(uwagi)})
    print("ZAPISANO:", os.path.relpath(a.wyj, REPO).replace(os.sep, "/"),
          "(kolory projektu; znaczniki i plan bez zmian)" if a.bez_swiatla else "+ swiat/gory_pas/znaczniki.json, plan_gor.json")
    return 1 if len(s.czesci) > LIMIT else 0


if __name__ == "__main__":
    sys.exit(main())
