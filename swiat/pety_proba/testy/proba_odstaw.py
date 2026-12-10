#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: odstawianie peta do zagrody z okna Pets w HUD (10.12.2026, błąd zgłoszony przez Karola:
„nie da się odłożyć peta do zagrody”).

    python -B swiat/pety_proba/testy/proba_odstaw.py --studio <id>

Play ze znacznikiem próby (tools/zapis_prob przez StudioMCP) — zapis gracza nietknięty. Punkty:
  O01 gotowość: zdalne ReplicatedStorage.OknoPetow jest, haczyk serwera petów odpowiada
  O02 dwa pety kupione haczykiem "kup" (wymuszony los), jeden za graczem (slot 1)
  O03 okno: "zdejmij", 1 bez peta w slocie 2 → nikt nie idzie za graczem, bez tekstu odmowy, pet stoi w zagrodzie
  O04 okno: "zaloz" z powrotem → pet za graczem; drugi do slotu 2; "zdejmij", 1 → zamiana (drugi wchodzi na slot 1)
  O05 okno: "zdejmij_wszystkie" → oba sloty puste, oba pety w zagrodzie
  O06 konsola: bez błędów OknoPetow / PetyProba
Kod wyjścia 0 = wszystko OK.
"""
import argparse
import json
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (os.path.join(REPO, "swiat", "test_walki2", "testy"), os.path.join(REPO, "tools"), os.path.dirname(TU)):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from sesja_play import SesjaPlay, log  # noqa: E402

J = ('local H = game:GetService("HttpService") ')
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
HACZYK = GR + 'local h = workspace.PetyProba.Sygnaly.SterowanieSerwera '
# okno po stronie klienta: to samo zdalne, którego używa OknoPetowClient
OKNO = (J + 'local F = game:GetService("ReplicatedStorage"):WaitForChild("OknoPetow", 10) '
        'local w = F:InvokeServer(%s) local z = {} '
        'for _, p in ipairs(w.pety or {}) do table.insert(z, { pet = p.pet, w = p.wZagrodzie, k = p.kopie }) end '
        'return H:JSONEncode({ ok = w.ok, tekst = w.tekst, pierwszy = w.pierwszy, drugi = w.drugi, pety = z })')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    lista = []

    def punkt(kod, ok, opis):
        lista.append((kod, ok))
        log("%-4s %s  %s" % (kod, "OK" if ok else "BŁĄD", opis))

    with SesjaPlay(studio=a.studio) as s:
        def okno(argi):
            for i in range(3):
                try:
                    return json.loads(s.luau(OKNO % argi, "Client"))
                except Exception as e:  # noqa: BLE001
                    if i == 2:
                        raise
                    log("okno: ponawiam:", str(e)[:160])
                    time.sleep(3)

        def w_zagrodzie(st):
            return sorted(p["pet"] for p in st["pety"] if p.get("w"))

        # O01
        st0 = okno('"stan"')
        hak = s.luau(HACZYK + 'local w = h:Invoke("stan", gracz) return tostring(type(w) == "table" and w.stanGracza)', "Server").strip()
        punkt("O01", st0.get("ok") is True and hak == "true", "okno stan ok=%s, haczyk serwera petów: %s, petów na starcie %d"
              % (st0.get("ok"), hak, len(st0["pety"])))

        # O02 — dwa różne pety z leśnego jajka (wymuszony los: początek i koniec tabeli szans)
        s.luau(GR + 'gracz:SetAttribute("Gold", 50000) return "ok"', "Server")
        kupione = []
        for r in (0.01, 0.55, 0.90, 0.97, 0.995):
            w = s.luau(HACZYK + J + 'local w = h:Invoke("kup", gracz, "jajko_lesne", { r = %f, bezPokazu = true }) '
                       'return H:JSONEncode({ ok = w and w.ok, pet = w and w.pet, powod = w and w.powod })' % r, "Server")
            w = json.loads(w)
            if w.get("ok") and w.get("pet") not in kupione:
                kupione.append(w["pet"])
            time.sleep(1.2)
            s.luau(HACZYK + 'h:Invoke("zwolnij", gracz) return "ok"', "Server")
            if len(kupione) >= 2:
                break
        time.sleep(1.0)
        st = okno('"stan"')
        if len(kupione) >= 2 and not st.get("pierwszy"):
            st = okno('"zaloz", "%s"' % kupione[0])
        punkt("O02", len(kupione) >= 2 and bool(st.get("pierwszy")), "kupione %s, slot 1: %s, slot 2: %s"
              % (kupione, st.get("pierwszy"), st.get("drugi")))
        if len(kupione) < 2:
            punkt("O03", False, "bez dwóch petów nie ma czego sprawdzać")
            return 1
        if st.get("drugi"):
            st = okno('"zdejmij", 2')
        pierwszy = st["pierwszy"]

        # O03 — sedno błędu: zdjęcie jedynego założonego peta
        time.sleep(0.4)
        po = okno('"zdejmij", 1')
        atr = s.luau(GR + 'return tostring(gracz:GetAttribute("PetAktywny"))', "Server").strip()
        punkt("O03", po.get("ok") is True and not po.get("pierwszy") and not po.get("tekst") and pierwszy in w_zagrodzie(po)
              and atr == "nil",
              "po zdjęciu „%s”: slot 1 = %s, tekst = %s, w zagrodzie %s, atrybut PetAktywny = %s"
              % (pierwszy, po.get("pierwszy"), po.get("tekst"), w_zagrodzie(po), atr))

        # O04 — założenie z powrotem, drugi do slotu 2, zdjęcie slotu 1 = zamiana (jak dotąd)
        time.sleep(0.4)
        z1 = okno('"zaloz", "%s"' % kupione[0])
        time.sleep(0.4)
        z2 = okno('"zaloz", "%s"' % kupione[1])
        time.sleep(0.4)
        z3 = okno('"zdejmij", 1')
        punkt("O04", z1.get("pierwszy") == kupione[0] and z2.get("drugi") == kupione[1] and z3.get("pierwszy") == kupione[1]
              and not z3.get("drugi"),
              "założony %s, drugi %s, po zdjęciu slotu 1: slot 1 = %s, slot 2 = %s"
              % (z1.get("pierwszy"), z2.get("drugi"), z3.get("pierwszy"), z3.get("drugi")))

        # O05 — UNEQUIP ALL
        time.sleep(0.4)
        okno('"zaloz", "%s"' % kupione[0])
        time.sleep(0.4)
        w5 = okno('"zdejmij_wszystkie"')
        punkt("O05", not w5.get("pierwszy") and not w5.get("drugi") and not w5.get("tekst")
              and set(kupione[:2]) <= set(w_zagrodzie(w5)),
              "po UNEQUIP ALL: slot 1 = %s, slot 2 = %s, tekst = %s, w zagrodzie %s"
              % (w5.get("pierwszy"), w5.get("drugi"), w5.get("tekst"), w_zagrodzie(w5)))

        # O06 — konsola
        kons = s.konsola() if hasattr(s, "konsola") else ""
        zle = [w for w in str(kons).splitlines() if ("OknoPetow" in w or "PetyProba" in w) and ("error" in w.lower() or "attempt to" in w)]
        punkt("O06", not zle, "linii błędów OknoPetow / PetyProba: %d %s" % (len(zle), zle[:2]))

    ok = all(o for _, o in lista)
    log("KONIEC:", "wszystko OK" if ok else "są błędy")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
