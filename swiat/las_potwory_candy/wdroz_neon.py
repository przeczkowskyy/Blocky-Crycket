#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Potwory Bagna i Dżungli (makieta v4) do Studio drogą Pustyni: kolor ze środka komórki palety, świecenia jako Neon.

    python -B swiat/las_potwory_candy/wdroz_neon.py siatki [id …]                # Blender → GLB (siatka na kość)
    python -B swiat/las_potwory_candy/wdroz_neon.py wgraj  [id …] --studio <id>  # GLB → zasób Model
    python -B swiat/las_potwory_candy/wdroz_neon.py probka [id …] --studio <id>  # ReplicatedStorage/ProbaPotworow (gra tego nie czyta)
    python -B swiat/las_potwory_candy/wdroz_neon.py usun_probke --studio <id>
    python -B swiat/las_potwory_candy/wdroz_neon.py wstaw  [id …] --studio <id> --zgoda-pawla
                                                    # ReplicatedStorage/SiatkiPotworow — PODMIANA W GRZE (potem szablon)

`wstaw` dopiero po wyraźnym „wchodzą” Pawła (25.12.2026: pierwsza podmiana była za wcześnie i ją cofnięto).
Kroki robi `swiat/pustynia_potwory/do_gry/wdroz.py`; tu są tylko inne potwory, stan i kontener próbki.
"""
import importlib
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.pustynia_potwory.do_gry import wdroz as P  # noqa: E402

W = P.W
KRAINA = {"rechotek": "bagno", "bulgotnik": "bagno", "klodoklap": "bagno", "ropucha_z_chatka": "bagno", "straznik_topieli": "bagno",
          "zwijogon": "dzungla", "gebokwiat": "dzungla", "kokosowy_silacz": "dzungla", "pancernik_ruin": "dzungla",
          "waz_stu_lian": "dzungla"}
GRA, PROBA = "SiatkiPotworow", "ProbaPotworow"
P.WYJ = os.path.join(REPO, "swiat", "postacie", "wynik", "krainy_potwory_candy")
P.STAN = os.path.join(TU, "zasoby_neon.json")


class _Klucz:                                                  # json z id gry zamiast „<id>_candy”
    def __init__(self, p, i):
        self._p, self._i = p, i

    def __getattr__(self, n):
        return getattr(self._p, n)

    def json(self):
        return dict(self._p.json(), id=self._i)


def model(i):
    p = importlib.import_module("swiat.%s_potwory_candy.%s" % (KRAINA[i], i)).zbuduj()
    bledy, _u = p.sprawdz()
    if bledy:
        sys.exit("%s: %s" % (i, "; ".join(bledy)))
    return _Klucz(p, i)


def zapisz_stan(s):
    s = dict(s, opis="Zasoby Model potworów Bagna i Dżungli (siatka na kość, Neon). Pisze swiat/las_potwory_candy/wdroz_neon.py.",
             zgoda="Paweł 2026-12-25: „to dawaj tak” — próbka w świetle gry; podmiana w grze osobno, po jego „wchodzą”")
    with open(P.STAN + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(s, ensure_ascii=False, indent=2) + "\n")
    os.replace(P.STAN + ".tmp", P.STAN)


def _chmura(s, sid, metoda, endpoint, body=None, files=None, scopes=("asset:read",), _stara=W.chmura):
    if body and "request" in body:
        body["request"]["description"] = "Blocky&Crycket: potwór Bagna lub Dżungli, siatki na kość"
    return _stara(s, sid, metoda, endpoint, body, files=files, scopes=scopes)


P.model, P.zapisz_stan, W.chmura = model, zapisz_stan, _chmura


def main():
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    sid = a.pop(a.index("--studio") + 1) if "--studio" in a else None
    zgoda = "--zgoda-pawla" in a
    co, ids = a[0], [x for x in a[1:] if not x.startswith("--")] or list(KRAINA)
    assert set(ids) <= set(KRAINA), ids
    if co == "siatki":
        return P.siatki(ids)
    if co == "wstaw" and not zgoda:
        sys.exit("wstaw podmienia potwory w grze — tylko po wyraźnym „wchodzą” Pawła (--zgoda-pawla)")
    if co in ("probka", "usun_probke"):
        W.NAGLOWEK = W.NAGLOWEK.replace(GRA, PROBA)
        W.KOD_KONTENER = W.KOD_KONTENER.replace(GRA, PROBA)
        W.KONTENER = PROBA

    def praca(luau, s, st):
        if co == "usun_probke":
            return print(luau('if K then K:Destroy() end\nreturn "próbka usunięta"'))
        {"wgraj": P.wgraj, "probka": P.wstaw, "wstaw": P.wstaw}[co](ids, luau, s, st)
    W._studio(type("A", (), {"studio": sid}), praca)


if __name__ == "__main__":
    main()
