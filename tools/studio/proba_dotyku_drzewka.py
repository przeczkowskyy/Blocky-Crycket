#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prawdziwy dotyk na symulowanym telefonie: karta heksa w drzewku umiejętności.

    python -B tools/studio/proba_dotyku_drzewka.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Karol 22.12.2026 (zadanie: „na telefonie po kliknięciu nie widać, co daje ulepszenie”). Sprawdza: karta zostaje po
puszczeniu palca, nie zasłania wybranego heksa, stuknięcie w kartę zamyka ją i nie zaznacza heksa pod spodem, drgnięcie
palca nie zamyka karty, przesunięcie mapy zamyka, przytrzymanie kupuje, „?” ma kartę, stuknięcie w puste miejsce zamyka.
Kod wyjścia 0 = wszystko OK. Wspólna część: dotyk_telefon.py.
"""
import argparse
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

STAN = r'''local pl=game:GetService("Players").LocalPlayer local g=pl.PlayerGui.SkillTree
local H=game:GetService("HttpService") local t=g:FindFirstChild("Tooltip",true) local c=g:FindFirstChild("Content",true)
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local h={} for _,x in g:GetDescendants() do if x.Name=="Hit" then h[x.Parent.Name]={r=r(x),zakryty=x.Parent:FindFirstChild("Icon")==nil} end end
return H:JSONEncode({karta=t.Visible,opis=t.Desc.Text,rk=r(t),mapa=r(c),heksy=h,gems=pl:GetAttribute("Gems"),drzewko=pl:GetAttribute("SkillTree")})'''


def srodek(r):
    return r[0] + r[2] / 2, r[1] + r[3] / 2


def w(r, p):
    return r[0] <= p[0] <= r[0] + r[2] and r[1] <= p[1] <= r[1] + r[3]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie", default="samsung_galaxy_a06")
    a = ap.parse_args()
    with Telefon(a.folder, a.studio, a.urzadzenie) as t:
        def dotknij(p, **k):
            t.dotknij(p[0], p[1], **k)
            return json.loads(t.lu(STAN))

        t.lu('game:GetService("Players"):GetPlayers()[1]:SetAttribute("Gems",500) return "ok"', "Server")
        t.otworz("Skills")
        m = json.loads(t.lu(STAN))["mapa"]
        t.zmierz(m[0] + m[2] * 0.5, m[1] + 6)
        for n in ("Player_Str1", "Player_Gold1", "Player_Con1", "Player_Slot1"):
            st = json.loads(t.lu(STAN))
            if st["karta"]:
                st = dotknij(srodek(st["rk"]))
                t.punkt("stuknięcie w kartę zamyka ją", not st["karta"])
            st = dotknij(srodek(st["heksy"][n]["r"]))
            t.punkt("karta zostaje: " + n, st["karta"], st["opis"])
            t.punkt("karta nie zasłania heksa: " + n, not w(st["rk"], srodek(st["heksy"][n]["r"])))
            t.zrzut("karta_" + n)
        st = dotknij(srodek(st["rk"]))
        p = srodek(st["heksy"]["Player_Str1"]["r"])
        st = dotknij((p[0] + 5, p[1] + 4), do=(p[0] + 12, p[1] + 9))
        t.punkt("drgnięcie palca nie zamyka karty", st["karta"])
        st = dotknij(p, do=(p[0] - 90, p[1] + 30))
        t.punkt("przesunięcie mapy zamyka kartę", not st["karta"])
        t.punkt("samo oglądanie nic nie kupuje", st["gems"] == 500, st["gems"])
        st = dotknij(srodek(st["heksy"]["Player_Gold1"]["r"]), ms=3200)
        t.punkt("przytrzymanie kupuje", st["gems"] < 500 and "Player_Gold1" in st["drzewko"], st["gems"])
        if st["karta"]:
            st = dotknij(srodek(st["rk"]))
        m = st["mapa"]
        zak = [h["r"] for h in st["heksy"].values() if h["zakryty"] and w([m[0] + 40, m[1] + 30, m[2] - 80, m[3] - 80], srodek(h["r"]))]
        if zak:
            st = dotknij(srodek(zak[0]))
            t.punkt("„?” mówi, co ulepszyć", st["karta"] and "reveal" in st["opis"], st["opis"])
            t.zrzut("karta_zakryty")
        wolne = [(m[0] + x, m[1] + y) for x in range(12, int(m[2]) - 12, 12) for y in range(20, int(m[3]) - 12, 12)]
        wolne = [q for q in wolne if not w(st["rk"], q) and not any(w(h["r"], q) for h in st["heksy"].values())]
        st = dotknij(wolne[0])
        t.punkt("stuknięcie obok zamyka kartę", not st["karta"])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
