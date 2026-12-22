#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zakładka PETS drzewka w grze (Karol 22.12.2026): czy każdy heks naprawdę coś zmienia.

    python -B tools/studio/proba_drzewka_pety.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Play na symulowanym telefonie, świeży gracz bez zapisu (dotyk_telefon.py). Kupuje wszystkie heksy PETS prawdziwym
zdarzeniem SkillTreeBuy i sprawdza: cenę i szanse na karcie jajka (EGG DEAL, LUCKY EGGS), licznik LUCKY NEST (w każdych
pięciu jajkach co najmniej jeden Rzadki albo lepszy), darmowe pety TWIN YOLK, DOUBLE HATCH na karcie, trzeciego peta
w drużynie z premią i modelem, PET BOND i MERGE DEAL w oknie Pets, magazyn, a na końcu napis o zwrocie Diamentów.
Kod wyjścia 0 = wszystko OK. Logi mogą zawierać nazwę konta — folder poza repozytorium.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

HEKSY = ["Pets_Lucky", "Pets_Cheap", "Pets_Nest", "Pets_Twin", "Pets_Double", "Pets_Bond", "Pets_Merge", "Pets_Slot",
         "Pets_Fish1", "Pets_Nap", "Pets_Bag1"]
ATRYBUTY = {"EggLuck": 50, "EggDiscount": 20, "EggNest": 3, "EggTwin": 20, "EggMulti": 1, "PetBond": 40, "MergeDeal": 40,
            "PetSlots": 1, "FishIncome": 40, "PenNap": 6, "PetStorage": 50}
