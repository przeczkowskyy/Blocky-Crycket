--[[
	LogikaPanelu — czysta logika panelu admina (ModuleScript Workspace/PanelAdmina/Moduly/LogikaPanelu; pakiet
	swiat/panel_admina, Karol 5.12.2026: „panel adminowski, lekki … przymierzalnia … i nowa gra”). Bez game, workspace,
	Instance i czasu — tę samą logikę sprawdza test bez Studio (testy/test_panelu.py, luau_mini).

	L.czyAdmin(userId, admini, tworcaId, wStudio) → boolean — admin = UserId z listy „Admini” (napis „1,2,…” albo
	    tabela liczb), właściciel miejsca (tworcaId; 0 = miejsce grupy — rangę sprawdza serwer), w Studio każdy
	    (wStudio = true tylko, gdy kontener na to pozwala: grają tam wyłącznie twórcy miejsca)
	L.katalog(z) → { wpisy } — wszystko, co da się założyć na kota: z = { bronie = { { id, a = atrybuty } },
	    zbroje = { { id, a } }, indeks = IndeksPrzedmioty.przedmioty, ikony = IkonyPrzedmiotow, wojownik =
	    StrojeKotaWojownika.przedmioty, stroje = StrojeKota.przedmioty }; wpis = { id, nazwa, klasa, kraina, slot,
	    rzadkosc, ikona, zrodlo }; bez powtórzeń id (kolejność źródeł jak u kota: broń, zbroja gładka, Wojownik, StrojeKota)
	L.filtruj(wpisy, f) → wpisy z f.klasa / f.kraina / f.slot / f.rzadkosc ("" = wszystkie)
	L.przymierz(obecne, poId, id, maks) → nowa lista id: ten sam id = zdjęty, inny = zastępuje przedmiot swojego slotu
	L.napis(lista) / L.lista(napis) — „id,id,…” ↔ { id }
	L.idOk(v) → boolean — napis z liter, cyfr i „_”, do 64 znaków
]]

local L = {}

L.SLOTY = { "Weapon", "OffHand", "Helmet", "Chest", "Legs", "Gloves", "Belt", "Boots", "Amulet", "Ring", "Trinket" }
L.KLASY = { "wojownik", "zwiadowca", "mag" }
L.KRAINY = { "start", "las", "bagno", "dzungla" }
L.RZADKOSCI = { "zwykly", "rzadki", "epicki", "legendarny", "unique" }

local KLASA = { warrior = "wojownik", wojownik = "wojownik", scout = "zwiadowca", zwiadowca = "zwiadowca",
	mage = "mag", mag = "mag" }
local RZADKOSC = { common = "zwykly", zwykly = "zwykly", ["zwykły"] = "zwykly", uncommon = "zwykly", rare = "rzadki",
	rzadki = "rzadki", epic = "epicki", epicki = "epicki", legendary = "legendarny", legendarny = "legendarny",
	unique = "unique" }

local function pozycje(lista)
	local w = {}
	for i, v in lista do
		w[v] = i
	end
	return w
end
local POZ_SLOTU = pozycje(L.SLOTY)
local POZ_KLASY = pozycje(L.KLASY)
local POZ_KRAINY = pozycje(L.KRAINY)
local POZ_RZADKOSCI = pozycje(L.RZADKOSCI)

function L.idOk(v): boolean
	if type(v) ~= "string" or #v < 1 or #v > 64 then
		return false
	end
	for i = 1, #v do
		local b = string.byte(v, i)
		if not ((b >= 48 and b <= 57) or (b >= 65 and b <= 90) or (b >= 97 and b <= 122) or b == 95) then
			return false
		end
	end
	return true
end

function L.klasa(v): string
	return if type(v) == "string" then (KLASA[string.lower(v)] or "") else ""
end

function L.rzadkosc(v): string
	if type(v) ~= "string" or v == "" then
		return "zwykly"
	end
	return RZADKOSC[string.lower(v)] or "zwykly"
end

function L.kraina(v): string
	return if type(v) == "string" and POZ_KRAINY[v] ~= nil then v else ""
end

-- kraina z nazwy zestawu zbroi gładkiej („bagno_flisak” → „bagno”)
function L.krainaZZestawu(v): string
	if type(v) ~= "string" then
		return ""
	end
	local k = string.find(v, "_", 1, true)
	return L.kraina(if k then string.sub(v, 1, k - 1) else v)
end

function L.slot(v): string
	return if type(v) == "string" and POZ_SLOTU[v] ~= nil then v else ""
end

