#!/usr/bin/env python3
"""Zestawienie walki do sejfu: umiejętności graczy, pasywki, efekty, zaklęcia i przeciwnicy krain z łupem.

Czyta to samo, co budują silnik i pakiety (nic nie zmienia w grze):
  tools/walka/dane_walki.json                       — silnik walki (umiejętności, pasywne, efekty, zaklęcia, Las)
  swiat/bagno_pas_gra/przeciwnicy.py, swiat/dzungla_pas_gra/przeciwnicy.py — przeciwnicy Bagna i Dżungli
  swiat/kuznia/ustawienia.json                      — składniki z potworów (łup do kuźni)
Zapisuje: B&C/Gra/Walka — umiejętności, efekty i przeciwnicy (zestawienie).md

Użycie: python tools/zestawienie_walki.py [--sucho]
"""
import importlib.util
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CEL = os.path.join(ROOT, "B&C", "Gra", "Walka — umiejętności, efekty i przeciwnicy (zestawienie).md")

KLASY = {"wojownik": "Wojownik", "zwiadowca": "Zwiadowca", "mag": "Mag"}
RANGI = {"zwykly": "zwykły", "rzadki": "rzadki", "straznik": "Strażnik"}
KRAINY = {"las": "Las", "bagno": "Bagno", "dzungla": "Dżungla"}
RODZAJ = {"fizyczne": "fizyczne", "magiczne": "magiczne", "": "—"}


def wczytaj(sciezka):
    with open(os.path.join(ROOT, sciezka), encoding="utf-8") as f:
        return json.load(f)


def modul(sciezka, nazwa):
    pelna = os.path.join(ROOT, sciezka)
    sys.path.insert(0, os.path.dirname(pelna))
    try:
        spec = importlib.util.spec_from_file_location(nazwa, pelna)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.pop(0)


def proc(x):
    return f"{x * 100:.0f}%" if abs(x) >= 0.1 else f"{x * 100:.1f}%"


def opis_efektu(e):
    """Krótki opis efektu z pól silnika (typ, trwanie, siła)."""
    typ = e.get("typ", "")
    trwa = e.get("trwa", 0)
    czesci = []
    if typ == "obrazenia_w_czasie":
        zrodlo = {"cios": "ciosu atakującego", "zycie_celu": "maks. życia celu", "trafienie": "trafienia"}.get(e.get("sila"), e.get("sila"))
        czesci.append(f"obrażenia co turę: {proc(e.get('udzial', 0))} {zrodlo}")
        if e.get("stosy_maks", 1) > 1:
            czesci.append(f"do {e['stosy_maks']} stosów")
        if e.get("limit_ciosu"):
            czesci.append(f"najwyżej {proc(e['limit_ciosu'])} ciosu")
    else:
        if e.get("wartosc"):
            czesci.append(f"wartość {e['wartosc']}")
        if e.get("mana_kara"):
            czesci.append(f"kara many {e['mana_kara']}")
        czesci.append(typ.replace("_", " "))
    czesci.append(f"{trwa} tur" if trwa else "")
    return ", ".join(c for c in czesci if c)


def efekty_listy(lista, efekty):
    out = []
    for x in lista or []:
        nazwa = efekty.get(x.get("efekt"), {}).get("nazwa", x.get("efekt"))
        szansa = x.get("szansa", 1)
        out.append(nazwa + ("" if szansa >= 1 else f" ({proc(szansa)})"))
    return ", ".join(out) or "—"


def mody(m):
    if not m:
        return "—"
    # trwanie_* (tury), stosy_* (sztuki) i mana_startowa (punkty) to liczby, reszta — ułamki (procenty)
    def wart(k, v):
        if k.startswith(("trwanie_", "stosy_")) or k == "mana_startowa" or abs(v) >= 5:
            return f"{v:g}"
        return proc(v)
    return ", ".join(f"{k} {'+' if v > 0 else ''}{wart(k, v)}" for k, v in m.items())