DOBRE = ("rzadki", "epicki", "legendarny")
G = 'local g=game:GetService("Players"):GetPlayers()[1] local H=game:GetService("HttpService") '
SERWER = G + '''g:SetAttribute("Class","Warrior") g:SetAttribute("Gems",900000) g:SetAttribute("Gold",90000000)
g:SetAttribute("Level",45) for _,k in {"Lasu","Bagna","Dzungli"} do g:SetAttribute("PokonalStraznika"..k,true) end
g:SetAttribute("SkillTree",'{"Player_Root":1,"Pets_Root":1}') task.wait(1.2) return "ok"'''
KUP = '''local e=game:GetService("ReplicatedStorage").SkillTreeBuy
for _,id in {%s} do for _=1,5 do e:FireServer(id) task.wait(.2) end end task.wait(1) return "ok"'''
KARTA = '''local H=game:GetService("HttpService") task.wait(1)
return H:JSONEncode(game:GetService("ReplicatedStorage").JajkoKorowe:InvokeServer("info","jajko_lesne"))'''
ST = G + '''local a={} for k,v in g:GetAttributes() do if k:sub(1,3)=="ST_" then a[k:sub(4)]=v end end
return H:JSONEncode({st=a,p1=g:GetAttribute("PetAktywny"),p2=g:GetAttribute("PetAktywny2"),p3=g:GetAttribute("PetAktywny3")})'''
JAJKA = G + '''local h=workspace.PetyProba.Sygnaly.SterowanieSerwera local w={}
for i=1,%d do h:Invoke("zwolnij",g) local x=h:Invoke("kup",g,"jajko_lesne",{bezPokazu=true,blizniak=true})
	table.insert(w,if x and x.ok then {pet=x.pet,b=x.blizniak and x.blizniak.pet,cena=x.cena} else {blad=x and x.powod or "nil"}) end
h:Invoke("zwolnij",g) return H:JSONEncode(w)'''
RZADKOSCI = '''local H=game:GetService("HttpService") local D=require(workspace.PetyProba.Moduly.DanePetow) local w={}
for _,p in D.pety do w[p.id]=p.rzadkosc end return H:JSONEncode(w)'''
OKNO = '''local H=game:GetService("HttpService") task.wait(.6)
return H:JSONEncode(game:GetService("ReplicatedStorage").OknoPetow:InvokeServer("%s"%s))'''
MODYF = G + '''local ok,w=pcall(function() return workspace.StanGracza.Sygnaly.Modyfikatory:Invoke("czytaj",g) end)
return H:JSONEncode(if ok then w else {blad=tostring(w)})'''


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

        def rzadkie(karta):
            return sum(s["szansa"] for s in karta["szanse"] if s["rzadkosc"] in DOBRE)

        t.lu(SERWER, "Server")
        rz = js(RZADKOSCI, "Server")
        przed = js(KARTA)
        t.punkt("karta jajka bez drzewka: jedno jajko, bez premii", przed.get("ok") and przed.get("ile") == 1, przed.get("premie"))
        t.lu(KUP % ",".join('"%s"' % h for h in HEKSY))
        s = js(ST, "Server")["st"]
        zle = {k: (s.get(k), v) for k, v in ATRYBUTY.items() if abs((s.get(k) or 0) - v) > 1e-6}
        t.punkt("wszystkie heksy PETS kupione, atrybuty co do liczby", not zle, zle or "")
        po = js(KARTA)
        t.punkt("EGG DEAL: jajko tańsze o 20%", abs(po["cena"] - przed["cena"] * .8) <= max(1, przed["cena"] * .02), [przed["cena"], po["cena"]])
        r0, r1 = rzadkie(przed), rzadkie(po)
        t.punkt("LUCKY EGGS: szansa na Rzadkiego i lepszego x1,5", r0 > 0 and abs(r1 / r0 - 1.5) < .02, [round(r0, 3), round(r1, 3)])
        t.punkt("szanse na karcie sumują się do 100%", abs(sum(x["szansa"] for x in po["szanse"]) - sum(x["szansa"] for x in przed["szanse"])) < .02)
        p = po.get("premie") or {}
        t.punkt("karta zna szczęście, bliźniaka, gniazdo i dwa jajka", p.get("szczescie") == 50 and p.get("blizniak") == 20 and
                (p.get("gniazdo") or {}).get("co") == 5 and po.get("ile") == 2, [p, po.get("ile")])
        # 60 prawdziwych losowań serwera
        w = js(JAJKA % 60, "Server")
        ok = [x for x in w if "pet" in x]
        t.punkt("60 zakupów przyjętych", len(ok) == 60, [x for x in w if "pet" not in x][:3])
        dobre = [rz.get(x["pet"]) in DOBRE for x in ok]
        przerwa = max((len(s) for s in "".join("1" if d else "0" for d in dobre).split("1")), default=0)
        t.punkt("LUCKY NEST: najwyżej 4 jajka z rzędu bez Rzadkiego", przerwa <= 4, "najdłuższa przerwa %d, dobrych %d z %d" % (przerwa, sum(dobre), len(ok)))
        bl = sum(1 for x in ok if x.get("b"))
        t.punkt("TWIN YOLK daje darmowe pety (ok. 20%)", 3 <= bl <= 25, "%d z %d" % (bl, len(ok)))
        # drużyna
        o = js(OKNO % ("stan", ""))
        ile = sum(x["kopie"] for x in o["pety"])
        t.punkt("w magazynie są kupione i darmowe", ile == len(ok) + bl and o["limit"] == 100, [ile, len(ok) + bl, o["limit"]])
        t.punkt("THIRD PET: trzy miejsca", o["sloty"] == 3 and o["slotyMaks"] == 3, [o["sloty"], o["slotyMaks"]])
        o = js(OKNO % ("najlepsze", ""))
        time.sleep(1.5)
        s2 = js(ST, "Server")
        trojka = [s2.get("p1"), s2.get("p2"), s2.get("p3")]
        t.punkt("trzy różne pety w drużynie", all(trojka) and len(set(trojka)) == 3, trojka)
        m = js(MODYF, "Server")
        tekst = json.dumps(m)
        t.punkt("premie z miejsc 2 i 3 dochodzą do bohatera", '"pety2"' in tekst and '"pety3"' in tekst, tekst[:400])
        # zakupy próby idą wprost przez serwer, bez scenki, więc klient czeka z petami do 45 s na jej koniec — kończymy ją
        t.lu('workspace.PetyProba.Sygnaly.PokazWyklucia:Fire("koniec") return "ok"')
        time.sleep(4)
        obok = t.lu('local h=game:GetService("Players").LocalPlayer.Character.HumanoidRootPart local w={} '
                    'for _,m in workspace.PetyProba.PetyLokalne:GetChildren() do if m:IsA("Model") and m.Name:sub(1,4)=="Pet " '
                    'and (m:GetPivot().Position-h.Position).Magnitude<25 then table.insert(w,m.Name:sub(5)) end end '
                    'table.sort(w) return table.concat(w," ")')
        t.punkt("trzy pety idą za graczem", obok.split() == sorted(trojka), obok)
        t.zrzut("trzy_pety")
        t.otworz("Pets")
        t.zrzut("okno_petow")
        t.otworz("Pets")
        # karta przy jajku i zakup z DOUBLE HATCH
        t.lu(G + '''local m=nil for _,x in workspace:GetDescendants() do if x:IsA("Model") and x:GetAttribute("Jajko")=="jajko_lesne" then m=x break end end
m=m or workspace:FindFirstChild("JajkoKorowePodglad") if not m then return "brak" end
local cf=m:GetPivot() g.Character.HumanoidRootPart.CFrame=CFrame.lookAt(cf.Position+cf.LookVector*9+Vector3.new(0,2,0),cf.Position+Vector3.new(0,2,0)) return "ok"''', "Server")
        time.sleep(4)
        t.zrzut("karta_jajka")
        # napis o zwrocie Diamentów po przebudowie drzewka
        t.lu(G + 'g:SetAttribute("DrzewkoZwrot",180) return "ok"', "Server")
        t.otworz("Skills")
        time.sleep(1)
        t.zrzut("zwrot")
        teksty = t.lu('local w={} for _,x in game:GetService("Players").LocalPlayer.PlayerGui.SkillTree:GetDescendants() do '
                      'if x:IsA("TextLabel") and x.Text:find("180") then table.insert(w,x.Text) end end return table.concat(w," | ")')
        t.punkt("okno drzewka mówi o zwrocie Diamentów", "180" in teksty, teksty)
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
