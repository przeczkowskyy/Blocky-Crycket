#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Opis peta na karcie szans nad jajkiem, myszką albo palcem — Play, świeży gracz bez zapisu.

    python -B tools/studio/proba_dotyku_jajka.py <folder wyników poza repo> --studio <id>
        [--urzadzenie samsung_galaxy_a06 | --urzadzenie komputer]

Karol 2.01.2027 (uwagi graczy: „przy jajku nie widać, co dają pety”; moduł src/client/OpisPetaJajka.luau). Telefon: przy
jajku sam pojawia się pasek petów (nie zachodzi na przyciski), stuknięcie w peta rozwija opis, drugie zwija, X chowa do
następnego podejścia, okno gry i odejście od jajka też chowają. Myszka: najechanie na wiersz karty pokazuje, zjazd chowa.
W obu: okienko całe na ekranie. Kod wyjścia 0 = wszystko OK. Wspólna część: dotyk_telefon.py.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

# poradnik pominięty haczykiem próby, a przelot „NEW BIOME” uznany za obejrzany — inaczej scenki zabierają kamerę
PRZYGOTUJ = r'''local g=game:GetService("Players"):GetPlayers()[1] g:SetAttribute("WidzialPrzelotLasu",true)
local p=workspace:FindFirstChild("Poradnik") local s=p and p.Sygnaly:FindFirstChild("SterowanieProby")
if s and g:GetAttribute("PoradnikTrwa")==true then s:Invoke("pomin",g) end return tostring(g:GetAttribute("PoradnikTrwa"))'''
BEZ_OKIEN = r'''local pg=game:GetService("Players").LocalPlayer.PlayerGui local w={} for _,n in {"NagrodyDzienne"} do
local o=pg:FindFirstChild(n) if o and o.Enabled then o.Enabled=false table.insert(w,n) end end return workspace.CurrentCamera.CameraType.Name.." "..table.concat(w,",")'''
DO_JAJKA = r'''local g=game:GetService("Players"):GetPlayers()[1] local c=workspace.JajkoKorowePodglad.PunktJajka
g.Character:PivotTo(CFrame.new(c.Position+Vector3.new(0,3,9),c.Position+Vector3.new(0,3,0))) return "ok"'''
ODEJDZ = r'''local g=game:GetService("Players"):GetPlayers()[1] local c=workspace.JajkoKorowePodglad.PunktJajka
g.Character:PivotTo(CFrame.new(c.Position+Vector3.new(0,3,34))) return "ok"'''
KAMERA = r'''local c=workspace.JajkoKorowePodglad.PunktJajka workspace.CurrentCamera.CFrame=CFrame.new(c.Position+Vector3.new(0,7,20),c.Position+Vector3.new(0,2.5,0)) return "ok"'''
# Punkty w świecie są w pikselach całego ekranu, a narzędzie myszy liczy od dolnej krawędzi paska gry, stąd inset.
STAN = r'''local pl=game:GetService("Players").LocalPlayer local pg=pl.PlayerGui local H=game:GetService("HttpService")
local cam=workspace.CurrentCamera local lg=game:GetService("GuiService"):GetGuiInset()
local function karta(n) for _,x in pg:GetChildren() do if x.Name==n and x.Adornee==workspace.JajkoKorowePodglad.PunktJajka then return x end end end -- każda kraina ma swoją
local k,d,o=karta("SzanseJajka"),karta("SzanseJajkaDotyk"),pg:FindFirstChild("OpisPetaJajka")
local function r(x) local a,s=x.AbsolutePosition,x.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local w={vp={cam.ViewportSize.X,cam.ViewportSize.Y},inset={lg.X,lg.Y},kamera=cam.CameraType.Name,karta=k~=nil and k.Enabled,wiersze={}}
if k and d and k.Adornee then
	local cf,p=cam.CFrame,k.StudsOffset
	local s=cam:WorldToViewportPoint(k.Adornee.Position+cf.RightVector*p.X+cf.UpVector*p.Y)
	local sk=k.AbsoluteSize.X/640
	w.srodek={s.X,s.Y} w.rozmiar={k.AbsoluteSize.X,k.AbsoluteSize.Y}
	for i=1,5 do local b=d.Projekt["Wiersz"..i] w.wiersze[i]={s.X+(b.Position.X.Offset+b.Size.X.Offset/2-320)*sk,s.Y+(b.Position.Y.Offset+b.Size.Y.Offset/2-450)*sk-lg.Y} end
	w.imiona={} for i=1,5 do local t=k.Projekt:FindFirstChild("Pet"..i) w.imiona[i]=t and t.Text or "" end
end
if o then
	w.otwarte=o.Enabled and o.Opis.Visible w.pasek=o.Opis.Pasek.Visible w.opis=o.Opis.Tresc.Visible w.cena=o.Opis.Pasek.Cena.Text
	w.kartaSchowana=k~=nil and not k.Projekt.Visible
	w.panel=r(o.Opis) w.ekran={o.AbsolutePosition.X,o.AbsolutePosition.Y,o.AbsoluteSize.X,o.AbsoluteSize.Y}
	w.nazwa=o.Opis.Tresc.Naglowek.Nazwa.Text w.szansa=o.Opis.Tresc.Naglowek.Szansa.Text
	w.premia=o.Opis.Tresc["Wartosc BONUS"].Text w.dochod=o.Opis.Tresc["Wartosc IN PET PEN"].Text
	w.x=r(o.Opis.Pasek.Zamknij) w.ikony={} for i=1,5 do local b=o.Opis.Pasek["Pet"..i] w.ikony[i]=if b.Visible then r(b) else false end
	w.szanse={} for i=1,5 do w.szanse[i]=o.Opis.Pasek["Szansa"..i].Text end
	-- przyciski gry, na które nachodzi okienko (bez pól na cały ekran i bez skrótów testera)
	w.zaslania={} local p=w.panel
	for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled and g~=o then for _,b in g:GetDescendants() do
		if b:IsA("GuiButton") and b.Visible and b.AbsoluteSize.X>20 and b.AbsoluteSize.X<cam.ViewportSize.X*0.4 then
			local v=b.Parent while v and v:IsA("GuiObject") and v.Visible do v=v.Parent end
			local q=r(b) if v==g and q[1]<p[1]+p[3] and p[1]<q[1]+q[3] and q[2]<p[2]+p[4] and p[2]<q[2]+q[4] then table.insert(w.zaslania,g.Name.."."..b.Name) end
		end end end end
end
return H:JSONEncode(w)'''


