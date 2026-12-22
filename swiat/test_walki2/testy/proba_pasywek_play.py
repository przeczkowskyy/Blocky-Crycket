#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play efektów pasywek i umiejętności w PRAWDZIWEJ walce krainy (nie w prototypie). Ok. 1 min, bez nagrań.

    python -B swiat/test_walki2/testy/proba_pasywek_play.py [--studio <id>]

Świeży gracz w pamięci (znacznik próby, zapis nietknięty) dostaje w slotach „ciecie” i dwie pasywki klasy, bije slime'a
w Lesie. Sprawdza: serwer krainy podaje umiejętności, klient pokazuje efekt obu pasywek, walka dochodzi do końca, konsola
nie ma błędów walki. Kod 0 = wszystko dobrze.
"""
import argparse
import os
import re
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
import film_walk_krain as F  # noqa: E402

KONT = "LasPasGra"
PASYWKI = {"wojownik": ("kolos", "furia"), "zwiadowca": ("zwinnosc", "oko_lowcy"), "mag": ("przeplyw_many", "skupiona_magia")}
AKTYWNA = {"wojownik": "ciecie", "zwiadowca": "zatruta_strzala", "mag": "kula_ognia"}
SLUCHACZ = ('workspace:SetAttribute("ProbaPasywek", "") for _, n in { "TestWalki2", "%s" } do local k = workspace:FindFirstChild(n) if k then '
            'k:GetAttributeChangedSignal("OstatniEfektPasywki"):Connect(function() workspace:SetAttribute("ProbaPasywek", '
            'workspace:GetAttribute("ProbaPasywek") .. k:GetAttribute("OstatniEfektPasywki") .. " ") end) end end return "ok"' % KONT)
WYNIKI = []


def punkt(nazwa, dobrze, opis):
    WYNIKI.append(bool(dobrze))
    F.log("%s %s: %s" % ("OK  " if dobrze else "ŹLE ", nazwa, opis))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    with F.Film(os.path.join(os.environ.get("TEMP", "."), "proba_pasywek"), "pasywki", a.studio, wierzch=False) as f:
        f.bez_poradnika()
        f.luau(F.KOD["cutscenki_oznacz"], "Server")
        f.czekaj(lambda: f.js(F.KOD["kont_atr"] % (KONT, '"SerwerPasaGotowy"'), "Server").get("SerwerPasaGotowy"), 60, 1.0)
        stan = f.js('return H:JSONEncode(J(workspace.%s.Sygnaly.SterowanieKlienta:Invoke("stan")))' % KONT)
        klasa = (stan.get("bohater") or {}).get("klasa")
        if klasa not in PASYWKI:
            punkt("bohater", False, stan)
            return 1
        lista = (AKTYWNA[klasa],) + PASYWKI[klasa]
        f.luau(SLUCHACZ)
        cel = f.czekaj(lambda: (lambda x: x if x.get("id") else None)(
            f.js((F.KOD["potwor_w_strefie"] % "s1").replace("PustyniaPasGra", KONT), "Server")), 40, 1.0) or {}
        p = f.js((F.KOD["pozycja_potwora"] % cel.get("id")).replace("PustyniaPasGra", KONT), "Server")
        f.luau(F.KOD["przestaw"] % (p[0] - 6, p[1] + 3.2, p[2], 1.0), "Server")
        time.sleep(1.5)
        f.luau('game:GetService("Players"):GetPlayers()[1]:SetAttribute("SkillLoadoutSilnik", \'["%s"]\') return "ok"' % '","'.join(lista), "Server")
        f.luau((F.KOD["walcz"] % cel["id"]).replace("PustyniaPasGra", KONT))
        ruszyla = f.czekaj(lambda: f.odtw('"stan"').get("faza") == "odtwarzanie", 15, 0.25)
        punkt("walka rusza", ruszyla, "%s, sloty %s" % (klasa, ", ".join(lista)))
        time.sleep(2)
        efekty = f.luau('return workspace:GetAttribute("ProbaPasywek")').split()
        punkt("efekty pasywek", efekty == list(PASYWKI[klasa]), efekty)
        koniec = f.czekaj(lambda: f.odtw('"stan"').get("faza") != "odtwarzanie", 90, 0.5)
        punkt("walka się kończy", koniec, f.odtw('"stan"').get("faza"))
        f.odtw('"zamknij"')
        zle = [w for w in f.call("get_console_output")["text"].splitlines()
               if re.search(r"TestWalki2|LasPasGra|ScenkiWalki|Efekty3D|OdtwarzaczWalki2", w) and re.search(r"rror|attempt to|Zdarzenie|Efekt:", w)]
        punkt("konsola", not zle, [f.maska(z)[:200] for z in zle[:5]] or "bez błędów walki")
    F.log("%d/%d" % (sum(WYNIKI), len(WYNIKI)))
    return 0 if WYNIKI and all(WYNIKI) else 1


if __name__ == "__main__":
    sys.exit(main())
