--[[
	KlientBramKrain — bramy na końcu krain u klienta (Script, RunContext = Client, w kontenerze Workspace/BramyKrain;
	budowa: swiat/bramy_krain/zbuduj.py). Propozycja 29.11.2026 (polecenie Pawła: animacje otwierania pozostałych bram
	w duchu Bramy Leśnej); przebieg od 3.12.2026 (rozmowa z przewodnikiem 2.12): po strażniku jedna scenka na wzór sceny
	z królem — klucz wypada ze strażnika, kot go podnosi i otwiera nim bramę, od razu przelot przez krainę za bramą.
	Klucz nie trafia do gracza (sesja 30.11) — jest tylko w scenie. Wariant odwracalny: pakiety krain bez zmian,
	usunięcie kontenera przywraca dzisiejsze bramy.

	Sygnał: wygraną rozstrzyga serwer pasa krainy — ustawia atrybut gracza strażnika (np. PokonalStraznikaLasu = true).
	Dla każdej bramy z DaneBramKrain.bramy (mapa i dane z kontenera gry krainy):
		• strażnik niepokonany: na wrotach kłódka i łańcuch krainy z Blendera (żaba Bagna, wąż Dżungli) zamiast klocka;
		• strażnik pokonany W TEJ sesji, gdy gracz jest w tej krainie: KlientPasa chowa wrota (jak dotąd), a tu w ich
		  miejscu stoją lokalne kopie z kłódką i niewidzialną zaporą (stan „czeka”). Gdy gracz nie walczy i nie ogląda
		  innej scenki (kamera za graczem od D.scena.spokoj_s s, bez przelotu, chmur i blokady walki) i jest w krainie
		  bramy (prostokąt DanePasa.wejscie), gra jedna scenka (ScenkaKrainy.otwarcie): klucz wypada z miejsca
		  strażnika przed kota, kot go podnosi, idzie do bramy (daleko — cięcie pod kłódkę), wbija klucz, kłódka pęka,
		  wrota się otwierają, zaraz potem przelot przez krainę za bramą (serwer cutscenki zapisuje „widział”), kamera
		  wraca za gracza. Gracz poza krainą (np. teleport zaraz po wygranej) — scenka czeka na jego powrót;
		• strażnik pokonany wcześniej (atrybut już przy wejściu albo postęp wczytany z zapisu, gdy gracz jest poza tą
		  krainą): wrota stoją otwarte (kopie na zawiasach), bez kłódki i bez sekwencji.
	Haczyki testowe: Sygnaly/SterowanieKlienta ("stan" · "sekwencja", id · "zamknij", id).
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
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener.Sygnaly.SterowanieKlienta
-- @/proby
local gracz = Players.LocalPlayer
local P = "[BramyKrain] "

-- dane dla modułów ScenkaBramy / KotScenki (dymek, dźwięki, modele krainy)
local function daneKrainy(cfg)
	return { dymek = D.dymek, dzwieki = D.dzwieki, modele = cfg.modele, teksty = D.teksty, scena = D.scena }
end

-- id → { cfg, Dk, b, o, stan, od = czas }; stan: "zamknieta" | "czeka" (strażnik pokonany, sekwencja przed nami) |
-- "sekwencja" | "otwarta"
local bramy = {}
local trwa = false -- sekwencja jednej z bram w toku (dwie naraz nigdy)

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

local function pozycja(): Vector3?
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	return if hrp and hrp:IsA("BasePart") then hrp.Position else nil
end

-- gracz w krainie tej bramy (prostokąt wejścia z DanePasa; bez niego — 140 st od przedbramia, jak dawniej)
local function wKrainie(w): boolean
	local p = pozycja()
	if not (p and w.b) then
		return false
	end
	local r = w.b.DP.wejscie
	if type(r) == "table" and r.x1 then
		return p.X >= math.min(r.x1, r.x2) and p.X <= math.max(r.x1, r.x2) and p.Z >= math.min(r.z1, r.z2)
			and p.Z <= math.max(r.z1, r.z2)
	end
	return Vector3.new(p.X - w.b.przed.X, 0, p.Z - w.b.przed.Z).Magnitude <= 140
end

local function otwarte(w)
	SK.zdejmij(w.o, true) -- brama otwarta: oryginalna kłódka, łańcuch i czarne pasy zostają schowane (wrota chowa KlientPasa)
	w.o = nil
	local ok, o = pcall(function()
		local o = { folder = Instance.new("Folder"), schowane = {}, korpus = {}, ogniwa = {}, skrzydla = {} }
		o.folder.Name = "BramaKrainy_" .. w.cfg.id
		o.folder.Parent = workspace
		SK.skrzydla(w.b, o, "otwarte")
		return o
	end)
	if ok then
		w.o = o
	end
	ustaw(w, "otwarta")
end

local function odswiez(w)
	if w.stan == "sekwencja" or w.stan == "czeka" then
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
		otwarte(w) -- strażnik pokonany wcześniej: wrota stoją otwarte, bez kłódki i łańcucha
	elseif w.stan == "zamknieta" and wKrainie(w) and w.o then
		-- strażnik pokonany teraz: kopie zamkniętych wrót z kłódką i zaporą; sekwencja, gdy będzie spokój
		pcall(SK.skrzydla, b, w.o, "zamkniete")
		ustaw(w, "czeka")
	elseif w.stan == "zamknieta" then
		otwarte(w) -- pokonany, ale gracz poza krainą (np. postęp wczytany z zapisu w miasteczku): bez sekwencji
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

local function graj(w)
	if trwa or w.stan == "sekwencja" or not przygotuj(w) then
		return false
	end
	trwa = true
	if not w.o then
		w.o = SK.nakladka(w.b, w.Dk)
	end
	SK.skrzydla(w.b, w.o, "zamkniete")
	ustaw(w, "sekwencja")
	local ok, wynik = pcall(SK.otwarcie, w.b, w.Dk, w.o, kontener)
	if not ok then
		warn(P .. "sekwencja " .. w.cfg.id .. ": " .. tostring(wynik))
		pcall(SK.skrzydla, w.b, w.o, "otwarte")
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	end
	ustaw(w, "otwarta")
	trwa = false
	return ok and wynik
end

-- spokój: kamera za graczem, żywa postać, bez przelotu krainy, przejścia przez chmury i blokady walki
local function zajety(): boolean
	local kam = workspace.CurrentCamera
	local hum = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
	if kam.CameraType ~= Enum.CameraType.Custom or not hum or hum.Health <= 0 then
		return true
	end
	if gracz:GetAttribute("BlokadaWalki") == true then
		return true
	end
	local c = workspace:FindFirstChild("CutscenkaBiomu")
	if c and c:GetAttribute("KlientTrwa") == true then
		return true
	end
	local ch = workspace:FindFirstChild("TeleportChmury")
	return ch ~= nil and ch:GetAttribute("Trwa") == true
end

-- pętla: strażnik pokonany, gracz w krainie i spokój od D.scena.spokoj_s s — sekwencja otwarcia z przelotem
local spokojOd = os.clock()
RunService.Heartbeat:Connect(function()
	if trwa or zajety() then
		spokojOd = os.clock()
		return
	end
	for _, w in bramy do
		if w.stan == "czeka" and os.clock() - spokojOd > D.scena.spokoj_s and os.clock() - w.od > D.scena.spokoj_s
			and os.clock() - (w.proba or 0) > 1 and wKrainie(w) then
			w.proba = os.clock() -- najwyżej jedna próba na sekundę (np. gdy brama jeszcze się nie wczytała)
			task.spawn(graj, w)
			break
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

-- haczyki testowe: "stan" → opis bram; "sekwencja", id → sekwencja otwarcia od razu (bez czekania na spokój);
-- "zamknij", id → brama znów zamknięta u klienta, jak tuż po wygranej (nakładka od nowa, stan „czeka” — sekwencja
-- ruszy sama przy spokoju; tylko do prób, bez względu na atrybut)
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
-- ile czarnych pasów „Szczelina” z oryginalnych skrzydeł jest jeszcze widocznych (po nakładce: 0)
local function szczelinyWidoczne(x): number?
	if not x.b then
		return nil
	end
	local n = 0
	for _, p in x.b.szczeliny do
		if p.Parent and p.LocalTransparencyModifier < 0.99 then
			n += 1
		end
	end
	return n
end

sterowanie.OnInvoke = function(co, id)
	if co == "stan" then
		local w = {}
		for k, x in bramy do
			w[k] = { stan = x.stan, mapa = x.b ~= nil, pokonany = pokonany(x.cfg), wKrainie = wKrainie(x),
				szczeliny = if x.b then #x.b.szczeliny else nil, szczelinyWidoczne = szczelinyWidoczne(x),
				zwlok = kontener:GetAttribute("BramaKrainyZwlok"),
				zwlokJest = x.o ~= nil and x.o.folder ~= nil and x.o.folder.Parent ~= nil
					and x.o.folder:FindFirstChild("ZwlokStraznika") ~= nil,
				przed = if x.b then { x.b.przed.X, x.b.przed.Y, x.b.przed.Z } else nil,
				zapora = x.o ~= nil and x.o.zapora ~= nil, etap = kontener:GetAttribute("BramaKrainyEtap"),
				klucz = x.o ~= nil and x.o.folder ~= nil and (x.o.folder:FindFirstChild("BramaKlucz") ~= nil
					or x.o.folder:FindFirstChild("Klucz trzon") ~= nil), -- (klucz z Blendera albo z klocków)
				czasy = kontener:GetAttribute("BramaKrainyCzasy") }
		end
		return w
	end
	local w = bramy[id]
	if not w then
		return false
	end
	if co == "sekwencja" then
		task.spawn(graj, w)
		return true
	elseif co == "zamknij" then
		SK.zdejmij(w.o)
		w.o = nil
		w.stan = nil
		w.b = nil
		if przygotuj(w) then
			w.o = SK.nakladka(w.b, w.Dk)
			SK.skrzydla(w.b, w.o, "zamkniete")
			ustaw(w, "czeka")
		end
		return true
	end
	return false
end
-- @/proby

kontener:SetAttribute("KlientBramKrainGotowy", true)
