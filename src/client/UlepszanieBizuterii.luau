--[[
	UlepszanieBizuterii — zakładka UPGRADE w oknie maga: ulepszanie ocen statystyk biżuterii (pierścienie, naszyjniki,
	talizmany) na kole F–SSS. Karol 16.12.2026 wieczór (D-292): „W upgraderze powinno też dać się upgradować pierścienie
	i ich statystyki. Ale to u maga powinien być ten upgrader — takie samo UI może być jak u kowala.”

	Strona jest TĄ SAMĄ stroną co UPGRADE u kowala (moduł OknoUlepszania: YOUR ITEMS, podest, „1. Pick a stat”, oś ocen,
	UPGRADE z ceną, AUTO, koło KoloOcen) — tutaj z dostawcą danych biżuterii zamiast kuźni. Wynik losuje serwer
	biżuterii (swiat/bizuteria, ReplicatedStorage/Bizuteria: „ulepszenie” → plany, „ulepsz” → przebieg rolek; te same
	liczby koła co kuźnia), „ulepsz” działa tylko przy magu. Statystyki biżuterii idą do walki bez mnożnika sprzętu,
	więc strona pokazuje liczby wprost (ctx.bezMnoznika).

	M.zbuduj(ctx) → { strona, pokaz = fn (wczytuje i dopiero potem pokazuje — bez migania), ukryj = fn, odswiez = fn }
	ctx = { panel, P = fn(x, y) → UDim2 (punkt makiety w panelu okna), scena, L, Dane, say, zajete = fn(bool?) → bool,
	        widoczna = fn() → bool }
]]
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Ikony = require(Shared:WaitForChild("IkonyBizuterii")) :: any
local okBizEq, BizEqM = pcall(function()
	return require(script.Parent:WaitForChild("BizuteriaEkwipunek", 5)) :: any
end)
local BizEq: any = if okBizEq and type(BizEqM) == "table" then BizEqM else nil
local okPodp, PodpM = pcall(function()
	return require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu", 5)) :: any
end)
local Podp: any = if okPodp and type(PodpM) == "table" then PodpM else nil

local M = {}

-- skróty statystyk biżuterii ↔ id statystyk okna (ikony i skróty jak w podpowiedzi przedmiotu)
local NA_OKNO: { [string]: string } = { STR = "Strength", CON = "Constitution", INT = "Intelligence", DEX = "Dexterity",
	LUCK = "Luck", ARM = "pancerz" }
local Z_OKNA: { [string]: string } = {}
for k, v in pairs(NA_OKNO) do
	Z_OKNA[v] = k
end
local RZ_OKNA = { common = "Common", rare = "Rare", epic = "Epic", legendary = "Legendary", unique = "Unique" }
local KOLEJ_RZ = { common = 1, rare = 2, epic = 3, legendary = 4, unique = 5 }

-- odstęp między zapytaniami (serwer biżuterii przyjmuje jedno na 0,3 s; strona JEWELRY woła ten sam RemoteFunction)
local ostatnie = 0
local function wolaj(...): any
	local rf = RS:FindFirstChild("Bizuteria")
	if not (rf and rf:IsA("RemoteFunction")) then
		return { ok = false, powod = "nieczynna", tekst = "The mage is busy right now. Try again soon." }
	end
	local function raz(...): any
		local odstep = os.clock() - ostatnie
		if odstep < 0.33 then
			task.wait(0.33 - odstep)
		end
		ostatnie = os.clock()
		local ok, w = pcall((rf :: RemoteFunction).InvokeServer, rf, ...)
		if not ok or type(w) ~= "table" then
			return { ok = false, powod = "blad", tekst = "The mage did not answer. Try again." }
		end
		return w
	end
	local w = raz(...)
	if w.ok == false and (w.powod == "za_szybko" or w.powod == "zajety") then -- jedno ponowienie
		task.wait(0.35)
		w = raz(...)
	end
	return w
