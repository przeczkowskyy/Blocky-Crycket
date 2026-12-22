#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: zbroje gładkie na kocie w świecie i w walce (4.12.2026, prośba Pawła: modele w grze, zbroja i broń
widoczne w animacjach walki). Status: propozycja.

    python -B swiat/postacie/zbroje_gladkie_proba_play.py [--studio <id>] [--wyj <folder>] [--bez-walki]

Jedna sesja Play przez próbnik Karola (swiat/test_walki2/testy/sesja_play.py — znacznik próby, prawdziwy zapis gracza
nietknięty; cudzy Play: czekamy, nie zatrzymujemy). Strój ustawiany atrybutem StrojKotaProba TYLKO u klienta (nie idzie
do serwera ani do zapisu). Sprawdzamy danymi z gry, nie obrazem:
  Z1 kontener ReplicatedStorage/ZbrojeKota (tyle wzorów i zestawów, ile ma numer w zbroje_gladkie_zasoby.json) i moduł
     Shared.StrojeKotaSiatki ładuje się u klienta
  Z2 kot w świecie w każdym z 9 zestawów Unique i legend: 5 przedmiotów w folderze StrojKota, siatki przyspawane do kości
  Z2b to samo dla zestawów krain (bagno_*, dzungla_*, pustynia_*), które są już w grze
  Z3 części ruchome (tag RuchZbroi): spaw RuchZbroi zmienia C0 w czasie (pętla klienta działa)
  Z3b ruch zależny od biegu (skrzydła Smoka, szal Ninja): największy kąt części, gdy kot stoi i gdy się porusza
      (postać gracza wodzona po kole o promieniu 3 studów, potem wraca na miejsce)
  Z4 aktor walki zrobiony ręcznie (Aktorzy.nowy + WlascicielId): dostaje zbroję (atrybut ZbrojaWalki, 5 przedmiotów),
     ma broń, zbroja idzie za kośćmi w klipie ataku, skorupy obrysu schowanych brył ukryte
  Z5 prawdziwa walka w Lesie (Wojownik/Human, Leśny Slime): aktor gracza w zbroi do końca walki, wynik bez błędów
  Z6 konsola bez błędów StrojeKotaSiatki / KotRasySwiat / OknoIndeksu
  Z7 okno Index, zakładka ITEMS: zestawy zbroi gładkich klasy gracza z ikonami; klik w kafelek zakłada część na kota
     (atrybut StrojKotaProba), klik w część tego samego slotu ją zastępuje, drugi klik zdejmuje
Wynik: <wyj>/wynik.json. Kod 0 = wszystko OK, 1 = błąd, 2 = brak warunków.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
from sesja_play import SesjaPlay, log, StudioMCP, wybierz_studio  # noqa: E402
import proba_kotow_play as PK  # noqa: E402

ZESTAWY = ("unique_smok", "unique_ninja", "unique_arcykot", "legenda_krol_topieli", "legenda_lowca_ognikow",
           "legenda_arcydruid", "legenda_pancernik", "legenda_jaguar", "legenda_kaplan_zacmienia")

def w_grze():
    """(liczba wzorów z numerem Roblox, [id zestawów krain w grze]) z rejestru zbroje_gladkie_zasoby.json."""
    with open(os.path.join(TU, "zbroje_gladkie_zasoby.json"), encoding="utf-8") as f:
        d = json.load(f)
    ids = [k for k, v in d.items() if isinstance(v, dict) and v.get("asset")]
    zest, las = [], 0
    for k in ids:
        # Karol 21.12 (zadanie: kaptury Pustyni v3): zestawy Pustyni liczone jak Bagno i Dżungla (wcześniej szły do Lasu)
        if not k.startswith(("unique_", "legenda_", "bagno_", "dzungla_", "pustynia_", "gory_")):
            las += 1                     # zestawy Lasu mają id przedmiotów z katalogu gry (po 5 części na zestaw)
            continue
        z = k.rsplit("_", 1)[0]
        if z not in zest:
            zest.append(z)
    # Karol 22.12 (zadanie: trzy nowe Unique): Unique spoza stałej listy ZESTAWY też idą do Z2b
    return len(ids), len(zest) + las // 5, [z for z in zest if z.startswith(("bagno_", "dzungla_", "pustynia_", "gory_"))
                                            or z.startswith("unique_") and z not in ZESTAWY]


