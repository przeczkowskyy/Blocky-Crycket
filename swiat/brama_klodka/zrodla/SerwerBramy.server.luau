--[[
	SerwerBramy — serwerowa połowa „Bramy Leśnej z kłódką i kluczem” (D-170; Script, RunContext = Server, w kontenerze
	Workspace/BramaKlodka; budowa: swiat/brama_klodka/zbuduj.py). Działa tylko w Roblox Studio: poza Studio usuwa cały
	kontener, jak pozostałe prototypy.

	Co robi:
		1. zgodność logiki: przypadki wzorcowe z lustra w Pythonie (DaneBramy.przypadki) → atrybut ZgodnoscLogikiBramy;
		2. po wejściu gracza czeka na wczytanie profilu (StanGraczaWczytany) i czyta jego stan bramy z pakietu
		   D.pakiet (Sygnaly/DanePakietu StanGracza); wpisu nie ma = brama zamknięta, klucz jeszcze nie dany;
		3. klucz: gdy gracz jest w miasteczku i ma wybraną rasę (albo minął czas awaryjny), po kilku sekundach dostaje klucz
		   (zapis w profilu, zdarzenie „klucz” do klienta — wyskok z ikoną klucza);
		4. otwarcie: klient po przytrzymaniu E wysyła „otworz”; serwer sprawdza klucz, odległość od bramy i odstęp,
		   zapisuje otwarcie (na stałe) i odpowiada „scenka” — scenkę z łańcuchami, kłódką i kamerą gra klient;
		5. stan dla klienta: atrybuty gracza BramaKlucz i BramaOtwarta (D.atrybuty); haczyki testowe Sygnaly/SterowanieSerwera.
	Teleport do Lasu (punkt E „Brama Leśna — do Lasu” w swiat/miasteczko_bazar_gra) działa bez zmian i od bramy nie zależy.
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
local sterowanie = kontener.Sygnaly.SterowanieSerwera
local P = "[BramaKlodka] "

local stany = {} -- gracz → { st = stan, wejscie = os.clock(), wMiasteczkuOd = nil, ostatnia = nil, gotowy = false }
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

local function dajKlucz(gracz, wpis, powod)
	if wpis.st.klucz or wpis.st.otwarta then
		return false
	end
	wpis.st = L.poKluczu(wpis.st)
	zapiszProfil(gracz, wpis.st)
	publikuj(gracz, wpis.st)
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
	local wpis = { st = L.nowyStan(), wejscie = os.clock(), wMiasteczkuOd = nil, ostatnia = nil, gotowy = false }
	stany[gracz] = wpis
	if not czekajNaProfil(gracz) then
		return
	end
	wpis.st = L.zProfilu(czytajProfil(gracz))
	wpis.gotowy = true
	publikuj(gracz, wpis.st)
	gracz:SetAttribute("BramaGotowa", true)
	local K = D.klucz
	while gracz.Parent == Players and not wpis.st.klucz and not wpis.st.otwarta do
		local r, s = korzenPostaci(gracz), srodekBramy()
		local wMiasteczku = r ~= nil and s ~= nil and (r.Position - s).Magnitude <= K.promien_miasteczka
		if wMiasteczku then
			wpis.wMiasteczkuOd = wpis.wMiasteczkuOd or os.clock()
		else
			wpis.wMiasteczkuOd = nil
		end
		local w = L.kluczPoWejsciu(D, wpis.st, {
			wczytany = wpis.gotowy,
			w_miasteczku = wMiasteczku,
			ma_rase = gracz:GetAttribute(D.stan_gracza.rasa) ~= nil,
			s_w_miasteczku = if wpis.wMiasteczkuOd then os.clock() - wpis.wMiasteczkuOd else 0,
			s_od_wejscia = os.clock() - wpis.wejscie,
		})
		if w.dac then
			dajKlucz(gracz, wpis, w.powod)
			break
		end
		task.wait(K.krok_s)
	end
end

zdarzenia.OnServerEvent:Connect(function(gracz, rodzaj)
	if rodzaj ~= "otworz" then
		return
	end
	local wpis = stany[gracz]
	if not wpis or not wpis.gotowy then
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

local ok, n, bledy = L.sprawdzPrzypadki(D)
kontener:SetAttribute("ZgodnoscLogikiBramy", if ok then string.format("OK %d/%d", n, n) else "BŁĄD: " .. table.concat(bledy, "; "))
kontener:SetAttribute("SerwerBramyGotowy", true)
