#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Statystyki w walce (D-287, Karol 16.12.2026, pytanie 214 b) — próba w trybie PLAY (sama wraca do Edit).

    python -B swiat/test_walki2/testy/proba_statow_play.py <folder wyjściowy poza repo> [--rozmiary okno,844x390,667x375]

LISTA KONTROLNA (na każdym ekranie: okno Studio = komputer, emulacja telefonu 844 × 390 i 667 × 375):
  S1 walka pokazowa (Zwiadowca 10 vs Leśny Troll 10, chwila z wstęgą umiejętności): pigułka DMG / CRIT / DODGE gracza
     widoczna, statystyki zwinięte (domyślnie), pigułka nie zachodzi na przyciski ani na wstęgę umiejętności
  S2 kliknięcie karty życia wroga (prawdziwe kliknięcie myszą w DotykStatow) rozwija statystyki: komputer — dwie karty
     (makieta 42), telefon — karta porównania; napisy statystyk ≥ 14 pkt na telefonie; karty nie zachodzą na przyciski,
     karty walczących ani ikony efektów
  S3 kliknięcie pigułki zwija statystyki
  S4 karta wyniku: statystyk nie widać
  S5 osobny egzemplarz interfejsu z danymi wzorcowymi (duże liczby, wróg wylosowany): kostka przy nazwie wroga,
     liczby wroga czerwone / zielone, skróty K (Liczby.skrot)
  S6 silnik w Studio (serwer): potwór z rozrzutem 0,1 — losowane, statystyki w widełkach ±10 %, ta sama walka z tego
     samego ziarna; SerwerPotworow w kontenerach krain woła silnik z rozrzutem 0,1
