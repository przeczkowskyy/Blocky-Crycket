#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba szczęścia w kuźni (D-323, 22.12.2026) w Play: heks LUCKY FORGE kupiony przez zdalne drzewka, składniki Strażnika
i rzadkie dołożone w oknie kuźni, a procent Legendary na ekranie zgodny z serwerem. Paweł 23.12.2026: każda sztuka
ponad 4 podnosi Rare, Epic i Legendary (szanse.ilosc), a litość widać jako pasek bez procentów.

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
local r=K.Sygnaly.SterowanieSerwera:Invoke("daj_skladniki",g,{kula_slime=24,mech_trolla=8,serce_gaju=20})
K.Sygnaly.SterowanieSerwera:Invoke("wykuj_ziarno",g,7,"las","Weapon",{kula_slime=4})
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
o.rare=(g:FindFirstChild("SzansaRare",true)).Napis.Text o.epic=(g:FindFirstChild("SzansaEpic",true)).Napis.Text
local pl=g:FindFirstChild("PasekLegendary",true) o.pasek=pl and wid(pl) and pl.Napis.Text o.pasekMiesci=pl and pl.Napis.TextFits
for _,id in {"kula_slime","mech_trolla","serce_gaju"} do local b=g:FindFirstChild(id,true) if b and wid(b) then o.kafle[id]=r(b) end end end end end return H:JSONEncode(o)'''

GNIAZDO = PG + WID + '''for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then local b=g:FindFirstChild("Gniazdo%d",true) if b and wid(b) then
local n=0 for _,t in b:GetDescendants() do if t:IsA("TextLabel") then n=tonumber((t.Text:gsub("x",""))) or n end end return H:JSONEncode({r=r(b),n=n>0 and n or nil}) end end end return "{}"'''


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
        # jedno wykucie jest już za nami (START): bez gwarancji Rare pierwszego wykucia, więc Common ma z czego oddawać
        s = js(SZANSE % json.dumps(wsady))
        t.punkt("serwer: składniki 2 / 2,4 / 3 / 7,8%", [round(x.get("l") or 0, 2) for x in s] == [2, 2.4, 3, 7.8], s)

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
        t.punkt("serwer: z heksem 4 / 4,4 / 5 / 9,8%", [round(x.get("l") or 0, 2) for x in s] == [4, 4.4, 5, 9.8], s)
        t.lu(PG + 'for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        t.otworz("Skills")
        t.zrzut("drzewko")
        t.otworz("Skills")

        # okno kuźni: dokładanie składników kliknięciami
        t.otworz("Forge")
        o = js(OKNO)
        t.punkt("okno: bez wsadu 4%", o.get("leg") == "4%", o)
        t.punkt("okno: pasek do Legendary bez procentów", "LEGENDARY" in str(o.get("pasek")) and "/" in o["pasek"] and "%" not in o["pasek"] and o.get("pasekMiesci"), o)
        t.zrzut("kuznia_pusta")
        # zwykły składnik: 4 sztuki = baza, każda następna podnosi szanse na oczach gracza
        licz = lambda x: float(str(x).strip("%") or 0)
        poprz, rosnie = None, []
        for ile in (4, 4, 4, 4):
            for _ in range(ile):
                t.dotknij(*srodek(o["kafle"]["kula_slime"]), czekaj=0.1)
            time.sleep(1.4)
            o = js(OKNO)
            ter = [licz(o.get(k)) for k in ("rare", "epic", "leg")]
            rosnie.append((o.get("licz"), ter, o.get("hint"), o.get("miesci")))
            t.punkt("okno: %s — szanse większe niż przedtem" % o.get("licz"), poprz is None or all(b > a_ for a_, b in zip(poprz, ter)), rosnie[-1])
            poprz = ter
            t.zrzut("kuznia_zwykle_%d" % len(rosnie))
        for i in range(1, 5):  # gniazda oddają składniki po sztuce: szybciej wyczyścić je kliknięciami
            for _ in range(16):
                g = js(GNIAZDO % i)
                if not g.get("n"):
                    break
                t.dotknij(*srodek(g["r"]), czekaj=0.05)
        time.sleep(1)
        o = js(OKNO)
        t.punkt("okno: po oddaniu składników znów baza 4%", o.get("leg") == "4%", o.get("leg"))
        for _ in range(4):
            t.dotknij(*srodek(o["kafle"]["serce_gaju"]), czekaj=0.15)
        time.sleep(1.6)
        o = js(OKNO)
        t.punkt("okno: 4 składniki Strażnika = 5% i napis +1%", o.get("leg") == "5%" and o.get("hint") == "LEGENDARY +1%!" and o.get("miesci"), o)
        t.zrzut("kuznia_4_straznik")
        for _ in range(12):
            t.dotknij(*srodek(o["kafle"]["serce_gaju"]), czekaj=0.1)
        time.sleep(1.6)
        o = js(OKNO)
        t.punkt("okno: 16 składników Strażnika = 9,8% i napis +5,8%", o.get("leg") == "9.8%" and o.get("hint") == "LEGENDARY +5.8%!", o)
        t.zrzut("kuznia_16_straznik")
        kons = [x for x in (t.call("get_console_output")["text"] or "").splitlines() if any(n in x for n in ("OknoKuzni", "SkillTree", "SerwerKuzni", "LogikaKuzni")) and "rror" in x]
        t.punkt("konsola bez błędów kuźni i drzewka", not kons, kons[:3])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