# okno Index: otwarcie, zakładka ITEMS, kafelki zbroi gładkich, przymiarka kliknięciem
Z7A = r'''
local H = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local lp = game:GetService("Players").LocalPlayer
lp:SetAttribute("StrojKotaProba", nil)
local gui = lp.PlayerGui:WaitForChild("OknoIndeksu", 10)
if not gui then return H:JSONEncode({ brak = "gui" }) end
if not gui.Enabled then RS.HUDButtonPressed:Fire("Index") task.wait(1) end
return H:JSONEncode({ otwarte = gui.Enabled, klasa = lp:GetAttribute("Class") })
'''
Z7B = r'''
-- 10.12.2026: okno Index w stylu Candy Sky (Paweł 9.12, OknoIndeksuClient): Holder.Panel.Wnetrze.List, panele
-- zestawów „Set_<nazwa>”, kafelki „Item_<id>” (atrybut Znaleziony, ikona „Icon”, znaczek „OnCat”), pasek „Found”
local H = game:GetService("HttpService")
local lp = game:GetService("Players").LocalPlayer
local gui = lp.PlayerGui.OknoIndeksu
local panel = gui.Holder.Panel
local list = panel.Wnetrze.List
local found = panel:FindFirstChild("Found")
local w = { zestawy = 0, kafle = 0, znalezione = 0, zIkona = 0, naKocie = 0,
	postep = found and found:FindFirstChild("Text") and found.Text.Text or "", stroj = lp:GetAttribute("StrojKotaProba") or "" }
local cel
for _, g in list:GetChildren() do
	if string.sub(g.Name, 1, 4) == "Set_" then
		w.zestawy += 1
		for _, b in g:GetChildren() do
			if b:IsA("ImageButton") and string.sub(b.Name, 1, 5) == "Item_" then
				w.kafle += 1
				if b:GetAttribute("Znaleziony") then
					w.znalezione += 1
					w.znalezioneId = w.znalezioneId or {}
					if #w.znalezioneId < 4 then table.insert(w.znalezioneId, string.sub(b.Name, 6)) end
				end
				if b:FindFirstChild("Icon") then w.zIkona += 1 end
				if b:FindFirstChild("OnCat") then w.naKocie += 1 end
				if b.Name == "Item___ID__" then
					cel = b
					w.sciezka = "OknoIndeksu.Holder.Panel.Wnetrze.List." .. g.Name .. "." .. b.Name
				end
			end
		end
	end
end
w.cel = cel ~= nil
if cel then
	list.CanvasPosition = Vector2.new(0, math.max(0, cel.AbsolutePosition.Y - list.AbsolutePosition.Y + list.CanvasPosition.Y - 30))
	task.wait(0.4)
end
w.przewiniecie = math.floor(list.CanvasPosition.Y)
return H:JSONEncode(w)
'''
Z7C = r'''
local H = game:GetService("HttpService")
local lp = game:GetService("Players").LocalPlayer
local t0 = os.clock()
local w = { stroj = lp:GetAttribute("StrojKotaProba") or "", naKocie = false }
while os.clock() - t0 < 10 and "__ID__" ~= "" do
	for _, d in workspace:GetDescendants() do
		if d:IsA("Model") and d.Name == lp.Name and d:GetAttribute("WlascicielId") == lp.UserId and d:FindFirstChild("Tail", true) then
			local f = d:FindFirstChild("StrojKota")
			w.naKocie = f ~= nil and f:FindFirstChild("__ID__") ~= nil
			break
		end
	end
	if w.naKocie then break end
	task.wait(0.4)
end
w.przewiniecie = math.floor(lp.PlayerGui.OknoIndeksu.Holder.Panel.Wnetrze.List.CanvasPosition.Y)
return H:JSONEncode(w)
'''

Z1 = r'''
local H = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local k = RS:FindFirstChild("ZbrojeKota")
local w = { kontener = k ~= nil, wzory = 0, zestawy = {} }
if k then
	for _, c in k:GetChildren() do if c:IsA("Model") then w.wzory += 1 end end
	for n, v in k:GetAttributes() do if string.sub(n, 1, 7) == "Zestaw_" then w.zestawy[n] = v end end
end
local m = RS:FindFirstChild("Shared") and RS.Shared:FindFirstChild("StrojeKotaSiatki")
w.modul = m ~= nil
if m then
	local ok, z = pcall(require, m)
	w.require = ok
	w.blad = if ok then nil else tostring(z)
	if ok then w.ma = z.ma("unique_ninja_helm") w.zestaw = z.zestaw("unique_ninja_zbroja") end
end
return H:JSONEncode(w)
'''

