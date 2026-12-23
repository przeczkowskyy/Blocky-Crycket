#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play (Paweł 23.12.2026): szyldy nad domkami miasteczka, biżuteria od Common do Unique (plecak, kolekcja, UPGRADE)
i zakładka CODES w sklepie. Zrzuty do obejrzenia zostają w folderze wyników.

    python -B tools/studio/proba_szyldow_i_bizuterii.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402
from proba_uwag_karola import ENCHANTER, Komputer, PG, WID, srodek  # noqa: E402

SZYLDY = PG + '''local e=pg:FindFirstChild("SzyldyMiasta") local w={} if e then for _,b in e:GetChildren() do if b:IsA("BillboardGui") then
local k=b.Adornee and b.Adornee.WorldPosition w[b.Name]={k and math.floor(k.X),k and math.floor(k.Y*10)/10,k and math.floor(k.Z),b.Napis.Text,b.Ikona.IsLoaded and b.Tablica.IsLoaded} end end end return H:JSONEncode(w)'''
WIDOK = '''local g=game:GetService("Players").LocalPlayer local h=g.Character.HumanoidRootPart local c=workspace.CurrentCamera
h.CFrame=CFrame.new(%s,%s,%s)*CFrame.Angles(0,math.rad(%s),0) task.wait(.2)
c.CFrame=h.CFrame*CFrame.new(0,5,14)*CFrame.Angles(math.rad(-4),0,0) task.wait(%s) return "ok"'''
DAJ = '''local g=game:GetService("Players"):GetPlayers()[1] local B=workspace:WaitForChild("Bizuteria",30) local S=B.Sygnaly.SterowanieSerwera local H=game:GetService("HttpService")
local st=S:Invoke("stan",g) local po={} local n=0 for _,p in st.katalog do po[p.rzadkosc]=po[p.rzadkosc] or {} table.insert(po[p.rzadkosc],p) end
for i=1,3 do for _,r in {"legendary","common","unique","rare","epic"} do local p=po[r] and po[r][i*3] if p then n+=1
local oc={} for _,s in {"STR","CON","INT","DEX","LUCK"} do oc[s]="C" end
S:Invoke("dodaj_sztuke",g,{uid="PROBA"..n,id=p.id,kraina="las",oceny=oc}) end end end
local w=S:Invoke("stan",g) return H:JSONEncode({n=#w.egzemplarze})'''
PLECAK = PG + WID + '''local R=require(game:GetService("ReplicatedStorage").Shared.CandyKit).Ramka local n={} for k,v in R do n[v]=k:sub(1,1):upper()..k:sub(2) end
local l={} for _,o in pg.EquipmentPanel:GetDescendants() do if o.Name=="RamkaRzadkosci" and wid(o) and n[o.Image] and o.Parent.Name:match("^BagSlot") then
local b=o.Parent table.insert(l,{n[o.Image],math.floor(b.AbsolutePosition.Y/8),b.AbsolutePosition.X}) end end return H:JSONEncode(l)'''
KOLEKCJA = PG + WID + '''local g=pg.OknoEnchantera local w={} local I=require(game:GetService("ReplicatedStorage").Shared.IkonyBizuterii)
for _,s in g:GetDescendants() do if s:IsA("ScrollingFrame") and wid(s) then local l={} for _,b in s:GetChildren() do if b:IsA("GuiObject") and I.Przedmioty[b.Name] then table.insert(l,{b.Name,b.LayoutOrder,b.AbsolutePosition.Y,b.AbsolutePosition.X}) end end if #l>0 then w=l end end end return H:JSONEncode(w)'''
SKLEP = PG + WID + '''local g=pg.SklepRobux local c=g:FindFirstChild("CodesButton",true) local p=g:FindFirstChild("Pssst",true) local z=g:FindFirstChild("Gems",true)
return H:JSONEncode({codes=wid(c),pssst=wid(p),r=r(c),gems=r(z),miesci=c.Label.TextFits})'''
KOLEJ = {"Common": 1, "Rare": 2, "Epic": 3, "Legendary": 4, "Unique": 5}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie")
    ap.add_argument("--tylko", default="szyldy,bizuteria,sklep")
    a = ap.parse_args()
    ust = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "swiat", "bizuteria", "ustawienia.json"), encoding="utf-8"))
    rz = {p["id"]: p["rzadkosc"].capitalize() for p in ust["przedmioty"]}
    with (Telefon(a.folder, a.studio, a.urzadzenie) if a.urzadzenie else Komputer(a.folder, a.studio)) as t:
        def js(kod, dm="Client"):
            w = t.lu(kod, dm) or "{}"
            try:
                return json.loads(w)
            except ValueError:
                raise SystemExit("odpowiedź Studio: " + w[:600])

        t.lu(PG + 'for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        if "szyldy" in a.tylko:
            time.sleep(2)
            for n, x, z, kat in (("start", 990, -690, 0), ("karczma", 962, -716, 0), ("mag_i_kowal", 1030, -714, 0), ("prawo", 1030, -700, -90), ("lewo", 975, -690, 60), ("sklep", 960, -697, 180)):
                t.lu(WIDOK % (x, 6, z, kat, 1.2))
                t.zrzut("szyldy_" + n)
            s = js(SZYLDY)  # po obejrzeniu wszystkich: silnik wczytuje grafikę dopiero, gdy szyld jest w kadrze
            t.punkt("osiem szyldów z wczytanymi grafikami", len(s) == 8 and all(x[4] for x in s.values()), s)
        if a.urzadzenie:
            t.zmierz(300, 20)
        if "bizuteria" in a.tylko:
            d = js(DAJ, "Server")
            t.otworz("Enchanter")
            e = js(ENCHANTER)
            t.dotknij(*srodek(e["guziki"]["JEWELRY"]), czekaj=2.5)
            k = sorted(js(KOLEKCJA), key=lambda x: (x[2], x[3]))
            ry = [KOLEJ[rz[x[0]]] for x in k]
            t.punkt("kolekcja: od Common do Unique", len(ry) > 20 and ry == sorted(ry), ry)
            t.zrzut("kolekcja")
            e = js(ENCHANTER)
            if "UPGRADE" in e["guziki"]:
                t.dotknij(*srodek(e["guziki"]["UPGRADE"]), czekaj=2.5)
                t.zrzut("ulepszanie")
            t.otworz("Enchanter")
            t.otworz("Equipment")
            time.sleep(1)
            t.lu(PG + WID + 'for _,x in pg.EquipmentPanel:GetDescendants() do if x:IsA("GuiButton") and x.Name:match("Jewel") then _G.ProbaTab=x end end return "ok"')
            tab = js(PG + WID + 'return H:JSONEncode(_G.ProbaTab and r(_G.ProbaTab) or {})')
            if tab:
                t.dotknij(*srodek(tab), czekaj=1.5)
            t.zrzut("plecak")
            p = [KOLEJ.get(x[0], 0) for x in sorted(js(PLECAK), key=lambda x: (x[1], x[2]))]
            t.punkt("plecak JEWELRY: od Common do Unique", len(p) >= 10 and p == sorted(p), (d, p))
            t.otworz("Equipment")
        if "sklep" in a.tylko:
            t.otworz("Shop")
            s = js(SKLEP)
            t.punkt("sklep: zakładka CODES pod handlarzem, bez „PSSST”", s["codes"] and not s["pssst"] and s["miesci"] and s["r"][0] + s["r"][2] < s["gems"][0], s)
            t.zrzut("sklep")
            t.dotknij(*srodek(s["r"]), czekaj=1.5)
            t.zrzut("sklep_kod")
        kons = [x for x in (t.call("get_console_output")["text"] or "").splitlines() if "rror" in x or "attempt to" in x]
        t.punkt("konsola bez błędów", not kons, kons[:4])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
