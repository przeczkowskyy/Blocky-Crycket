# -*- coding: utf-8 -*-
"""Luau z typami dla testów bez Studio (24.12.2026): skrypty z src/ mają deklaracje typów (`type X = …`) i rzutowania
(`x :: any`), których parser tools/walka/luau_mini.py celowo nie zna (czysta logika pakietów ma ich nie używać — pilnują
tego ich testy). Tu parser je pomija, a reszta języka zostaje bez zmian.

    wykonaj(it, tekst, nazwa)   — jak LM.Interpreter.wykonaj
    skladnia(tekst, nazwa)      — tylko parsowanie; błąd = LM.BladSkladni
    modul_danych(sciezka)       — moduł danych bez usług Roblox (np. src/shared/SklepRobuxDane.luau) → słownik Pythona
"""
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
WALKA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(TU))), "tools", "walka")
if WALKA not in sys.path:
    sys.path.insert(0, WALKA)
import luau_mini as LM  # noqa: E402


class ParserZTypami(LM.Parser):
    def instrukcja(self):
        r, w, _ = self.pk()
        if r == "nazwa" and w in ("type", "export") and self.pk(1)[0] == "nazwa":
            self.bierz()
            if w == "export":
                self.bierz()
            self.nazwa_t()
            if self.jest("<"):
                self.nawiasy("<", ">")
            self.oczekuj("=")
            self.typ_()
            return lambda z: None
        return super().instrukcja()

    def wyrazenie_proste(self):
        e = super().wyrazenie_proste()
        while self.jest("::"):
            self.bierz()
            self.typ_()
        return e


def wykonaj(it, tekst, nazwa="kod"):
    cialo = ParserZTypami(tekst, nazwa, it).program()
    try:
        cialo(LM.Zasieg(it.globalne))
    except LM._Zwroc as r:
        return r.wartosci
    return []


def skladnia(tekst, nazwa="kod"):
    ParserZTypami(tekst, nazwa, LM.Interpreter()).program()


def modul_danych(sciezka):
    with open(sciezka, encoding="utf-8-sig") as f:
        t = wykonaj(LM.Interpreter(), f.read(), os.path.basename(sciezka))[0]
    # funkcje modułu (np. Dane.pozycja) pomijamy — do testów danych potrzebne są same dane
    czyste = LM.Tabela()
    for k in t.klucze():
        if not isinstance(t.get(k), LM.Funkcja):
            czyste.set(k, t.get(k))
    return LM.z_luau(czyste)
