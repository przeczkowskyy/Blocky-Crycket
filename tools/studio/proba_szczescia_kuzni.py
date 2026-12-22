#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba szczęścia w kuźni (D-323, 22.12.2026) w Play: heks LUCKY FORGE kupiony przez zdalne drzewka, składniki Strażnika
i rzadkie dołożone w oknie kuźni, a procent Legendary na ekranie zgodny z serwerem.

    python -B tools/studio/proba_szczescia_kuzni.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402
from proba_uwag_karola import Komputer, PG, WID, srodek  # noqa: E402

START = '''local g=game:GetService("Players"):GetPlayers()[1] local K=workspace:WaitForChild("Kuznia",30)
local t0=os.clock() repeat task.wait() until K:GetAttribute("SerwerKuzniGotowy") or os.clock()-t0>20
g:SetAttribute("Gold",5000) g:SetAttribute("Gems",2000) g:SetAttribute("Level",9)
local r=K.Sygnaly.SterowanieSerwera:Invoke("daj_skladniki",g,{kula_slime=20,mech_trolla=8,serce_gaju=20})
return tostring(type(r)=="table" and r.ok~=false)'''
KUP = '''local r=game:GetService("ReplicatedStorage"):FindFirstChild("%s",true) r:FireServer("%s") task.wait(.45) return "ok"'''
STAN = '''local g=game:GetService("Players"):GetPlayers()[1] return game:GetService("HttpService"):JSONEncode({atr=g:GetAttribute("DrzewkoKuzni_legendary"),
drzewko=g:GetAttribute("SkillTree"),gems=g:GetAttribute("Gems")})'''
SZANSE = '''local H=game:GetService("HttpService") local f=game:GetService("ReplicatedStorage").Kuznia local o={}
for i,w in H:JSONDecode([=[%s]=]) do task.wait(.4) local r=f:InvokeServer("szanse",nil,w,"Weapon") o[i]={ok=r.ok,l=r.szanse and r.szanse.legendary,c=r.szanse and r.szanse.common,p=r.premiaSkladnikow,g=r.gwarancja,powod=r.powod} end
return H:JSONEncode(o)'''
OKNO = PG + WID + '''local o={kafle={}} for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then
local s=g:FindFirstChild("SzansaLegendary",true) if s and wid(s) then o.leg=s.Napis.Text o.com=(g:FindFirstChild("SzansaCommon",true)).Napis.Text o.hint=(g:FindFirstChild("PodpowiedzWsadu",true)).Text o.licz=(g:FindFirstChild("Licznik",true)).Text
local h=g:FindFirstChild("PodpowiedzWsadu",true) o.miesci=h.TextFits
for _,id in {"kula_slime","mech_trolla","serce_gaju"} do local b=g:FindFirstChild(id,true) if b and wid(b) then o.kafle[id]=r(b) end end end end end return H:JSONEncode(o)'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie")
    a = ap.parse_args()
    with (Telefon(a.folder, a.studio, a.urzadzenie) if a.urzadzenie else Komputer(a.folder, a.studio)) as t:
        def js(kod, dm="Client"):
            w = t.lu(kod, dm) or "{}"
            try:
                return json.loads(w)
            except ValueError:
                raise SystemExit("odpowiedź Studio: " + w[:600])

        if a.urzadzenie:
            t.zmierz(300, 20)
        t.punkt("składniki dane", t.lu(START, "Server").strip('"') == "true")
        wsady = [{"kula_slime": 4}, {"mech_trolla": 4}, {"serce_gaju": 4}, {"serce_gaju": 16}]
        # pierwsze wykucie ma gwarancję Rare: Legendary bez zmian, Common = 0
        s = js(SZANSE % json.dumps(wsady))
        t.punkt("serwer: składniki 2 / 2,4 / 3 / 6%", [round(x.get("l") or 0, 2) for x in s] == [2, 2.4, 3, 6], s)

        # heks: przed poziomem 10 zablokowany, potem 5 poziomów za Diamenty
        zd = "SkillTreeBuy" if "true" in t.lu('return tostring(game:GetService("ReplicatedStorage"):FindFirstChild("SkillTreeBuy",true)~=nil)') else "BuySkill"
        for n in ("Player_Gold1", "Player_Gold2", "Player_Forge"):
            t.lu(KUP % (zd, n))
        w = js(STAN, "Server")
        t.punkt("poziom 9: heks jeszcze zamknięty", not w.get("atr") and "Player_Gold2" in w["drzewko"] and "Player_Forge" not in w["drzewko"], w)
        t.lu('game:GetService("Players"):GetPlayers()[1]:SetAttribute("Level",12) return "ok"', "Server")
        time.sleep(1)
        g0 = js(STAN, "Server")["gems"]
        for _ in range(6):  # szósty raz: ponad maksimum, nic nie bierze
            t.lu(KUP % (zd, "Player_Forge"))
        w = js(STAN, "Server")
        t.punkt("LUCKY FORGE 5/5 = +2 punkty, koszt 375 Diamentów", abs((w.get("atr") or 0) - 2) < 1e-6 and g0 - w["gems"] == 375, w)
        s = js(SZANSE % json.dumps(wsady))
        t.punkt("serwer: z heksem 4 / 4,4 / 5 / 8%", [round(x.get("l") or 0, 2) for x in s] == [4, 4.4, 5, 8], s)
        t.lu(PG + 'for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        t.otworz("Skills")
        t.zrzut("drzewko")
        t.otworz("Skills")

        # okno kuźni: dokładanie składników kliknięciami
        t.otworz("Forge")
        o = js(OKNO)
        t.punkt("okno: bez wsadu 4%", o.get("leg") == "4.0%", o)
        for _ in range(4):
            t.dotknij(*srodek(o["kafle"]["serce_gaju"]), czekaj=0.15)
        time.sleep(1.6)
        o = js(OKNO)
        t.punkt("okno: 4 składniki Strażnika = 5% i napis +1%", o.get("leg") == "5.0%" and o.get("hint") == "LEGENDARY +1.0%!" and o.get("miesci"), o)
        t.zrzut("kuznia_4_straznik")
        for _ in range(12):
            t.dotknij(*srodek(o["kafle"]["serce_gaju"]), czekaj=0.1)
        time.sleep(1.6)
        o = js(OKNO)
        t.punkt("okno: 16 składników Strażnika = 8% i napis +4%", o.get("leg") == "8.0%" and o.get("hint") == "LEGENDARY +4.0%!", o)
        t.zrzut("kuznia_16_straznik")
        kons = [x for x in (t.call("get_console_output")["text"] or "").splitlines() if any(n in x for n in ("OknoKuzni", "SkillTree", "SerwerKuzni", "LogikaKuzni")) and "rror" in x]
        t.punkt("konsola bez błędów kuźni i drzewka", not kons, kons[:3])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
