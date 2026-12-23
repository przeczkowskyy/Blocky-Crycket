#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pliki scenek walki (zrodla/Scenka<Nazwa>.luau): jedna lista dla gry, buildera, nagrań, podglądu i testów.

Nowy efekt umiejętności = jeden nowy plik. Ma w nim być:
  - `function M.zarejestruj(Efekty, ScenkiWalki)`: dopisuje scenkę do ScenkiWalki.SCENKI (i ozdobę statusu do Efekty.WYGLADY),
  - `M.WPISY = { <aktor> = { <umiejętność> = { styl = …, scenka = …, stop = …, nazwa = … } } }`: PEŁNY wpis choreografii
    (opis: Choreografie.luau przy Ch.WPISY_SCENEK). Aktor = potwór albo klasa gracza (wojownik, zwiadowca, mag).
Odtwarzacz wczytuje takie pliki sam. Choreografie.luau, OdtwarzaczWalki2.luau, zbuduj.py i testy zostają bez zmian,
więc kilka sesji może pracować naraz.

    python -B swiat/test_walki2/scenki.py          # lista plików i ich wpisów
    BC_SCENKI_POMIN=ScenkaA,ScenkaB …              # testy, podgląd i nagrania pomijają te pliki (cudza niedokończona praca)
"""
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
ZRODLA = os.path.join(TU, "zrodla")
WZOR = re.compile(r"^(Scenka[A-Z]\w*)\.luau$")


def nazwy():
    """Nazwy modułów Scenka<Nazwa> w kolejności wczytywania (alfabetycznie), bez wymienionych w BC_SCENKI_POMIN."""
    pomin = {x.strip() for x in os.environ.get("BC_SCENKI_POMIN", "").split(",") if x.strip()}
    return sorted(m.group(1) for m in map(WZOR.match, os.listdir(ZRODLA)) if m and m.group(1) not in pomin)


def zrodlo(nazwa):
    with open(os.path.join(ZRODLA, nazwa + ".luau"), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def blok(tekst, poczatek):
    """Treść nawiasu klamrowego otwartego tuż przed `poczatek` (napisy i komentarze Luau nie liczą się do dopasowania)."""
    i, ile = poczatek, 1
    while ile:
        if i >= len(tekst):
            raise ValueError("niezamknięta tabela")
        if tekst.startswith("--[[", i):
            i = tekst.index("]]", i) + 2
            continue
        if tekst.startswith("--", i):
            i = tekst.index("\n", i)
            continue
        c = tekst[i]
        if c in "\"'":
            i += 1
            while tekst[i] != c:
                i += 2 if tekst[i] == "\\" else 1
        ile += (c == "{") - (c == "}")
        i += 1
    return tekst[poczatek:i - 1]


def wpisy_pliku(nazwa):
    """Tabela WPISY pliku scenki jako słownik Pythona: {aktor: {umiejętność: wpis}}; plik bez WPISY → {}."""
    t = zrodlo(nazwa)
    m = re.search(r"^M\.WPISY = \{", t, re.M)
    if not m:
        return {}
    if os.path.join(REPO, "tools", "walka") not in sys.path:
        sys.path.insert(0, os.path.join(REPO, "tools", "walka"))
    import luau_mini as LM
    I = LM.Interpreter()
    I.laduj(nazwa + ".WPISY", "return {" + blok(t, m.end()) + "}")
    return LM.z_luau(I.wymagaj(nazwa + ".WPISY"))


def wpisy():
    """Wpisy wszystkich plików razem; ten sam aktor i umiejętność w dwóch plikach = błąd."""
    razem, skad = {}, {}
    for n in nazwy():
        for aktor, um in wpisy_pliku(n).items():
            for u, w in um.items():
                if (aktor, u) in skad:
                    raise ValueError("%s/%s ma wpis w dwóch plikach: %s i %s" % (aktor, u, skad[aktor, u], n))
                skad[aktor, u] = n
                razem.setdefault(aktor, {})[u] = w
    return razem


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for n in nazwy():
        w = wpisy_pliku(n)
        print("%-18s %s" % (n, "; ".join("%s: %s" % (a, ", ".join("%s → %s" % (u, x.get("scenka")) for u, x in um.items())) for a, um in w.items()) or "bez WPISY"))