def main():
    sucho = "--sucho" in sys.argv
    W = wczytaj("tools/walka/dane_walki.json")
    K = wczytaj("swiat/kuznia/ustawienia.json")
    efekty, umiej = W["efekty"], W["umiejetnosci"]
    bagno = modul("swiat/bagno_pas_gra/przeciwnicy.py", "przeciwnicy_bagna")
    dzungla = modul("swiat/dzungla_pas_gra/przeciwnicy.py", "przeciwnicy_dzungli")

    L = []
    L += ["---", "status: propozycja", "tags: [gra, walka, zestawienie]",
          f'źródło: "wygenerowane {date.today().isoformat()} przez tools/zestawienie_walki.py z danych silnika i pakietów krain"',
          "---", "# Walka — umiejętności, efekty i przeciwnicy (zestawienie)", "",
          "> [!info] Co to jest",
          "> Stan kodu, nie decyzja: spis tego, co dziś jest w silniku walki (`tools/walka/dane_walki.json` = "
          "`src/server/Walka/Dane.luau`) i w pakietach krain. Zbudowane na prośbę Pawła z 2.12.2026, żeby łatwo "
          "było coś zmienić, dodać albo usunąć. Liczby zmienia się w źródłach, potem tę notatkę generuje się "
          "od nowa: `python tools/zestawienie_walki.py`.", ""]

    # --- umiejętności graczy
    L += ["## Umiejętności aktywne (gracz)", "",
          "Koszt many 100 = pasek many pełny (mana rośnie z ciosów i z otrzymanych obrażeń). Siła = cios × mnożnik × moc (Inteligencja).", "",
          "| Klasa | Umiejętność | Na kogo | Mnożnik ciosu | Rodzaj | Efekty | Koszt many |", "|---|---|---|---|---|---|---|"]
    gracza = [(k, u) for k, u in umiej.items() if u.get("klasa") in KLASY]
    for kid, u in sorted(gracza, key=lambda x: (list(KLASY).index(x[1]["klasa"]), x[0])):
        L.append(f"| {KLASY[u['klasa']]} | {u['nazwa']} (`{kid}`) | {'wróg' if u['cel'] == 'wrog' else 'siebie'} | "
                 f"{u['mnoznik'] or '—'} | {RODZAJ.get(u.get('rodzaj', ''), u.get('rodzaj'))} | {efekty_listy(u.get('efekty'), efekty)} | {u['koszt_many']} |")
    L += ["", "## Umiejętności pasywne (gracz)", "", "| Klasa | Pasywka | Co robi | Modyfikatory |", "|---|---|---|---|"]
    for kid, p in sorted(W["pasywne"].items(), key=lambda x: (list(KLASY).index(x[1]["klasa"]) if x[1]["klasa"] in KLASY else 9, x[0])):
        L.append(f"| {KLASY.get(p['klasa'], p['klasa'])} | {p['nazwa']} (`{kid}`){' ★' if p.get('legendarna') else ''} | {p.get('opis', '')} | {mody(p.get('modyfikatory'))} |")
    L += ["", "## Pasywki broni", "", "| Klasa | Broń | Co robi | Modyfikatory |", "|---|---|---|---|"]
    for kid, p in sorted(W["pasywki_broni"].items(), key=lambda x: x[1]["klasa"]):
        L.append(f"| {KLASY.get(p['klasa'], p['klasa'])} | {p['nazwa']} (`{kid}`) | {p.get('opis', '')} | {mody(p.get('modyfikatory'))} |")

    # --- efekty i zaklęcia
    L += ["", "## Efekty w walce", "", "Trwają N tur nosiciela (na końcu jego tury tracą 1).", "",
          "| Efekt | Rodzaj | Działanie |", "|---|---|---|"]
    for kid, e in efekty.items():
        L.append(f"| {e['nazwa']} (`{kid}`) | {RODZAJ.get(e.get('rodzaj', ''), e.get('rodzaj'))} | {opis_efektu(e)} |")
    L += ["", "## Zaklęcia broni (silnik)", "",
          "Silnik zna dziś tyle zaklęć; szansa zadziałania jest stała (nie zależy jeszcze od rzadkości zaklęcia z enchantera).", "",
          "| Zaklęcie | Efekt | Szansa przy ciosie |", "|---|---|---|"]
    for kid, z in W["zaklecia"].items():
        L.append(f"| {z['nazwa']} (`{kid}`) | {efekty.get(z['efekt'], {}).get('nazwa', z['efekt'])} | {proc(z['szansa'])} |")
    L += ["", "Enchanter projektuje szansę według rzadkości zaklęcia: " +
          ", ".join(f"{k} {proc(v)}" for k, v in K["enchanter"]["szansaZadzialania"].items()) +
          " — w silniku to jeszcze nie działa (README kuźni, „Zaklęcie w walce”)."]

    # --- przeciwnicy
    skl = {}
    for s in K["skladniki"]:
        skl.setdefault(s["gatunek"], []).append(s)
    lup = K["lup"]

    def lup_tekst(gatunek, ranga):
        s = skl.get(gatunek)
        if not s:
            return "—"
        r = lup.get(ranga, {})
        ile = f"{r.get('sztuk', 1)}" + (f" (+1 z szansą {proc(r['szansaDrugiej'])})" if r.get("szansaDrugiej") else "")
        return f"{s[0]['nazwa']} × {ile}"

    def umiej_tekst(lista):
        out = []
        for u in lista or []:
            d = umiej.get(u)
            if d:
                ef = efekty_listy(d.get("efekty"), efekty)
                out.append(f"{d['nazwa']} (×{d['mnoznik'] or '—'}{', ' + ef if ef != '—' else ''})")
            else:
                out.append(u)
        return "; ".join(out) or "zwykły cios"

    wiersze = []
    for p in W["przeciwnicy"]:
        wiersze.append((p["kraina"], p))
    for kraina, m in (("bagno", bagno), ("dzungla", dzungla)):
        for p in m.PRZEPISY:
            wiersze.append((kraina, p))
    L += ["", "## Przeciwnicy krain", "",
          "Łup: wygrana daje składnik gatunku do kuźni (przegrana nic). Umiejętność potwora to atak jak cios gracza: "
          "można go uniknąć i zablokować.", ""]
    for kraina in ("las", "bagno", "dzungla"):
        L += [f"### {KRAINY[kraina]}", "", "| Przeciwnik | Ranga | Charakter | Umiejętności | Premie | Łup (kuźnia) |", "|---|---|---|---|---|---|"]
        for kr, p in wiersze:
            if kr != kraina:
                continue
            L.append(f"| {p['nazwa']} (`{p['id']}`) | {RANGI.get(p['ranga'], p['ranga'])} | {p.get('charakter', '')} | "
                     f"{umiej_tekst(p.get('umiejetnosci'))} | {mody(p.get('modyfikatory'))} | {lup_tekst(p['id'], p['ranga'])} |")
        L.append("")

    # --- umiejętności potworów (pełna lista z silnika)
    potw = [(k, u) for k, u in umiej.items() if u.get("klasa") not in KLASY]
    if potw:
        L += ["## Umiejętności potworów (silnik)", "", "| Umiejętność | Na kogo | Mnożnik | Rodzaj | Efekty |", "|---|---|---|---|---|"]
        for kid, u in potw:
            L.append(f"| {u['nazwa']} (`{kid}`) | {'wróg' if u['cel'] == 'wrog' else 'siebie'} | {u['mnoznik'] or '—'} | "
                     f"{RODZAJ.get(u.get('rodzaj', ''), u.get('rodzaj'))} | {efekty_listy(u.get('efekty'), efekty)} |")
        L.append("")

    L += ["## Powiązane", "", "- [[Kuźnia i enchanter — dane i balans (propozycja)]] · [[Rejestr decyzji]] · [[Pytania otwarte]]", ""]
    tekst = "\n".join(L)
    if sucho:
        print(tekst)
        return
    with open(CEL, "w", encoding="utf-8", newline="\n") as f:
        f.write(tekst)
    print("zapisano:", os.path.relpath(CEL, ROOT), f"({len(wiersze)} przeciwników)")


if __name__ == "__main__":
    main()
