--[[
	PokazPotworow — potwory Pustyni na mapie, zanim dostaną prawdziwe walki (swiat/pustynia_potwory/do_gry/wdroz.py).

	Tylko wygląd, po stronie klienta: potwory krążą po węzłach swoich stref, przystają, a gdy gracz podejdzie, stają do
	niego przodem i pokazują po kolei ruchy walki. Nic nie wysyła do serwera, nie zadaje obrażeń i nie rusza zapisów.
	Rig: Aktorzy/<klucz> (ten sam szablon co w walkach), klipy: moduł Klipy z TestWalki2.
]]
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
if not RunService:IsStudio() then
	return -- kraina zamknięta dla graczy: w opublikowanej grze pokaz nie działa
end
local kontener = script.Parent
-- 17.12.2026 (agent Karola): gdy stoi warstwa gry Pustyni (Workspace/PustyniaPasGra, swiat/pustynia_pas_gra), potwory
-- na mapie wystawia ona i z nimi się walczy — pokaz by je podwajał
local gra = workspace:WaitForChild("PustyniaPasGra", 5)
if gra and gra:GetAttribute("Wygenerowane") == true then
	return
end

local moduly = workspace:WaitForChild("TestWalki2", 60)
moduly = moduly and moduly:WaitForChild("Moduly", 30)
local modul = moduly and moduly:WaitForChild("Klipy", 30)
if not modul then
	return
end
local Klipy = require(modul) :: any

local Strefy = require(kontener:WaitForChild("Strefy")) :: any
local WIDAC, BLISKO = 260, 110 -- dalej niż WIDAC nic nie rysujemy; dalej niż BLISKO liczymy co drugą klatkę
local PODEJSCIE = { kamienny_sfinks = 20, straznik_klepsydry = 27 }
local KOLEJNOSC = { "atak", "umiejetnosc", "kamienna_skora", "bariera", "ogluszajace_uderzenie", "skupienie", "kula_ognia",
	"przekrecenie", "unik", "trafienie", "wiwat", "upadek" }

local widok = Instance.new("Folder")
widok.Name = "PustyniaPotworyWidok"
widok.Parent = workspace