# kot w świecie: ustaw strój u klienta, poczekaj na przebudowę, opisz folder StrojKota
Z2 = r'''
local H = game:GetService("HttpService")
local lp = game:GetService("Players").LocalPlayer
lp:SetAttribute("StrojKotaProba", "__STROJ__")
local t0 = os.clock()
local opis
while os.clock() - t0 < 12 do
	task.wait(0.4)
	local kot
	for _, d in workspace:GetDescendants() do
		if d:IsA("Model") and d.Name == lp.Name and d:GetAttribute("WlascicielId") == lp.UserId and d:FindFirstChild("Tail", true) then kot = d break end
	end
	local f = kot and kot:FindFirstChild("StrojKota")
	if f then
		local w = { przedmioty = 0, siatki = 0, spawy = 0, ruchome = 0, bezKosci = 0, nazwy = {} }
		for _, m in f:GetChildren() do
			if string.find(m.Name, "__PRZEDROSTEK__", 1, true) == 1 then
				w.przedmioty += 1
				table.insert(w.nazwy, m.Name)
				for _, p in m:GetDescendants() do
					if p:IsA("MeshPart") then
						w.siatki += 1
						local s = p:FindFirstChildOfClass("WeldConstraint") or p:FindFirstChild("RuchZbroi")
						if s and s.Part0 and s.Part0:IsDescendantOf(kot) then w.spawy += 1 else w.bezKosci += 1 end
						if p:HasTag("RuchZbroi") then w.ruchome += 1 end
					end
				end
			end
		end
		opis = w
		if w.przedmioty >= 5 then break end
	end
end
return H:JSONEncode(opis or { brak = true })
'''

Z3 = r'''
local H = game:GetService("HttpService")
local CS = game:GetService("CollectionService")
local w = { czesci = 0, ruszaja = 0, nazwy = {} }
pcall(function() w.jakosc = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value end)
local przed = {}
for _, p in CS:GetTagged("RuchZbroi") do
	local s = p:FindFirstChild("RuchZbroi")
	if s and p:IsDescendantOf(workspace) then przed[p] = s.C0 w.czesci += 1 end
end
task.wait(0.6)
for p, c0 in przed do
	local s = p:FindFirstChild("RuchZbroi")
	if s and not s.C0:FuzzyEq(c0, 1e-4) then w.ruszaja += 1 else table.insert(w.nazwy, p.Name) end
end
return H:JSONEncode(w)
'''

Z3B = r'''
local H = game:GetService("HttpService")
local CS = game:GetService("CollectionService")
local RS = game:GetService("RunService")
local lp = game:GetService("Players").LocalPlayer
local w = { czesci = 0 }
local lista = {}
for _, p in CS:GetTagged("RuchZbroi") do
	local s = p:FindFirstChild("RuchZbroi")
	local baza = p:GetAttribute("RuchBaza")
	if s and typeof(baza) == "CFrame" and p:IsDescendantOf(workspace)
		and (p:GetAttribute("RuchBiegKat") or p:GetAttribute("RuchBiegOkres") or p:GetAttribute("RuchOdchyl")) then
		table.insert(lista, { s = s, baza = baza })
	end
end
w.czesci = #lista
local function pomiar(czas, krok)
	local maks, t0 = 0, os.clock()
	while os.clock() - t0 < czas do
		local dt = RS.Heartbeat:Wait()
		if krok then krok(dt) end
		for _, x in lista do
			local _, kat = (x.s.C0 * x.baza:Inverse()):ToAxisAngle()
			maks = math.max(maks, math.deg(kat))
		end
	end
	return math.floor(maks * 10 + 0.5) / 10
end
w.stoi = pomiar(2.5)
local hrp = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
if hrp and #lista > 0 then
	local start, fi = hrp.CFrame, 0
	w.biegnie = pomiar(4, function(dt)
		fi += dt * 14 / 3
		hrp.CFrame = start + Vector3.new(3 * math.cos(fi) - 3, 0, 3 * math.sin(fi))
	end)
	hrp.CFrame = start
	task.wait(1.5)
	w.poBiegu = pomiar(2.5)
end
return H:JSONEncode(w)
'''