end

-- sztuka z widoku serwera → przedmiot okna (uid, nazwa, rzadkość jak w kuźni, ikona)
local function przedmiotOkna(e: any): any
	return { uid = e.uid, id = e.id, nazwa = e.nazwa, rzadkosc = RZ_OKNA[e.rzadkosc] or "Common", ikona = Ikony.Przedmioty[e.id],
		plus = e.plus, zalozony = e.zalozony }
end

local function planOkna(w: any): any
	if w.przedmiot then
		w.przedmiot = przedmiotOkna(w.przedmiot)
	end
	for _, s in ipairs(w.statystyki or {}) do
		s.id = NA_OKNO[s.id] or s.id
	end
	return w
end

local dostawca = {}
function dostawca.stan(): any
	local w = wolaj("stan")
	if not w.ok then
		return { ok = false, tekst = w.tekst, przedmioty = {} }
	end
	-- ta sama prawda w EQ (zakładka JEWELRY): odświeżone oceny po ulepszeniu
	if BizEq and BizEq.zeStanu then
		pcall(BizEq.zeStanu, w)
	end
	local lista = {}
	for _, e in ipairs(w.egzemplarze or {}) do
		table.insert(lista, e)
	end
	table.sort(lista, function(a, b)
		local ra, rb = KOLEJ_RZ[a.rzadkosc] or 0, KOLEJ_RZ[b.rzadkosc] or 0
		if ra ~= rb then
			return ra < rb -- od Common do Unique (Paweł 23.12.2026)
		end
		return tostring(a.nazwa) < tostring(b.nazwa)
	end)
	local przedmioty = {}
	for _, e in ipairs(lista) do
		table.insert(przedmioty, przedmiotOkna(e))
	end
	return { ok = true, przedmioty = przedmioty, rybki = w.rybki }
end
function dostawca.ulepszenie(uid: string): any
	local w = wolaj("ulepszenie", uid)
	return if w.ok then planOkna(w) else w
end
function dostawca.ulepsz(uid: string, statystyka: string, ocena: string): any
	local w = wolaj("ulepsz", uid, Z_OKNA[statystyka] or statystyka, ocena)
	if w.ok and w.przedmiot then
		w.przedmiot = przedmiotOkna(w.przedmiot)
	end
	return w
end

function M.zbuduj(ctx: any): any
	local L, P = ctx.L, ctx.P
	local X0, Y0 = 188, 226
	local strona = L.new("Frame", { Name = "StronaUlepszaniaBizuterii", BackgroundTransparency = 1, Position = P(X0, Y0),
		Size = UDim2.fromOffset(1544, 716), Visible = false, ZIndex = 3 }, ctx.panel)
	local function Q(x: number, y: number): UDim2
		return UDim2.fromOffset(x - X0, y - Y0)
	end
	local Ulepszanie = require(script.Parent:WaitForChild("OknoUlepszania")).zbuduj({
		strona = strona, Q = Q, scena = ctx.scena, L = L, Dane = ctx.Dane,
		dostawca = function()
			return dostawca
		end,
		ekwipunek = nil, podpowiedz = Podp, say = ctx.say, zajete = ctx.zajete, widoczna = ctx.widoczna,
		bezMnoznika = true, pusto = "Open a Jewel Pouch first",
	})
	return {
		strona = strona,
		-- najpierw dane, potem widok: strona pojawia się już wypełniona (D-292: bez migania przy zmianie zakładki)
		pokaz = function()
			Ulepszanie.odswiez()
			strona.Visible = true
		end,
		ukryj = function()
			strona.Visible = false
		end,
		odswiez = Ulepszanie.odswiez,
		-- Karol 18.12 (zadanie: Biżuteria na telefonie): układ telefonu strony (OknoUlepszania.uklad), woła okno maga przy otwarciu
		uklad = function(tel: boolean)
			Ulepszanie.uklad(tel)
		end,
	}
end

return M
