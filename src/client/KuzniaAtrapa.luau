--[[
	KuzniaAtrapa — ATRAPA dostawcy danych kuźni i enchantera (Paweł 1.12.2026), żeby okna dało się obejrzeć i przeklikać,
	zanim powstanie serwer Karola (pytanie 145). Działa tylko u klienta, w pamięci: NICZEGO nie zapisuje, nie daje
	prawdziwych przedmiotów i nie zabiera prawdziwego łupu. Kształt wywołań jest taki jak w propozycji styku
	(B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md) — okna podmienią ten moduł na zdalne
	funkcje serwera bez przebudowy.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Dane = require(Shared:WaitForChild("KuzniaDane"))
local Katalog = require(Shared:WaitForChild("IndeksPrzedmioty"))
local IkonyPrzedmiotow = require(Shared:WaitForChild("IkonyPrzedmiotow"))

local player = Players.LocalPlayer
local rng = Random.new()
local A = {}

local KOLEJNOSC = {}
for _, r in ipairs(Dane.Rzadkosci) do
	table.insert(KOLEJNOSC, r.id)
end
local STATY = { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck", "Armor" }

-- stan w pamięci: przykładowy łup, odkryte przedmioty (id → najlepsza rzadkość) i wykute egzemplarze
local skladniki = { sluz = 28, kiel = 16, kosc = 14, grzyb = 12, skrzydlo = 9, jedwab = 8, serce = 5, luska = 3 }
local odkryte: { [string]: string } = {}
local egzemplarze: { any } = {}

local function klasa(): string?
	local c = player:GetAttribute("Class")
	return if type(c) == "string" and c ~= "" then c else nil
end

local function dlaKlasy(p): boolean
	local k = klasa()
	if not k or type(p.klasy) ~= "table" then
		return true
	end
	return table.find(p.klasy, k) ~= nil
end

-- przedmioty katalogu danego rodzaju (dla klasy gracza), bez części ukrytych w sklepie (np. nogawice)
local function przedmiotyRodzaju(rodzaj: string): { any }
	local r = Dane.RodzajPoId[rodzaj]
	local w = {}
	for _, p in ipairs(Katalog.przedmioty) do
		if r and r.sloty[p.slot] and p.sprzedawany ~= false and dlaKlasy(p) then
			table.insert(w, p)
		end
	end
	return w
end

function A.stan()
	local katalog = {}
	for _, r in ipairs(Dane.Rodzaje) do
		for _, p in ipairs(przedmiotyRodzaju(r.id)) do
			table.insert(katalog, { id = p.id, nazwa = p.nazwa, rodzaj = r.id, ikona = IkonyPrzedmiotow[p.id], odkryty = odkryte[p.id] ~= nil,
				rzadkosc = odkryte[p.id] })
		end
	end
	local lup = {}
	for _, s in ipairs(Dane.Skladniki) do
		table.insert(lup, { id = s.id, nazwa = s.nazwa, ikona = s.ikona, ile = skladniki[s.id] or 0, szczescie = s.szczescie })
	end
	return { ok = true, katalog = katalog, skladniki = lup, przedmioty = egzemplarze }
end

function A.szanse(_rodzaj: string, wsad: { [string]: number })
	local szczescie, sztuk = Dane.szczescieWsadu(wsad)
	return { ok = true, szczescie = szczescie, sztuk = sztuk, szanse = Dane.szanse(szczescie) }
end

function A.wykuj(rodzaj: string, wsad: { [string]: number })
	local szczescie, sztuk = Dane.szczescieWsadu(wsad)
	if sztuk < Dane.MIN or sztuk > Dane.MAX then
		return { ok = false, tekst = "Add " .. Dane.MIN .. " to " .. Dane.MAX .. " ingredients" }
	end
	for id, ile in pairs(wsad) do
		if (skladniki[id] or 0) < ile then
			return { ok = false, tekst = "Not enough ingredients" }
		end
	end
	local pula = przedmiotyRodzaju(rodzaj)
	if #pula == 0 then
		return { ok = false, tekst = "Nothing to forge here yet" }
	end
	for id, ile in pairs(wsad) do
		skladniki[id] -= ile
	end
	local szanse = Dane.szanse(szczescie)
	local rz = Dane.losuj(szanse, KOLEJNOSC, rng)
	local stopien = Dane.StopienRzadkosci[rz]
	local p = pula[rng:NextInteger(1, #pula)]
	-- losowe statystyki egzemplarza (D-186, D-194): 1–3 statystyki, wartości rosną z rzadkością
	local ile = math.min(3, 1 + math.floor(stopien / 2) + (rng:NextNumber() < 0.4 and 1 or 0))
	local wolne = table.clone(STATY)
	local staty = {}
	for _ = 1, ile do
		local nazwa = table.remove(wolne, rng:NextInteger(1, #wolne))
		table.insert(staty, { nazwa = nazwa, wartosc = rng:NextInteger(4, 10) * stopien + rng:NextInteger(0, 6) })
	end
	local nowy = odkryte[p.id] == nil
	if nowy or Dane.StopienRzadkosci[odkryte[p.id]] < stopien then
		odkryte[p.id] = rz
	end
	local egz = { id = p.id, nazwa = p.nazwa, rodzaj = rodzaj, rzadkosc = rz, statystyki = staty, ikona = IkonyPrzedmiotow[p.id], zaklecie = nil }
	table.insert(egzemplarze, 1, egz)
	return { ok = true, przedmiot = egz, szanse = szanse, szczescie = szczescie, nowy = nowy }
end

-- szczęście przy zaklinaniu: statystyka Luck gracza razem z premią z drzewka (atrybuty ST_Luck, ST_AllStats)
function A.szczescieGracza(): number
	local l = player:GetAttribute("Luck")
	local luck = if typeof(l) == "number" then l else 0
	local procent = 0
	for _, a in ipairs({ "ST_Luck", "ST_AllStats" }) do
		local v = player:GetAttribute(a)
		if typeof(v) == "number" then
			procent += v
		end
	end
	return math.floor(luck * (1 + procent / 100) + 0.5)
end

function A.zaklnij(indeks: number)
	local egz = egzemplarze[indeks]
	if not egz then
		return { ok = false, tekst = "Put an item on the table" }
	end
	local szczescie = A.szczescieGracza()
	local szanse = Dane.szanseZaklec(szczescie)
	local kolejnosc = {}
	for _, z in ipairs(Dane.Zaklecia) do
		table.insert(kolejnosc, z.id)
	end
	local id = Dane.losuj(szanse, kolejnosc, rng)
	for _, z in ipairs(Dane.Zaklecia) do
		if z.id == id then
			egz.zaklecie = z -- nowe zaklęcie zastępuje poprzednie (do potwierdzenia przez Karola)
			return { ok = true, zaklecie = z, szanse = szanse, szczescie = szczescie }
		end
	end
	return { ok = false, tekst = "?" }
end

return A
