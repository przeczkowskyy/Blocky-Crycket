#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drzewko w walce (D-320): kupuje dziewięć heksów walki każdą klasą i sprawdza, czy liczby dochodzą do walki.

    python -B tools/studio/proba_drzewka_walka.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Play na symulowanym telefonie, świeży gracz bez zapisu (dotyk_telefon.py). Dla Wojownika, Zwiadowcy i Maga: podgląd
bohatera przed zakupami, zakup wszystkich poziomów przez prawdziwe zdarzenie SkillTreeBuy, atrybuty ST_*, opis bohatera
wysyłany do walki (pole premie) i podgląd po zakupach (życie, unik, krytyk, blok, Pancerz…). Potem karty heksów
w oknie (nazwa klasy, NOW / NEXT), SKILL SLOT II po Strażniku Bagna, poziom 1 umiejętności w opisie walki i wiersze
„Skill tree: …” na kartach statystyk. Kod wyjścia 0 = wszystko OK.
"""
import argparse
import json
import sys
import os
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

HEKSY = ["Player_Str1", "Player_Con1", "Player_Int1", "Player_Dex1", "Player_Arm1", "Player_Luck1", "Player_Str2",
         "Player_Con2", "Player_All"]
# nazwy, które mają być na heksach klasy (reszta wspólna)
NAZWY = {"Warrior": {"Player_Str1": "BIG PAWS", "Player_Int1": "IRON GUARD", "Player_Str2": "ARMOR BREAK"},
         "Scout": {"Player_Str1": "BIG PAWS", "Player_Int1": "DEADLY AIM", "Player_Str2": "QUICK DRAW"},
         "Mage": {"Player_Str1": "SPELL POWER", "Player_Int1": "MANA SPARK", "Player_Str2": "CHEAP SPELLS"}}
WSPOLNE = {"zycie": .10, "unik": .05, "pancerz": .25, "krytyk": .075, "leczenie": .10, "leczenie_prog": .35}
PREMIE = {"Warrior": dict(WSPOLNE, cios_zwykly=.15, blok=.06, pancerz_wroga=-.15),
          "Scout": dict(WSPOLNE, cios_zwykly=.15, mnoznik_krytyka=.25, mana_startowa=40),
          "Mage": dict(WSPOLNE, moc=.15, mana_startowa=25, koszt_many=.10)}

SERWER = '''local g=game:GetService("Players"):GetPlayers()[1]
g:SetAttribute("Class","%s") g:SetAttribute("Gems",900000) g:SetAttribute("Level",40)
g:SetAttribute("PokonalStraznikaBagna",true)
g:SetAttribute("SkillTree",'{"Player_Root":1,"Pets_Root":1}') task.wait(1.2) return "ok"'''
OPIS = '''local g=game:GetService("Players"):GetPlayers()[1] local H=game:GetService("HttpService")
local ok,o=pcall(function() return workspace.StanGracza.Sygnaly.Bohater:Invoke(g) end)
if not ok or type(o)~="table" then return H:JSONEncode({blad=tostring(o)}) end
local a={} for k,v in g:GetAttributes() do if k:sub(1,3)=="ST_" then a[k]=v end end
return H:JSONEncode({premie=o.premie or {},um=o.umiejetnosci,poz=o.poziomy_umiejetnosci or {},st=a,drzewko=g:GetAttribute("SkillTree"),stp=g:GetAttribute("STP_Strength")})'''
PODGLAD = '''task.wait(.5) local w=game:GetService("ReplicatedStorage").PodgladBohatera:InvokeServer()
return game:GetService("HttpService"):JSONEncode(w)'''
KUP = '''local e=game:GetService("ReplicatedStorage").SkillTreeBuy
for _,id in {%s} do for _=1,%d do e:FireServer(id) task.wait(.2) end end task.wait(.8) return "ok"'''
OKNO = r'''local g=game:GetService("Players").LocalPlayer.PlayerGui.SkillTree
local H=game:GetService("HttpService") local t=g:FindFirstChild("Tooltip",true) local c=g:FindFirstChild("Content",true)
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local h={} for _,x in g:GetDescendants() do if x.Name=="Hit" then local n=x.Parent:FindFirstChild("NodeName") h[x.Parent.Name]={r=r(x),n=n and n.Text:gsub("\n"," ") or "?"} end end
return H:JSONEncode({karta=t.Visible,opis=t.Desc.Text,teraz=t.Now.Visible and t.Now.Text or "",potem=t.Next.Visible and t.Next.Text or "",rk=r(t),mapa=r(c),heksy=h})'''
STATYSTYKI = r'''local pg=game:GetService("Players").LocalPlayer.PlayerGui local H=game:GetService("HttpService")
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local k={} for _,x in pg.EquipmentPanel.Panel.Stats:GetChildren() do if x.Name:match("^Card_") then k[x.Name]=r(x) end end
local l={} for _,x in pg.PodpowiedzPrzedmiotu.Tooltip:GetDescendants() do if x:IsA("TextLabel") and x.Visible and x.Text~="" then table.insert(l,x.Text) end end
return H:JSONEncode({staty=k,teksty=l,karta=pg.PodpowiedzPrzedmiotu.Tooltip.Visible})'''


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
        def js(kod, dm="Client"):
            tekst = t.lu(kod, dm)
            try:
                return json.loads(tekst)
            except ValueError:
                raise SystemExit("zła odpowiedź: " + tekst[:300])

        zmierzone = False
        for klasa, nazwy in NAZWY.items():
            t.lu(SERWER % klasa, "Server")
            przed_o, przed = js(OPIS, "Server"), js(PODGLAD)
            t.punkt("%s: bez zakupów drzewko nic nie dodaje" % klasa, not przed_o.get("premie"), przed_o.get("premie"))
            t.lu(KUP % (",".join('"%s"' % h for h in HEKSY[:3]), 1))
            # karty na poziomie 1: nazwa klasy, NOW i NEXT
            t.otworz("Skills")
            st = js(OKNO)
            if not zmierzone:
                t.zmierz(st["mapa"][0] + st["mapa"][2] * .5, st["mapa"][1] + 6)
                zmierzone = True
            st = js(OKNO)
            for h, n in nazwy.items():
                if h == "Player_Str2":
                    continue
                t.punkt("%s: heks %s" % (klasa, n), st["heksy"].get(h, {}).get("n") == n, st["heksy"].get(h))
                if st["karta"]:
                    t.dotknij(*srodek(st["rk"]))
                t.dotknij(*srodek(js(OKNO)["heksy"][h]["r"]))
                st = js(OKNO)
                t.punkt("%s: karta %s ma NOW i NEXT" % (klasa, n), st["karta"] and st["teraz"].startswith("NOW") and
                        st["potem"].startswith("NEXT"), "%s | %s | %s" % (st["opis"], st["teraz"], st["potem"]))
                t.zrzut("%s_%s" % (klasa, n.replace(" ", "_")))
            t.otworz("Skills")  # zamyka okno
            t.lu(KUP % (",".join('"%s"' % h for h in HEKSY), 5))
            t.lu(KUP % ('"Player_Slot1"', 1))
            po_o, po = js(OPIS, "Server"), js(PODGLAD)
            pr = po_o.get("premie", {})
            zle = {k: (pr.get(k), v) for k, v in PREMIE[klasa].items() if abs((pr.get(k) or 0) - v) > 1e-6}
            t.punkt("%s: premie walki co do liczby" % klasa, not zle and len(pr) == len(PREMIE[klasa]), zle or pr)
            t.punkt("%s: ALL STATS daje punkty statystyk" % klasa, (po_o.get("stp") or 0) >= 50, po_o.get("stp"))
            t.punkt("%s: życie w górę o ok. 10%% i więcej" % klasa, po["zycie"] >= przed["zycie"] * 1.09,
                    "%s -> %s" % (przed["zycie"], po["zycie"]))
            t.punkt("%s: unik, krytyk i Pancerz w górę" % klasa, po["unik"] > przed["unik"] + .04 and
                    po["krytyk"] > przed["krytyk"] + .06 and po["pancerz"] > przed["pancerz"] * 1.2,
                    {k: (przed[k], po[k]) for k in ("unik", "krytyk", "pancerz", "blok", "mnoznikKrytyka", "moc", "ciosDo")})
            t.otworz("Skills")
            t.zrzut("%s_drzewko" % klasa)
            st = js(OKNO)
            t.punkt("%s: heks %s na trzecim pierścieniu" % (klasa, nazwy["Player_Str2"]),
                    st["heksy"].get("Player_Str2", {}).get("n") == nazwy["Player_Str2"], st["heksy"].get("Player_Str2"))
            t.otworz("Skills")
        # SKILL SLOT II po Strażniku Bagna (bez Dżungli) i poziom 1 umiejętności w walce — Mag z ostatniego przebiegu
        t.lu(KUP % ('"Player_Fireball","Player_Slot2","Player_Flow","Player_Barrier"', 1))
        t.lu('local f=game:GetService("ReplicatedStorage").SkillSloty f:InvokeServer("wybierz",1,"Player_Fireball") task.wait(.4) '
             'f:InvokeServer("wybierz",2,"Player_Barrier") task.wait(.6) return "ok"')
        o = js(OPIS, "Server")
        t.punkt("SKILL SLOT II kupiony po Bagnie, BARRIER w slocie 2", o.get("um") == ["kula_ognia", "bariera"], o.get("um"))
        t.punkt("poziom 1 umiejętności dochodzi do walki", (o.get("poz") or {}).get("bariera") == 1, o.get("poz"))
        # karty umiejętności: liczby z danych walki (SkilleDane); mapa przesunięta, żeby dolne heksy były na ekranie
        t.otworz("Skills")
        m = js(OKNO)["mapa"]
        p = (m[0] + m[2] * .12, m[1] + m[3] * .8)
        t.dotknij(p[0], p[1], do=(p[0], p[1] - m[3] * .6))
        for h, szukaj in (("Player_Barrier", "In a slot"), ("Player_Flow", "Mana"), ("Player_Slot2", "slot")):
            st = js(OKNO)
            if st["karta"]:
                t.dotknij(*srodek(st["rk"]))
                st = js(OKNO)
            t.dotknij(*srodek(st["heksy"][h]["r"]))
            st = js(OKNO)
            t.punkt("karta %s mówi liczbami" % h, st["karta"] and szukaj in st["opis"], [st["opis"], st["teraz"], st["potem"]])
            t.zrzut("karta_" + h)
        t.otworz("Skills")
        t.otworz("Equipment")
        time.sleep(1)
        st = js(STATYSTYKI)
        for karta in ("Card_Constitution", "Card_Intelligence"):
            t.dotknij(*srodek(st["staty"][karta]))
            s2 = js(STATYSTYKI)
            t.punkt("%s: wiersze z drzewka" % karta, s2["karta"] and any("Skill tree:" in x for x in s2["teksty"]), s2["teksty"])
            t.zrzut("postac_" + karta)
            t.dotknij(*srodek(st["staty"][karta]))
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