# bieg ninja (Paweł 5.12): w komplecie Ninja obie łapy kota są w biegu jednocześnie za tułowiem, po biegu wracają
Z8 = r'''
local H = game:GetService("HttpService")
local RS = game:GetService("RunService")
local lp = game:GetService("Players").LocalPlayer
local char = lp.Character
local hum, hrp = char and char:FindFirstChildOfClass("Humanoid"), char and char:FindFirstChild("HumanoidRootPart")
local kot
for _, d in workspace:GetDescendants() do
	if d:IsA("Model") and d.Name == lp.Name and d ~= char and d:FindFirstChild("HumanoidRootPart") then kot = d break end
end
if not (hum and hrp and kot) then return H:JSONEncode({ brak = true }) end
local lh, ph = kot:FindFirstChild("LeftHand", true), kot:FindFirstChild("RightHand", true)
local function pomiar(czas)
	local suma, n, t0 = 0, 0, os.clock()
	while os.clock() - t0 < czas do
		RS.Heartbeat:Wait()
		local r = kot.HumanoidRootPart.CFrame
		suma += math.min(r:PointToObjectSpace(lh.Position).Z, r:PointToObjectSpace(ph.Position).Z)
		n += 1
	end
	return math.floor(suma / math.max(n, 1) * 100 + 0.5) / 100
end
local w = { stoi = pomiar(1), bron = lp:GetAttribute("BronWyjeta") == true, predkosc = hum.WalkSpeed }
local start = hrp.CFrame
hum:MoveTo((start * CFrame.new(0, 0, -40)).Position)
task.wait(0.9)
w.biegnie = pomiar(1.4)
w.predkoscBiegu = math.floor(hrp.AssemblyLinearVelocity.Magnitude * 10) / 10
hum:MoveTo(hrp.Position)
task.wait(0.4)
hrp.CFrame = start
task.wait(1.6)
w.poBiegu = pomiar(1)
return H:JSONEncode(w)
'''

Z4 = r'''
local H = game:GetService("HttpService")
local lp = game:GetService("Players").LocalPlayer
lp:SetAttribute("StrojKotaProba", "__STROJ__")
local A = require(workspace.TestWalki2.Moduly.Aktorzy)
local f = Instance.new("Folder") f.Name = "ProbaZbroiAktor" f.Parent = workspace
local w = { klasa = lp:GetAttribute("Class") }
local ok, blad = pcall(function()
	local a = A.nowy("__KLUCZ__", CFrame.new(0, 500, 0), { rodzic = f, reczny = true, obrys = "skorupa", bezSpoczynku = true, rasa = "Human" })
	a.model:SetAttribute("WlascicielId", lp.UserId)
	task.wait(0.5)
	local m = a.model
	w.zbrojaWalki = m:GetAttribute("ZbrojaWalki")
	w.przedmioty, w.siatki, w.ruchome, w.bron = 0, 0, 0, {}
	local sf = m:FindFirstChild("StrojKota")
	local helm
	if sf then
		w.nazwy = {}
		for _, x in sf:GetChildren() do
			table.insert(w.nazwy, x.Name)
			local n = x.Name
			-- 10.12.2026: w StrojKota aktora jest też wyposażenie gracza (tarcza, zbroja startowa) — liczymy części zestawu
			if string.match(n, "_helm$") or string.match(n, "_klata$") or string.match(n, "_rekawice$") or string.match(n, "_pas$") or string.match(n, "_buty$") then w.przedmioty += 1 end
			for _, p in x:GetDescendants() do
				if p:IsA("MeshPart") then
					w.siatki += 1
					if p:HasTag("RuchZbroi") then w.ruchome += 1 end
					if not helm and p:GetAttribute("Glowna") == true and string.find(x.Name, "helm") then helm = p end
				end
			end
		end
	end
	for _, c in m:GetChildren() do
		if c:IsA("Model") and (string.sub(c.Name, 1, 5) == "Bron_" or string.sub(c.Name, 1, 13) == "BronStartowa_" or string.sub(c.Name, 1, 7) == "Tarcza_") then
			table.insert(w.bron, c.Name)
		end
	end
	-- skorupy obrysu: ile ukrytych razem ze schowaną bryłą, ile wystaje przy schowanej bryle
	w.skorupyUkryte, w.skorupyWystaja = 0, 0
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Obrys") ~= nil then
			local s = d:FindFirstChildOfClass("Weld")
			local c = s and s.Part0
			if c and c.Transparency >= 1 then
				if d.Transparency >= 1 then w.skorupyUkryte += 1 else w.skorupyWystaja += 1 end
			end
		end
	end
	-- zbroja idzie za kością w klipie ataku
	local glowa = m:FindFirstChild("Head", true)
	if helm and glowa then
		local rel0 = glowa.CFrame:ToObjectSpace(helm.CFrame)
		local p0 = glowa.Position
		local ruchGlowy, odchylka = 0, 0
		local tor = a:graj("atak", { przejscie = 0, petla = false })
		local kroki = math.max(1, math.floor(((tor and tor.dlugosc) or 1) * 30 + 0.5))
		for i = 1, kroki do
			a.klipy:krok(1 / 30)
			a.klipy:zastosuj()
			if i % 4 == 0 then task.wait() end
			ruchGlowy = math.max(ruchGlowy, (glowa.Position - p0).Magnitude)
			local rel = glowa.CFrame:ToObjectSpace(helm.CFrame)
			odchylka = math.max(odchylka, (rel.Position - rel0.Position).Magnitude)
		end
		w.ruchGlowy = math.floor(ruchGlowy * 1000) / 1000
		w.odchylkaHelmu = math.floor(odchylka * 10000) / 10000
	end
	a:zniszcz()
end)
w.ok, w.blad = ok, if ok then nil else tostring(blad)
f:Destroy()
return H:JSONEncode(w)
'''

