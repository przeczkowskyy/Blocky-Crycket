#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Okna gry na telefonie (Device Simulator Studio) — zrzut i geometria każdego głównego okna (wyniki POZA repo).

    python -B tools/studio/ui_okna_telefon.py <folder wyników poza repo> [--urzadzenie samsung_galaxy_a06]
                                              [--studio <id>] [--tylko Equipment,Pets] [--bez-telefonu]
                                              [--czekaj 1.6] [--pety] [--okienka] [--karty] [--wybor] [--min-napis 11]

--min-napis N (Karol 19.12, zadanie: czytelne napisy na telefonie): próg małego napisu w px ekranu (domyślnie 11);
przy każdym małym napisie w wyniki.json jest też krój pisma („f”: LuckiestGuy, FredokaOne …).

--wybor (Karol 19.12, zadanie: wybór klasy i rasy na telefonie): na ekranie wyboru pomiar każdej klasy i każdej rasy
(strzałka w prawo z klawiatury między pomiarami — premie ras mają różne długości, Półbóg ma opis zamiast premii); potem
powrót na pierwszą klasę i rasę (Półboga, rasy premium, nie da się wybrać). Z --tylko ClassSelect tylko ten ekran.

--okienka (Karol 18.12, zadanie: okienka nad oknami na telefonie): zamiast głównych okien — okienka nad nimi: bęben
i karta wyniku wykucia, tabela „?”, menu ARMOR (kuźnia), ODDS, SPELLS, bęben i karta zaklęcia (enchanter), wynik
otwarcia sakwy (jedna i x5) i karta klejnotu (biżuteria), koło ulepszania w trakcie i na końcu (trafienie, pudło z AUTO).
Okienka otwierają zdarzenia OknoMiejsca (kuznia_szanse, kuznia_armor, enchanter_odds, enchanter_spells,
bizuteria_otworz_N, bizuteria_karta) albo wprost moduły klienta (OknaLosowania.beben / karta, KoloOcen.pokaz) z danymi
próbnymi. Mierzy się tylko to, co powstało po otwarciu (znacznik _UiPrzed na wszystkim, co było wcześniej) w podanych
warstwach (np. OknoKuzni/Scena). Biżuteria: gracz próby stoi przy magu i dostaje Rybki (jak swiat/bizuteria/testy).

--karty (Paweł 22.12: „outliny … nawet na takie karty podpowiedzi”): karta przedmiotu nad ekwipunkiem i Indexem, karta
umiejętności i karta heksa nad drzewkiem; na koniec bez_obrysu.json — jasne ramki (Frame) od 120 × 40 px projektu bez
ciemnego obrysu, we wszystkich oknach (także zamkniętych).

--pety (Karol 18.12, zadanie: Pety na telefonie): przed oknami gracz próby dostaje pety z obu jajek (haczyk „kup”
pakietu swiat/pety_proba z wymuszonym losem, Złoto w atrybucie jak w próbie petów) i zakłada najlepsze — okno Pets
mierzy się wtedy z kafelkami (nazwa, liczba kopii, Rybki/s), kartą peta i premią drużyny. Tylko w próbie (świeży gracz).

Karol 18.12.2026 (zadanie: okna na telefonie). Wzór: swiat/poradnik/testy/proba_telefon.py — telefon przez
StudioDeviceSimulatorService (LandscapeLeft) w Edit, Play przez tools/studio_mcp.py (znacznik próby: świeży gracz bez
prawdziwego zapisu; poradnik w próbie nie rusza, bo PoradnikWProbie zostaje puste — a gdyby jego ScreenGui jednak był,
próba chowa go lokalnie u klienta). Na symulowanym telefonie kliknięcia z narzędzi Studio nie trafiają w ekran,
więc próba NIE klika: okna otwiera zdarzeniami gry (ReplicatedStorage.HUDButtonPressed / OknoMiejsca), a zamyka tym
samym zdarzeniem (przełącznik) albo — gdy okno nie ma przełącznika — wyłącza je wprost.

Dla każdego okna: zrzut (screen_capture) i pomiar widocznych GuiObject tego, co się otworzyło (ScreenGui włączony
przez zdarzenie albo jego nowo widoczne dzieci), względem pełnego ekranu i bezpiecznego obszaru urządzenia:
  (a) elementy z treścią (napis, przycisk) wystające poza ekran albo pod wycięcie (ozdoby liczone osobno),
  (b) napisy o efektywnej wysokości linii < 11 px (TextBounds z UIScale przodków; TextScaled z zawijaniem
      → liczba linii z GetTextBoundsAsync),
  (c) przyciski (GuiButton) mniejsze niż 32 px w którejś osi,
  (d) przycisk zamknięcia (CloseButton, LeaveButton, Back …) na ekranie i niezasłonięty (GetGuiObjectsAtPosition).
