--!nonstrict
-- Zapis gracza z blokadą sesji. Gdy wczytanie się nie uda, gramy bez zapisu i niczego nie nadpisujemy.
-- Próba bez magazynu Roblox: testy/zapis.luau (udawany magazyn, awarie, dwa serwery naraz).
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local Z = {}
local BLOKADA = 150 -- po tylu sekundach bez odświeżenia cudza blokada wygasa (autozapis jest co minutę)
local PROBY = 6 -- tyle razy czekamy na serwer, z którego gracz właśnie wyszedł; potem przejmujemy zapis
local JOB = if game.JobId ~= "" then game.JobId else "studio"
-- numer sesji profilu: każde wczytanie podbija go w magazynie, więc spóźniony zapis ze starego serwera nigdy nie nadpisze nowszego postępu
local numer = setmetatable({} :: any, { __mode = "k" })
local oddane = setmetatable({} :: any, { __mode = "k" }) -- gracz wyszedł: spóźniony autozapis nie może znowu założyć blokady

local magazyn
do
	local ok, m = pcall(function() return DataStoreService:GetDataStore("KociaArmia", "v1") end)
	if ok then magazyn = m end
end
local function klucz(uid) return "gracz_" .. uid end
local function calk(x) return type(x) == "number" and x == x and x >= 1 and x < 1e15 end
-- uzupełnia stary zapis o nowe pola i wyrzuca to, czego gra już nie zna (np. kota usuniętego w aktualizacji)
local function uzupelnij(p)
	local n = R.nowyProfil()
	if type(p) ~= "table" then return n end
	for k, v in n do
		if p[k] == nil or type(p[k]) ~= type(v) then p[k] = v end
	end
	for k, v in n.ustaw do if p.ustaw[k] == nil then p.ustaw[k] = v end end
	for k, ile in p.koty do
		local id, gw, war = R.rozbij(tostring(k))
		if D.koty[id] == nil or D.odmiany[war] == nil or R.klucz(id, gw, war) ~= k or not calk(ile) then p.koty[k] = nil end
	end
	local zna = {}
	for _, x in D.przedmioty do zna[x.id] = true end
	for id, ile in p.przedmioty do if not zna[id] or not calk(ile) then p.przedmioty[id] = nil end end
	if p.przedmiot ~= nil and p.przedmioty[p.przedmiot] == nil then p.przedmiot = nil end
	for _, pole in { "rybki", "zdobyte" } do if p[pole] ~= p[pole] or p[pole] < 0 or p[pole] == math.huge then p[pole] = 0 end end
	local misje = {}
	for _, x in D.MISJE do misje[x.id] = true end
	for _, m in if type(p.misje.l) == "table" then p.misje.l else { 0 } do if type(m) ~= "table" or not misje[m.id] then p.misje = n.misje; break end end
	if D.koty[p.oferta.kot] == nil or D.skrzynki[p.oferta.pudlo] == nil or D.KOT_DNIA.produkt[D.koty[p.oferta.kot].rzadkosc] == nil then p.oferta = n.oferta end
	p.etap = math.clamp(math.floor(p.etap), 1, D.OSTATNI + 1)
	p.rekord = math.clamp(math.floor(p.rekord), 0, D.OSTATNI)
	return p
end
Z.uzupelnij = uzupelnij
local function cudza(s): boolean
	return type(s) == "table" and s.job ~= JOB and os.time() - (tonumber(s.t) or 0) < BLOKADA
end

-- zwraca: profil, czyWolnoZapisywac, powod
function Z.wczytaj(uid: number)
	if not magazyn then return R.nowyProfil(), false, "brak magazynu" end
	for proba = 1, PROBY do
		local zajety, dane, nr = false, nil, 0
		local ok, blad = pcall(function()
			magazyn:UpdateAsync(klucz(uid), function(stary)
				zajety, dane = false, nil
				-- ostatnia próba: gracz jest już tutaj, więc tamten serwer najpewniej padł; jego spóźniony zapis odbije się od naszej blokady
				if type(stary) == "table" and cudza(stary.sesja) and proba < PROBY then zajety = true; return nil end
				dane = if type(stary) == "table" and type(stary.p) == "table" then stary.p else R.nowyProfil()
				nr = (if type(stary) == "table" then tonumber(stary.nr) or 0 else 0) + 1
				return { p = dane, nr = nr, sesja = { job = JOB, t = os.time() } }, { uid }
			end)
		end)
		if ok and not zajety and dane then
			dane = uzupelnij(dane)
			numer[dane] = nr
			return dane, true
		end
		if not ok and RunService:IsStudio() then return R.nowyProfil(), false, tostring(blad) end
		if not ok then warn("[zapis] wczytanie", proba, blad) end
		if proba < PROBY then task.wait(if zajety then 4 else 2 * proba) end
	end
	return R.nowyProfil(), false, "nie udało się wczytać"
end
function Z.zapisz(uid: number, p, zwolnij: boolean?): boolean
	local nr = numer[p]
	if not magazyn or not nr then return false end
	if zwolnij then oddane[p] = true elseif oddane[p] then return false end
	for proba = 1, 3 do
		local obcy = false
		local ok, blad = pcall(function()
			magazyn:UpdateAsync(klucz(uid), function(stary)
				obcy = type(stary) == "table" and (tonumber(stary.nr) or 0) ~= nr or (not zwolnij and oddane[p] == true)
				if obcy then return nil end
				return { p = p, nr = nr, sesja = if zwolnij then nil else { job = JOB, t = os.time() } }, { uid }
			end)
		end)
		if ok then return not obcy end
		warn("[zapis] zapis", proba, blad)
		task.wait(1.5 * proba)
	end
	return false
end
-- gra od zera w prywatnej próbie: czysty profil przejmuje prawo do zapisu, a stary je traci
function Z.odNowa(stary)
	local p = R.nowyProfil()
	numer[p], oddane[stary] = numer[stary], true
	return p
end
-- ranking: rekord bazy i życia w jednej liczbie
local rank
pcall(function() rank = DataStoreService:GetOrderedDataStore("KociaArmiaRanking", "v1") end)
function Z.ranking(uid: number, wynik: number)
	if rank and wynik > 0 then pcall(function() rank:UpdateAsync(tostring(uid), function(s) return math.max(tonumber(s) or 0, wynik) end) end) end
end
local function czolo(m, ile: number)
	local w = {}
	if not m then return w end
	pcall(function()
		for _, x in m:GetSortedAsync(false, ile):GetCurrentPage() do table.insert(w, { uid = tonumber(x.key), wynik = x.value }) end
	end)
	return w
end
function Z.najlepsi(ile: number) return czolo(rank, ile) end
-- sen: najgłębsze piętro tygodnia; w każdy poniedziałek tablica zaczyna się od nowa
local tydzien, sny = nil, nil
local function magazynSnow()
	local t = (os.time() // 86400 + 3) // 7
	if t ~= tydzien then
		local ok, m = pcall(function() return DataStoreService:GetOrderedDataStore("KociaArmiaSen", "t" .. t) end)
		if ok then tydzien, sny = t, m end
	end
	return sny
end
function Z.rankingSnu(uid: number, pietro: number)
	local m = magazynSnow()
	if m and pietro > 0 then pcall(function() m:UpdateAsync(tostring(uid), function(s) return math.max(tonumber(s) or 0, pietro) end) end) end
end
function Z.najlepsiSnu(ile: number) return czolo(magazynSnow(), ile) end
return Z
