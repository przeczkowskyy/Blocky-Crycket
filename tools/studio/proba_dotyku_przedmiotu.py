#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prawdziwy dotyk na symulowanym telefonie: karta przedmiotu w ekwipunku, umiejętnościach i Indeksie.

    python -B tools/studio/proba_dotyku_przedmiotu.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Karol 22.12.2026 (zadanie: karta ma zostać po dotknięciu, jak w drzewku). Trzy części zbroi z kuźni dostaje świeży
gracz bez zapisu. Sprawdza: karta zostaje obok przedmiotu, stuknięcie obok i w kartę zamyka ją (i nie zaznacza niczego
pod spodem), dwa szybkie stuknięcia zakładają, przeciągnięcie zakłada bez karty, MULTI SELL zaznacza bez karty,
zamknięcie okna chowa kartę. Kod wyjścia 0 = wszystko OK. Wspólna część: dotyk_telefon.py.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

STAN = r'''local pg=game:GetService("Players").LocalPlayer.PlayerGui local H=game:GetService("HttpService")
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local t=pg.PodpowiedzPrzedmiotu.Tooltip local eq=pg.EquipmentPanel local s={}
for _,x in eq:GetDescendants() do if x:IsA("GuiButton") and x.Visible and (x.Name:match("^Slot_") or x.Name:match("^BagSlot") or x.Name:match("^Tab") or x.Name:match("^MultiSell")) then
local i=x:FindFirstChild("Icon") s[x.Name]={r=r(x),pelny=i~=nil and i:IsA("ImageLabel") and i.Image~="",x=x:FindFirstChild("SprzedazX",true)~=nil and x:FindFirstChild("SprzedazX",true).Visible} end end
local k={} for _,x in eq.Panel.Stats:GetChildren() do if x.Name:match("^Card_") then k[x.Name]=r(x) end end
local tyt="" for _,x in t:GetDescendants() do if x:IsA("TextLabel") and x.Visible and tyt=="" and x.Text~="" then tyt=x.Text end end
local ix={} local oi=pg:FindFirstChild("OknoIndeksu") if oi and oi.Enabled then for _,x in oi:GetDescendants() do if x:IsA("GuiButton") and x.Name:match("^Item_") and x:GetAttribute("Znaleziony") then ix[x.Name]=r(x) end end end
return H:JSONEncode({karta=t.Visible,rk=r(t),tytul=tyt,sloty=s,staty=k,indeks=ix,eq=eq.Enabled,ekran={eq.AbsoluteSize.X,eq.AbsoluteSize.Y}})'''


# klient czyta przedmioty kuźni na wejściu; zdarzenie „starter” (jak po zakupie STARTER PACK) każe mu przeczytać je jeszcze raz
ZBROJA = '''local P=game:GetService("Players") local K=workspace:WaitForChild("Kuznia",30) local t0=os.clock()
repeat task.wait() until (P:GetPlayers()[1] and K:GetAttribute("SerwerKuzniGotowy")) or os.clock()-t0>30
local g=P:GetPlayers()[1] local SK=K.Sygnaly.SterowanieSerwera local o={}
for _,c in {"helm","buty","rekawice"} do local r repeat r=SK:Invoke("daj_przedmiot",g,"bagno_flisak_"..c,"common","bagno") if not (r and r.ok) then task.wait(.1) end until (r and r.ok) or os.clock()-t0>40
table.insert(o,if r and r.ok then "true" else tostring(r and (r.powod or r.tekst))) end
g:SetAttribute("Level",25) game:GetService("ReplicatedStorage").SklepRobuxZdarzenie:FireClient(g,"starter")
return table.concat(o," ")'''


