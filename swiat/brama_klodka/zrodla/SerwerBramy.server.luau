--[[
	SerwerBramy — serwerowa połowa „Bramy Leśnej z kłódką i kluczem” (D-170; Script, RunContext = Server, w kontenerze
	Workspace/BramaKlodka; budowa: swiat/brama_klodka/zbuduj.py). Działa tylko w Roblox Studio: poza Studio usuwa cały
	kontener, jak pozostałe prototypy.

	Co robi:
		1. zgodność logiki: przypadki wzorcowe z lustra w Pythonie (DaneBramy.przypadki) → atrybut ZgodnoscLogikiBramy;
		2. po wejściu gracza czeka na wczytanie profilu (StanGraczaWczytany) i czyta jego stan bramy z pakietu
		   D.pakiet (Sygnaly/DanePakietu StanGracza); wpisu nie ma = brama zamknięta, klucz jeszcze nie dany;
		3. klucz daje król przy bramie (29.11, wariant (a) z raportu dla Karola): klient prosi („kluczOdKrola”) w chwili,
		   gdy kot łapie rzucony klucz; serwer sprawdza profil, odległość od bramy i odstęp (LogikaBramy.kluczOdKrola),
		   zapisuje klucz w profilu i odpowiada „klucz” (dawniej: klucz sam po 5 s w miasteczku);
		4. otwarcie: klient po przytrzymaniu E wysyła „otworz”; serwer sprawdza klucz, odległość od bramy i odstęp,
		   zapisuje otwarcie (na stałe) i odpowiada „scenka” — scenkę z łańcuchami, kłódką i kamerą gra klient;
		5. stan dla klienta: atrybuty gracza BramaKlucz i BramaOtwarta (D.atrybuty); haczyki testowe Sygnaly/SterowanieSerwera;
		6. tryb próby (tylko w Studio, życzenie Pawła 29.11 „raz na sesję”): przy atrybucie kontenera ScenkaZawsze ≠ false
		   każde wejście zaczyna od zamkniętej bramy bez klucza (scenka króla od nowa), a stan bramy żyje tylko w pamięci
		   serwera — nic nie jest zapisywane w profilu. Poza Studio tryb jest zawsze wyłączony (stan z profilu, scenka raz).
		   14.12.2026 (swiat/poradnik, prototyp u Karola): to samo dla jednego gracza — atrybut gracza
		   D.tryb_proby.atrybut_gracza (BramaOdNowa = true; ustawia go serwer poradnika przy „poradnik od nowa”, zanim
		   wczyta się profil) daje mu zamkniętą bramę bez klucza tylko w pamięci, a zapis bramy w jego profilu zostaje.
	Teleport do Lasu (punkt E „Brama Leśna — do Lasu” w swiat/miasteczko_bazar_gra) po stronie serwera bez zmian; podpowiedź
	wyłącza lokalnie klient (KlientBramy): gdy gracz ma klucz i — od 2.01.2027 — gdy brama jest już otwarta.
]]
if not game:GetService("RunService"):IsStudio() then
	-- poza Studio (opublikowane miejsce) pakiet usuwa cały kontener, zanim ktokolwiek dołączy
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")

local kontener = script.Parent
local D = require(kontener.Moduly.DaneBramy)
local L = require(kontener.Moduly.LogikaBramy)
local zdarzenia = kontener.Zdalne.ZdarzeniaBramy
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener.Sygnaly.SterowanieSerwera
-- @/proby
local P = "[BramaKlodka] "

local stany = {} -- gracz → { st = stan, wejscie = os.clock(), ostatnia = nil, ostatniKlucz = nil, gotowy = false }

-- tryb próby: tylko w Studio i tylko, gdy atrybut kontenera nie jest wyłączony
local function trybProby()
	return game:GetService("RunService"):IsStudio() and kontener:GetAttribute(D.tryb_proby.atrybut) ~= false
end
-- tryb próby jednego gracza (14.12.2026, poradnik od nowa — swiat/poradnik): tylko w Studio
local function odNowa(gracz)
	return game:GetService("RunService"):IsStudio() and D.tryb_proby.atrybut_gracza ~= nil
		and gracz:GetAttribute(D.tryb_proby.atrybut_gracza) == true
end
local ile = { klucze = 0, otwarcia = 0, odmowy = 0 }