Na początku także ekran wyboru klasy i HUD. Wynik: <folder>/lista.txt, wyniki.json, zrzuty *.jpg (nazwy kont
maskowane — nigdy nie commitować). Po Stop symulator telefonu wyłączony. --bez-telefonu: ten sam pomiar na ekranie
Studio (porównanie z komputerem).
"""
import io
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools"),
           os.path.join(REPO, "swiat", "poradnik", "testy")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

MIN_TXT, MIN_BTN = 11, 32
H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '

# (nazwa w liście, jak otworzyć, jak zamknąć: None = wyłączyć wprost, zakres pomiaru: None = to, co się otworzyło)
PLAN = [
    ("Equipment", ("hud", "Equipment"), ("hud", "Equipment"), None),
    ("SkillTree", ("hud", "Skills"), ("hud", "Skills"), None),
    ("SkillTree_SKILLS", ("hud", "SkillsTab"), ("hud", "Skills"), None),
    ("Index", ("hud", "Index"), ("hud", "Index"), None),
    # Karol 18.12 (zadanie: Index na telefonie): zakładka ITEMS (HUD „IndexItems” otwiera Index wprost na niej)
    ("Index_ITEMS", ("hud", "IndexItems"), ("hud", "Index"), None),
    ("Pets", ("hud", "Pets"), ("hud", "Pets"), None),
    ("SklepRobux", ("hud", "Shop"), ("hud", "Shop"), None),
    ("Kuznia", ("hud", "Forge"), ("hud", "Forge"), None),
    # Karol 18.12 (zadanie: Kuźnia na telefonie): strona UPGRADE kuźni (OknoMiejsca „ulepszanie_kuzni”)
    ("Kuznia_UPGRADE", ("miejsce", "ulepszanie_kuzni"), ("hud", "Forge"), None),
    # ("Kowal", …) — 19.12.2026 (D-304): stare okno kowala usunięte z gry
    ("Enchanter", ("hud", "Enchanter"), ("hud", "Enchanter"), None),
    ("Bizuteria", ("miejsce", "bizuteria"), ("hud", "Enchanter"), None),
    ("UlepszanieBizuterii", ("miejsce", "ulepszanie_bizuterii"), ("hud", "Enchanter"), None),
    ("Questy_szuflada", ("hud", "Quests"), ("questy", "zamknij"), [{"g": "HUD", "d": ["QuestDrawer"]}]),
    ("TablicaQuestow", ("miejsce", "tablica"), None, None),
    # Karol 18.12 (zadanie: Tablica questów na telefonie): karta GOALS (OknoMiejsca „tablica_cele”)
    ("TablicaQuestow_GOALS", ("miejsce", "tablica_cele"), None, None),
    # Karol 22.12: SklepZbrojowni usunięty z planu — zbrojownia zniknęła z miasteczka, gracz nie ma jak otworzyć tego okna
    ("MistrzGier", ("miejsce", "mistrz_gier"), None, None),
    ("Teleport", ("hud", "Teleport"), None, None),
    # Karol 22.12 (zadanie: przegląd gry na telefonie): okno opcji z 20.12 (dźwięk, auto-sprzedaż)
    ("Opcje", ("hud", "Options"), ("hud", "Options"), None),
    # 26.12.2026 (agent Pawła, D-354): nagrody dzienne; „Daily” otwiera, każdy inny przycisk HUD zamyka
    ("NagrodyDzienne", ("hud", "Daily"), ("hud", "Daily"), None),
]
POMIJANE = ("_UiProba", "Poradnik", "Freecam", "BubbleChat", "TouchGui")

KARTA_HEKSA = r'''
local D = require(game:GetService("ReplicatedStorage").Shared.SkillTreeData)
local wybor
for id, n in pairs(D.Nodes) do
	if n.tab == "Class" and n.depth == 1 and not n.hidden and not n.soon and n.stat then -- CLASS otwiera się pierwsza
		if not wybor or id < wybor then wybor = id end
	end
end
local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("SkillTree")
if g and wybor then g:SetAttribute("ProbaPodglad", wybor) end
return tostring(wybor)
'''

OTWORZ = {
    "hud": 'game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("%s") return "ok"',
    "miejsce": 'game:GetService("ReplicatedStorage"):WaitForChild("OknoMiejsca"):Fire("%s") return "ok"',
    "questy": ('local q = game:GetService("ReplicatedStorage"):FindFirstChild("QuestyPanel") '
               'if q then q:Invoke("%s") end return "ok"'),
}

# migawka: które ScreenGui są włączone i które ich bezpośrednie dzieci widać na ekranie
STAN = H + r'''
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local vp = workspace.CurrentCamera.ViewportSize
local w = {}
for _, g in pg:GetChildren() do
	if g:IsA("LayerCollector") and string.sub(g.Name, 1, 8) ~= "_UiProba" then
		local d = {}
		for _, c in g:GetChildren() do
			if c:IsA("GuiObject") and c.Visible and not (c:IsA("CanvasGroup") and c.GroupTransparency > 0.97) then
				local a, s = c.AbsolutePosition, c.AbsoluteSize
				if s.X > 1 and s.Y > 1 and a.X + s.X > 2 and a.Y + s.Y > -40 and a.X < vp.X - 2 and a.Y < vp.Y - 2 then
					table.insert(d, c.Name)
				end
			end
		end
		w[g.Name] = { e = g.Enabled, d = d }
	end
end
return H:JSONEncode({ g = w, kam = workspace.CurrentCamera.CameraType.Name })
'''

# pomiar: __SPEC__ = [{ g = nazwa ScreenGui, d = { dzieci } | nil }]
POMIAR = H + r'''
local GS = game:GetService("GuiService")
local TS = game:GetService("TextService")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local SPEC = H:JSONDecode([==[__SPEC__]==])
local MIN_TXT, MIN_BTN = __MINTXT__, __MINBTN__
local tymczasowe = {}
local function ref(nazwa, insets, ignoruj)
	local g = Instance.new("ScreenGui")
	g.Name = nazwa
	g.ResetOnSpawn = false
	g.IgnoreGuiInset = ignoruj
	pcall(function() g.ScreenInsets = insets end)
	g.DisplayOrder = -1000
	local f = Instance.new("Frame")
	f.Name = "F"
	f.Size = UDim2.fromScale(1, 1)
	f.BackgroundTransparency = 1
	f.Active = false
	f.Parent = g
	g.Parent = pg
	table.insert(tymczasowe, g)
	return f
end
local fPelny = ref("_UiProbaPelny", Enum.ScreenInsets.None, true)
local fBezp = ref("_UiProbaBezp", Enum.ScreenInsets.DeviceSafeInsets, true)
local fCore = ref("_UiProbaCore", Enum.ScreenInsets.CoreUISafeInsets, false)
local fKal = ref("_UiProbaKal", Enum.ScreenInsets.None, true)
local us = Instance.new("UIScale") us.Scale = 0.5 us.Parent = fKal
local kl = Instance.new("TextLabel")
kl.Size = UDim2.fromOffset(400, 200) kl.TextSize = 40 kl.Text = "Ag" kl.BackgroundTransparency = 1 kl.TextTransparency = 1
kl.Parent = fKal
-- Karol 18.12 (zadanie: SKILLS na telefonie): kalibracja względna — próg „< 30” nie działał (40 px pod UIScale 0,5 daje
-- dokładnie 30), więc wysokości napisów wychodziły zaniżone ok. 3 razy; porównanie z tym samym napisem bez UIScale
local kl2 = Instance.new("TextLabel")
kl2.Size = UDim2.fromOffset(400, 200) kl2.TextSize = 40 kl2.Text = "Ag" kl2.BackgroundTransparency = 1 kl2.TextTransparency = 1
kl2.Parent = fPelny
local t0 = os.clock()
repeat task.wait(0.1) until (kl.TextBounds.Y > 0 and kl2.TextBounds.Y > 0) or os.clock() - t0 > 2
task.wait(0.2)
local KAL = { kl.TextBounds.Y, kl2.TextBounds.Y }
local tbZeSkala = kl.TextBounds.Y < 0.75 * kl2.TextBounds.Y -- czy TextBounds już zawiera UIScale
local E0, ES = fPelny.AbsolutePosition, fPelny.AbsoluteSize
local W, Hh = ES.X, ES.Y
local B0, BS = fBezp.AbsolutePosition, fBezp.AbsoluteSize
local C0, CS = fCore.AbsolutePosition, fCore.AbsoluteSize
local inset = GS:GetGuiInset()
local function rel(x0, y0, x1, y1)
	return { math.floor(x0 - E0.X + 0.5), math.floor(y0 - E0.Y + 0.5), math.floor(x1 - x0 + 0.5), math.floor(y1 - y0 + 0.5) }
end
local function widoczny(o)
	local p = o
	while p and not p:IsA("LayerCollector") do
		if p:IsA("GuiObject") and not p.Visible then return false end
		if p:IsA("CanvasGroup") and p.GroupTransparency > 0.97 then return false end
		p = p.Parent
	end
	return p ~= nil and p.Enabled
end
local function skala(o)
	local s, p = 1, o
	while p and not p:IsA("LayerCollector") do
		for _, c in p:GetChildren() do
			if c:IsA("UIScale") then s *= c.Scale end
		end
		p = p.Parent
	end
	return s
end
local function klip(o)
	local a, s = o.AbsolutePosition, o.AbsoluteSize
	local x0, y0, x1, y1 = a.X, a.Y, a.X + s.X, a.Y + s.Y
	local p = o.Parent
	while p and p:IsA("GuiObject") do
		if p.ClipsDescendants or p:IsA("ScrollingFrame") or p:IsA("CanvasGroup") then
			local pa, ps = p.AbsolutePosition, p.AbsoluteSize
			x0, y0 = math.max(x0, pa.X), math.max(y0, pa.Y)
			x1, y1 = math.min(x1, pa.X + ps.X), math.min(y1, pa.Y + ps.Y)
		end
		p = p.Parent
	end
	if x1 - x0 < 1 or y1 - y0 < 1 then return nil end
	return x0, y0, x1, y1
end
local function sciezka(o)
	local t, p = {}, o
	while p and not p:IsA("LayerCollector") do
		table.insert(t, 1, p.Name)
		p = p.Parent
	end
	if #t > 4 then t = { t[1], "…", t[#t - 2], t[#t - 1], t[#t] } end
	return (p and p.Name or "?") .. "/" .. table.concat(t, "/")
end
local function tekst(o)
	local ok, t = pcall(function() return o.ContentText end)
	return ok and t or o.Text
end
local function rodzaj(o)
	if (o:IsA("TextLabel") or o:IsA("TextButton") or o:IsA("TextBox")) and tekst(o) ~= "" and o.TextTransparency < 0.95 then
		return "tekst"
	end
	if o:IsA("GuiButton") then return "przycisk" end
	if (o:IsA("ImageLabel") or o:IsA("ImageButton")) and o.Image ~= "" and o.ImageTransparency < 0.95 then return "obraz" end
	if o:IsA("ViewportFrame") then return "obraz" end
	if o.BackgroundTransparency < 0.95 then return "tlo" end
	return nil
end
local r100, szer100, budzet = {}, {}, 500
local function granice(t, font)
	local p = Instance.new("GetTextBoundsParams")
	p.Text = t
	p.Font = font
	p.Size = 100
	p.Width = 1e6
	return TS:GetTextBoundsAsync(p)
end
local function wys100(font)
	local k = tostring(font.Family) .. tostring(font.Weight) .. tostring(font.Style)
	if r100[k] == nil then
		local ok, v = pcall(granice, "Ag", font)
		r100[k] = ok and v.Y or 115
	end
	return r100[k]
end
local function szer(linia, font)
	local k = tostring(font.Family) .. tostring(font.Weight) .. "|" .. linia
	if szer100[k] == nil then
		if budzet <= 0 then return nil end
		budzet -= 1
		local ok, v = pcall(granice, linia, font)
		szer100[k] = ok and v.X or false
	end
	return szer100[k] or nil
end
-- efektywna wysokość jednej linii napisu w px ekranu (+ liczba linii)
local function wysLinii(o)
	local s = skala(o)
	local tby = o.TextBounds.Y
	local loc = if tbZeSkala then tby / math.max(s, 0.01) else tby
	local linie = string.split(tekst(o), "\n")
	local L = #linie
	if o.TextWrapped and o.AbsoluteSize.X > 0 then
		local boxW = o.AbsoluteSize.X / math.max(s, 0.01)
		local r = wys100(o.FontFace) / 100
		local w = {}
		for i, l in linie do w[i] = szer(l, o.FontFace) end
		for proba = #linie, #linie + 12 do
			local f = loc / (proba * r)
			local potrzeba = 0
			for i in linie do
				potrzeba += if w[i] then math.max(1, math.ceil(w[i] * f / 100 / boxW - 0.03)) else 1
			end
			if potrzeba <= proba then
				L = proba
				break
			end
		end
	end
	return loc / math.max(1, L) * s, L
end
local ZAMK = { "^Close", "Close$", "^Leave", "^Back$", "^BackButton", "^Zamknij", "^X$", "^Exit" }
local function czyZamkniecie(o)
	if not o:IsA("GuiButton") then return false end
	for _, w in ZAMK do
		if string.find(o.Name, w) then return true end
	end
	local t = (o:IsA("TextButton") and o.Text) or ""
	return t == "X" or t == "✕" or t == "×"
end
local function naWierzchu(b)
	local a, s = b.AbsolutePosition, b.AbsoluteSize
	local cx, cy = a.X + s.X / 2, a.Y + s.Y / 2
	for _, dy in { 0, inset.Y } do
		local lista = pg:GetGuiObjectsAtPosition(cx, cy + dy)
		local jest = false
		for _, o in lista do
			if o == b or o:IsDescendantOf(b) then jest = true break end
		end
		if jest then
			for _, o in lista do
				if o == b or o:IsDescendantOf(b) then return true, nil end
				if (o:IsA("GuiButton") or o.Active) and not b:IsDescendantOf(o) and string.sub(o:GetFullName(), 1, 1) ~= "_" then
					return false, sciezka(o)
				end
			end
		end
	end
	return false, "punkt środka nie trafia w przycisk"
end

local wynik = {
	ekran = { math.floor(W), math.floor(Hh) },
	bezp = rel(B0.X, B0.Y, B0.X + BS.X, B0.Y + BS.Y),
	core = rel(C0.X, C0.Y, C0.X + CS.X, C0.Y + CS.Y),
	inset = { math.floor(inset.X), math.floor(inset.Y) },
	vp = { math.floor(workspace.CurrentCamera.ViewportSize.X), math.floor(workspace.CurrentCamera.ViewportSize.Y) },
	tbZeSkala = tbZeSkala, kal = KAL, okna = {}, poza = {}, wyciecie = {}, male = {}, guziki = {}, zamkniecie = {}, uciete = {},
	ozdoby_poza = 0, calkiem_poza = 0, obiekty = 0, odcisk = {},
}
local obiekty = {}
for _, sp in SPEC do
	local g = if sp.g then pg:FindFirstChild(sp.g) else nil
	if sp.nowe then
		-- Karol 18.12 (zadanie: okienka na telefonie): tylko to, co powstało po znaczniku _UiPrzed, w podanych warstwach
		local CS = game:GetService("CollectionService")
		local ile = 0
		for _, sc in sp.pod or {} do
			local o = pg
			for _, n in string.split(sc, "/") do
				o = o and o:FindFirstChild(n)
			end
			if o then
				for _, d in o:GetDescendants() do
					if d:IsA("GuiObject") and not CS:HasTag(d, "_UiPrzed") then
						table.insert(obiekty, d)
						ile += 1
					end
				end
			end
		end
		if ile > 0 then
			table.insert(wynik.okna, "nowe w " .. table.concat(sp.pod or {}, ","))
		end
	elseif g and g:IsA("LayerCollector") and g.Enabled then
		table.insert(wynik.okna, sp.g .. (if sp.d then "/" .. table.concat(sp.d, ",") else ""))
		local korzenie = {}
		if sp.d then
			for _, n in sp.d do
				for _, c in g:GetChildren() do
					if c.Name == n then table.insert(korzenie, c) end
				end
			end
		else
			korzenie = g:GetChildren()
		end
		for _, k in korzenie do
			if k:IsA("GuiObject") then table.insert(obiekty, k) end
			for _, d in k:GetDescendants() do
				if d:IsA("GuiObject") then table.insert(obiekty, d) end
			end
		end
	end
end
local bx0, by0, bx1, by1 = math.huge, math.huge, -math.huge, -math.huge
local maleT, guzT = {}, {}
local bezpInny = math.abs(BS.X - W) > 2 or math.abs(BS.Y - Hh) > 2
for _, o in obiekty do
	if widoczny(o) then
		local x0, y0, x1, y1 = klip(o)
		local rz = rodzaj(o)
		if x0 and rz then
			wynik.obiekty += 1
			-- Karol 18.12 (zadanie: okienka na telefonie): odcisk geometrii (porównanie komputera przed i po zmianach)
			if #wynik.odcisk < 800 then
				table.insert(wynik.odcisk, string.format("%s|%s|%d|%d|%d|%d|%d", o.Name, o.ClassName, math.floor(x0 + 0.5), math.floor(y0 + 0.5),
					math.floor(x1 - x0 + 0.5), math.floor(y1 - y0 + 0.5), if rz == "tekst" then math.floor(o.TextBounds.Y + 0.5) else 0))
			end
			local tlo = (x1 - x0) >= 0.9 * W and (y1 - y0) >= 0.9 * Hh
			local wazny = rz == "tekst" or rz == "przycisk"
			if not tlo then
				local sx0, sy0, sx1, sy1 = E0.X, E0.Y, E0.X + W, E0.Y + Hh
				local m = math.max(sx0 - x0, sy0 - y0, x1 - sx1, y1 - sy1, 0)
				if x1 <= sx0 or x0 >= sx1 or y1 <= sy0 or y0 >= sy1 then
					wynik.calkiem_poza += 1
				else
					bx0, by0 = math.min(bx0, math.max(x0, sx0)), math.min(by0, math.max(y0, sy0))
					bx1, by1 = math.max(bx1, math.min(x1, sx1)), math.max(by1, math.min(y1, sy1))
					if m > 2 then
						if wazny then
							table.insert(wynik.poza, { p = sciezka(o), k = rz, r = rel(x0, y0, x1, y1), o = math.floor(m), t = if rz == "tekst" then string.sub(tekst(o), 1, 30) else nil })
						else
							wynik.ozdoby_poza += 1
						end
					elseif wazny and bezpInny then
						local mb = math.max(B0.X - x0, B0.Y - y0, x1 - (B0.X + BS.X), y1 - (B0.Y + BS.Y), 0)
						if mb > 2 then
							table.insert(wynik.wyciecie, { p = sciezka(o), r = rel(x0, y0, x1, y1), o = math.floor(mb) })
						end
					end
				end
			end
			if rz == "tekst" then
				local h, L = wysLinii(o)
				if h < MIN_TXT then
					local t = string.sub(tekst(o), 1, 30)
					local k = t .. "|" .. o.Name
					if not maleT[k] or maleT[k].h > h then
						-- Karol 19.12 (zadanie: czytelne napisy na telefonie): krój pisma małego napisu (Luckiest / Fredoka …)
						local okR, ff = pcall(function() return o.FontFace.Family end)
						local kroj = if okR and ff then (string.match(tostring(ff), "families/(%w+)") or tostring(ff)) else "?"
						maleT[k] = { t = t, h = math.floor(h * 10 + 0.5) / 10, l = L, p = sciezka(o), f = kroj }
					end
				end
				local okF, fits = pcall(function() return o.TextFits end)
				if okF and fits == false and #wynik.uciete < 20 then
					table.insert(wynik.uciete, { t = string.sub(tekst(o), 1, 30), p = sciezka(o) })
				end
			end
			if o:IsA("GuiButton") then
				local okI, inter = pcall(function() return o.Interactable end)
				local s = o.AbsoluteSize
				if (not okI or inter ~= false) and math.min(s.X, s.Y) < MIN_BTN and math.min(s.X, s.Y) > 2 then
					local k = o.Name .. "|" .. math.floor(s.X) .. "x" .. math.floor(s.Y)
					if guzT[k] then
						guzT[k].n += 1
					else
						guzT[k] = { p = sciezka(o), s = { math.floor(s.X + 0.5), math.floor(s.Y + 0.5) }, n = 1 }
					end
				end
			end
		end
		if czyZamkniecie(o) then
			local a, s = o.AbsolutePosition, o.AbsoluteSize
			local naEkranie = a.X >= E0.X - 1 and a.Y >= E0.Y - 1 and a.X + s.X <= E0.X + W + 1 and a.Y + s.Y <= E0.Y + Hh + 1
			local wBezp = a.X >= B0.X - 1 and a.Y >= B0.Y - 1 and a.X + s.X <= B0.X + BS.X + 1 and a.Y + s.Y <= B0.Y + BS.Y + 1
			local wierzch, co = naWierzchu(o)
			table.insert(wynik.zamkniecie, { p = sciezka(o), r = rel(a.X, a.Y, a.X + s.X, a.Y + s.Y), ekran = naEkranie,
				bezp = wBezp, wierzch = wierzch, co = co, rozmiar_ok = math.min(s.X, s.Y) >= MIN_BTN })
		end
	end
end
if bx0 < math.huge then wynik.ramka = rel(bx0, by0, bx1, by1) end
table.sort(wynik.poza, function(a, b) return a.o > b.o end)
while #wynik.poza > 14 do table.remove(wynik.poza) end
while #wynik.wyciecie > 10 do table.remove(wynik.wyciecie) end
for _, v in maleT do table.insert(wynik.male, v) end
table.sort(wynik.male, function(a, b) return a.h < b.h end)
wynik.male_n = #wynik.male
wynik.male_kroje = {} -- Karol 19.12 (zadanie: czytelne napisy na telefonie): ile małych napisów w każdym kroju
for _, v in wynik.male do wynik.male_kroje[v.f or "?"] = (wynik.male_kroje[v.f or "?"] or 0) + 1 end
while #wynik.male > 16 do table.remove(wynik.male) end
for _, v in guzT do table.insert(wynik.guziki, v) end
table.sort(wynik.guziki, function(a, b) return math.min(a.s[1], a.s[2]) < math.min(b.s[1], b.s[2]) end)
wynik.guziki_n = #wynik.guziki
while #wynik.guziki > 14 do table.remove(wynik.guziki) end
for _, g in tymczasowe do g:Destroy() end
return H:JSONEncode(wynik)
'''

# Karol 18.12 (zadanie: Pety na telefonie): pety dla gracza próby — Złoto, zakupy z wymuszonym losem, zwolnienie blokady
PETY_SERWER = GR + r'''
local k = workspace:FindFirstChild("PetyProba")
local s = k and k:FindFirstChild("Sygnaly") and k.Sygnaly:FindFirstChild("SterowanieSerwera")
if not s then return "brak PetyProba/Sygnaly/SterowanieSerwera" end
gracz:SetAttribute("Gold", 1000000)
local straznik = gracz:GetAttribute("PokonalStraznikaBagna")
gracz:SetAttribute("PokonalStraznikaBagna", true) -- jajko Bagna (jak w próbie petów)
local n = 0
for _, jajko in { "jajko_lesne", "jajko_bagienne" } do
	for _, r in { 0.1, 0.6, 0.8, 0.9, 0.995, 0.1 } do
		pcall(function() s:Invoke("zwolnij", gracz) end)
		local ok = pcall(function() s:Invoke("kup", gracz, jajko, r) end)
		if ok then n += 1 end
		task.wait(0.3)
	end
end
pcall(function() s:Invoke("zwolnij", gracz) end)
gracz:SetAttribute("PokonalStraznikaBagna", straznik)
return "zakupy: " .. n
'''
PETY_KLIENT = ('local ok, w = pcall(function() return game:GetService("ReplicatedStorage"):WaitForChild("OknoPetow", 10)'
               ':InvokeServer("najlepsze") end) '
               'return if ok and type(w) == "table" and w.pety then "pety: " .. #w.pety else "najlepsze: " .. tostring(w)')

CHOWAJ_PORADNIK = ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("Poradnik") '
                   'if g and g.Enabled then g.Enabled = false return "schowany" end return g and "wyłączony" or "brak"')

WYMUS_ZAMKNIECIE = H + r'''
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local SPEC = H:JSONDecode([==[__SPEC__]==])
local z = {}
for _, sp in SPEC do
	local g = pg:FindFirstChild(sp.g)
	if g then
		if sp.d then
			for _, c in g:GetChildren() do
				if table.find(sp.d, c.Name) and c:IsA("GuiObject") then c.Visible = false table.insert(z, sp.g .. "/" .. c.Name) end
			end
		elseif g:IsA("LayerCollector") then
			g.Enabled = false
			table.insert(z, sp.g)
		end
	end
end
local hud = pg:FindFirstChild("HUD")
if hud and __HUD__ and not hud.Enabled then hud.Enabled = true table.insert(z, "HUD włączony") end
local kam = workspace.CurrentCamera
if kam.CameraType ~= Enum.CameraType.Custom then kam.CameraType = Enum.CameraType.Custom table.insert(z, "kamera Custom") end
local ch = game:GetService("Players").LocalPlayer.Character
local hum = ch and ch:FindFirstChildOfClass("Humanoid")
if hum then kam.CameraSubject = hum end
return H:JSONEncode(z)
'''


# Karol 18.12 (zadanie: okienka nad oknami na telefonie): znacznik tego, co już jest na ekranie, i zamykanie nowego
OZNACZ = r'''
local CS = game:GetService("CollectionService")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local n = 0
for _, d in pg:GetDescendants() do
	CS:AddTag(d, "_UiPrzed")
	n += 1
end
return n
'''
ZAMKNIJ_NOWE = H + r'''
local CS = game:GetService("CollectionService")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local POD = H:JSONDecode([==[__POD__]==])
local z = {}
for _, sc in POD do
	local o = pg
	for _, n in string.split(sc, "/") do
		o = o and o:FindFirstChild(n)
	end
	if o and not CS:HasTag(o, "_UiPrzed") and o:IsA("LayerCollector") then
		o:Destroy()
		table.insert(z, sc)
	elseif o then
		for _, d in o:GetDescendants() do
			if d.Parent and not CS:HasTag(d, "_UiPrzed") and CS:HasTag(d.Parent, "_UiPrzed") then
				table.insert(z, d.Name)
				d:Destroy()
			end
		end
	end
end
return H:JSONEncode(z)
'''
KL = r'''
local P = game:GetService("Players").LocalPlayer
local pg = P.PlayerGui
local RS = game:GetService("ReplicatedStorage")
local cl = P.PlayerScripts:WaitForChild("Client")
local function mod(n) return require(cl:WaitForChild(n)) end
local Dane = require(RS.Shared.KuzniaDane)
local Kit = require(RS.Shared.CandyKit)
local function scena(okno) return pg:WaitForChild(okno):FindFirstChild("Scena") end
local function schowaj(okno)
	for _, c in pg:WaitForChild(okno):GetChildren() do
		if c:IsA("GuiObject") and c.Name ~= "Scena" and c.Visible then
			c.Visible = false
			c:SetAttribute("_ProbaSchowane", true)
		end
	end
end
local function pokaz(okno)
	for _, c in pg:WaitForChild(okno):GetChildren() do
		if c:GetAttribute("_ProbaSchowane") then
			c.Visible = true
			c:SetAttribute("_ProbaSchowane", nil)
		end
	end
end
'''
# bęben w scence (OknaLosowania.beben, opcje.scenka): kuźnia — rzadkości z ikonami, enchanter — zaklęcia
BEBEN_KUZNI = r'''
schowaj("OknoKuzni")
local L = mod("OknaLosowania")
local KZ = Kit.Kuznia
local pula, szanse = {}, {}
for _, rz in ipairs(Dane.RzadkosciKuzni) do
	table.insert(pula, { id = rz.id, tekst = rz.nazwa, kolor = rz.kolor, ikona = KZ.Rzadkosc and KZ.Rzadkosc[string.lower(rz.id)] or nil })
	szanse[rz.id] = 0.2
end
local pola, wynik = L.polaBebna(pula, szanse, "Legendary", 26)
L.beben(scena("OknoKuzni"), nil, pola, wynik, function() end, { scenka = true })
return "ok"
'''
BEBEN_MAGA = r'''
schowaj("OknoEnchantera")
local L = mod("OknaLosowania")
local pula, szanse = {}, {}
for _, z in ipairs(Dane.Zaklecia) do
	for _, rz in { "Common", "Rare", "Epic", "Legendary" } do
		local rr = Dane.RzadkoscPoId[rz]
		local id = z.id .. "|" .. rz
		table.insert(pula, { id = id, tekst = z.nazwa, kolor = rr.kolor, ikona = L.Icons[z.ikona] })
		szanse[id] = 0.05
	end
end
local naj = pula[1].id
for _, p in pula do
	if #p.tekst > #string.split(naj, "|")[1] then
		naj = p.id
	end
end
local pola, wynik = L.polaBebna(pula, szanse, naj, 26)
L.beben(scena("OknoEnchantera"), nil, pola, wynik, function() end, { scenka = true })
return "ok"
'''
# karta wyniku wykucia: wiersze jak w OknoKuzniClient (plakietka oceny, skrót, liczba, ikonka), najdłuższa nazwa
KARTA_KUZNI = r'''
schowaj("OknoKuzni")
local L = mod("OknaLosowania")
local Rama = mod("CandyRama")
local KZ = Kit.Kuznia
local function wiersz(ocena, skrot, liczba)
	return { zbuduj = function(row, h)
		local px = math.floor(h * 0.8)
		local z = row.ZIndex + 1
		local u = Instance.new("UIListLayout")
		u.FillDirection = Enum.FillDirection.Horizontal
		u.HorizontalAlignment = Enum.HorizontalAlignment.Center
		u.VerticalAlignment = Enum.VerticalAlignment.Center
		u.Padding = UDim.new(0, math.floor(px * 0.22))
		u.SortOrder = Enum.SortOrder.LayoutOrder
		u.Parent = row
		local pl = KZ.Ocena and KZ.Ocena[ocena or ""]
		if pl then
			local hp = px * 1.15
			local i = Instance.new("ImageLabel")
			i.BackgroundTransparency = 1 i.Image = pl[1] i.ScaleType = Enum.ScaleType.Fit i.LayoutOrder = 1
			i.Size = UDim2.fromOffset(math.floor(hp * pl[2] / pl[3]), math.floor(hp)) i.ZIndex = z i.Parent = row
		end
		local function tekst(t, kolor, font, obrys, nr)
			Rama.napis(row, t, { FontFace = font, TextScaled = false, TextSize = px, AutomaticSize = Enum.AutomaticSize.X,
				Size = UDim2.fromOffset(0, px * 1.2), TextColor3 = kolor, LayoutOrder = nr, ZIndex = z }, px, obrys)
		end
		tekst(skrot, Rama.GRANAT, Rama.FREDOKA, 0, 2)
		tekst(liczba, Color3.new(1, 1, 1), Rama.LG, math.max(1.5, px * 0.08), 3)
	end }
end
local rz = Dane.RzadkoscPoId.Legendary
local linie = { wiersz("S", "DMG", "1.25K-1.52K"), wiersz("A", "STR", "348"), wiersz("B", "CON", "212"), wiersz("C", "DEX", "96"),
	wiersz("SS", "LUCK", "41") }
L.karta(scena("OknoKuzni"), nil, { ikona = KZ.Rzadkosc and KZ.Rzadkosc.legendary or "", nazwa = "OBSIDIAN GREATSWORD", podtytul = rz.nazwa,
	kolor = rz.kolor, rzadkosc = rz.id, linie = linie, nowy = true })
return "ok"
'''
KARTA_MAGA = r'''
schowaj("OknoEnchantera")
local L = mod("OknaLosowania")
local z = Dane.Zaklecia[1]
for _, x in ipairs(Dane.Zaklecia) do
	if #Dane.opisZaklecia(x, 3) > #Dane.opisZaklecia(z, 3) then
		z = x
	end
end
local rr = Dane.RzadkoscPoId.Epic
L.karta(scena("OknoEnchantera"), nil, { ikona = L.Icons[z.ikona], nazwa = z.nazwa .. " III", podtytul = rr.nazwa .. "  -  TIER III",
	kolor = rr.kolor, rzadkosc = rr.id, linie = { Dane.opisZaklecia(z, 3) }, nowy = true })
return "ok"
'''
# koło ulepszania (KoloOcen.pokaz) na warstwie kuźni: trafienie F → C ręcznie, pudło w AUTO (STOP, numer próby)
KOLO = r'''
local K = mod("KoloOcen")
local L = mod("OknaLosowania")
local pudlo = __PUDLO__
local przebieg = { { z = "F", na = "D", szansa = 0.88, los = 0.2, trafiona = true },
	{ z = "D", na = "C", szansa = 0.76, los = if pudlo then 0.9 else 0.3, trafiona = not pudlo } }
local d = { przebieg = przebieg, cel = "C", obecna = "F", sukces = not pudlo, nazwa = "STR", skrot = "STR",
	kolor = Color3.fromHex("FF7A5C"), teraz = 120, potem = 144, wartosci = { F = 120, D = 132, C = 144 }, kosztRolki = 15,
	ikony = { KuzniaPoswiata = L.Icons.KuzniaPoswiata, KuzniaRozblysk = L.Icons.KuzniaRozblysk, Rybka = Kit.Menu.Rybka },
	auto = if pudlo then { proba = 3, stop = function() end } else nil }
task.spawn(K.pokaz, scena("OknoKuzni"), d)
return "ok"
'''
# biżuteria: gracz próby przy magu i Rybki (jak swiat/bizuteria/testy/proba_play.py „przygotuj”)
BIZU_SERWER = GR + r'''
local B = workspace:FindFirstChild("Bizuteria")
if not B then return "brak Workspace/Bizuteria" end
local M = require(B.Moduly.DaneBizuterii).mag
local k = workspace:FindFirstChild(M.kontener)
local gr = k and k:FindFirstChild(M.grupa)
local i = gr and gr:FindFirstChild("_Interakcja")
local c = i and i:FindFirstChild(M.czesc)
local p = if c then c.Position else Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
gracz.Character:PivotTo(CFrame.new(p + Vector3.new(0, 3, 4)))
local SGs = workspace.StanGracza.Sygnaly.SterowanieSerwera
local n = SGs:Invoke("nagroda", gracz, { zloto = 20000 }, "Questy")
task.wait(0.5)
return "przy magu, Rybki: " .. tostring(gracz:GetAttribute("Gold"))
'''
JEST_OK = 'local s = scena("%s") return tostring(s ~= nil and s:FindFirstChild("Ok", true) ~= nil)'
JEST_TEKST = ('local s = scena("%s") if not s then return "false" end for _, d in s:GetDescendants() do '
              'if d:IsA("TextLabel") and d.Text == "%s" then return "true" end end return "false"')
BRAK_KOLA = 'local s = scena("OknoKuzni") return tostring(s == nil or s:FindFirstChild("KoloOcen") == nil)'
MIEJSCE = 'RS:WaitForChild("OknoMiejsca"):Fire("%s") return "ok"'

# nazwa, okno (otwórz), zamknij okno, kod serwera, kod okienka (KL), pomiary [(warunek KL | None, s, przyrostek)], warstwy, po
OKIENKA = [
    dict(n="Kuznia_szanse", okno=("miejsce", "kuznia"), zam=("hud", "Forge"), kod=MIEJSCE % "kuznia_szanse",
         pomiary=[(None, 2.2, "")], pod=["OknoKuzni/Scena"]),
    dict(n="Kuznia_armor", okno=("miejsce", "kuznia"), zam=("hud", "Forge"), kod=MIEJSCE % "kuznia_armor",
         pomiary=[(None, 1.8, "")], pod=["MenuKolowe"]),
    dict(n="Kuznia_beben", okno=("miejsce", "kuznia"), zam=("hud", "Forge"), kod=BEBEN_KUZNI,
         pomiary=[(None, 1.3, "")], pod=["OknoKuzni/Scena"], po='pokaz("OknoKuzni") return "ok"'),
    dict(n="Kuznia_karta", okno=("miejsce", "kuznia"), zam=("hud", "Forge"), kod=KARTA_KUZNI,
         pomiary=[(None, 1.4, "")], pod=["OknoKuzni/Scena"], po='pokaz("OknoKuzni") return "ok"'),
    dict(n="Enchanter_odds", okno=("miejsce", "enchanter"), zam=("hud", "Enchanter"), kod=MIEJSCE % "enchanter_odds",
         pomiary=[(None, 1.6, "")], pod=["OknoEnchantera/Scena"]),
    dict(n="Enchanter_spells", okno=("miejsce", "enchanter"), zam=("hud", "Enchanter"), kod=MIEJSCE % "enchanter_spells",
         pomiary=[(None, 1.6, "")], pod=["OknoEnchantera/Scena"]),
    dict(n="Enchanter_beben", okno=("miejsce", "enchanter"), zam=("hud", "Enchanter"), kod=BEBEN_MAGA,
         pomiary=[(None, 1.3, "")], pod=["OknoEnchantera/Scena"], po='pokaz("OknoEnchantera") return "ok"'),
    dict(n="Enchanter_karta", okno=("miejsce", "enchanter"), zam=("hud", "Enchanter"), kod=KARTA_MAGA,
         pomiary=[(None, 1.4, "")], pod=["OknoEnchantera/Scena"], po='pokaz("OknoEnchantera") return "ok"'),
    dict(n="Bizuteria_sakwa1", okno=("miejsce", "bizuteria"), zam=("hud", "Enchanter"), serwer=BIZU_SERWER,
         kod=MIEJSCE % "bizuteria_otworz_1", pomiary=[(JEST_OK % "OknoEnchantera", 25, "")], pod=["OknoEnchantera/Scena"],
         po=MIEJSCE % "proba_odblokuj"),
    dict(n="Bizuteria_sakwa5", okno=("miejsce", "bizuteria"), zam=("hud", "Enchanter"), serwer=BIZU_SERWER,
         kod=MIEJSCE % "bizuteria_otworz_5", pomiary=[(JEST_OK % "OknoEnchantera", 25, "")], pod=["OknoEnchantera/Scena"],
         po=MIEJSCE % "proba_odblokuj", zwloka=1.6),
    dict(n="Bizuteria_karta", okno=("miejsce", "bizuteria"), zam=("hud", "Enchanter"), kod=MIEJSCE % "bizuteria_karta",
         pomiary=[(None, 2.0, "")], pod=["OknoEnchantera/Scena"]),
    dict(n="Kolo_trafienie", okno=("miejsce", "ulepszanie_kuzni"), zam=("hud", "Forge"), kod=KOLO.replace("__PUDLO__", "false"),
         pomiary=[(None, 1.6, "_w_trakcie"), (JEST_TEKST % ("OknoKuzni", "GRADE C!"), 20, "_wynik")], pod=["OknoKuzni/Scena"],
         koniec=BRAK_KOLA),
    dict(n="Kolo_pudlo_auto", okno=("miejsce", "ulepszanie_kuzni"), zam=("hud", "Forge"), kod=KOLO.replace("__PUDLO__", "true"),
         pomiary=[(None, 1.6, "_w_trakcie"), (JEST_TEKST % ("OknoKuzni", "ITEM KEEPS"), 20, "_wynik")], pod=["OknoKuzni/Scena"],
         koniec=BRAK_KOLA),
]


# --karty: karta podpowiedzi nad otwartym oknem (moduł PodpowiedzPrzedmiotu z danymi próbnymi; heks — zdarzenie okna)
KARTA_PRZEDMIOTU = r'''
local I = require(RS.Shared.IndeksPrzedmioty)
local naj = nil
for _, p in ipairs(I.przedmioty) do
	if p.slot == "Chest" and (naj == nil or #p.nazwa > #naj.nazwa) then naj = p end
end
mod("PodpowiedzPrzedmiotu").pokaz(naj.id, { ulepszenie = 3 })
return naj.nazwa
'''
KARTA_SKILLA = r'''
mod("PodpowiedzPrzedmiotu").pokazUmiejetnosc({ nazwa = "FROST BOLT", rodzaj = "ACTIVE", mana = 100,
	opis = { "Hits one enemy for 136% of your attack as magic damage.", "Slows the enemy for 2 turns." } })
return "ok"
'''
KARTA_STATU = r'''
mod("PodpowiedzPrzedmiotu").pokazUmiejetnosc({ nazwa = "DEXTERITY", rodzaj = "STAT", rich = true, opis = {
	"Chance to dodge an attack: <font weight=\"heavy\" color=\"#2C84E2\" size=\"20\">38%</font>",
	"Archer damage from every point of dexterity: <font weight=\"heavy\" color=\"#D63C32\" size=\"20\">+1.25K DMG</font>" } })
return "ok"
'''
ZMIANY = r'''
local p = pg:WaitForChild("Opcje").Holder.Panel
for _, c in p:GetChildren() do
	if c:IsA("Frame") and c:FindFirstChild("List") == nil and c.Name == "Settings" then c.Visible = false end
end
p.Changelog.Visible = true
return "ok"
'''
SCHOWAJ_KARTE = 'mod("PodpowiedzPrzedmiotu").schowaj() return "ok"'
KARTY = [
    dict(n="Karta_ekwipunek", okno=("hud", "Equipment"), zam=("hud", "Equipment"), kod=KARTA_PRZEDMIOTU,
         pomiary=[(None, 0.8, "")], pod=["PodpowiedzPrzedmiotu"], spec=[{"g": "PodpowiedzPrzedmiotu"}], po=SCHOWAJ_KARTE),
    dict(n="Karta_statystyki", okno=("hud", "Equipment"), zam=("hud", "Equipment"), kod=KARTA_STATU,
         pomiary=[(None, 0.8, "")], pod=["PodpowiedzPrzedmiotu"], spec=[{"g": "PodpowiedzPrzedmiotu"}], po=SCHOWAJ_KARTE),
    dict(n="Zmiany", okno=("hud", "Options"), zam=("hud", "Options"), kod=ZMIANY,
         pomiary=[(None, 0.8, "")], pod=["Opcje"], spec=[{"g": "Opcje"}]),
    dict(n="Karta_index", okno=("hud", "Index"), zam=("hud", "Index"), kod=KARTA_PRZEDMIOTU,
         pomiary=[(None, 0.8, "")], pod=["PodpowiedzPrzedmiotu"], spec=[{"g": "PodpowiedzPrzedmiotu"}], po=SCHOWAJ_KARTE),
    dict(n="Karta_skilla", okno=("hud", "SkillsTab"), zam=("hud", "Skills"), kod=KARTA_SKILLA,
         pomiary=[(None, 0.8, "")], pod=["PodpowiedzPrzedmiotu"], spec=[{"g": "PodpowiedzPrzedmiotu"}], po=SCHOWAJ_KARTE),
    dict(n="Karta_heksa", okno=("hud", "Skills"), zam=("hud", "Skills"), kod=KARTA_HEKSA,
         pomiary=[(None, 0.8, "")], pod=["SkillTree"], spec=[{"g": "SkillTree"}], po='pg.SkillTree:SetAttribute("ProbaPodglad", nil) return "ok"'),
]
BEZ_OBRYSU = H + r'''
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local function jas(c) return 0.3 * c.R + 0.59 * c.G + 0.11 * c.B end
local w = {}
for _, g in pg:GetChildren() do
	if g:IsA("ScreenGui") then
		for _, o in g:GetDescendants() do
			if o:GetAttribute("ObrysPanelu") == "pominiety" then
				table.insert(w, { p = o:GetFullName():gsub("^.-PlayerGui%.", ""), r = {}, tlo = "", obrys = "pominiety: układ w środku" })
			end
			if o:IsA("Frame") and o.BackgroundTransparency < 0.4 and jas(o.BackgroundColor3) > 0.62 then
				local k, p = 1, o
				while p and p ~= g do
					local u = p:FindFirstChildOfClass("UIScale")
					if u then k *= math.max(u.Scale, 0.001) end
					p = p.Parent
				end
				local s = o.AbsoluteSize / k
				local ciemny, jasny = false, ""
				for _, c in o:GetChildren() do
					if c:IsA("UIStroke") and c.Enabled and c.Transparency < 0.6 then
						if jas(c.Color) < 0.45 then ciemny = true else jasny = c.Color:ToHex() end
					end
				end
				if s.X >= 120 and s.Y >= 40 and not ciemny then
					local sc, q = o.Name, o.Parent
					while q and q ~= pg do sc = q.Name .. "/" .. sc q = q.Parent end
					table.insert(w, { p = sc, r = { math.floor(s.X), math.floor(s.Y) }, tlo = o.BackgroundColor3:ToHex(), obrys = jasny })
				end
			end
		end
	end
end
return H:JSONEncode(w)
'''


def roznica(przed, po, pomijane=POMIJANE):
    """Co się otworzyło: ScreenGui nowo włączone (całe) albo nowo widoczne dzieci włączonych."""
    spec = []
    for n, st in (po.get("g") or {}).items():
        if any(n.startswith(x) for x in pomijane):
            continue
        p = (przed.get("g") or {}).get(n)
        if st.get("e") and (not p or not p.get("e")):
            spec.append({"g": n})
        elif st.get("e") and p and p.get("e"):
            nowe = sorted(set(st.get("d") or []) - set(p.get("d") or []))
            if nowe:
                spec.append({"g": n, "d": nowe})
    return spec


def zamkniete(spec, po):
    g = po.get("g") or {}
    for sp in spec:
        st = g.get(sp["g"])
        if not st:
            continue
        if "d" not in sp:
            if st.get("e"):
                return False
        elif st.get("e") and set(sp["d"]) & set(st.get("d") or []):
            return False
    return True


def ocen(geo):
    """→ (lista uwag poważnych, lista informacji)."""
    uw, inf = [], []
    if not isinstance(geo, dict) or "ekran" not in geo:
        return ["brak pomiaru %s" % str(geo)[:200]], []
    if not geo.get("okna"):
        return ["nic się nie otworzyło"], []
    poza = geo.get("poza") or []
    if poza:
        uw.append("poza ekranem %d: %s" % (len(poza), ", ".join(
            "%s%s o %d px" % (x["p"], (" „%s”" % x["t"]) if x.get("t") else "", x["o"]) for x in poza[:6])))
    wyc = geo.get("wyciecie") or []
    if wyc:
        uw.append("pod wycięciem %d: %s" % (len(wyc), ", ".join("%s o %d px" % (x["p"], x["o"]) for x in wyc[:4])))
    male = geo.get("male") or []
    if male:
        uw.append("małe napisy (<%d px) %d: %s" % (MIN_TXT, geo.get("male_n", len(male)), ", ".join(
            "„%s” %.1f px%s%s" % (x["t"], x["h"], (" (%d l.)" % x["l"]) if x.get("l", 1) > 1 else "",
                                 (" " + x["f"][:4]) if x.get("f") else "") for x in male[:8])))
    guz = geo.get("guziki") or []
    if guz:
        uw.append("małe przyciski (<%d px) %d: %s" % (MIN_BTN, geo.get("guziki_n", len(guz)), ", ".join(
            "%s %d×%d%s" % (x["p"], x["s"][0], x["s"][1], (" ×%d" % x["n"]) if x.get("n", 1) > 1 else "") for x in guz[:6])))
    zam = geo.get("zamkniecie") or []
    if not zam:
        inf.append("brak rozpoznanego przycisku zamknięcia")
    else:
        dobre = [z for z in zam if z.get("ekran") and z.get("wierzch")]
        if not dobre:
            uw.append("zamknięcie nieosiągalne: " + "; ".join(
                "%s %s%s%s" % (z["p"], z["r"], "" if z.get("ekran") else " poza ekranem",
                               "" if z.get("wierzch") else " zasłonięte (%s)" % z.get("co")) for z in zam[:3]))
        else:
            z = dobre[0]
            inf.append("zamknięcie %s %d×%d%s" % (z["p"].split("/")[-1], z["r"][2], z["r"][3],
                                                  "" if z.get("bezp") else " (poza bezpiecznym obszarem)"))
    if geo.get("ozdoby_poza"):
        inf.append("ozdoby poza ekranem: %d" % geo["ozdoby_poza"])
    if geo.get("uciete"):
        inf.append("TextFits=false: %d (%s)" % (len(geo["uciete"]), ", ".join("„%s”" % x["t"] for x in geo["uciete"][:4])))
    if geo.get("odcisk"):  # Karol 18.12 (zadanie: okienka na telefonie): skrót geometrii do porównania przed/po
        import hashlib
        inf.append("odcisk %s (%d)" % (hashlib.md5("\n".join(sorted(geo["odcisk"])).encode("utf-8")).hexdigest()[:8],
                                        len(geo["odcisk"])))
    r = geo.get("ramka")
    if r:
        W, Hh = geo["ekran"]
        inf.append("okno zajmuje x %d–%d, y %d–%d (%d%%×%d%% ekranu)" % (
            r[0], r[0] + r[2], r[1], r[1] + r[3], round(100 * r[2] / max(W, 1)), round(100 * r[3] / max(Hh, 1))))
    return uw, inf


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    urz = argv[argv.index("--urzadzenie") + 1] if "--urzadzenie" in argv else "samsung_galaxy_a06"
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    tylko = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else None
    # Karol 19.12 (zadanie: czytelne napisy na telefonie): wyższy próg małego napisu, np. --min-napis 14
    global MIN_TXT
    if "--min-napis" in argv:
        MIN_TXT = int(argv[argv.index("--min-napis") + 1])
    telefon = "--bez-telefonu" not in argv
    czekaj_okno = float(argv[argv.index("--czekaj") + 1]) if "--czekaj" in argv else 1.6
    plan = [x for x in PLAN if not tylko or x[0] in tylko]
    okienka = "--okienka" in argv  # Karol 18.12 (zadanie: okienka nad oknami na telefonie)
    plan_ok = [x for x in OKIENKA if not tylko or x["n"] in tylko] if okienka else []
    if "--karty" in argv:  # Paweł 22.12: karty podpowiedzi nad oknami
        okienka, plan_ok = True, [x for x in KARTY if not tylko or x["n"] in tylko]
    if okienka:
        plan = []
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    import proba_play as PP  # noqa: E402  (KOD: wybór klasy, ukrycie listy graczy)
    KOD = PP.KOD

    WYN, LISTA, maski = {}, [], []

    def log(*a):
        print(time.strftime("%H:%M:%S"), *a, flush=True)

    def maskuj(t):
        t = json.dumps(t, ensure_ascii=False) if not isinstance(t, str) else t
        for m in maski:
            if m and len(m) > 2:
                t = t.replace(m, "<konto>")
        return t

    def zapisz(k, v):
        WYN[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            f.write(maskuj(WYN))

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", maskuj(opis)))
        log("%s %s — %s" % (kod, LISTA[-1][1], LISTA[-1][2]))
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("Okna na telefonie (%s), %s\n" % (urz if telefon else "ekran Studio", time.strftime("%Y-%m-%d %H:%M")))
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=150)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip()

        def js(kod, dm):
            t = luau(kod, dm)
            try:
                v = json.loads(t)
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {"surowe": t[:300]}

        def czekaj(f, limit, krok=0.4):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = f()
                    if w:
                        return w
                except StudioError:
                    pass
                time.sleep(krok)
            return None

        def zrzut(nazwa):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=90)
                if r["is_error"] or not r.get("images"):
                    return None
                cel = os.path.join(wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=88)
                return cel
            except Exception as e:  # noqa: BLE001
                log("zrzut %s: %s" % (nazwa, e))
                return None

        def pomiar(spec):
            kod = POMIAR.replace("__SPEC__", json.dumps(spec, ensure_ascii=False)) \
                        .replace("__MINTXT__", str(MIN_TXT)).replace("__MINBTN__", str(MIN_BTN))
            return js(kod, "Client")

        def stan():
            return js(STAN, "Client")

        def sprawdz(kod, nazwa, opis, spec):
            geo = pomiar(spec)
            plik = zrzut(nazwa)
            uw, inf = ocen(geo)
            zapisz(nazwa, {"opis": opis, "spec": spec, "geometria": geo, "zrzut": plik and os.path.basename(plik)})
            ekr = geo.get("ekran") if isinstance(geo, dict) else None
            punkt(kod, not uw, "%s: %s; okna %s; ekran %s, bezp. %s%s%s" % (
                nazwa, opis, geo.get("okna") if isinstance(geo, dict) else "?", ekr,
                geo.get("bezp") if isinstance(geo, dict) else "?",
                ("; UWAGI: " + " | ".join(uw)) if uw else "", ("; info: " + " | ".join(inf)) if inf else ""))
            return geo

        stan_studio = call("get_studio_state")["text"]
        if "Current Studio Mode: Edit" not in stan_studio:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        if telefon:
            log("telefon:", luau(('local svc = game:GetService("StudioDeviceSimulatorService") svc:SetDeviceAsync("%s") task.wait(0.3) '
                                  'svc:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) '
                                  'return tostring(svc:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)') % urz, "Edit"))
        log("poradnik w próbie:", luau('local P = workspace:FindFirstChild("Poradnik") '
                                       'return tostring(P and P:GetAttribute("PoradnikWProbie"))', "Edit"))
        log("Play:", call("start_stop_play", {"is_start": True})["text"][:80])
        try:
            czekaj(lambda: "true" == luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client"), 60)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                          luau('return game:GetService("Players"):GetPlayers()[1].DisplayName', "Server").strip('"'),
                          luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
            nr = 1
            # ekran wyboru klasy (pierwsze, co widzi nowy gracz)
            w = czekaj(lambda: (lambda v: v if v.get("ekran") or v.get("klasa") else None)(js(KOD["wybor_stan"], "Client")), 40, 0.5)
            wybor = "--wybor" in argv  # Karol 19.12 (zadanie: wybór klasy i rasy na telefonie): każda klasa i rasa

            def klawisz(k):
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": k}]})

            if w and w.get("ekran") and (not tylko or "ClassSelect" in tylko) and "--karty" not in argv:
                time.sleep(1.5)
                sprawdz("O%02d" % nr, "o%02d_ClassSelect_klasa" % nr, "wybór klasy", [{"g": "ClassSelect"}])
                nr += 1
                if wybor:  # 3 klasy: dwie kolejne, potem trzecia strzałka wraca na pierwszą
                    for i in (2, 3):
                        klawisz("Right")
                        time.sleep(1.0)
                        sprawdz("O%02d" % nr, "o%02d_ClassSelect_klasa%d" % (nr, i), "wybór klasy (%d.)" % i, [{"g": "ClassSelect"}])
                        nr += 1
                    klawisz("Right")
                    time.sleep(0.8)
                klawisz("Return")
                time.sleep(1.8)
                w = js(KOD["wybor_stan"], "Client")
                if w.get("ekran"):
                    sprawdz("O%02d" % nr, "o%02d_ClassSelect_rasa" % nr, "wybór rasy", [{"g": "ClassSelect"}])
                    nr += 1
                    if wybor:  # 7 ras: sześć kolejnych (ostatni Półbóg), siódma strzałka wraca na pierwszą
                        for i in range(2, 8):
                            klawisz("Right")
                            time.sleep(1.0)
                            sprawdz("O%02d" % nr, "o%02d_ClassSelect_rasa%d" % (nr, i), "wybór rasy (%d.)" % i, [{"g": "ClassSelect"}])
                            nr += 1
                        klawisz("Right")
                        time.sleep(0.8)
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                luau(KOD["wybor"], "Client")
                time.sleep(1.0)
                luau(KOD["zamknij_wybor"], "Client")
            luau(KOD["ukryj"], "Client")
            czekaj(lambda: "true" == luau('local h = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("HUD") '
                                          'return tostring(h ~= nil and h.Enabled)', "Client"), 30)
            time.sleep(2.0)
            log("poradnik u klienta:", luau(CHOWAJ_PORADNIK, "Client"))
            if telefon:
                # Karol 19.12 (zadanie: czytelne napisy na telefonie): HUD rozpoznaje telefon po dotyku, a symulator
                # Studio zgłasza klawiaturę — atrybut HUD „TelefonProba” włącza ten sam układ co na prawdziwym telefonie
                log("HUD telefon:", luau('local h = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("HUD") '
                                         'if h then h:SetAttribute("TelefonProba", true) end return tostring(h ~= nil)',
                                         "Client"))
                time.sleep(0.5)
            if "--pety" in argv:  # Karol 18.12 (zadanie: Pety na telefonie)
                log("pety:", luau(PETY_SERWER, "Server"), "·", luau(PETY_KLIENT, "Client"))
                time.sleep(1.0)
            if (not tylko or "HUD" in tylko) and not okienka:
                sprawdz("O%02d" % nr, "o%02d_HUD" % nr, "HUD po wyborze klasy", [{"g": "HUD"}])
                nr += 1
            # Karol 18.12 (zadanie: okienka nad oknami na telefonie): okienka losowania, szans i kart
            for o in plan_ok:
                luau(CHOWAJ_PORADNIK, "Client")
                if o.get("serwer"):
                    log("%s serwer:" % o["n"], luau(o["serwer"], "Server"))
                luau(OTWORZ[o["okno"][0]] % o["okno"][1], "Client")
                time.sleep(o.get("zwloka", 1.8))
                log("%s znacznik:" % o["n"], luau(OZNACZ, "Client"))
                log("%s otwórz:" % o["n"], luau(KL + o["kod"], "Client")[:120])
                spec = o.get("spec") or [{"nowe": True, "pod": o["pod"]}]
                for war, limit, suf in o["pomiary"]:
                    if war:
                        if not czekaj(lambda: "true" == luau(KL + war, "Client"), limit, 0.3):
                            log("%s: warunek pomiaru nie spełniony w %d s" % (o["n"], limit))
                    else:
                        time.sleep(limit)
                    sprawdz("O%02d" % nr, "o%02d_%s%s" % (nr, o["n"], suf), "okienko %s%s" % (o["n"], suf), spec)
                    nr += 1
                if o.get("koniec"):
                    czekaj(lambda: "true" == luau(KL + o["koniec"], "Client"), 20, 0.5)
                log("%s zamknięte:" % o["n"], luau(ZAMKNIJ_NOWE.replace("__POD__", json.dumps(o["pod"])), "Client")[:160])
                if o.get("po"):
                    luau(KL + o["po"], "Client")
                    time.sleep(0.6)
                luau(OTWORZ[o["zam"][0]] % o["zam"][1], "Client")
                time.sleep(1.2)
            if "--karty" in argv:
                bez = js(BEZ_OBRYSU, "Client")
                zapisz("bez_obrysu", bez)
                with open(os.path.join(wyj, "bez_obrysu.json"), "w", encoding="utf-8") as f:
                    f.write(maskuj(bez))
                log("jasne ramki bez ciemnego obrysu: %s" % (len(bez) if isinstance(bez, list) else bez))
            for nazwa, otw, zam, zakres in plan:
                luau(CHOWAJ_PORADNIK, "Client")
                przed = stan()
                hud_przed = ((przed.get("g") or {}).get("HUD") or {}).get("e")
                luau(OTWORZ[otw[0]] % otw[1], "Client")
                time.sleep(czekaj_okno)
                spec = zakres or roznica(przed, stan())
                if not spec:
                    time.sleep(2.0)
                    spec = roznica(przed, stan())
                opis = "%s %s" % otw
                if not spec:
                    zrzut("o%02d_%s" % (nr, nazwa))
                    punkt("O%02d" % nr, False, "%s: %s — nic się nie otworzyło" % (nazwa, opis))
                    nr += 1
                    continue
                sprawdz("O%02d" % nr, "o%02d_%s" % (nr, nazwa), opis, spec)
                nr += 1
                if nazwa == "SkillTree" and telefon:
                    # Karol 19.12 (zadanie: karta heksa na telefonie): karta pierwszego widocznego heksa statystyk
                    # (haczyk okna „ProbaPodglad” = id heksa — to samo, co stuknięcie palcem)
                    log("karta heksa:", luau(KARTA_HEKSA, "Client"))
                    time.sleep(1.0)
                    sprawdz("O%02d" % nr, "o%02d_%s_karta" % (nr, nazwa), "karta heksa po stuknięciu", spec)
                    nr += 1
                    luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("SkillTree") '
                         'if g then g:SetAttribute("ProbaPodglad", "") end return "ok"', "Client")
                # zamykanie: tym samym zdarzeniem (przełącznik), inaczej wprost
                if zam:
                    luau(OTWORZ[zam[0]] % zam[1], "Client")
                    time.sleep(1.2)
                po = stan()
                if not zam or not zamkniete(spec, po):
                    log("zamknięcie wprost:", js(WYMUS_ZAMKNIECIE.replace("__SPEC__", json.dumps(spec, ensure_ascii=False))
                                                 .replace("__HUD__", "true" if hud_przed else "false"), "Client"))
                    time.sleep(0.8)
                else:
                    js(WYMUS_ZAMKNIECIE.replace("__SPEC__", "[]").replace("__HUD__", "true" if hud_przed else "false"), "Client")
                    time.sleep(0.4)
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:80])
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
            if telefon:
                try:
                    luau('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "ok"', "Edit")
                except Exception as e:  # noqa: BLE001
                    log("sprzątanie:", e)
    bledy = [x for x in LISTA if x[1] != "OK"]
    log("WYNIK: %d/%d OK — %s" % (len(LISTA) - len(bledy), len(LISTA), os.path.join(wyj, "lista.txt")))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
