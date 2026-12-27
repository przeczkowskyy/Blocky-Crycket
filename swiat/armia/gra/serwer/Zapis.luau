--!nonstrict
-- Zapis gracza z blokadą sesji. Gdy wczytanie się nie uda, gramy bez zapisu i niczego nie nadpisujemy.
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local R = require(W:WaitForChild("Rachunki"))
local Z = {}
local BLOKADA = 420 -- po tylu sekundach bez odświeżenia cudza blokada wygasa
local JOB = if game.JobId ~= "" then game.JobId else "studio"

local magazyn
do
	local ok, m = pcall(function() return DataStoreService:GetDataStore("KociaArmia", "v1") end)
	if ok then magazyn = m end
end
local function klucz(uid) return "gracz_" .. uid end
-- uzupełnia stary zapis o nowe pola
local function uzupelnij(p)
	local n = R.nowyProfil()
	if type(p) ~= "table" then return n end
	for k, v in n do
		if p[k] == nil or (type(v) == "table" and type(p[k]) ~= "table") then p[k] = v end
	end
	for k, v in n.ustaw do if p.ustaw[k] == nil then p.ustaw[k] = v end end
	return p
end

-- zwraca: profil, czyWolnoZapisywac, powod
function Z.wczytaj(uid: number)
	if not magazyn then return R.nowyProfil(), false, "brak magazynu" end
	for proba = 1, 6 do
		local zajety, dane = false, nil
		local ok, blad = pcall(function()
			magazyn:UpdateAsync(klucz(uid), function(stary)
				zajety = false
				local s = type(stary) == "table" and stary.sesja
				if type(s) == "table" and s.job ~= JOB and os.time() - (tonumber(s.t) or 0) < BLOKADA then zajety = true; return nil end
				dane = if type(stary) == "table" and type(stary.p) == "table" then stary.p else R.nowyProfil()
				return { p = dane, sesja = { job = JOB, t = os.time() } }, { uid }
			end)
		end)
		if ok and not zajety and dane then return uzupelnij(dane), true end
		if not ok and RunService:IsStudio() then return R.nowyProfil(), false, tostring(blad) end
		if not ok then warn("[zapis] wczytanie", proba, blad) end
		task.wait(if zajety then 4 else 2 * proba)
	end
	return R.nowyProfil(), false, "nie udało się wczytać"
end
function Z.zapisz(uid: number, p, zwolnij: boolean?): boolean
	if not magazyn then return false end
	for proba = 1, 3 do
		local obcy = false
		local ok, blad = pcall(function()
			magazyn:UpdateAsync(klucz(uid), function(stary)
				obcy = false
				local s = type(stary) == "table" and stary.sesja
				if type(s) == "table" and s.job ~= JOB and os.time() - (tonumber(s.t) or 0) < BLOKADA then obcy = true; return nil end
				return { p = p, sesja = if zwolnij then nil else { job = JOB, t = os.time() } }, { uid }
			end)
		end)
		if ok then return not obcy end
		warn("[zapis] zapis", proba, blad)
		task.wait(1.5 * proba)
	end
	return false
end
-- ranking: rekord bazy i życia w jednej liczbie
local rank
pcall(function() rank = DataStoreService:GetOrderedDataStore("KociaArmiaRanking", "v1") end)
function Z.ranking(uid: number, wynik: number)
	if rank and wynik > 0 then pcall(function() rank:UpdateAsync(tostring(uid), function(s) return math.max(tonumber(s) or 0, wynik) end) end) end
end
function Z.najlepsi(ile: number)
	local w = {}
	if not rank then return w end
	pcall(function()
		for _, x in rank:GetSortedAsync(false, ile):GetCurrentPage() do table.insert(w, { uid = tonumber(x.key), wynik = x.value }) end
	end)
	return w
end
return Z