local function sciezka(korzen, nazwy)
	local o = korzen
	for _, n in nazwy do
		o = o and o:FindFirstChild(n)
	end
	return o
end

-- środek bramy z modelu (położeń nie ma w kodzie): środek obu skrzydeł
local function srodekBramy()
	local M = D.model
	local m = sciezka(workspace, { M.mapa, M.brama })
	if not m then
		return nil
	end
	local a = sciezka(m, { M.lewe, M.skrzydlo })
	local b = sciezka(m, { M.prawe, M.skrzydlo })
	if a and b then
		return (a.Position + b.Position) / 2
	end
	return nil
end

local function korzenPostaci(gracz)
	local c = gracz.Character
	return c and c:FindFirstChild("HumanoidRootPart")
end

local function odlegloscOdBramy(gracz)
	local r, s = korzenPostaci(gracz), srodekBramy()
	if not r or not s then
		return nil
	end
	return (r.Position - s).Magnitude
end

local function sygnalProfilu()
	local k = workspace:FindFirstChild(D.stan_gracza.kontener)
	local sy = k and k:FindFirstChild("Sygnaly")
	return sy and sy:FindFirstChild(D.stan_gracza.sygnal)
end

local function czytajProfil(gracz)
	local f = sygnalProfilu()
	if not f then
		return nil
	end
	local ok, w = pcall(function()
		return f:Invoke("czytaj", gracz, D.pakiet)
	end)
	return if ok then w else nil
end

local function zapiszProfil(gracz, st)
	if trybProby() or odNowa(gracz) then
		return true -- tryb próby: stan bramy tylko w pamięci serwera
	end
	local f = sygnalProfilu()
	if not f then
		return false
	end
	local ok, w = pcall(function()
		return f:Invoke("zapisz", gracz, D.pakiet, L.doProfilu(D, st))
	end)
	if not ok or type(w) ~= "table" or w.ok ~= true then
		warn(P .. "zapis w profilu nie wyszedł: " .. tostring(if ok and type(w) == "table" then w.powod else w))
		return false
	end
	return true
end

local function publikuj(gracz, st)
	gracz:SetAttribute(D.atrybuty.klucz, st.klucz)
	gracz:SetAttribute(D.atrybuty.otwarta, st.otwarta)
end

-- 15.12.2026 (Karol, telefon): „już widział scenkę króla” → klient pokazuje przycisk SKIP przy drugim i kolejnym
-- oglądaniu. Trwałe bez nowego pola w zapisie: klucz daje tylko król, więc profil z kluczem albo otwartą bramą = gracz
-- scenkę widział (także gdy tryb próby albo „poradnik od nowa” zaczyna mu bramę od nowa w pamięci); w tej sesji
-- serwera — po kluczu od króla.
local function oznaczWidzial(gracz, wpis)
	wpis.widzial = true
	if D.atrybuty.widzial then
		gracz:SetAttribute(D.atrybuty.widzial, true)
	end
end

local function dajKlucz(gracz, wpis, powod)
	if wpis.st.klucz or wpis.st.otwarta then
		return false
	end
	wpis.st = L.poKluczu(wpis.st)
	zapiszProfil(gracz, wpis.st)
	publikuj(gracz, wpis.st)
	oznaczWidzial(gracz, wpis)
	ile.klucze += 1
	kontener:SetAttribute("Klucze", ile.klucze)
	kontener:SetAttribute("OstatniKlucz", gracz.Name .. ": " .. powod)
	zdarzenia:FireClient(gracz, "klucz")
	return true
end

-- czeka, aż StanGracza wczyta profil (bez tego "czytaj" daje nil i gracz wyglądałby jak nowy)
local function czekajNaProfil(gracz)
	local t0 = os.clock()
	local A = D.stan_gracza
	while gracz.Parent == Players and os.clock() - t0 < A.maks_s do
		local v = gracz:GetAttribute(A.wczytany)
		if v == true then
			return true
		end
		if v == nil and os.clock() - t0 >= A.czekaj_s then
			return true -- StanGracza nie prowadzi tego gracza (brak pakietu): stan tylko w pamięci serwera
		end
		task.wait(0.25)
	end
	return gracz.Parent == Players
end