# zakładka ITEMS w Indeksie i przewinięcie listy do pierwszego znalezionego przedmiotu
ZAKLADKA = '''local o=game:GetService("Players").LocalPlayer.PlayerGui.OknoIndeksu for _,x in o:GetDescendants() do if x:IsA("TextLabel") and x.Text=="ITEMS" then
local b=x:FindFirstAncestorWhichIsA("GuiButton") or x local p,s=b.AbsolutePosition,b.AbsoluteSize return game:GetService("HttpService"):JSONEncode({p.X,p.Y,s.X,s.Y}) end end return "[]"'''
PRZEWIN = '''local o=game:GetService("Players").LocalPlayer.PlayerGui.OknoIndeksu for _,x in o:GetDescendants() do if x:IsA("GuiButton") and x:GetAttribute("Znaleziony") then
local l=x:FindFirstAncestorWhichIsA("ScrollingFrame") if l then l.CanvasPosition+=Vector2.new(0,x.AbsolutePosition.Y-l.AbsolutePosition.Y-l.AbsoluteSize.Y*.4) end return x.Name end end return ""'''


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
        def stan():
            return json.loads(t.lu(STAN))

        def dotknij(p, **k):
            t.dotknij(p[0], p[1], **k)
            return stan()

        def pelne(st, wzor="BagSlot"):
            return sorted(n for n, s in st["sloty"].items() if n.startswith(wzor) and s["pelny"])

        wyk = t.lu(ZBROJA, "Server")
        t.punkt("trzy części zbroi z haczyka kuźni", wyk == "true true true", wyk)
        time.sleep(3)
        t.lu('local p=game:GetService("Players").LocalPlayer.PlayerGui for _,g in p:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        t.otworz("Equipment")
        t.zmierz(3, 3)
        st = stan()
        if not st["eq"]:
            t.otworz("Equipment")
            st = stan()
        st = dotknij(srodek(st["sloty"]["TabArmor"]["r"]))
        torba = pelne(st)
        t.punkt("zbroja w plecaku", len(torba) >= 3, torba)
        t.zrzut("eq_plecak")
        p1, p2 = (srodek(st["sloty"][n]["r"]) for n in torba[:2])
        st = dotknij(p1)
        t.punkt("karta zostaje po dotknięciu", st["karta"], st["tytul"])
        t.punkt("karta nie zasłania przedmiotu", not w(st["rk"], p1), st["rk"])
        r = st["rk"]
        t.punkt("karta mieści się na ekranie", r[0] >= 0 and r[0] + r[2] <= st["ekran"][0] + 1, st["ekran"])
        t.zrzut("eq_karta")
        time.sleep(2)
        t.punkt("karta stoi dalej po 3 s", stan()["karta"])
        st = dotknij(srodek(st["rk"]))
        t.punkt("stuknięcie w kartę zamyka ją", not st["karta"])
        st = dotknij(p2)
        t.punkt("karta drugiego przedmiotu", st["karta"], st["tytul"])
        st = dotknij((6, st["ekran"][1] - 70))
        t.punkt("stuknięcie obok zamyka kartę", not st["karta"])
        if not st["eq"]:
            t.otworz("Equipment")
            st = stan()
        n0 = len(pelne(st, "Slot_"))
        t.lu('_G.Stuki={} game:GetService("UserInputService").InputEnded:Connect(function(i) if i.UserInputType.Name=="Touch" then table.insert(_G.Stuki,os.clock()) end end) return "ok"')
        t.dwa_razy(*p1)
        print("odstęp stuknięć:", t.lu('local s=_G.Stuki return #s>=2 and string.format("%.2f s",s[#s]-s[#s-1]) or tostring(#s)'))
        st = stan()
        t.punkt("dwa szybkie stuknięcia zakładają", len(pelne(st, "Slot_")) == n0 + 1, pelne(st, "Slot_"))
        t.punkt("po założeniu nie zostaje stara karta", not st["karta"])
        zal = pelne(st, "Slot_")
        if not zal:
            return t.kod()
        st = dotknij(srodek(st["sloty"][zal[0]]["r"]))
        t.punkt("karta założonego przedmiotu", st["karta"], st["tytul"])
        t.zrzut("eq_zalozony")
        st = dotknij(srodek(st["rk"]))
        zalozono = None
        for n in torba[1:]:
            if st["sloty"][n]["pelny"]:
                q = srodek(st["sloty"][n]["r"])
                cel = next(c for c in ("Slot_Boots", "Slot_Gloves", "Slot_Helmet") if not st["sloty"][c]["pelny"])
                st = dotknij(q, do=srodek(st["sloty"][cel]["r"]))
                if st["sloty"][cel]["pelny"]:
                    zalozono = cel
                    break
        t.punkt("przeciągnięcie zakłada", zalozono, zalozono)
        t.punkt("po przeciągnięciu nie ma karty", not st["karta"])
        nk = sorted(st["staty"])[0]
        st = dotknij(srodek(st["staty"][nk]))
        t.punkt("karta statystyki zostaje", st["karta"], nk + ": " + st["tytul"])
        t.zrzut("eq_statystyka")
        st = dotknij(srodek(st["rk"]))
        st = dotknij(srodek(st["sloty"]["MultiSell"]["r"]))
        reszta = pelne(st)
        st = dotknij(srodek(st["sloty"][reszta[0]]["r"]))
        t.punkt("MULTI SELL zaznacza bez karty", st["sloty"][reszta[0]]["x"] and not st["karta"], reszta[0])
        t.zrzut("eq_multisell")
        st = dotknij(srodek(st["sloty"]["MultiSellCancel"]["r"]))
        st = dotknij(srodek(st["sloty"][reszta[0]]["r"]))
        t.punkt("po CANCEL karta znowu zostaje", st["karta"])
        t.otworz("Equipment")
        t.punkt("zamknięcie okna chowa kartę", not stan()["karta"])
        t.otworz("Index")
        z = json.loads(t.lu(ZAKLADKA) or "[]")
        if z:
            t.dotknij(*srodek(z), czekaj=2)
        t.lu(PRZEWIN)
        time.sleep(1)
        ix = {n: r for n, r in dict(stan()["indeks"] or {}).items() if 40 < r[1] < 260}
        t.zrzut("index")
        if ix:
            n = sorted(ix)[0]
            st = dotknij(srodek(ix[n]))
            t.punkt("Index: karta zostaje po dotknięciu", st["karta"], n + ": " + st["tytul"])
            t.zrzut("index_karta")
        else:
            print("uwaga: na pierwszym ekranie Indeksu nie ma znalezionego przedmiotu — pominięte")
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