-- „id,id,…” → { id } (tylko poprawne id, bez powtórzeń)
function L.lista(napis): { string }
	local w, byly = {}, {}
	if type(napis) ~= "string" then
		return w
	end
	local i = 1
	while i <= #napis + 1 do
		local k = string.find(napis, ",", i, true) or (#napis + 1)
		local id = string.sub(napis, i, k - 1)
		if L.idOk(id) and not byly[id] then
			byly[id] = true
			table.insert(w, id)
		end
		i = k + 1
	end
	return w
end

function L.napis(lista): string
	return table.concat(lista, ",")
end

function L.czyAdmin(userId, admini, tworcaId, wStudio): boolean
	if type(userId) ~= "number" then
		return false
	end
	if wStudio == true then
		return true
	end
	if type(tworcaId) == "number" and tworcaId > 0 and userId == tworcaId then
		return true
	end
	if type(admini) == "string" then
		for _, id in L.lista(admini) do
			if tonumber(id) == userId then
				return true
			end
		end
	elseif type(admini) == "table" then
		for _, id in admini do
			if tonumber(id) == userId then
				return true
			end
		end
	end
	return false
end

local function napis(v): string?
	return if type(v) == "string" and v ~= "" then v else nil
end

function L.katalog(z)
	local wpisy, poId = {}, {}
	local indeks = {}
	for _, p in z.indeks or {} do
		if type(p) == "table" and type(p.id) == "string" then
			indeks[p.id] = p
		end
	end
	local ikony = z.ikony or {}
	local function dodaj(id, w)
		if not L.idOk(id) or poId[id] ~= nil or w.slot == "" then
			return
		end
		w.id = id
		w.nazwa = w.nazwa or id
		w.ikona = w.ikona or ""
		poId[id] = w
		table.insert(wpisy, w)
	end
	local function zIndeksu(id)
		return indeks[id] or {}
	end
	local function klasaZIndeksu(i)
		return if type(i.klasy) == "table" then i.klasy[1] else nil
	end
	-- 1. bronie i tarcze (ReplicatedStorage.BronieKlas: atrybuty Nazwa, Klasa, Kraina, Rzadkosc, Ikona, Chwyt, Slot)
	for _, b in z.bronie or {} do
		local a, i = b.a or {}, zIndeksu(b.id)
		dodaj(b.id, {
			nazwa = napis(a.Nazwa) or i.nazwa,
			klasa = L.klasa(a.Klasa or klasaZIndeksu(i)),
			kraina = L.kraina(napis(a.Kraina) or i.stopien),
			slot = if a.Slot == "OffHand" or a.Chwyt == "tarcza" then "OffHand" else "Weapon",
			rzadkosc = L.rzadkosc(a.Rzadkosc),
			ikona = napis(a.Ikona) or ikony[b.id],
			zrodlo = "bron",
		})
	end
	-- 2. zbroje gładkie (ReplicatedStorage.ZbrojeKota: atrybuty NazwaPL, Nazwa, Slot, Klasa, Zestaw, Rzadkosc)
	for _, m in z.zbroje or {} do
		local a, i = m.a or {}, zIndeksu(m.id)
		local kraina = L.kraina(i.stopien)
		if kraina == "" then
			kraina = L.krainaZZestawu(a.Zestaw)
		end
		dodaj(m.id, {
			nazwa = napis(a.NazwaPL) or napis(a.Nazwa) or i.nazwa,
			klasa = L.klasa(a.Klasa or klasaZIndeksu(i)),
			kraina = kraina,
			slot = L.slot(a.Slot or i.slot),
			rzadkosc = L.rzadkosc(a.Rzadkosc),
			ikona = ikony[m.id],
			zrodlo = "zbroja",
		})
	end
	-- 3. zbroje Wojownika z pakietu przymierzalni (pula Lv 1–10 = las) i 4. StrojeKota Pawła (zestawy Ucznia, Lasu…)
	for _, zr in { { z.wojownik, "wojownik", "las" }, { z.stroje, "stroj", "" } } do
		local ids = {}
		for id, p in zr[1] or {} do
			if type(id) == "string" and type(p) == "table" and type(p.slot) == "string" then
				table.insert(ids, id)
			end
		end
		table.sort(ids)
		for _, id in ids do
			local p, i = zr[1][id], zIndeksu(id)
			dodaj(id, {
				nazwa = napis(p.nazwa_pl) or napis(p.nazwa) or i.nazwa,
				klasa = L.klasa(p.klasa or klasaZIndeksu(i)),
				kraina = L.kraina(napis(p.kraina) or i.stopien or zr[3]),
				slot = L.slot(p.slot),
				rzadkosc = L.rzadkosc(p.rzadkosc),
				ikona = napis(p.ikona) or ikony[id],
				zrodlo = zr[2],
			})
		end
	end
	local function poz(t, v)
		return t[v] or 99
	end
	table.sort(wpisy, function(x, y)
		if x.slot ~= y.slot then
			return poz(POZ_SLOTU, x.slot) < poz(POZ_SLOTU, y.slot)
		end
		if x.kraina ~= y.kraina then
			return poz(POZ_KRAINY, x.kraina) < poz(POZ_KRAINY, y.kraina)
		end
		if x.rzadkosc ~= y.rzadkosc then
			return poz(POZ_RZADKOSCI, x.rzadkosc) < poz(POZ_RZADKOSCI, y.rzadkosc)
		end
		if x.klasa ~= y.klasa then
			return poz(POZ_KLASY, x.klasa) < poz(POZ_KLASY, y.klasa)
		end
		return x.id < y.id
	end)
	return wpisy
end

function L.filtruj(wpisy, f)
	local w = {}
	for _, p in wpisy do
		if (f.klasa == nil or f.klasa == "" or p.klasa == f.klasa)
			and (f.kraina == nil or f.kraina == "" or p.kraina == f.kraina or (f.kraina == "inne" and p.kraina == ""))
			and (f.slot == nil or f.slot == "" or p.slot == f.slot)
			and (f.rzadkosc == nil or f.rzadkosc == "" or p.rzadkosc == f.rzadkosc) then
			table.insert(w, p)
		end
	end
	return w
end

function L.przymierz(obecne, poId, id, maks)
	local nowy = poId[id]
	local w = {}
	local zdjety = false
	for _, x in obecne do
		if x == id then
			zdjety = true
		elseif poId[x] ~= nil and not (nowy ~= nil and poId[x].slot == nowy.slot) then
			table.insert(w, x)
		end
	end
	if nowy ~= nil and not zdjety and #w < (maks or 16) then
		table.insert(w, id)
	end
	return w
end

return L
