#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ikony 2D mieczy i zbroi Wojownika (pula Lv 1–10, pięć zestawów z arkuszy Pawła) → Roblox → rejestr
ikony_pula_wojownika.json (D-207 etap 3, część 2). Status: propozycja (nazwy — pytanie 94).

    python -B swiat/postacie/pula_wojownika_ikony.py obrob           # rendery z Blendera → assets/processed/ZestawyIkony
    python -B swiat/postacie/pula_wojownika_ikony.py stan            # lista ikon, sha256, co już jest w Roblox
    python -B swiat/postacie/pula_wojownika_ikony.py wgraj --sucho   # co zostałoby wgrane (nic nie wysyła)
    python -B swiat/postacie/pula_wojownika_ikony.py wgraj           # wgrywa TYLKO ikony bez numeru obrazu albo zmienione
    python -B swiat/postacie/pula_wojownika_ikony.py moderacja       # odświeża stan moderacji
    … --rzeczy helm[,buty]   # obrob / stan / wgraj tylko dla tych rzeczy (3.12.2026: nowe ikony samych hełmów)

Źródło: ikony przedmiotów renderowane przez przebuduj.py pula_wojownika_<zestaw> (512 px, przezroczyste tło,
komiksowy obrys): wynik/pula_wojownika_<zestaw>/ekwipunek/ikony/kot_rycerz_<zestaw>_<rzecz>_ikona.png. Obróbka jak
inne ikony przedmiotów (tools/process_image.py, kategoria item: przycięcie, kwadrat, margines 4%, 512 px) do
assets/processed/ZestawyIkony/Zestaw_Wojownik<n>_<Helm|Klata|Rekawice|Pas|Buty|Bron>.png (n = 1…5 w kolejności
poziomów: podwórkowy, targowy, kuchenny, mleczarz, giermek — jak ikony zestawów Maga i Zwiadowcy).

Wgrywanie: ta sama droga co swiat/postacie/ikony_broni.py (konto osoby zalogowanej w Studio, open_cloud_invoke,
kopia pliku na czas wysyłki w wynik/_ikony_pula_wojownika, numer operacji zapisany przed czekaniem, ten sam plik
nigdy drugi raz, prawo „Use” dla gry). Zgoda: Karol 29.11.2026 (tekstury i ikony do gry wgrywane bez pytania) i 2.12
(„Tak, proszę zrób to”). Obrazów nie podpinamy do okien (pliki Pawła) — numery idą do rejestru i katalogu kowala
(pula_wojownika_sklep.json, pole ikona_roblox; miecze: bronie_klas_sklep.json zostaje bez zmian).

14.12.2026 (playtest Pawła #24: „czemu tutaj przedmioty nie mają ikon, tylko są modele”): w grze są już ikony 2D wycięte
z arkuszy Pawła (assets/processed/IkonyWojownikaLas, rejestr obrazy.json), a ikona_roblox w pula_wojownika_sklep.json
wskazuje na nie. Nie uruchamiaj „obrob”/„wgraj” tego narzędzia bez zgody Pawła — wróciłyby rendery.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import ikony_broni as IB  # noqa: E402

JSON = os.path.join(TU, "ikony_pula_wojownika.json")
CEL = os.path.join(REPO, "assets", "processed", "ZestawyIkony")
ZESTAWY = ("podworkowy", "targowy", "kuchenny", "mleczarz", "giermek")
RZECZY = (("helm", "Helm"), ("zbroja", "Klata"), ("rekawice", "Rekawice"), ("pas", "Pas"), ("buty", "Buty"),
          ("miecz", "Bron"))
ZGODA = "Karol 2026-11-29 (tekstury i ikony do gry bez pytania) i 2026-12-02 („Tak, proszę zrób to”)"
TYLKO = None            # --rzeczy: zbiór rzeczy (helm, zbroja, …), które obrabiamy i wgrywamy; None = wszystkie


def ikony():
    """[(id przedmiotu, klucz ikony, render z Blendera, plik po obróbce)]"""
    wynik = []
    for n, z in enumerate(ZESTAWY, 1):
        for rzecz, slot in RZECZY:
            if TYLKO is not None and rzecz not in TYLKO:
                continue
            pid = "kot_rycerz_%s_%s" % (z, rzecz)
            klucz = "Zestaw_Wojownik%d_%s" % (n, slot)
            render = os.path.join(TU, "wynik", "pula_wojownika_" + z, "ekwipunek", "ikony", pid + "_ikona.png")
            wynik.append((pid, klucz, render, os.path.join(CEL, klucz + ".png")))
    return wynik


def wczytaj():
    if os.path.isfile(JSON):
        with open(JSON, encoding="utf-8") as f:
            return json.load(f)
    return {}


def zapisz(d):
    d.setdefault("opis", "Ikony mieczy i zbroi Wojownika (pula Lv 1–10): rendery z Blendera po obróbce, wgrane do "
                         "Roblox. Klucz = id przedmiotu. Rejestr pisze swiat/postacie/pula_wojownika_ikony.py — nie "
                         "edytować ręcznie. Nazwy to propozycja, nie kanon.")
    d["zgoda"] = ZGODA
    tmp = JSON + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, JSON)