Zrzuty: <wyj>/staty_<ekran>_{zwiniete,rozwiniete,wzorcowe}.jpg, wynik: <wyj>/wynik_statow.json.
Play przez tools/studio_mcp.py (znacznik próby D-110 — bez prawdziwego zapisu postępu).
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(KATALOG))
for _s in (TU, os.path.join(REPO, "tools", "walka")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from sesja_play import SesjaPlay, log  # noqa: E402
from telefon import zmierz, wytnij, chwila_walki, WYBOR_WALKI  # noqa: E402

MIN_PKT = 14.0

POMIAR = r'''
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local gui = pg:FindFirstChild("__GUI__")
local I = require(workspace.TestWalki2.Moduly.InterfejsWalki2)
local ox, oy, sz, wys, f = I.ekran()
local w = { atr = {}, prost = {}, napisy = {}, f = f }
if not gui then
	w.brak = true
	return game:GetService("HttpService"):JSONEncode(w)
end
for _, n in { "StatyWidoczne", "StatyRozwiniete", "StatyUklad" } do
	w.atr[n] = gui:GetAttribute(n)
end
local function widoczny(o)
	local p = o
	while p and p ~= gui do
		if p:IsA("GuiObject") and not p.Visible then return false end
		p = p.Parent
	end
	return gui.Enabled
end
local function prost(o)
	return { x = o.AbsolutePosition.X, y = o.AbsolutePosition.Y, w = o.AbsoluteSize.X, h = o.AbsoluteSize.Y }
end
local kadr = gui:FindFirstChild("Kadr")
for _, n in { "StatyPigulka", "StatyGracza", "StatyWroga", "StatyPorownanie", "Umiejetnosc", "TabliczkaGracza", "TabliczkaWroga" } do
	local o = kadr and kadr:FindFirstChild(n)
	if o and widoczny(o) then
		w.prost[n] = prost(o)
	end
end
-- przyciski rzędu (każdy widoczny osobno) i ikony efektów pod kartami (gdy jakieś są)
local rzad = kadr and kadr:FindFirstChild("Przyciski")
if rzad then
	for _, b in rzad:GetChildren() do
		if b:IsA("GuiObject") and widoczny(b) and b.AbsoluteSize.X > 1 then
			w.prost["Przycisk" .. b.Name] = prost(b)
		end
	end
end
for _, n in { "TabliczkaGracza", "TabliczkaWroga" } do
	local t = kadr and kadr:FindFirstChild(n)
	local e = t and t:FindFirstChild("Efekty")
	if e and widoczny(e) then
		for _, k in e:GetChildren() do
			if k:IsA("GuiObject") and widoczny(k) and k.AbsoluteSize.X > 1 then
				w.prost["Efekt" .. n .. k.Name] = prost(k)
			end
		end
	end
end
if kadr then
	for _, o in kadr:GetDescendants() do
		if o:IsA("TextLabel") and o.Text ~= "" and widoczny(o) and string.find(o:GetFullName(), "Staty") then
			local sciezka = string.gsub(o:GetFullName(), "^.-Kadr%.", "")
			table.insert(w.napisy, { n = sciezka, t = o.Text, pkt = math.floor(o.TextBounds.Y / f * 10 + 0.5) / 10,
				kolor = o.TextColor3:ToHex() })
		end
	end
	local k = kadr:FindFirstChild("StatyWroga")
	local kp = kadr:FindFirstChild("StatyPorownanie")
	w.kostka = (k and k:FindFirstChild("Kostka") and widoczny(k.Kostka)) or (kp and kp:FindFirstChild("Kostka") and widoczny(kp.Kostka)) or false
end
return game:GetService("HttpService"):JSONEncode(w)
'''

WZORCOWE = r'''
local M = workspace.TestWalki2.Moduly
local I = require(M.InterfejsWalki2)
local U = require(M.Ustawienia)
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local stary = pg:FindFirstChild("ProbaStatow")
if stary then stary:Destroy() end
local ui = I.nowy(pg, U)
ui.gui.Name = "ProbaStatow"
local function st(s, k, i, z, l, p)
	return { sila = s, kondycja = k, inteligencja = i, zrecznosc = z, szczescie = l, pancerz = p }
end
ui:ustawStrony({
	gracz = { nazwa = "Zwiadowca", rodzaj = "postac", id = "zwiadowca", ranga = "gracz", poziom = 30, zycie = 12850, mana = 0,
		mana_maks = 100, statystyki = st(140, 220, 58, 12500, 160, 2000), cios_min = 10950, cios_max = 13400, krytyk = 11, unik = 7,
		losowane = false },
	wrog = { nazwa = "Leśny Troll", rodzaj = "potwor", id = "lesny_troll", ranga = "rzadki", poziom = 30, zycie = 15200, mana = 0,
		mana_maks = 100, statystyki = st(460, 400, 6, 100, 160, 3400), cios_min = 3800, cios_max = 5200, krytyk = 6, unik = 4,
		losowane = true },
}, { gracz = "zwiadowca", wrog = "lesny_troll" })
ui:pokazPaski(true)
ui:przelaczStaty(true)
task.wait(0.4)
_G.ProbaStatowUI = ui
return "ok"
'''

SILNIK = r'''
local W = workspace.TestWalki2.Moduly.Walka
local Silnik = require(W.Silnik)
local Przeciwnicy = require(W.Przeciwnicy)
local Wz = require(workspace.TestWalki2.Moduly.Wzorcowe)
local wyn = { bledy = {} }
local ok, g = pcall(function() return Wz.postac("zwiadowca", 10) end)
if not ok then
	table.insert(wyn.bledy, "Wzorcowe.postac: " .. tostring(g))
	return game:GetService("HttpService"):JSONEncode(wyn)
end
local baza = Przeciwnicy.wartosciPotwora("lesny_troll", 10).efektywne
local rozne, poza = {}, 0
for z = 1, 30 do
	local a = Silnik.symuluj(g, { potwor = "lesny_troll", poziom = 10, rozrzut = 0.1 }, z)
	local b = Silnik.symuluj(g, { potwor = "lesny_troll", poziom = 10, rozrzut = 0.1 }, z)
	if a.wynik ~= b.wynik or #a.dziennik ~= #b.dziennik or a.strony.wrog.zycie ~= b.strony.wrog.zycie then
		table.insert(wyn.bledy, "rozna walka z ziarna " .. z)
	end
	if a.strony.wrog.losowane ~= true then
		table.insert(wyn.bledy, "losowane ~= true (ziarno " .. z .. ")")
	end
	local klucz = {}
	for n, v in a.strony.wrog.statystyki do
		if math.abs(v - baza[n]) > 0.1 * baza[n] + 2 then
			poza += 1
		end
		table.insert(klucz, n .. "=" .. v)
	end
	table.sort(klucz)
	rozne[table.concat(klucz, ",")] = true
end
local ile = 0
for _ in rozne do ile += 1 end
wyn.roznych_zestawow = ile
wyn.poza_widelkami = poza
local c = Silnik.symuluj(g, { potwor = "lesny_troll", poziom = 10 }, 5)
wyn.bez_rozrzutu_losowane = c.strony.wrog.losowane
wyn.pola = { cios_min = c.strony.gracz.cios_min, cios_max = c.strony.gracz.cios_max, krytyk = c.strony.gracz.krytyk, unik = c.strony.gracz.unik }
wyn.serwery = {}
for _, n in { "LasPasGra", "BagnoPasGra", "DzunglaPasGra" } do
	local k = workspace:FindFirstChild(n)
	local s = k and k:FindFirstChild("SerwerPotworow", true)
	wyn.serwery[n] = if s then (string.find(s.Source, "poziom = p.poziom, rozrzut = 0.1 }", 1, true) ~= nil) else "brak"
end
return game:GetService("HttpService"):JSONEncode(wyn)
'''


def przeciecie(a, b, zapas=1):
    return (a["x"] + zapas < b["x"] + b["w"] and b["x"] + zapas < a["x"] + a["w"]
            and a["y"] + zapas < b["y"] + b["h"] and b["y"] + zapas < a["y"] + a["h"])


def nakladania(p, karty):
    """Pary (karta statystyk, inny element) zachodzące na siebie."""
    zle = []
    for k in karty:
        if k not in p["prost"]:
            continue
        for n, r in p["prost"].items():
            if n == k or n.startswith("Staty") and (k, n) in (("StatyGracza", "StatyPigulka"), ("StatyPigulka", "StatyGracza")):
                continue
            if przeciecie(p["prost"][k], r):
                zle.append("%s ~ %s" % (k, n))
    return zle


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("wyj")
    ap.add_argument("--rozmiary", default="okno,844x390,667x375")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"data": time.strftime("%Y-%m-%d %H:%M"), "ekrany": {}, "bledy": []}
    bledy = wynik["bledy"]
    tau = chwila_walki()
    with SesjaPlay(a.studio) as s:
        for _ in range(40):
            if s.luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("LoadingScreen") '
                      'local b = g and g:FindFirstChild("Background") '
                      'return tostring(g == nil or not g.Enabled or b == nil or not b.Visible or b.BackgroundTransparency >= 0.99)').strip() == "true":
                break
            time.sleep(0.5)
        s.przy_tablicy()
        s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        try:
            # S6 silnik w Studio
            sil = json.loads(s.luau(SILNIK, "Server"))
            wynik["silnik"] = sil
            log("S6 silnik:", json.dumps(sil, ensure_ascii=False)[:400])
            if sil.get("bledy") or sil.get("poza_widelkami", 1) != 0 or sil.get("roznych_zestawow", 0) < 5 \
                    or sil.get("bez_rozrzutu_losowane") is not False or any(v is not True for v in sil.get("serwery", {}).values()):
                bledy.append("S6 silnik/serwery: %s" % json.dumps(sil, ensure_ascii=False)[:300])
            for rozmiar in a.rozmiary.split(","):
                klucz = rozmiar
                telefon = rozmiar != "okno"
                if telefon:
                    w, h = (int(v) for v in rozmiar.split("x"))
                    s.luau('workspace.TestWalki2:SetAttribute("EmulacjaEkranu", Vector2.new(%d, %d)) return "ok"' % (w, h))
                else:
                    s.luau('workspace.TestWalki2:SetAttribute("EmulacjaEkranu", nil) return "ok"')
                log("ekran", klucz)
                e = wynik["ekrany"][klucz] = {}
                s.steruj('"zamknij"')
                time.sleep(0.8)
                s.ziarno(WYBOR_WALKI[3])
                s.start(WYBOR_WALKI[0], WYBOR_WALKI[1], str(WYBOR_WALKI[2]), "{ reczny = true }")
                st, _ = s.czekaj(("odtwarzanie",), 15)
                if st.get("OstatniStan") != "odtwarzanie":
                    bledy.append("%s: walka nie wystartowała (%s)" % (klucz, st.get("OstatniaOdmowa")))
                    continue
                s.steruj('"przewinDo", %f' % tau)
                s.steruj('"przewin", 0.25')
                time.sleep(0.4)
                # S1 zwinięte
                p = json.loads(s.luau(POMIAR.replace("__GUI__", "TestWalki2Cutscenka")))
                e["zwiniete"] = p
                if p["atr"].get("StatyWidoczne") is not True or p["atr"].get("StatyRozwiniete") is not False \
                        or "StatyPigulka" not in p["prost"] or any(k in p["prost"] for k in ("StatyGracza", "StatyWroga", "StatyPorownanie")):
                    bledy.append("S1 %s: stan zwinięty zły %s" % (klucz, p["atr"]))
                pig = [x for x in p["napisy"] if x["n"].startswith("StatyPigulka.Napis")]
                if not pig or not pig[0]["t"].startswith("DMG "):
                    bledy.append("S1 %s: pigułka bez DMG (%s)" % (klucz, pig))
                for z in nakladania(p, ["StatyPigulka"]):
                    bledy.append("S1 %s: nakładanie %s" % (klucz, z))
                if telefon:
                    for x in p["napisy"]:
                        if x["pkt"] < MIN_PKT and not x["n"].endswith("Znak.Napis"):
                            bledy.append("S1 %s: napis %.1f pkt %s %r" % (klucz, x["pkt"], x["n"], x["t"]))
                pz = zmierz(s, "TestWalki2Cutscenka")
                im, _ = s.zrzut_odtwarzacza()
                wytnij(im, pz).save(os.path.join(a.wyj, "staty_%s_zwiniete.jpg" % klucz), "JPEG", quality=88)
                # S2 rozwinięcie kliknięciem karty życia wroga
                log("klik:", s.klik("TestWalki2Cutscenka.Kadr.TabliczkaWroga.DotykStatow")[:80])
                time.sleep(0.5)
                p = json.loads(s.luau(POMIAR.replace("__GUI__", "TestWalki2Cutscenka")))
                e["rozwiniete"] = p
                uklad = p["atr"].get("StatyUklad")
                karty = ["StatyGracza", "StatyWroga"] if uklad == "szeroki" else ["StatyPorownanie"]
                if p["atr"].get("StatyRozwiniete") is not True or any(k not in p["prost"] for k in karty):
                    bledy.append("S2 %s: nie rozwinęło się (%s, %s)" % (klucz, p["atr"], sorted(p["prost"])))
                if telefon and uklad != "telefon" and klucz == "667x375":
                    bledy.append("S2 %s: układ %s na małym telefonie" % (klucz, uklad))
                for z in nakladania(p, karty + ["StatyPigulka"]):
                    bledy.append("S2 %s: nakładanie %s" % (klucz, z))
                if telefon:
                    for x in p["napisy"]:
                        if x["pkt"] < MIN_PKT and not x["n"].endswith("Znak.Napis"):
                            bledy.append("S2 %s: napis %.1f pkt %s %r" % (klucz, x["pkt"], x["n"], x["t"]))
                e["najmniejszy_pkt"] = min((x["pkt"] for x in p["napisy"]), default=None)
                log("S2 %s: układ %s, napisów %d, najmniejszy %s pkt" % (klucz, uklad, len(p["napisy"]), e["najmniejszy_pkt"]))
                pz = zmierz(s, "TestWalki2Cutscenka")
                im, _ = s.zrzut_odtwarzacza()
                wytnij(im, pz).save(os.path.join(a.wyj, "staty_%s_rozwiniete.jpg" % klucz), "JPEG", quality=88)
                # S3 zwinięcie kliknięciem pigułki
                log("klik:", s.klik("TestWalki2Cutscenka.Kadr.StatyPigulka.Dotyk")[:80])
                time.sleep(0.5)
                p = json.loads(s.luau(POMIAR.replace("__GUI__", "TestWalki2Cutscenka")))
                if p["atr"].get("StatyRozwiniete") is not False:
                    bledy.append("S3 %s: pigułka nie zwinęła (%s)" % (klucz, p["atr"]))
                # S4 karta wyniku
                s.steruj('"przewinDo", 1000')
                time.sleep(1.8)
                p = json.loads(s.luau(POMIAR.replace("__GUI__", "TestWalki2Cutscenka")))
                if p["atr"].get("StatyWidoczne") is not False:
                    bledy.append("S4 %s: statystyki widać na karcie wyniku (%s)" % (klucz, p["atr"]))
                s.steruj('"zamknij"')
                time.sleep(0.8)
                # S5 egzemplarz z danymi wzorcowymi
                r = s.luau(WZORCOWE).strip()
                if r != "ok":
                    bledy.append("S5 %s: %s" % (klucz, r[:200]))
                else:
                    p = json.loads(s.luau(POMIAR.replace("__GUI__", "ProbaStatow")))
                    e["wzorcowe"] = p
                    teksty = " ".join(x["t"] for x in p["napisy"])
                    if not p.get("kostka"):
                        bledy.append("S5 %s: brak kostki przy wylosowanym wrogu" % klucz)
                    if "12.5K" not in teksty or "10.95K" not in teksty:
                        bledy.append("S5 %s: brak skrótów K (%s)" % (klucz, teksty[:200]))
                    kolory = {x["kolor"].upper() for x in p["napisy"] if x["n"].split(".")[-1] == "Wartosc" or "Wrog" in x["n"]}
                    if "FF5B4F" not in kolory or "7BE25A" not in kolory:
                        bledy.append("S5 %s: brak czerwonych/zielonych liczb wroga (%s)" % (klucz, sorted(kolory)))
                    if telefon:
                        for x in p["napisy"]:
                            if x["pkt"] < MIN_PKT and not x["n"].endswith("Znak.Napis"):
                                bledy.append("S5 %s: napis %.1f pkt %s %r" % (klucz, x["pkt"], x["n"], x["t"]))
                    pz = zmierz(s, "ProbaStatow")
                    im = s.zrzut()
                    wytnij(im, pz).save(os.path.join(a.wyj, "staty_%s_wzorcowe.jpg" % klucz), "JPEG", quality=88)
                    s.luau('if _G.ProbaStatowUI then _G.ProbaStatowUI:zniszcz() _G.ProbaStatowUI = nil end return "ok"')
        finally:
            try:
                s.luau('workspace.TestWalki2:SetAttribute("EmulacjaEkranu", nil) return "ok"')
                s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", nil) workspace.TestWalki2:SetAttribute("ZiarnoTestowe", nil) return "ok"', "Server")
            except Exception:  # noqa: BLE001
                pass
    wynik["edit_po"] = s.edit_po
    with open(os.path.join(a.wyj, "wynik_statow.json"), "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=1)
    for b in bledy:
        log("BŁĄD:", b)
    log("WYNIK: %s; błędów %d; Studio w trybie Edit: %s" % ("OK" if not bledy else "BŁĘDY", len(bledy), s.edit_po))
    sys.exit(0 if not bledy and s.edit_po else 1)


if __name__ == "__main__":
    main()
