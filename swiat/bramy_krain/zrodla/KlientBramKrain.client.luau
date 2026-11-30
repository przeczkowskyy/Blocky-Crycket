--[[
	KlientBramKrain — bramy na końcu krain u klienta (Script, RunContext = Client, w kontenerze Workspace/BramyKrain;
	budowa: swiat/bramy_krain/zbuduj.py). Propozycja 29.11.2026 (polecenie Pawła: animacje otwierania pozostałych bram
	w duchu Bramy Leśnej, „każdy boss wyrzuca klucz do następnej bramy”). Wariant odwracalny: pakiety krain bez zmian,
	usunięcie kontenera przywraca dzisiejsze bramy.

	Dla każdej bramy z DaneBramKrain.bramy (mapa i dane z kontenera gry krainy):
		• strażnik niepokonany (atrybut gracza, np. PokonalStraznikaLasu ≠ true): na wrotach kłódka i łańcuch krainy
		  z Blendera (żaba Bagna, wąż Dżungli) zamiast żółtego klocka;
		• gracz pokonał strażnika W TEJ sesji: KlientPasa chowa wrota (jak dotąd), a tu w ich miejscu stoją lokalne kopie
		  z kłódką i niewidzialną zaporą; po walce (kamera znów za graczem) strażnik „wyrzuca” klucz — klucz spada na
		  ziemię przed kotem i tam leży (stan „lezy”); gdy gracz podejdzie do klucza, kot go podnosi („podnosi” → „niesie”);
		  gdy kot z kluczem podejdzie pod bramę — scenka otwarcia (ScenkaKrainy.scenka); pod bramą bez klucza — klucz
		  sam leci do łapy tuż przed scenką (Paweł 29.11: „dropi klucz… postać zbierze sobie ten klucz i wsadza go do dziury”);
		• strażnik pokonany wcześniej (atrybut już przy wejściu): wrota stoją otwarte (kopie na zawiasach), bez kłódki.
	Haczyki testowe: Sygnaly/SterowanieKlienta ("stan" · "klucz", id · "podnies", id · "scenka", id · "zamknij", id).
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local kontener = script.Parent
local D = require(kontener.Moduly.DaneBramKrain)
local SK = require(kontener.Moduly.ScenkaKrainy)
local sterowanie = kontener.Sygnaly.SterowanieKlienta
local gracz = Players.LocalPlayer
local P = "[BramyKrain] "

-- dane dla modułów ScenkaBramy / KotScenki (dymek, dźwięki, modele krainy)
local function daneKrainy(cfg)
	return { dymek = D.dymek, dzwieki = D.dzwieki, modele = cfg.modele, teksty = D.teksty, scena = D.scena }
end

-- id → { cfg, Dk, b, o, stan, od = czas }; stan: "zamknieta" | "czeka_na_klucz" | "klucz" (wyrzut trwa) | "lezy" (klucz na
-- ziemi) | "podnosi" | "niesie" | "scenka" | "otwarta"
local bramy = {}
local W_TRAKCIE = { klucz = true, podnosi = true, scenka = true }

local function pokonany(cfg)
	return gracz:GetAttribute(cfg.atrybut) == true
end

local function przygotuj(w)
	if w.b and w.b.wrota.Parent then
		return true
	end
	local b = SK.brama(w.cfg)
	if not b then
		return false
	end
	w.b = b
	return true
end

local function ustaw(w, stan)
	w.stan = stan
	w.od = os.clock()
	kontener:SetAttribute("Brama_" .. w.cfg.id, stan)
end

-- gracz przy bramie / arenie tej krainy (przegląd 30.11.2026): świeża wygrana i wyrzut klucza tylko tutaj — postęp
-- wczytany z zapisu przy wejściu do gry (gracz w miasteczku) albo klucz po szybkim teleporcie nie grają scenek daleko
local BLISKO_BRAMY = 140
local function przyBramie(w): boolean
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	if not (hrp and hrp:IsA("BasePart") and w.b) then
		return false
	end
	local p = hrp.Position
	return Vector3.new(p.X - w.b.przed.X, 0, p.Z - w.b.przed.Z).Magnitude <= BLISKO_BRAMY
end

local function odswiez(w)
	if W_TRAKCIE[w.stan] then
		return
	end
	-- do wczytania profilu atrybuty Pokonal* są jeszcze false — nie oceniamy bram (inaczej postęp z zapisu wyglądał
	-- chwilę później jak świeża wygrana)
	if gracz:GetAttribute("StanGraczaWczytany") == false then
		return
	end
	if not przygotuj(w) then
		return
	end
	local b = w.b
	if not pokonany(w.cfg) then
		if w.stan ~= "zamknieta" then
			SK.zdejmij(w.o)
			w.o = nil
		end
		if not w.o then
			local ok, o = pcall(SK.nakladka, b, w.Dk)
			if ok then
				w.o = o
			else
				warn(P .. w.cfg.id .. ": " .. tostring(o))
			end
		end
		ustaw(w, "zamknieta")
	elseif w.stan == nil then
		-- strażnik pokonany wcześniej: wrota stoją otwarte, bez kłódki i łańcucha
		local ok, o = pcall(function()
			local o = { folder = Instance.new("Folder"), schowane = {}, korpus = {}, ogniwa = {}, skrzydla = {} }
			o.folder.Name = "BramaKrainy_" .. w.cfg.id
			o.folder.Parent = workspace
			SK.skrzydla(b, o, "otwarte")
			return o
		end)
		if ok then
			w.o = o
		end
		ustaw(w, "otwarta")
	elseif w.stan == "zamknieta" and przyBramie(w) then
		-- strażnik pokonany teraz: kopie zamkniętych wrót z kłódką i zaporą, klucz po walce
		pcall(SK.skrzydla, b, w.o, "zamkniete")
		ustaw(w, "czeka_na_klucz")
	elseif w.stan == "zamknieta" then
		-- pokonany, ale gracz daleko od bramy (np. postęp wczytany z zapisu): wrota od razu otwarte, bez scenki
		SK.zdejmij(w.o)
		w.o = nil
		local ok, o = pcall(function()
			local o = { folder = Instance.new("Folder"), schowane = {}, korpus = {}, ogniwa = {}, skrzydla = {} }
			o.folder.Name = "BramaKrainy_" .. w.cfg.id
			o.folder.Parent = workspace
			SK.skrzydla(b, o, "otwarte")
			return o
		end)
		if ok then
			w.o = o
		end
		ustaw(w, "otwarta")
	end
end

for _, cfg in D.bramy do
	local w = { cfg = cfg, Dk = nil, b = nil, o = nil, stan = nil }
	w.Dk = daneKrainy(cfg)
	bramy[cfg.id] = w
	gracz:GetAttributeChangedSignal(cfg.atrybut):Connect(function()
		odswiez(w)
	end)
end

local function graj(w, co)
	if W_TRAKCIE[w.stan] then
		return false
	end
	if not przygotuj(w) then
		return false
	end
	if not w.o then
		w.o = SK.nakladka(w.b, w.Dk)
	end
	if co == "klucz" then
		SK.skrzydla(w.b, w.o, "zamkniete")
		ustaw(w, "klucz")
		local ok = pcall(SK.wyrzutKlucza, w.b, w.Dk, w.o, kontener)
		ustaw(w, if not ok then "czeka_na_klucz" elseif w.o.lezy then "lezy" else "niesie")
		return ok
	elseif co == "podnies" then
		if not (w.o.klucz and w.o.lezyPoz) then
			return false
		end
		ustaw(w, "podnosi")
		local ok = pcall(SK.podnies, w.b, w.Dk, w.o, kontener)
		ustaw(w, "niesie")
		return ok
	end
	ustaw(w, "scenka")
	local ok, wynik = pcall(SK.scenka, w.b, w.Dk, w.o, kontener)
	if not ok then
		warn(P .. "scenka " .. w.cfg.id .. ": " .. tostring(wynik))
	end
	ustaw(w, "otwarta")
	return ok and wynik
end

-- pętla: po walce wyrzut klucza, z kluczem pod bramą — scenka otwarcia
local spokojOd = os.clock()
RunService.Heartbeat:Connect(function()
	local kam = workspace.CurrentCamera
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	if kam.CameraType ~= Enum.CameraType.Custom or not hrp then
		spokojOd = os.clock()
		return
	end
	for _, w in bramy do
		if w.stan == "czeka_na_klucz" and os.clock() - spokojOd > D.scena.spokoj_s and os.clock() - w.od > D.scena.spokoj_s
			and przyBramie(w) then -- klucz wylatuje od strażnika tylko przy jego bramie
			task.spawn(graj, w, "klucz")
		elseif (w.stan == "niesie" or w.stan == "lezy") and w.b and os.clock() - w.od > 0.5 then
			local d = Vector3.new(hrp.Position.X - w.b.przed.X, 0, hrp.Position.Z - w.b.przed.Z).Magnitude
			local lp = w.o and w.o.lezyPoz
			if w.stan == "lezy" and lp and (Vector3.new(hrp.Position.X - lp.X, 0, hrp.Position.Z - lp.Z).Magnitude <= SK.PODNIESIENIE) then
				task.spawn(graj, w, "podnies") -- gracz podszedł do leżącego klucza
			elseif d <= D.scena.start_zasieg then
				task.spawn(graj, w, "scenka") -- (bez klucza w łapie: scenka najpierw ściąga klucz z ziemi)
			end
		end
	end
end)

task.spawn(function()
	while true do
		for _, w in bramy do
			if w.stan == nil or w.stan == "zamknieta" or not (w.b and w.b.wrota.Parent) then
				pcall(odswiez, w)
			end
		end
		task.wait(2)
	end
end)

-- haczyki testowe: "stan" → opis bram (z położeniem leżącego klucza); "klucz", id → wyrzut klucza od razu; "podnies", id →
-- podniesienie od razu; "scenka", id → scenka otwarcia od razu; "zamknij", id → brama znów zamknięta u klienta (nakładka od
-- nowa, bez względu na atrybut — tylko do prób)
sterowanie.OnInvoke = function(co, id)
	if co == "stan" then
		local w = {}
		for k, x in bramy do
			local lp = x.o and x.o.lezyPoz
			w[k] = { stan = x.stan, mapa = x.b ~= nil, pokonany = pokonany(x.cfg), klucz = x.o ~= nil and x.o.klucz ~= nil,
				przed = if x.b then { x.b.przed.X, x.b.przed.Y, x.b.przed.Z } else nil,
				lezy = if (lp and x.o.lezy) then { lp.X, lp.Y, lp.Z } else nil,
				etap = kontener:GetAttribute("BramaKrainyEtap") }
		end
		return w
	end
	local w = bramy[id]
	if not w then
		return false
	end
	if co == "klucz" or co == "podnies" or co == "scenka" then
		task.spawn(graj, w, co)
		return true
	elseif co == "zamknij" then
		SK.zdejmij(w.o)
		w.o = nil
		w.stan = nil
		w.b = nil
		if przygotuj(w) then
			w.o = SK.nakladka(w.b, w.Dk)
			SK.skrzydla(w.b, w.o, "zamkniete")
			ustaw(w, "czeka_na_klucz")
		end
		return true
	end
	return false
end

kontener:SetAttribute("KlientBramKrainGotowy", true)