def uzupelnij(d):
    from swiat.postacie import pula_wojownika as PW
    ik = d.setdefault("ikony", {})
    for pid, klucz, render, plik in ikony():
        if not os.path.isfile(plik):
            raise SystemExit("brak ikony po obróbce: %s (uruchom: obrob)" % IB.rel(plik))
        z, rzecz = pid[len("kot_rycerz_"):].rsplit("_", 1)
        e = ik.setdefault(pid, {})
        nowe = IB.sha(plik)
        if e.get("sha256") and e["sha256"] != nowe and e.get("obraz"):
            print("  %s: plik zmienił się po wgraniu (obraz %s) — wgraj wyśle nową wersję" % (pid, e["obraz"]))
        e.update({"klucz": klucz, "nazwa": PW.ZESTAWY[z]["przedmioty"][rzecz], "klasa": "wojownik", "zestaw": z,
                  "plik": IB.rel(plik), "sha256": nowe, "render": IB.rel(render)})
    return d


def cmd_obrob(_a):
    os.makedirs(CEL, exist_ok=True)
    for pid, klucz, render, plik in ikony():
        if not os.path.isfile(render):
            raise SystemExit("brak renderu %s (python -B swiat/postacie/przebuduj.py pula_wojownika_<zestaw>)"
                             % IB.rel(render))
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "process_image.py"), render, plik,
                            "--category", "item", "--bg", "none", "--no-previews"], capture_output=True)
        if r.returncode:
            raise SystemExit("process_image %s: %s" % (pid, r.stderr.decode("utf-8", "replace")[-400:]))
        print("  %-32s -> %s" % (pid, IB.rel(plik)))


def cmd_stan(_a):
    d = uzupelnij(wczytaj())
    for pid, *_ in ikony():
        e = d["ikony"][pid]
        print("  %-32s %-26s %s  obraz: %s  moderacja: %s" % (pid, e["klucz"], e["sha256"][:12], e.get("obraz") or "-",
                                                             e.get("moderacja") or "-"))


def cmd_wgraj(a):
    """Jak ikony_broni.cmd_wgraj, na tym rejestrze (podmiana stałych modułu na czas wywołania)."""
    d = uzupelnij(wczytaj())
    if a.sucho:
        lista = [pid for pid, *_ in ikony()
                 if not (d["ikony"][pid].get("obraz") and d["ikony"][pid].get("wgrany_sha256") == d["ikony"][pid]["sha256"])]
        print("do wgrania: %d %s" % (len(lista), ", ".join(lista)))
        print("sucho: nic nie wysłano (Studio nieużywane)")
        return
    # nowa wersja pliku po wgraniu (3.12.2026: hełmy przerobione): stary obraz idzie do historii „poprzednie”, a nowy
    # dostaje numer obrazu jak przy pierwszym wgraniu (IB.cmd_wgraj pyta o obraz tylko wpisy bez pola „obraz”)
    for pid, *_ in ikony():
        e = d["ikony"][pid]
        if e.get("obraz") and e.get("wgrany_sha256") != e["sha256"]:
            nowy_decal = e.get("operacja_sha256") == e["sha256"]       # nowa wersja już wysłana, decal jest nowy
            stary = {k: e[k] for k in ("obraz", "wgrany_sha256", "moderacja") if e.get(k)}
            if not nowy_decal and e.get("decal"):
                stary["decal"] = e["decal"]
            e.setdefault("poprzednie", []).append(stary)
            for k in ("obraz", "moderacja", "moderacja_sprawdzona", "uzycie_gry") + (
                    () if nowy_decal else ("decal", "moderacja_decal")):
                e.pop(k, None)
    zapisz(d)
    stare = (IB.JSON, IB.IKONY, IB.POCZEKALNIA, IB.ZGODA, IB.wczytaj, IB.zapisz, IB.uzupelnij, IB.cmd_luau)
    try:
        IB.JSON = JSON
        IB.IKONY = [(pid, d["ikony"][pid]["nazwa"], "wojownik", "", pid, False) for pid, *_ in ikony()]
        IB.POCZEKALNIA = os.path.join(TU, "wynik", "_ikony_pula_wojownika")
        IB.ZGODA = ZGODA
        IB.wczytaj = wczytaj
        IB.zapisz = zapisz
        IB.uzupelnij = lambda x: x
        IB.cmd_luau = lambda _a: None
        IB.cmd_wgraj(a)
    finally:
        (IB.JSON, IB.IKONY, IB.POCZEKALNIA, IB.ZGODA, IB.wczytaj, IB.zapisz, IB.uzupelnij, IB.cmd_luau) = stare


def cmd_moderacja(a):
    d = wczytaj()
    RI, StudioMCP, StudioError, first_studio_id = IB._sesja()
    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)
        stare = IB.zapisz
        IB.zapisz = zapisz
        try:
            IB._moderacja(d, IB.Chmura(s, sid, RI), RI)
        finally:
            IB.zapisz = stare


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("polecenie", choices=["obrob", "stan", "wgraj", "moderacja"])
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--rzeczy", default=None, help="np. helm albo helm,buty — tylko te ikony")
    a = ap.parse_args()
    global TYLKO
    if a.rzeczy:
        TYLKO = set(a.rzeczy.split(","))
        nie = TYLKO - {r for r, _s in RZECZY}
        if nie:
            raise SystemExit("nieznane rzeczy: %s" % ", ".join(sorted(nie)))
    {"obrob": cmd_obrob, "stan": cmd_stan, "wgraj": cmd_wgraj, "moderacja": cmd_moderacja}[a.polecenie](a)


if __name__ == "__main__":
    main()