def srodek(r):
    return r[0] + r[2] / 2, r[1] + r[3] / 2


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie", default="samsung_galaxy_a06")
    a = ap.parse_args()
    komputer = a.urzadzenie == "komputer"
    with Telefon(a.folder, a.studio, None if komputer else a.urzadzenie) as t:
        def stan():
            return json.loads(t.lu(STAN))

        def przy_jajku():
            t.lu(DO_JAJKA, "Server")
            time.sleep(1.5)
            for _ in range(25):  # przelot „NEW BIOME” pomijamy spacją, a okno nagród dnia chowamy
                kam, _, okna = t.lu(BEZ_OKIEN).partition(" ")
                if kam == "Custom" and not okna:
                    break
                if kam != "Custom":
                    t.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Space"}]})
                time.sleep(1.0)
            t.lu(DO_JAJKA, "Server")  # po przelocie kot mógł zostać gdzie indziej
            time.sleep(1.0)
            t.lu(KAMERA)
            time.sleep(1.0)
            return stan()

        def myszka(x, y, czekaj=0.8):
            t.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": x, "y": y}]})
            time.sleep(czekaj)

        def caly(st):
            """Okienko w całości na ekranie (ekran liczony jak samo okno, bez wcięcia telefonu)."""
            p, e = st.get("panel"), st.get("ekran")
            return bool(p and e) and p[0] >= e[0] and p[1] >= e[1] and p[0] + p[2] <= e[0] + e[2] and p[1] + p[3] <= e[1] + e[3]

        def obok(st):
            """Okienko nie zasłania karty: w poziomie kończy się przed nią albo zaczyna za nią."""
            if not st.get("panel"):
                return False
            x = st["srodek"][0] - t.dx
            pol = st["rozmiar"][0] / 2
            return st["panel"][0] >= x + pol - 2 or st["panel"][0] + st["panel"][2] <= x - pol + 2

        t.lu(PRZYGOTUJ, "Server")
        time.sleep(5)
        t.lu(BEZ_OKIEN)
        t.zmierz(3, 3)
        st = przy_jajku()
        t.punkt("karta szans widoczna", st["karta"] and len(st["wiersze"]) == 5 and st["rozmiar"][0] > 20, {k: st.get(k) for k in ("vp", "inset", "srodek", "rozmiar", "kamera")})
        t.zrzut("karta")
        if komputer:
            for i in (1, 3, 5):
                myszka(*st["wiersze"][i - 1])
                s = stan()
                t.punkt("najechanie na wiersz %d pokazuje opis" % i, s.get("otwarte") and s["nazwa"] == s["imiona"][i - 1],
                        {k: s.get(k) for k in ("nazwa", "szansa", "premia", "dochod")})
                t.punkt("okienko całe na ekranie i obok karty", caly(s) and obok(s), s.get("panel"))
                t.zrzut("opis_%d" % i)
            myszka(40, 300)
            t.punkt("zjazd myszą chowa", not stan().get("otwarte"))
        else:
            def czekaj_na(war, s=4.0):
                koniec = time.time() + s
                while True:
                    x = stan()
                    if war(x) or time.time() > koniec:
                        return x
                    time.sleep(0.3)

            def pasek(x):
                return bool(x.get("otwarte") and x.get("pasek") and not x.get("opis"))

            def stuknij(r):
                t.dotknij(*srodek(r))
                return stan()
            t.dotknij(3, 3)  # spacja pomijająca przelot przełączyła grę na klawiaturę; dotknięcie obok przycisków przywraca dotyk
            s = czekaj_na(pasek)
            t.zrzut("pasek")
            t.punkt("przy jajku sam pojawia się pasek petów z ceną", pasek(s) and s["cena"] != "" and all(s["szanse"]), {"cena": s.get("cena"), "szanse": s.get("szanse")})
            if not pasek(s):
                return t.kod()
            t.punkt("karta w świecie schowana na ten czas", s["kartaSchowana"])
            t.punkt("pasek cały na ekranie", caly(s), {"panel": s["panel"], "ekran": s["ekran"]})
            t.punkt("pasek nie zachodzi na przyciski gry", not s["zaslania"], s["zaslania"])
            t.punkt("pięć ikon petów, każda co najmniej 44 punkty", all(s["ikony"]) and min(r[2] for r in s["ikony"]) >= 44, s["ikony"])
            for i in (5, 2):
                s = stuknij(s["ikony"][i - 1])
                t.punkt("stuknięcie w peta %d rozwija jego opis" % i, s["otwarte"] and s["opis"] and s["nazwa"] == s["imiona"][i - 1],
                        {k: s.get(k) for k in ("nazwa", "szansa", "premia", "dochod")})
                t.punkt("rozwinięte okienko całe na ekranie", caly(s), s["panel"])
                t.zrzut("opis_%d" % i)
            s = stuknij(s["ikony"][1])
            t.punkt("drugie stuknięcie w tego samego peta zwija opis", pasek(s))
            for okno in ("Equipment", "Skills"):  # ekwipunek ma inną budowę ekranu niż pozostałe okna
                t.otworz(okno)
                s = stan()
                t.punkt("otwarte okno %s chowa pasek" % okno, not s["otwarte"])
                t.zrzut("przy_oknie")
                t.otworz(okno)  # drugi raz ten sam przycisk zamyka okno
                s = czekaj_na(pasek, 6)
                t.punkt("po zamknięciu okna %s pasek wraca" % okno, pasek(s))
            s = stuknij(s["x"])
            t.punkt("X chowa pasek, a karta w świecie wraca", not s["otwarte"] and not s["kartaSchowana"])
            time.sleep(1.5)
            t.punkt("po X pasek nie wraca sam", not stan()["otwarte"])
            t.lu(ODEJDZ, "Server")
            time.sleep(1.5)
            t.lu(DO_JAJKA, "Server")
            t.punkt("po odejściu i powrocie pasek jest znowu", pasek(czekaj_na(pasek)))
        # odejście od jajka: okienko samo znika
        if komputer:
            myszka(*st["wiersze"][0])
        przed = stan().get("otwarte")
        t.lu(ODEJDZ, "Server")
        time.sleep(1.5)
        t.punkt("odejście od jajka zamyka", przed and not stan()["otwarte"])
        return t.kod()


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")
    sys.exit(main())