# aktor gracza w prawdziwej walce: czy ma zbroję (pytane zaraz po starcie walki)
Z5 = r'''
local H = game:GetService("HttpService")
local t0 = os.clock()
local w = { brak = true }
while os.clock() - t0 < 25 do
	for _, d in workspace:GetDescendants() do
		if d:IsA("Model") and d.Name == "__KLUCZ___lokalny" and d:GetAttribute("Lokalny") and d:GetAttribute("WlascicielId") then
			local sf = d:FindFirstChild("StrojKota")
			w = { zbrojaWalki = d:GetAttribute("ZbrojaWalki"), przedmioty = 0, nazwy = {}, siatki = 0, ruchome = 0,
				bron = d:GetAttribute("BronKowala"), rodzaj = d:GetAttribute("RodzajBroni") }
			if sf then
				for _, x in sf:GetChildren() do
					table.insert(w.nazwy, x.Name)
					local n = x.Name
			-- 10.12.2026: w StrojKota aktora jest też wyposażenie gracza (tarcza, zbroja startowa) — liczymy części zestawu
			if string.match(n, "_helm$") or string.match(n, "_klata$") or string.match(n, "_rekawice$") or string.match(n, "_pas$") or string.match(n, "_buty$") then w.przedmioty += 1 end
				end
				for _, p in sf:GetDescendants() do
					if p:IsA("MeshPart") then
						w.siatki += 1
						if p:HasTag("RuchZbroi") then w.ruchome += 1 end
					end
				end
			end
			-- Paweł 5.12: zbroja Unique bez tęczowej obwódki („EfektPryzmat”) także na aktorze walki; broń ją zachowuje
			w.obwodkiZbroi, w.obwodkiInne = 0, 0
			for _, p in d:GetDescendants() do
				if p:IsA("Highlight") and p.Name == "EfektPryzmat" then
					if sf and p:IsDescendantOf(sf) then w.obwodkiZbroi += 1 else w.obwodkiInne += 1 end
				end
			end
			return H:JSONEncode(w)
		end
	end
	pcall(function() workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("przewin", 0.1) end)
	task.wait(0.3)
end
return H:JSONEncode(w)
'''


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--wyj", default=os.path.join(TU, "wynik", "zbroje_gladkie", "_proba_play"))
    ap.add_argument("--bez-walki", action="store_true")
    ap.add_argument("--bez-indeksu", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "punkty": {}}
    sciezka = os.path.join(a.wyj, "wynik.json")

    def zapisz():
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        zapisz()
        log("%-4s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

    with StudioMCP(timeout=60) as s:
        sid = wybierz_studio(s, a.studio)
        for i in range(7):
            st = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" in st:
                break
            log("Studio nie w Edit (ktoś gra?) — czekam 2 min (%d/6)" % (i + 1))
            if i == 6:
                wynik["przerwane"] = "Studio nie wróciło do Edit w 12 min"
                zapisz()
                return 2
            time.sleep(120)

    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=200: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        ile_wzorow, ile_zestawow, nowe = w_grze()
        z1 = js(Z1)
        punkt("Z1", bool(z1.get("kontener") and z1.get("wzory") == ile_wzorow and z1.get("require") and z1.get("ma")
                         and len(z1.get("zestawy") or {}) == ile_zestawow),
              "kontener %s, wzorów %s, zestawów %s, moduł ładuje się: %s %s" % (
                  z1.get("kontener"), z1.get("wzory"), len(z1.get("zestawy") or {}), z1.get("require"), z1.get("blad") or ""), z1)
        # bohater próby (tryb TestBohater: bez sesji i zapisu) — kot w świecie i klasa gracza
        sp.luau(PK.KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        js(PK.KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
           'return H:JSONEncode({ serwer = k:GetAttribute("SerwerGotowy") })', "Server", 60)
        # rasa gracza zostaje, jaka jest; tylko gdy jej nie ma, na czas próby Human (na końcu wraca brak)
        rasa0 = sp.luau(PK.GRACZ + 'return tostring(g:GetAttribute("Race"))', "Server").strip()
        if rasa0 in ("nil", ""):
            sp.luau(PK.GRACZ + 'g:SetAttribute("Race", "Human") return "ok"', "Server")
        bo = sp.luau(PK.KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "wojownik", "auto"))')
        time.sleep(2.0)
        zle, opisy, bieg, niska_b, bieg_ninja = [], {}, {}, False, None
        for zid in ZESTAWY:
            w = js(Z2.replace("__STROJ__", zid + "_zbroja").replace("__PRZEDROSTEK__", zid + "_"), "Client", 60)
            opisy[zid] = w
            if not (w.get("przedmioty") == 5 and w.get("siatki", 0) >= 5 and w.get("bezKosci") == 0):
                zle.append(zid)
            if zid == "unique_smok":
                z3 = js(Z3)
                niska = z3.get("jakosc") in (1, 2, 3)        # niska jakość grafiki: ruch z założenia stoi
                punkt("Z3", None if niska else bool(z3.get("czesci", 0) > 0 and z3.get("ruszaja") == z3.get("czesci")),
                      "części ruchomych %s, ruszają się %s (stoją: %s), jakość grafiki %s%s" % (
                          z3.get("czesci"), z3.get("ruszaja"), z3.get("nazwy"), z3.get("jakosc"),
                          " — niska, ruch wyłączony z założenia" if niska else ""), z3)
            if zid in ("unique_smok", "unique_ninja"):
                z3b = js(Z3B, "Client", 60)
                bieg[zid] = z3b
                if zid == "unique_ninja":
                    bieg_ninja = js(Z8, "Client", 60)
                niska_b = niska_b or js('local ok, q = pcall(function() return UserSettings():GetService("UserGameSettings")'
                                        '.SavedQualityLevel.Value end) return tostring(ok and q or 0)') in (1, 2, 3)
        punkt("Z2", not zle, "kot w świecie (bohater %s): %s" % (bo, "; ".join(
            "%s %s prz./%s siatek/%s ruch." % (k.split("_", 1)[1], v.get("przedmioty"), v.get("siatki"), v.get("ruchome"))
            for k, v in opisy.items())) + ("" if not zle else " — ZŁE: %s" % zle), opisy)
        zle2, opisy2 = [], {}
        for zid in nowe:
            w = js(Z2.replace("__STROJ__", zid + "_zbroja").replace("__PRZEDROSTEK__", zid + "_"), "Client", 60)
            opisy2[zid] = w
            if not (w.get("przedmioty") == 5 and w.get("siatki", 0) >= 5 and w.get("bezKosci") == 0):
                zle2.append(zid)
        if nowe:
            punkt("Z2b", not zle2, "zestawy krain na kocie w świecie: %d, %s" % (len(nowe), "; ".join(
                "%s %s prz./%s siatek" % (k, v.get("przedmioty"), v.get("siatki")) for k, v in opisy2.items()))
                + ("" if not zle2 else " — ZŁE: %s" % zle2), opisy2)
        z8 = bieg_ninja or {}
        punkt("Z8", bool(z8.get("biegnie") is not None and z8.get("biegnie") >= z8.get("stoi", 0) + 0.35
                         and abs(z8.get("poBiegu", 9) - z8.get("stoi", 0)) <= 0.15),
              "bieg ninja: łapa bliższa przodu względem korzenia (study, + = za kotem) — stoi %s, biegnie %s, po biegu %s; "
              "prędkość %s, broń wyjęta %s" % (z8.get("stoi"), z8.get("biegnie"), z8.get("poBiegu"), z8.get("predkoscBiegu"),
                                              z8.get("bron")), z8)
        dobre_b = all(v.get("czesci", 0) > 0 and (v.get("biegnie") or 0) >= (v.get("stoi") or 0) + 5
                      and (v.get("poBiegu") or 99) <= (v.get("stoi") or 0) + 3 for v in bieg.values()) and len(bieg) == 2
        punkt("Z3b", None if niska_b else dobre_b, "ruch zależny od biegu (największy kąt części, stopnie): " + "; ".join(
            "%s: części %s, stoi %s, biegnie %s, po biegu %s" % (k.split("_", 1)[1], v.get("czesci"), v.get("stoi"),
                                                               v.get("biegnie"), v.get("poBiegu")) for k, v in bieg.items()), bieg)
        z4 = js(Z4.replace("__STROJ__", "unique_smok_zbroja").replace("__KLUCZ__", "wojownik"), "Client", 120)
        punkt("Z4", bool(z4.get("ok") and z4.get("przedmioty") == 5 and z4.get("bron") and z4.get("skorupyWystaja") == 0
                         and (z4.get("odchylkaHelmu") is not None and z4.get("odchylkaHelmu") < 0.01)),
              "aktor ręczny: zbroja %s (%s prz., %s siatek, %s ruchomych), broń %s, ruch głowy w ataku %s st, odchyłka hełmu %s st, "
              "skorupy ukryte/wystają %s/%s %s" % (z4.get("zbrojaWalki"), z4.get("przedmioty"), z4.get("siatki"), z4.get("ruchome"),
                                                  z4.get("bron"), z4.get("ruchGlowy"), z4.get("odchylkaHelmu"),
                                                  z4.get("skorupyUkryte"), z4.get("skorupyWystaja"), (z4.get("blad") or "") + (" " + ",".join(z4.get("nazwy") or []) if z4.get("przedmioty") != 5 else "")), z4)
        if not a.bez_walki:
            try:
                fps = js('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                         'task.wait(2) c:Disconnect() return tostring(n / 2)')
                pchaj = float(fps) < 1.0
                start, proby = False, []
                for _ in range(4):
                    cel = js(PK.KP + PK.J + 'for _, c in k.Stan:GetChildren() do if c:GetAttribute("Gatunek") == "lesny_slime" '
                             'and c:GetAttribute("Stan") ~= "zajety" then return H:JSONEncode({ id = c.Name, p = J(c:GetAttribute("Pozycja")) }) end end '
                             'return H:JSONEncode({})', "Server")
                    if not cel:
                        proby.append("brak slime'a")
                        time.sleep(3)
                        continue
                    p = cel["p"]
                    sp.luau(PK.GRACZ + 'local hrp = g.Character.HumanoidRootPart local p = Vector3.new(%f, %f, %f) '
                            'hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) hrp.AssemblyLinearVelocity = Vector3.zero '
                            'return "ok"' % (p[0] - 4, p[1] + 3.2, p[2]), "Server")
                    time.sleep(0.8)
                    r = sp.luau(PK.KP + 'k:SetAttribute("OstatniaOdmowa", nil) return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))' % cel["id"])
                    time.sleep(2.0)
                    trwa = js('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan"))')
                    proby.append({"id": cel["id"], "walcz": r, "faza": trwa.get("faza")})
                    if trwa.get("faza") in ("prosba", "odtwarzanie"):
                        start = True
                        break
                    time.sleep(4)
                if not start:
                    punkt("Z5", False, "walka nie ruszyła: %s" % proby, proby)
                else:
                    z5 = js(Z5.replace("__KLUCZ__", "wojownik"), "Client", 60)
                    w = js(PK.PROBNIK.replace("__KLUCZ__", "wojownik").replace("__PCHAJ__", "true" if pchaj else "false"), "Client", 240)
                    kl = w.get("klient") or {}
                    ok = (z5.get("przedmioty") == 5 and z5.get("obwodkiZbroi") == 0 and w.get("koniecFazy") and kl.get("wynik") not in (None, "")
                          and not kl.get("many") and not kl.get("paski") and not kl.get("bledy"))
                    punkt("Z5", bool(ok), "walka: aktor gracza w zbroi %s (%s prz., %s siatek, %s ruchomych, tęczowych obwódek na zbroi %s, poza zbroją %s), broń %s/%s; fazy %s, "
                          "wynik klienta %s, niezgodności %s/%s, błędy obsługi %s" % (
                              z5.get("zbrojaWalki"), z5.get("przedmioty"), z5.get("siatki"), z5.get("ruchome"), z5.get("obwodkiZbroi"),
                              z5.get("obwodkiInne"), z5.get("bron"),
                              z5.get("rodzaj"), w.get("fazy"), kl.get("wynik"), kl.get("many"), kl.get("paski"), kl.get("bledy")),
                          {"aktor": z5, "probnik": {k: v for k, v in w.items() if k not in ("katy", "odBroni")}})
            except Exception as e:  # noqa: BLE001
                punkt("Z5", False, "wyjątek %s" % str(e)[:300])
        if nowe and not a.bez_indeksu:
            try:
                # po walce panel wyniku zasłania ekran — zamykamy go jak gracz, inaczej kliknięcia w okno Index nie trafiają
                try:
                    sp.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"')
                    time.sleep(3)
                except Exception:  # noqa: BLE001
                    pass
                # 10.12.2026: okno Candy Sky pokazuje jako znalezione tylko to, co odkryła kuźnia Pawła (Kuznia "stan"), i tylko
                # znaleziony kafelek da się kliknąć. Stanu kuźni nie zmieniamy: przymiarkę sprawdzamy na znalezionych
                # częściach zbroi krain, a gdy gracz próby żadnej nie ma — sam wygląd okna (przymiarka „nie dotyczy”).
                okno = js(Z7A, "Client", 60)
                sp.klik("OknoIndeksu.Holder.Panel.TabItems")
                time.sleep(1.2)
                krainy, cele = {}, []
                for kr in ("las", "bagno", "dzungla"):
                    sp.klik("OknoIndeksu.Holder.Panel.Wnetrze.RealmTabs.Realm_%s" % kr)
                    time.sleep(1.0)
                    st = js(Z7B.replace("__ID__", "-"), "Client", 60)
                    krainy[kr] = st
                    cele += [(kr, i) for i in (st.get("znalezioneId") or []) if i.endswith(("_helm", "_klata", "_rekawice", "_pas", "_buty"))]
                wyglad = all(v.get("zestawy", 0) > 0 and v.get("kafle", 0) >= v.get("zestawy", 0) * 5
                             and v.get("zIkona") == v.get("znalezione") for v in krainy.values())
                kroki = []
                if len(cele) >= 1:
                    (kr_a, id_a), (kr_b, id_b) = cele[0], cele[1] if len(cele) > 1 else cele[0]
                    for kr, id_ in ((kr_a, id_a), (kr_b, id_b), (kr_b, id_b)):
                        sp.klik("OknoIndeksu.Holder.Panel.Wnetrze.RealmTabs.Realm_%s" % kr)
                        time.sleep(1.0)
                        przed = js(Z7B.replace("__ID__", id_), "Client", 60)
                        sp.klik(przed.get("sciezka") or "OknoIndeksu.Holder.Panel.Wnetrze.List.brak.Item_%s" % id_)
                        time.sleep(1.2)
                        po = js(Z7C.replace("__ID__", id_ if len(kroki) < 2 else ""), "Client", 60)
                        kroki.append({"klik": id_, "przed": przed, "po": po})
                koniec = js(Z7B.replace("__ID__", "-"), "Client", 60)
                sp.luau('local RS = game:GetService("ReplicatedStorage") local g = game:GetService("Players").LocalPlayer.PlayerGui.OknoIndeksu '
                        'if g.Enabled then RS.HUDButtonPressed:Fire("Index") end return "ok"')
                opis_kr = "; ".join("%s: zestawów %s, kafelków %s, znalezionych %s, z ikoną %s" % (
                    k, v.get("zestawy"), v.get("kafle"), v.get("znalezione"), v.get("zIkona")) for k, v in krainy.items())
                if kroki:
                    k1, k2, k3 = kroki
                    przym = (k1["po"].get("stroj") == id_a and k1["po"].get("naKocie") and k2["po"].get("stroj") == id_b
                             and k2["po"].get("naKocie") and k3["po"].get("stroj") == "" and koniec.get("naKocie") == 0)
                    punkt("Z7", bool(okno.get("otwarte") and wyglad and przym),
                          "okno Index (klasa %s, „%s”): %s; klik %s → „%s”, na kocie %s; klik %s → „%s”, na kocie %s; drugi klik → „%s”" % (
                              okno.get("klasa"), koniec.get("postep"), opis_kr, id_a, k1["po"].get("stroj"), k1["po"].get("naKocie"),
                              id_b, k2["po"].get("stroj"), k2["po"].get("naKocie"), k3["po"].get("stroj")),
                          {"okno": okno, "krainy": krainy, "kroki": kroki, "koniec": koniec})
                else:
                    punkt("Z7", None if (okno.get("otwarte") and wyglad) else False,
                          "okno Index (klasa %s, „%s”): %s; przymiarka nie dotyczy — gracz próby nie ma znalezionej żadnej części "
                          "zbroi krain (znalezione liczy kuźnia)" % (okno.get("klasa"), koniec.get("postep"), opis_kr),
                          {"okno": okno, "krainy": krainy, "koniec": koniec})
            except Exception as e:  # noqa: BLE001
                punkt("Z7", False, "wyjątek %s" % str(e)[:300])
        sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("StrojKotaProba", nil) return "ok"')
        if rasa0 in ("nil", ""):
            sp.luau(PK.GRACZ + 'g:SetAttribute("Race", nil) return "ok"', "Server")
        kon = sp.konsola()
        tekst = kon if isinstance(kon, str) else json.dumps(kon, ensure_ascii=False)
        linie = [x for x in tekst.replace("\\n", "\n").split("\n")
                 if ("StrojeKotaSiatki" in x or "KotRasySwiat" in x or "OknoIndeksu" in x) and ("rror" in x or "łąd" in x or "bez zbroi" in x or "attempt" in x)]
        punkt("Z6", not linie, "konsola: %d linii błędów naszych modułów%s" % (len(linie), (" — " + " | ".join(linie[:4])[:600]) if linie else ""), linie[:20])
    zle = [k for k, v in wynik["punkty"].items() if v["ok"] is False]
    log("KONIEC:", "wszystko OK" if not zle else "błędy: %s" % zle)
    return 0 if not zle else 1


if __name__ == "__main__":
    sys.exit(main())
