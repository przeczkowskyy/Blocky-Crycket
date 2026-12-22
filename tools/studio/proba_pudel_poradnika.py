#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba limitu pudeł w kroku ulepszenia poradnika (22.12.2026) w Play: trzy nieudane próby pod rząd przenoszą gracza do
maga, także gdy dwa pudła są takie same (dawniej liczyło się tylko pierwsze — atrybut kuźni miał ten sam napis).

    python -B tools/studio/proba_pudel_poradnika.py <folder wyników poza repo> --studio <id>

Gracz celuje w ocenę SSS, więc pudło jest prawie pewne; trafienie kończy próbę komunikatem „powtórz”.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proba_uwag_karola import Komputer  # noqa: E402

BRON = '''local g=game:GetService("Players"):GetPlayers()[1] local H=game:GetService("HttpService")
local K=workspace:WaitForChild("Kuznia",30) local t0=os.clock() repeat task.wait() until K:GetAttribute("SerwerKuzniGotowy") or os.clock()-t0>20
local S=K.Sygnaly.SterowanieSerwera g:SetAttribute("Gold",5000)
S:Invoke("daj_skladniki",g,{kula_slime=4}) S:Invoke("daj_tokeny",g,"las",1)
local b=S:Invoke("wykuj_ziarno",g,7,"las","Weapon",{kula_slime=4}) return H:JSONEncode({uid=type(b)=="table" and b.przedmiot and b.przedmiot.uid})'''
KROK = '''local g=game:GetService("Players"):GetPlayers()[1] local H=game:GetService("HttpService") local P=workspace.Poradnik.Sygnaly.SterowanieProby
P:Invoke("start",g) local t0=os.clock() repeat task.wait(.2) local s=P:Invoke("stan",g) until (s.aktywny and s.krok) or os.clock()-t0>15
local r=P:Invoke("krok",g,"ulepszenie") task.wait(1)
local e=workspace.KowalProba:FindFirstChild("E",true) if g.Character and e then g.Character:PivotTo(CFrame.new(e.Position+Vector3.new(0,1,3))) end task.wait(1)
return H:JSONEncode({ok=r.ok,krok=P:Invoke("stan",g).krok,rybki=g:GetAttribute("Gold")})'''
RZUT = '''local H=game:GetService("HttpService") local f=game:GetService("ReplicatedStorage"):FindFirstChild("Kuznia")
local w=f:InvokeServer("ulepszenie","UID") local s=w.statystyki and w.statystyki[1] if not s then return H:JSONEncode({blad=w.powod or "brak"}) end
local c=s.cele[#s.cele] task.wait(.5) local r=f:InvokeServer("ulepsz","UID",s.id,c.ocena)
return H:JSONEncode({ok=r.ok,powod=r.powod,sukces=r.sukces,cel=c.ocena,koszt=r.koszt})'''
STAN = '''local g=game:GetService("Players"):GetPlayers()[1] task.wait(.5)
return game:GetService("HttpService"):JSONEncode({krok=workspace.Poradnik.Sygnaly.SterowanieProby:Invoke("stan",g).krok,napis=(workspace.Kuznia:GetAttribute("OstatnieUlepszenie") or ""):gsub("^[^:]*:","")})'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    a = ap.parse_args()
    with Komputer(a.folder, a.studio) as t:
        uid = json.loads(t.lu(BRON, "Server")).get("uid")
        k = json.loads(t.lu(KROK, "Server"))
        t.punkt("krok ulepszenia, broń wykuta", uid and k.get("krok") == "ulepszenie", k)
        for i in (1, 2, 3):
            r = json.loads(t.lu(RZUT.replace("UID", str(uid)), "Client"))
            s = json.loads(t.lu(STAN, "Server"))
            if r.get("sukces"):
                print("trafione mimo celu %s — powtórz próbę" % r.get("cel"))
                return 2
            chce = "mag" if i == 3 else "ulepszenie"
            t.punkt("pudło %d: krok %s" % (i, chce), r.get("ok") and s["krok"] == chce, {**r, **s})
            time.sleep(1)
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
