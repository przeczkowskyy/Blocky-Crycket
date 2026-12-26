#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play (Paweł 23.12.2026): wspólne wiadomości Candy (src/client/CandyKomunikaty.luau) na prawdziwych sygnałach gry —
serwer wysyła to samo, co przy kluczu, sekrecie, łupie, awansie, braku punktów i zakupie; do tego pokaz trzech pigułek naraz,
baneru i karty. Sprawdza tekst, mieszczenie się na ekranie i konsolę; zrzuty zostają w folderze wyników.

    python -B tools/studio/proba_komunikatow.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402
from proba_uwag_karola import Komputer, PG  # noqa: E402

# wszystkie ekrany „Komunikaty” (moduł gry i kopia wzięta przez narzędzie w pokazie)
STAN = PG + '''local v=workspace.CurrentCamera.ViewportSize local w={pig={},baner={},karta={},miesci=true,v={v.X,v.Y}}
for _,g in pg:GetChildren() do if g.Name=="Komunikaty" and g:IsA("ScreenGui") then for _,o in g:GetChildren() do if o:IsA("GuiObject") then
local p,s=o.AbsolutePosition,o.AbsoluteSize if o.Name~="Karta" and (p.X<0 or p.X+s.X>v.X) then w.miesci=false end
if o.Name=="Komunikat" then table.insert(w.pig,o.Tekst.Text) if not o.Tekst.TextFits then w.miesci=false end
elseif o.Name=="Baner" then local t=o.Tablica.Tytul table.insert(w.baner,t.Text) if not t.TextFits then w.miesci=false end
elseif o.Name=="Karta" then table.insert(w.karta,o.Nazwa.Tekst.Text) end end end end end
local b=pg:FindFirstChild("Boost_xp",true) w.boost=b and b.Visible or false return H:JSONEncode(w)'''
CZYSC = PG + 'for _,g in pg:GetChildren() do if g.Name=="Komunikaty" then for _,o in g:GetChildren() do o:Destroy() end end end return "ok"'
POKAZ = '''local K=require(game:GetService("Players").LocalPlayer.PlayerScripts.Client.CandyKomunikaty) %s return "ok"'''
WYSLIJ = 'local g=game:GetService("Players"):GetPlayers()[1] local R=game:GetService("ReplicatedStorage") %s return "ok"'
# (nazwa, kod serwera, gdzie szukać, fragment tekstu, ile sekund od wysłania)
SYGNALY = [
    ("klucz do bramy", 'workspace.BramaKlodka.Zdalne.ZdarzeniaBramy:FireClient(g,"klucz")', "baner", "Forest Gate Key", 1),
    ("odmowa bramy", 'workspace.BramaKlodka.Zdalne.ZdarzeniaBramy:FireClient(g,"odmowa","brak_klucza")', "pig", "key from the King", 1),
    ("sekret Lasu", 'workspace.SekretLasu.Zdalne.ZdarzeniaSekretu:FireClient(g,"przybycie",false)', "pig", "", 1),
    ("zapasowy przedmiot", 'workspace.KowalProba.Zdalne.ZdarzeniaKowala:FireClient(g,"lup","Forest Sword",false)', "pig", "sell it in your backpack", 1),
    ("brak punktów", 'workspace.StanGracza.Zdalne.ZdarzeniaStanu:FireClient(g,"brak_punktow")', "pig", "", 1.5),
    ("kara za przegraną", 'workspace.StanGracza.Zdalne.ZdarzeniaStanu:FireClient(g,"przegrana",12,40)', "pig", "", 1.5),
    ("Diamenty VIP przy zamkniętym sklepie", 'R.SklepRobuxZdarzenie:FireClient(g,"vip_dzienne",25)', "pig", "VIP: +25 DIAMONDS TODAY", 1),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie")
    a = ap.parse_args()
    with (Telefon(a.folder, a.studio, a.urzadzenie) if a.urzadzenie else Komputer(a.folder, a.studio)) as t:
        def stan():
            w = t.lu(STAN) or "{}"
            try:
                return json.loads(w)
            except ValueError:
                raise SystemExit("odpowiedź Studio: " + w[:600])

        t.lu(PG + 'for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        for i, (nazwa, kod, gdzie, tekst, s) in enumerate(SYGNALY):
            t.lu(CZYSC)
            t.lu(WYSLIJ % kod, "Server")
            time.sleep(s)
            w = stan()
            t.punkt(nazwa, w["miesci"] and any(tekst in x for x in w[gdzie]) and len(w[gdzie]) > 0, w)
            if i in (0, 3, 5):
                t.zrzut("sygnal_%d" % i)
            time.sleep(4.2 if gdzie == "baner" else 0.2)
        # plakietka boostu (dymek AUTO sprawdza tools/proba_auto_walki.py — przycisk jest tylko w krainach)
        t.lu(WYSLIJ % 'g:SetAttribute("BoostXPDo",workspace:GetServerTimeNow()+900)', "Server")
        time.sleep(1.5)
        w = stan()
        t.punkt("plakietka 2X EXP", w["boost"], w)
        t.zrzut("boost")
        t.lu(WYSLIJ % 'g:SetAttribute("BoostXPDo",nil)', "Server")
        # ukończony quest: pierwsza lista milczy, przejście na gotowe mówi
        t.lu(CZYSC)
        q = 'game:GetService("ReplicatedStorage").QuestyPanel:Invoke("ustaw",{{nazwa="Defeat Slimes",opis="Defeat 5 slimes",postep=%d,cel=5,gotowe=%s,nagroda=50,waluta="ryby"}}) return "ok"'
        t.lu(q % (3, "false"))
        t.lu(q % (5, "true"))
        time.sleep(1)
        w = stan()
        t.punkt("ukończony quest", any("QUEST DONE" in x for x in w["pig"]), w)
        t.zrzut("quest")
        t.lu(CZYSC)
        t.lu(POKAZ % 'K.pokaz("Come closer to the monster",{rodzaj="uwaga",czas=4}) K.pokaz("+250 DIAMONDS",{rodzaj="diamenty",czas=4}) K.pokaz("Your progress could not be loaded. Please rejoin the game in a moment.",{rodzaj="zapis",czas=4})')
        time.sleep(1)
        w = stan()
        t.punkt("kilka pigułek naraz, bez wychodzenia za ekran", w["miesci"] and len(w["pig"]) == (2 if a.urzadzenie else 3), w)
        t.zrzut("pigulki")
        time.sleep(4.5)  # moduł liczy pokazane pigułki — samo skasowanie z ekranu nie zwalnia miejsca
        t.lu(POKAZ % 'K.pokaz("Forest is locked. Beat the Forest Guardian first!",{rodzaj="klodka",czas=9}) K.pokaz("You found a pet egg!",{rodzaj="pet",czas=9}) K.pokaz("New item: Bark Shield",{rodzaj="przedmiot",czas=9})')
        time.sleep(1)
        t.zrzut("pigulki_2")
        t.lu(CZYSC)
        t.lu(POKAZ % 'K.karta({tytul="SECRET FOUND!",nazwa="Bell Collar",rzadkosc="legendary",ikona=require(game:GetService("ReplicatedStorage").Shared.CandyKit).Menu.Rybka,podpis="Check your backpack"})')
        time.sleep(1.2)
        w = stan()
        t.punkt("karta znaleziska", w["karta"] == ["Bell Collar"], w)
        t.zrzut("karta")
        kons = [x for x in (t.call("get_console_output")["text"] or "").splitlines() if "rror" in x or "attempt to" in x or "CandyKomunikaty]" in x]
        t.punkt("konsola bez błędów", not kons, kons[:4])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
