--[[
	KuzniaAtrapa — ATRAPA dostawcy danych kuźni i enchantera (Paweł 1.12.2026), żeby okna dało się obejrzeć i przeklikać,
	zanim powstanie pakiet serwera swiat/kuznia (D-214). Działa tylko u klienta, w pamięci: NICZEGO nie zapisuje, nie daje
	prawdziwych przedmiotów i nie zabiera prawdziwego łupu. Liczby i listy z src/shared/KuzniaDane.luau (kopia
	swiat/kuznia/ustawienia.json). Kształt wywołań jak w propozycji styku — okna podmienią ten moduł na zdalne funkcje.
	Czego atrapa nie robi, a serwer Karola ma robić: token krainy w slocie bazy, koszt w Rybkach, ochrona pierwszego
	wykucia, statystyki z przedziału poziomu (tu: proste losowanie).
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
local STATY = { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck" }

-- stan w pamięci: przykładowy łup (dużo zwykłego, mało od strażników), odkryte przedmioty (id → najlepsza rzadkość)
local skladniki: { [string]: number } = {}
for _, s in ipairs(Dane.Skladniki) do
	skladniki[s.id] = ({ zwykly = 18, rzadki = 7, straznik = 4 })[s.ranga]
end
local odkryte: { [string]: string } = {}
local egzemplarze: { any } = {}

local function klasa(): string?
	local c = player:GetAttribute("Class")
	return if type(c) == "string" and c ~= "" then c else nil
end

-- przedmioty katalogu danego rodzaju dla klasy gracza: bez startowych (pulaBezStartowych) i bez części ukrytych
-- oraz bez zbroi gładkich (gladka = true): są w katalogu dla podpowiedzi i okna Index, a sposób ich zdobywania
-- czeka na decyzję ludzi (Pytania otwarte 166)
local function przedmiotyRodzaju(rodzaj: string): { any }
	local r = Dane.RodzajPoId[rodzaj]
	local k = klasa()
	local w = {}
	for _, p in ipairs(Katalog.przedmioty) do
		if r and r.sloty[p.slot] and p.sprzedawany ~= false and not p.gladka and Dane.NrKrainy[p.stopien]
			and (not k or type(p.klasy) ~= "table" or table.find(p.klasy, k)) then
			table.insert(w, p)
		end
	end
	return w
end

function A.stan()
	local katalog = {}
	for _, r in ipairs(Dane.Rodzaje) do
		for _, p in ipairs(przedmiotyRodzaju(r.id)) do
			table.insert(katalog, { id = p.id, nazwa = p.nazwa, rodzaj = r.id, kraina = p.stopien, ikona = IkonyPrzedmiotow[p.id],
				odkryty = odkryte[p.id] ~= nil, rzadkosc = odkryte[p.id] })
		end
	end
	local lup = {}
	for _, s in ipairs(Dane.Skladniki) do
		table.insert(lup, { id = s.id, nazwa = s.nazwa, ikona = s.ikona, ile = skladniki[s.id] or 0, pozycja = s.pozycja, ranga = s.ranga,
			kraina = s.kraina })
	end
	return { ok = true, katalog = katalog, skladniki = lup, przedmioty = egzemplarze }
end

function A.wykuj(rodzaj: string, wsad: { [string]: number })
	local sztuk = Dane.sztukWsadu(wsad) -- D-283, Karol 15.12: bez szczęścia, stałe szanse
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
	local szanse = Dane.szanseStale()
	szanse.Unique = nil -- atrapa nie ma przedmiotów Unique
	local rz = Dane.losuj(szanse, KOLEJNOSC, rng)
	local stopien = Dane.StopienRzadkosci[rz]
	local p = pula[rng:NextInteger(1, #pula)]
	-- losowe statystyki egzemplarza (D-186, D-194): 1–3 statystyki, wartości rosną z rzadkością i krainą
	local ile = math.min(3, 1 + math.floor(stopien / 2) + (rng:NextNumber() < 0.4 and 1 or 0))
	local wolne = table.clone(STATY)
	local staty = {}
	local nr = Dane.NrKrainy[p.stopien] or 1
	for _ = 1, ile do
		local nazwa = table.remove(wolne, rng:NextInteger(1, #wolne))
		table.insert(staty, { nazwa = nazwa, wartosc = math.floor((rng:NextInteger(3, 6) * nr + 2) * (0.75 + stopien * 0.25) + 0.5) })
	end
	local nowy = odkryte[p.id] == nil
	if nowy or Dane.StopienRzadkosci[odkryte[p.id]] < stopien then
		odkryte[p.id] = rz
	end
	local egz = { id = p.id, nazwa = p.nazwa, rodzaj = rodzaj, rzadkosc = rz, statystyki = staty, ikona = IkonyPrzedmiotow[p.id], zaklecie = nil,
		rzadkoscZaklecia = nil }
	table.insert(egzemplarze, 1, egz)
	return { ok = true, przedmiot = egz, szanse = szanse, nowy = nowy }
end

-- sprzedaż (D-197: za Rybki) — w atrapie tylko podgląd: cena robocza z rzadkości i krainy, przedmiot znika z listy
function A.cenaSprzedazy(egz: any): number
	local kat = Katalog.przedmioty
	local kraina = 1
	for _, p in ipairs(kat) do
		if p.id == egz.id then
			kraina = Dane.NrKrainy[p.stopien] or 1
			break
		end
	end
	return 25 * kraina * Dane.StopienRzadkosci[egz.rzadkosc] ^ 2
end

function A.sprzedaj(indeks: number)
	local egz = egzemplarze[indeks]
	if not egz then
		return { ok = false, tekst = "No such item" }
	end
	table.remove(egzemplarze, indeks)
	return { ok = true, rybki = A.cenaSprzedazy(egz) }
end

function A.zaklnij(indeks: number)
	local egz = egzemplarze[indeks]
	if not egz then
		return { ok = false, tekst = "Put a weapon on the table" }
	end
	if egz.rodzaj ~= "Weapon" then
		return { ok = false, tekst = "Only weapons can be enchanted" }
	end
	local kolejnosc = {}
	for _, z in ipairs(Dane.Zaklecia) do
		table.insert(kolejnosc, z.id)
	end
	local szanse = Dane.szanseZaklec()
	local id = Dane.losuj(szanse, kolejnosc, rng)
	local x, acc, tier = rng:NextNumber(), 0, 1
	for i, t in ipairs(Dane.Tiery) do
		acc += t.szansa
		if x <= acc then
			tier = i
			break
		end
	end
	for _, z in ipairs(Dane.Zaklecia) do
		if z.id == id then
			egz.zaklecie, egz.tierZaklecia = z, tier -- nowe zaklęcie zastępuje poprzednie
			return { ok = true, zaklecie = z, tier = tier, szanse = szanse }
		end
	end
	return { ok = false, tekst = "?" }
end

return A
