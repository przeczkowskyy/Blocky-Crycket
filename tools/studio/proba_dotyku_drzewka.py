#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prawdziwy dotyk na symulowanym telefonie: karta heksa i wybór ścieżki w drzewku umiejętności.

    python -B tools/studio/proba_dotyku_drzewka.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Karol 22.12.2026 (zadanie: „na telefonie po kliknięciu nie widać, co daje ulepszenie”). Sprawdza: karta zostaje po
puszczeniu palca, nie zasłania wybranego heksa, stuknięcie w kartę zamyka ją i nie zaznacza heksa pod spodem, drgnięcie
palca nie zamyka karty, przesunięcie mapy zamyka, przytrzymanie kupuje, stuknięcie w puste miejsce zamyka.
Ścieżki klas (Karol 22.12.2026): wszystkie heksy widać od razu, trzy zakładki przełączają się palcem, przed Strażnikiem
Lasu ścieżka mówi, czego brakuje, po nim okienko z NOT YET i UNLOCK, druga ścieżka kosztuje osobno i nie przełącza
aktywnej, USE THIS PATH przełącza za darmo.
Kod wyjścia 0 = wszystko OK. Wspólna część: dotyk_telefon.py.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

STAN = r'''local pl=game:GetService("Players").LocalPlayer local g=pl.PlayerGui.SkillTree
local H=game:GetService("HttpService") local t=g:FindFirstChild("Tooltip",true) local c=g:FindFirstChild("Content",true)
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local h={} for _,x in g:GetDescendants() do if x.Name=="Hit" then h[x.Parent.Name]={r=r(x),zakryty=x.Parent:FindFirstChild("Icon")==nil} end end
local gz={} for _,n in {"TabClass","TabPlayer","TabPets","UzyjBerserker","UzyjPaladin"} do local b=g:FindFirstChild(n,true) if b and b.Visible then gz[n]=r(b) end end
local o=g:FindFirstChild("WyborSciezki",true) local ok=nil
if o then ok={nie=r(o.Okienko.Nie),tak=r(o.Okienko.Tak),teksty={}} for _,x in o.Okienko:GetDescendants() do if x:IsA("TextLabel") then table.insert(ok.teksty,x.Text) end end end
return H:JSONEncode({karta=t.Visible,opis=t.Desc.Text,rk=r(t),mapa=r(c),heksy=h,guziki=gz,okienko=ok,aktywna=pl:GetAttribute("SkillPath"),
ciosy=pl:GetAttribute("ST_Damage") or 0,zycie=pl:GetAttribute("ST_MaxHp") or 0,gems=pl:GetAttribute("Gems"),drzewko=pl:GetAttribute("SkillTree")})'''
GRACZ = '''local g=game:GetService("Players"):GetPlayers()[1] g:SetAttribute("Class","Warrior") g:SetAttribute("Gems",%d)
%s task.wait(1) return "ok"'''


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
            tekst = t.lu(STAN)
            try:
                return dict({"okienko": None, "aktywna": None}, **json.loads(tekst))
            except ValueError:
                raise SystemExit("zła odpowiedź okna: " + tekst[:300])

        def dotknij(p, **k):
            t.dotknij(p[0], p[1], **k)
            return stan()

        def bez_karty(st):
            return dotknij(srodek(st["rk"])) if st["karta"] else st

        def karty(st, nazwy):
            for n in nazwy:
                if st["karta"]:
                    st = dotknij(srodek(st["rk"]))
                    t.punkt("stuknięcie w kartę zamyka ją", not st["karta"])
                if n not in st["heksy"] or not w(st["mapa"], srodek(st["heksy"][n]["r"])):
                    t.punkt("heks na ekranie: " + n, False, st["heksy"].get(n))
                    continue
                st = dotknij(srodek(st["heksy"][n]["r"]))
                t.punkt("karta zostaje: " + n, st["karta"], st["opis"])
                t.punkt("karta nie zasłania heksa: " + n, not w(st["rk"], srodek(st["heksy"][n]["r"])))
                t.zrzut("karta_" + n)
            return st

        # świeży gracz przed Strażnikiem Lasu: karty w pierwszej zakładce (CLASS)
        t.lu(GRACZ % (500, ""), "Server")
        t.otworz("Skills")
        m = stan()["mapa"]
        t.zmierz(m[0] + m[2] * 0.5, m[1] + 6)
        st = stan()
        t.punkt("trzy zakładki drzewka", all(k in st["guziki"] for k in ("TabClass", "TabPlayer", "TabPets")), list(st["guziki"]))
        t.punkt("wszystkie heksy widać od razu", "Player_Colossus" in st["heksy"] and "Player_Berserk" in st["heksy"] and
                not any(h["zakryty"] for h in st["heksy"].values()), len(st["heksy"]))
        t.zrzut("klasa_start")
        st = karty(st, ("Player_Slash", "Player_PathPaladin", "Player_Stone", "Player_Slot1"))
        t.punkt("przed Strażnikiem Lasu nie ma okienka ścieżki", st["okienko"] is None)
        st = bez_karty(st)
        p = srodek(st["heksy"]["Player_Slot1"]["r"])
        st = dotknij((p[0] + 5, p[1] + 4), do=(p[0] + 12, p[1] + 9))
        t.punkt("drgnięcie palca nie zamyka karty", st["karta"])
        st = dotknij(p, do=(p[0] + 90, p[1] + 20))
        t.punkt("przesunięcie mapy zamyka kartę", not st["karta"])
        t.punkt("samo oglądanie nic nie kupuje", st["gems"] == 500, st["gems"])
        st = dotknij(srodek(st["heksy"]["Player_Slot1"]["r"]), ms=3200)
        t.punkt("przytrzymanie kupuje", st["gems"] < 500 and "Player_Slot1" in st["drzewko"], st["gems"])
        st = bez_karty(st)
        m = st["mapa"]
        zajete = [h["r"] for h in st["heksy"].values()] + list(st["guziki"].values())
        wolne = [(m[0] + x, m[1] + y) for x in range(12, int(m[2]) - 12, 12) for y in range(20, int(m[3]) - 12, 12)]
        st = dotknij(srodek(st["heksy"]["Player_Slash"]["r"]))
        wolne = [q for q in wolne if not w(st["rk"], q) and not any(w(r, q) for r in zajete)]
        st = dotknij(wolne[0])
        t.punkt("stuknięcie obok zamyka kartę", not st["karta"])
        # zakładka HERO
        st = dotknij(srodek(st["guziki"]["TabPlayer"]), czekaj=1.8)
        t.punkt("palec przełącza na HERO", "Player_Str1" in st["heksy"] and "Player_Slash" not in st["heksy"], len(st["heksy"]))
        st = bez_karty(karty(st, ("Player_Str1", "Player_Gold1")))
        st = dotknij(srodek(st["guziki"]["TabPets"]), czekaj=1.8)
        t.punkt("palec przełącza na PETS", "Pets_Lucky" in st["heksy"], len(st["heksy"]))
        st = bez_karty(karty(st, ("Pets_Lucky", "Pets_Nest", "Pets_Slot")))
        st = dotknij(srodek(st["guziki"]["TabClass"]), czekaj=1.8)
        t.zrzut("powrot_na_klase")
        t.punkt("palec wraca na zakładkę klasy", "Player_PathPaladin" in st["heksy"], [len(st["heksy"]), st["karta"]])
        # ścieżki: Strażnik Lasu pokonany, jest umiejętność startowa
        t.lu(GRACZ % (2000, 'g:SetAttribute("PokonalStraznikaLasu",true) g:SetAttribute("SkillTree",'
                            '\'{"Player_Root":1,"Pets_Root":1,"Player_Slot1":1,"Player_Slash":1}\')'), "Server")
        time.sleep(10)  # napis FOREST GEM! chowa na chwilę pasek Robloxa i okno wraca na środek — czekamy, aż minie
        st = dotknij(srodek(stan()["heksy"]["Player_PathPaladin"]["r"]))
        t.punkt("stuknięcie w ścieżkę otwiera okienko", bool(st["okienko"]), (st["okienko"] or {}).get("teksty"))
        t.zrzut("okienko_pierwsza")
        if not st["okienko"]:
            return t.kod()
        t.punkt("okienko nie zasłania własnych guzików", all(r[1] > 0 and r[1] + r[3] <= m[1] + m[3] + 60 for r in
                                                             (st["okienko"]["nie"], st["okienko"]["tak"])), st["okienko"]["nie"])
        st = dotknij(srodek(st["okienko"]["nie"]))
        t.punkt("NOT YET nic nie kupuje", st["okienko"] is None and st["gems"] == 2000 and not st["aktywna"], st["gems"])
        st = dotknij(srodek(st["heksy"]["Player_PathPaladin"]["r"]))
        st = dotknij(srodek(st["okienko"]["tak"]), czekaj=4)
        po1 = st["gems"]
        t.punkt("UNLOCK kupuje ścieżkę i ją włącza", po1 < 2000 and st["aktywna"] == "Paladin" and st["zycie"] == 4, [po1, st["aktywna"], st["zycie"]])
        t.zrzut("paladin")
        st = dotknij(srodek(bez_karty(st)["heksy"]["Player_PathBerserker"]["r"]))
        t.punkt("druga ścieżka też do kupienia", bool(st["okienko"]), (st["okienko"] or {}).get("teksty"))
        t.zrzut("okienko_druga")
        st = dotknij(srodek(st["okienko"]["tak"]), czekaj=4)
        t.punkt("druga ścieżka kosztuje osobno i nie przełącza aktywnej", st["gems"] < po1 and st["aktywna"] == "Paladin" and
                st["ciosy"] == 0 and st["zycie"] == 4, [st["gems"], st["aktywna"], st["ciosy"], st["zycie"]])
        st = bez_karty(st)
        t.zrzut("obie")
        t.punkt("na drugiej ścieżce jest USE THIS PATH", "UzyjBerserker" in st["guziki"], list(st["guziki"]))
        ile = st["gems"]
        st = dotknij(srodek(st["guziki"]["UzyjBerserker"]), czekaj=2)
        t.punkt("USE THIS PATH przełącza za darmo", st["gems"] == ile and st["aktywna"] == "Berserker" and st["ciosy"] == 4 and
                st["zycie"] == 0, [st["gems"], st["aktywna"], st["ciosy"], st["zycie"]])
        t.zrzut("po_przelaczeniu")
        t.punkt("teraz guzik jest na pierwszej ścieżce", "UzyjPaladin" in st["guziki"] and "UzyjBerserker" not in st["guziki"], list(st["guziki"]))
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