local function obsluzGracza(gracz)
	local wpis = { st = L.nowyStan(), wejscie = os.clock(), ostatnia = nil, ostatniKlucz = nil, gotowy = false }
	stany[gracz] = wpis
	if not czekajNaProfil(gracz) then
		return
	end
	local zProfilu = L.zProfilu(czytajProfil(gracz))
	wpis.st = if trybProby() or odNowa(gracz) then L.nowyStan() else zProfilu
	wpis.gotowy = true
	publikuj(gracz, wpis.st)
	if zProfilu.klucz or zProfilu.otwarta then
		oznaczWidzial(gracz, wpis)
	end
	gracz:SetAttribute("BramaGotowa", true)
end

-- klucz od króla: klient prosi, gdy kot złapał rzucony klucz (scenka KrolBramy)
local function kluczOdKrola(gracz, wpis)
	local teraz = os.clock()
	local w = L.kluczOdKrola(D, wpis.st, {
		wczytany = wpis.gotowy,
		odleglosc = odlegloscOdBramy(gracz),
		s_od_ostatniej = if wpis.ostatniKlucz then teraz - wpis.ostatniKlucz else nil,
	})
	wpis.ostatniKlucz = teraz
	if not w.dac then
		ile.odmowy += 1
		kontener:SetAttribute("OstatniaOdmowa", "klucz: " .. w.powod)
		zdarzenia:FireClient(gracz, "odmowaKlucza", w.powod)
		return
	end
	dajKlucz(gracz, wpis, w.powod)
end

zdarzenia.OnServerEvent:Connect(function(gracz, rodzaj)
	local wpis = stany[gracz]
	if not wpis or not wpis.gotowy then
		return
	end
	if rodzaj == "kluczOdKrola" then
		kluczOdKrola(gracz, wpis)
		return
	end
	if rodzaj ~= "otworz" then
		return
	end
	local teraz = os.clock()
	local w = L.otworz(D, wpis.st, {
		odleglosc = odlegloscOdBramy(gracz),
		s_od_ostatniej = if wpis.ostatnia then teraz - wpis.ostatnia else nil,
	})
	wpis.ostatnia = teraz
	if not w.ok then
		ile.odmowy += 1
		kontener:SetAttribute("OstatniaOdmowa", w.powod)
		zdarzenia:FireClient(gracz, "odmowa", w.powod)
		return
	end
	wpis.st = L.poOtwarciu(wpis.st)
	zapiszProfil(gracz, wpis.st)
	publikuj(gracz, wpis.st)
	ile.otwarcia += 1
	kontener:SetAttribute("Otwarcia", ile.otwarcia)
	zdarzenia:FireClient(gracz, "scenka")
end)

Players.PlayerAdded:Connect(function(gracz)
	task.spawn(obsluzGracza, gracz)
end)
Players.PlayerRemoving:Connect(function(gracz)
	stany[gracz] = nil
end)
for _, g in Players:GetPlayers() do
	task.spawn(obsluzGracza, g)
end

-- haczyki testowe: "stan", gracz · "dajKlucz", gracz · "reset", gracz (brama znów zamknięta, bez klucza) · "licznik"
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(co, gracz)
	local wpis = gracz and stany[gracz]
	if co == "licznik" then
		return { klucze = ile.klucze, otwarcia = ile.otwarcia, odmowy = ile.odmowy }
	end
	if not wpis then
		return { ok = false, powod = "brak_gracza" }
	end
	if co == "stan" then
		return { ok = true, klucz = wpis.st.klucz, otwarta = wpis.st.otwarta, gotowy = wpis.gotowy,
			profil = czytajProfil(gracz) }
	elseif co == "dajKlucz" then
		return { ok = dajKlucz(gracz, wpis, "haczyk") }
	elseif co == "reset" then
		wpis.st = L.nowyStan()
		wpis.ostatnia = nil
		zapiszProfil(gracz, wpis.st)
		publikuj(gracz, wpis.st)
		return { ok = true }
	end
	return { ok = false, powod = "nieznane" }
end
-- @/proby

local ok, n, bledy = L.sprawdzPrzypadki(D)
kontener:SetAttribute("ZgodnoscLogikiBramy", if ok then string.format("OK %d/%d", n, n) else "BŁĄD: " .. table.concat(bledy, "; "))
kontener:SetAttribute("TrybProby", trybProby())
kontener:SetAttribute("SerwerBramyGotowy", true)