local potwory = {}
for _, strefa in Strefy do
	local szablon = kontener.Aktorzy:FindFirstChild(strefa.klucz)
	local zrodlo = kontener.Dane:FindFirstChild(strefa.klucz)
	if szablon and zrodlo then
		local dane = require(zrodlo) :: any
		local wezly, razem = {}, 0
		for i, w in strefa.wezly do
			wezly[i] = Vector3.new(w[1], w[2], w[3])
		end
		for i, w in wezly do
			razem += (wezly[i % #wezly + 1] - w).Magnitude
		end
		local pokaz = {}
		for _, n in KOLEJNOSC do
			if dane.klipy[n] then
				table.insert(pokaz, n)
			end
		end
		local ruch = dane.klipy.ruch
		for nr = 1, strefa.naraz do
			local model = szablon:Clone()
			model.Name = strefa.klucz .. "_" .. nr
			local s = razem * (nr - 1) / strefa.naraz
			local p = { model = model, dane = dane, wezly = wezly, razem = razem, s = s, pokaz = pokaz, nr = nr - 1,
				predkosc = if ruch then dane.krok * ruch.fps / ruch.dl else 0, stan = "", strefa = strefa,
				zasieg = PODEJSCIE[strefa.klucz] or 16, koniec = 0, klatka = nr, los = Random.new(nr * 977),
				kier = if strefa.patrz then Vector3.new(strefa.patrz[1], 0, strefa.patrz[2]) else nil }
			p.poz = wezly[1]
			p.klipy = Klipy.nowy(model, dane, { reczny = true })
			table.insert(potwory, p)
		end
	end
end

local function naPetli(p, s: number): (Vector3, Vector3)
	s %= math.max(p.razem, 1e-3)
	for i, w in p.wezly do
		local n = p.wezly[i % #p.wezly + 1]
		local d = (n - w).Magnitude
		if s <= d and d > 0 then
			return w:Lerp(n, s / d), (n - w).Unit
		end
		s -= d
	end
	return p.wezly[1], Vector3.xAxis
end

local function stan(p, nazwa: string, klip: string?, petla: boolean, przejscie: number?)
	p.stan = nazwa
	if klip and p.dane.klipy[klip] then
		p.klipy:graj(klip, { petla = petla, przejscie = przejscie or 0.2 })
	end
end

-- poza między ciosami: Sfinks w walce stoi na czterech łapach, a w spoczynku siada (idle)
local function postawa(p): string
	return if p.dane.klipy.postawa then "postawa" else "idle"
end

-- czy ktoś z tej samej strefy stoi tuż przed nami na pętli
local function zajeteZPrzodu(p): boolean
	for _, q in potwory do
		if q ~= p and q.strefa == p.strefa then
			local d = (q.s - p.s) % p.razem
			if d > 0 and d < 13 then
				return true
			end
		end
	end
	return false
end

-- pokaz ruchów robi jeden potwór naraz; reszta strefy patrzy na gracza
local function innyWalczy(p): boolean
	for _, q in potwory do
		if q ~= p and q.strefa == p.strefa and (q.stan == "cios" or q.stan == "oddech" or q.stan == "lezy") then
			return true
		end
	end
	return false
end

local function myslenie(p, teraz: number, dt: number, gracz: Vector3?)
	local odl = if gracz then ((gracz - p.poz) * Vector3.new(1, 0, 1)).Magnitude else math.huge
	local walka = p.stan == "cios" or p.stan == "oddech" or p.stan == "lezy"
	if walka then
		if p.stan ~= "lezy" and gracz and odl > 0.5 then
			p.kier = (gracz - p.poz) * Vector3.new(1, 0, 1) / odl
		end
		if teraz < p.koniec then
			return
		end
		if p.stan == "cios" and p.ostatni == "upadek" then
			p.stan, p.koniec = "lezy", teraz + 1.6
		elseif p.stan ~= "oddech" then
			stan(p, "oddech", postawa(p), true, if p.stan == "lezy" then 0.7 else 0.25)
			p.koniec = teraz + (if p.ostatni == "upadek" then 1.6 else 0.9)
		elseif odl > p.zasieg * 1.35 then
			p.stan = ""
		else
			p.nr = p.nr % #p.pokaz + 1
			p.ostatni = p.pokaz[p.nr]
			local k = p.dane.klipy[p.ostatni]
			stan(p, "cios", p.ostatni, k.petla, 0.12)
			p.koniec = teraz + k.dl / k.fps * (if k.petla then 2 else 1)
		end
		return
	end
	if odl < p.zasieg and innyWalczy(p) then
		if p.stan ~= "stoi" then
			stan(p, "stoi", postawa(p), true, 0.3)
		end
		p.koniec = teraz + 0.5
		p.kier = if odl > 0.5 then ((gracz :: Vector3) - p.poz) * Vector3.new(1, 0, 1) / odl else p.kier
		return
	end
	if odl < p.zasieg then
		local powitanie = p.dane.klipy.ryk and "ryk"
		if p.dane.klipy.przebudzenie and (p.stan == "siada" or p.stan == "siedzi") then
			powitanie = "przebudzenie" -- klip zaczyna się z siadu; w marszu od razu staje do walki
		end
		if powitanie and not p.przywital then
			p.przywital, p.ostatni = true, powitanie
			stan(p, "cios", powitanie, false, 0.15)
			p.koniec = teraz + p.dane.klipy[powitanie].dl / p.dane.klipy[powitanie].fps
		else
			stan(p, "oddech", postawa(p), true, 0.25)
			p.koniec = teraz + 0.5
		end
		return
	end
	p.przywital = false
	if p.razem < 1 or p.predkosc <= 0 then -- strażnik pilnuje swojego miejsca
		if p.stan ~= "stoi" then
			stan(p, "stoi", "idle", true)
			p.kier = Vector3.new(p.strefa.patrz[1], 0, p.strefa.patrz[2])
		end
	elseif p.stan == "idzie" then
		p.s = (p.s + p.predkosc * dt) % p.razem
		if teraz > p.koniec or zajeteZPrzodu(p) then
			if p.dane.klipy.siada then
				stan(p, "siada", "siada", false, 0.25)
				p.koniec = teraz + p.dane.klipy.siada.dl / p.dane.klipy.siada.fps
			else
				stan(p, "stoi", "idle", true, 0.3)
				p.koniec = teraz + p.los:NextNumber(2, 4.5)
			end
		end
	elseif p.stan == "siada" or p.stan == "siedzi" or p.stan == "wstaje" then
		if teraz > p.koniec then
			if p.stan == "siada" then
				stan(p, "siedzi", "idle", true, 0.1)
				p.koniec = teraz + p.los:NextNumber(5, 8)
			elseif p.stan == "siedzi" then
				stan(p, "wstaje", "wstaje", false, 0.15)
				p.koniec = teraz + p.dane.klipy.wstaje.dl / p.dane.klipy.wstaje.fps
			else
				p.stan = ""
			end
		end
	elseif p.stan ~= "stoi" or (teraz > p.koniec and not zajeteZPrzodu(p)) then
		stan(p, "idzie", "ruch", true, 0.3)
		p.koniec = teraz + p.los:NextNumber(6, 13)
	end
	if p.stan == "idzie" then
		p.poz, p.kier = naPetli(p, p.s)
	end
end

for _, p in potwory do
	if p.razem >= 1 then
		p.poz, p.kier = naPetli(p, p.s)
	end
	p.patrzy = p.kier or Vector3.xAxis
end

RunService.PreSimulation:Connect(function(dt: number)
	local kamera = workspace.CurrentCamera
	local postac = Players.LocalPlayer and Players.LocalPlayer.Character
	local gracz = if postac then postac:GetPivot().Position else nil
	local oko = if kamera then kamera.CFrame.Position else Vector3.zero
	local teraz = os.clock()
	for _, p in potwory do
		local d = (oko - p.poz).Magnitude
		if d > WIDAC or kontener:GetAttribute("Walka") then -- w czasie próbnej walki scena ma własnego potwora
			if p.model.Parent then
				p.model.Parent = nil
			end
			continue
		end
		if not p.model.Parent then
			p.model.Parent = widok
		end
		p.klatka += 1
		p.dt = (p.dt or 0) + dt
		if d > BLISKO and p.klatka % 2 == 0 then
			continue
		end
		local krok = math.min(p.dt, 0.1)
		p.dt = 0
		myslenie(p, teraz, krok, gracz)
		if p.kier then -- płynny obrót najkrótszą drogą
			local a = math.atan2(p.patrzy.X, p.patrzy.Z)
			local roznica = (math.atan2(p.kier.X, p.kier.Z) - a + math.pi) % (2 * math.pi) - math.pi
			a += roznica * (1 - math.exp(-6 * krok))
			p.patrzy = Vector3.new(math.sin(a), 0, math.cos(a))
		end
		p.model:PivotTo(CFrame.lookAt(p.poz, p.poz + p.patrzy))
		p.klipy:krok(krok)
		p.klipy:zastosuj()
	end
end)
