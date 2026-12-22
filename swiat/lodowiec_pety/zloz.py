#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Motywy efektów i dane petów Lodowca — trzymane OBOK gry, dopóki Lodowiec nie jest budowany (D-322).

    python -B swiat/lodowiec_pety/zloz.py            # sprawdza, czy fragmenty pasują do dzisiejszych plików petów; nic nie zapisuje
    python -B swiat/lodowiec_pety/zloz.py --wpisz    # DOPIERO przy budowie krainy: dopisuje do swiat/pety_proba (gra zobaczy pety!)

Po --wpisz zwykła droga pakietu petów: dane_petow.py → zbuduj.py --sucho → testy/test_petow.py → Studio.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
EFEKTY = os.path.join(REPO, "swiat", "pety_proba", "zrodla", "EfektyPetow.luau")
USTAWIENIA = os.path.join(REPO, "swiat", "pety_proba", "ustawienia.json")
MOTYWY = ("banka", "zorza")


def czytaj(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def efekty(stare=None):
    """EfektyPetow.luau z motywami Lodowca (tekst)."""
    s = stare or czytaj(EFEKTY)
    if "local function banka(" in s:
        return s
    m = list(re.finditer(r"^local MOTYWY = \{.*?\}", s, re.M | re.S))
    if len(m) != 1:
        raise SystemExit("STOP: w EfektyPetow.luau nie ma jednej tabeli MOTYWY — plik się zmienił")
    m = m[0]
    tab = m.group(0)[:-1].rstrip().rstrip(",") + ",\n\t" + ", ".join("%s = %s" % (x, x) for x in MOTYWY) + " }"
    return s[:m.start()] + czytaj(os.path.join(TU, "motywy.luau")) + "\n" + tab + s[m.end():]


def wpis():
    return json.loads(czytaj(os.path.join(TU, "wpis_petow.json")))


def ustawienia(stare=None):
    """ustawienia.json z petami Lodowca (słownik) — do sprawdzenia, że nic się nie powtarza."""
    u, w = stare or json.loads(czytaj(USTAWIENIA)), wpis()
    ma = {p["id"] for p in u["pety"]} | {j["id"] for j in u["jajka"]}
    for p in w["pety"] + [w["jajko"]]:
        if p["id"] in ma:
            raise SystemExit("STOP: %s już jest w ustawienia.json" % p["id"])
    u["pety"] += w["pety"]
    u["jajka"].append(w["jajko"])
    u["efekty_rzadkosci"]["pety"].update(w["efekty"])
    u["zagroda"]["mnozniki_jajek"][w["jajko"]["id"]] = w["mnoznik_zagrody"]
    return u


def wpisz_ustawienia():
    """Dopisek w tekście, żeby nie przeformatować pliku pisanego ręcznie."""
    s, w = czytaj(USTAWIENIA), wpis()
    j = lambda x: json.dumps(x, ensure_ascii=False)

    def wstaw(tekst, kotwica, nowe):
        """Dopisuje `nowe` za ostatnim elementem listy albo obiektu, który zaczyna `kotwica`."""
        i = tekst.index(kotwica) + len(kotwica)
        gl, nap, k = 1, False, i
        while gl:
            c = tekst[k]
            if nap:
                k += c == "\\"
                nap = c != '"'
            elif c == '"':
                nap = True
            else:
                gl += (c in "[{") - (c in "]}")
            k += 1
        k -= 1
        kon = len(tekst[:k].rstrip())
        return tekst[:kon] + ",\n    " + nowe + tekst[kon:]
    s = wstaw(s, '"pety": [', ",\n    ".join(j(p) for p in w["pety"]))
    s = wstaw(s, '"jajka": [', j(w["jajko"]))
    k = s.index('"efekty_rzadkosci"')
    s = s[:k] + wstaw(s[k:], '"pety": {', ",\n      ".join("%s: %s" % (j(a), j(b)) for a, b in w["efekty"].items()))
    s = wstaw(s, '"mnozniki_jajek": {', "%s: %s" % (j(w["jajko"]["id"]), j(w["mnoznik_zagrody"])))
    if json.loads(s) != ustawienia():
        raise SystemExit("STOP: dopisek nie zgadza się ze scalonymi danymi")
    return s


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    e, u = efekty(), wpisz_ustawienia()
    print("pasuje: motywy %s, 5 petów i %s (EfektyPetow %d wierszy, ustawienia %d wierszy)" % (", ".join(MOTYWY), wpis()["jajko"]["id"], e.count("\n"), u.count("\n")))
    if "--wpisz" not in sys.argv:
        print("nic nie zapisano; --wpisz dopiero przy budowie Lodowca")
        return
    for p, t in ((EFEKTY, e), (USTAWIENIA, u)):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        print("zapisano", os.path.relpath(p, REPO))


if __name__ == "__main__":
    main()
