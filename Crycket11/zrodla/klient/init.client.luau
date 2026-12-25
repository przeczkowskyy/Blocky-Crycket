--!optimize 2
-- CRYCKET 11: pętla gry u klienta. Lobby (sklepy, trening, notatniki, zagrody) → brama → prywatna strefa (szczęście, obrońcy, strzał skillem) → zwierzak.
-- Ten plik prowadzi kotka i przełącza tryby; wyniki, monety i losowania liczy serwer (Stan.luau rozmawia z nim).
-- Tryby (g.tryb): lobby → trening | notatnik → lobby; pasy; boisko → zamach → scena → otwieranie → boisko.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")
local Wspolne = RS:WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local Crycket = RS:WaitForChild("Crycket")
for _, x in { "Backpack", "PlayerList", "EmotesMenu", "Health" } do pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType[x], false) end
local Interfejs = require(script:WaitForChild("Interfejs"))
local Skille = require(Crycket:WaitForChild("Skille"))
Interfejs.podpis("CRYCKET 11")
Interfejs.pas(1, Skille.STREFY.lobby) -- pasy zasłaniają ekran, aż lobby i kotek będą gotowe

local L = require(Wspolne:WaitForChild("Klocki"))
local Dane = require(Crycket:WaitForChild("BoiskoDane"))
local LobbyDane = require(Crycket:WaitForChild("LobbyDane"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local Skladanka = require(Crycket:WaitForChild("Skladanka"))
local Postac = require(Crycket:WaitForChild("Postac"))
local Boisko = require(Crycket:WaitForChild("Boisko"))
local Lobby = require(Crycket:WaitForChild("Lobby"))
local Stan = require(script:WaitForChild("Stan"))
local Aura = require(script:WaitForChild("Aura"))
local Dzwiek = require(script:WaitForChild("Dzwiek"))
local Rzeczy = require(script:WaitForChild("Rzeczy"))
local Trening = require(script:WaitForChild("Trening"))
local Inni = require(script:WaitForChild("Inni"))
local Podpowiedzi = require(script:WaitForChild("Podpowiedzi"))
local Obroncy = require(script:WaitForChild("Obroncy"))
local Otwieranie = require(script:WaitForChild("Otwieranie"))
local hud, pokaz, B = Interfejs.hud, Interfejs.pokaz, Interfejs.B
pokaz.naLitere = Dzwiek.litera
local gladko, mix = L.gladko, L.mix
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, min, max, abs, exp, rad = math.sin, math.cos, math.pi, math.min, math.max, math.abs, math.exp, math.rad
local ZERO, Y, PLASKO = Vector3.zero, Vector3.yAxis, V3(1, 0, 1)
local BC, RP = Dane.CF, Dane.RP
local CI = BC:Inverse()
local skrot = Liczby.skrot
local gracz = Players.LocalPlayer
local kamera = workspace.CurrentCamera

-- grafiki okien ładują się od razu, żeby pierwsze otwarcie sklepu nie pokazało pustych kart
task.spawn(function()
	local g = {}
	for _, id in require(Crycket:WaitForChild("Grafiki")) do table.insert(g, id) end
	game:GetService("ContentProvider"):PreloadAsync(g)
end)

---------------------------------------------------------------- ustawienia
local KROK = 5.6 -- długość pełnego kroku
local DYSTANS, KAT_MAX = 21, rad(52) -- najbliższe miejsce strzału i największy kąt do bramki; kotek najpierw tam odskakuje
local PAS = 0.42 -- jak długo pasy zakrywają ekran
local PROGI = { 1 / 3, 2 / 3, 1 } -- część szczęścia strefy → poziom aury
local BARWY = { Color3.fromRGB(110, 232, 120), Color3.fromRGB(84, 200, 255), Color3.fromRGB(255, 206, 60) }

---------------------------------------------------------------- światło
local SWIATLO = {
	FogStart = 5000, FogEnd = 10000, ClockTime = 14, GeographicLatitude = 60, Brightness = 1.35,
	Ambient = Color3.fromRGB(158, 146, 168), OutdoorAmbient = Color3.fromRGB(158, 146, 168),
	EnvironmentDiffuseScale = 0, EnvironmentSpecularScale = 0, GlobalShadows = false,
}
local bloom = Instance.new("BloomEffect")
bloom.Name, bloom.Intensity, bloom.Size, bloom.Threshold, bloom.Parent = "BloomBoiska", 0.10, 18, 1.8, Lighting
local function swiatlo() for k, v in SWIATLO do Lighting[k] = v end end
swiatlo()

---------------------------------------------------------------- stan gry
local st -- stan z serwera (Stan.teraz)
local g = {
	tryb = "pasy", t = 0,
	p = LobbyDane.START, v = ZERO, kat = LobbyDane.KAT or 0, faza = 0, skret = 0, bieg = 0, stopa = 0, ra = 0, sm = 0, wz = 0, tr = 0, -- kotek (kat 0 = twarzą do −Z)
	pp = Dane.PILKA, pv = ZERO, obr = CF(), ma = false, chwyt = 0, wolnaOd = 0, trafy = 0, -- piłka
	bx = 0, bv = 0, fazaB = 0, droga = 0, poziom = 0, tlum = 0, smutek = 0, fokus = Dane.START, widac = 0, szcz = 1,
	strzalOd = -99, -- chwila ostatniego strzału
	strefa = nil, -- wpis z Katalogu, gdy kotek jest na boisku
}
local lobby, boisko, obroncy, inni, trening, aura
local boiskoId
local kotek, bramkarz, para -- para: skill, który właśnie gra
local buty = Rzeczy.buty()
local notes -- notatnik w łapce: { m = model, id }
local otw -- otwieranie kapsuły

---------------------------------------------------------------- kotki w strojach, budowane raz
local koty = {}
local function kot(rodzaj, id)
	local klucz = rodzaj .. id
	while koty[klucz] == "budowa" do task.wait() end
	if not koty[klucz] then
		koty[klucz] = "budowa"
		local ok, k = pcall(function() return Postac.nowa(Skladanka.dane(rodzaj, id), nil, rodzaj == "Ataki" and Skille.A[id].szalik) end)
		if not ok then
			koty[klucz] = nil
			error(k)
		end
		koty[klucz] = k
	end
	return koty[klucz]
end
local function skillId() -- założony skill; nieznany albo jeszcze bez animacji gra zwykłym kopnięciem
	local id = st and st.skill or "zwykly"
	return if Skladanka.jest("Ataki", id) then id else "zwykly"
end
local function wGrze() return g.tryb ~= "scena" end
local function ubierz(nowy)
	if kotek == nowy then return end
	if kotek then kotek:pokaz(false) end
	kotek = nowy
	if wGrze() then
		kotek:pokaz(true, workspace)
		buty:pokaz(workspace)
	end
end
local function przebierz() -- w strój założonego skilla; pierwsza budowa oddaje klatki, więc nie stoi w pętli gry
	task.spawn(function()
		local id = skillId()
		local k = kot("Ataki", id)
		if skillId() == id and wGrze() and g.tryb ~= "zamach" then ubierz(k) end
	end)
end

---------------------------------------------------------------- pasy: zasłaniają ekran, praca idzie pod nimi, potem odjeżdżają
local pas, pasBarwy, praca = 1, Skille.STREFY.lobby, nil
local function zaslon(barwy, podpis, f) -- f może oddawać klatki
	if pas > 0 then return false end
	pas, pasBarwy, praca = 0.001, barwy, f
	Interfejs.podpis(podpis)
	return true
end

---------------------------------------------------------------- skill w pogotowiu: buduje się w tle kilka sekund, potem ten sam gra wiele razy (cały efekt jest funkcją czasu)
local gotowa, zbedne = nil, {}
local czeka = false -- gracz strzelił, zanim skill się zbudował
local function klucz() -- jaka para jest teraz potrzebna
	if not g.strefa or not st then return nil end
	local w = workspace:GetAttribute("WymusWynik") -- do prób
	local gol = if w == "Gol" then true elseif w == "Obrona" then false else Wzory.czyGol(st, g.strefa)
	local ob = if Skladanka.jest("Obrony", g.strefa.obrona) then g.strefa.obrona else "tytan"
	return skillId() .. "|" .. ob .. "|" .. tostring(gol), skillId(), ob, gol
end
local function zbuduj(kl, atak, ob, gol)
	kot("Ataki", atak)
	kot("Obrony", ob)
	for proba = 1, 4 do -- brak pamięci na siatki mija po sprzątaniu
		local ok, x = pcall(Skladanka.zbuduj, atak, ob, gol, Wzory.silaRazem(st), g.strefa and g.strefa.sila or 1)
		if ok then
			x.klucz, x.skill = kl, Skille.A[atak]
			x.stan.bloom.Enabled = false
			x.stan:naBoisku({ G = BC * Dane.START })
			x.stan:ustaw(0, kamera.CFrame)
			x.stan:wejdzPoKawalku(workspace)
			return x
		end
		warn("Skill " .. kl .. " nie zbudował się, próba " .. proba .. ": " .. tostring(x))
		task.wait(proba)
	end
	return nil
end
local function robotnik()
	while true do
		task.wait()
		if g.tryb == "scena" or g.tryb == "zamach" or g.tryb == "otwieranie" then continue end -- w czasie skilla nic nie buduje się w tle
		local z = table.remove(zbedne)
		if z then
			Skladanka.zwolnij(z)
			continue
		end
		local kl, atak, ob, gol = klucz()
		if not kl or (gotowa and gotowa.klucz == kl) then continue end
		if gotowa then
			table.insert(zbedne, gotowa)
			gotowa = nil
			continue
		end
		workspace:SetAttribute("Gotowa", "")
		local x = zbuduj(kl, atak, ob, gol)
		if x then gotowa = x end
		workspace:SetAttribute("Gotowa", if x then kl else "blad") -- do prób
	end
end

---------------------------------------------------------------- lobby
local function schowajNotes()
	if notes then
		notes.m:usun()
		notes = nil
	end
	hud:zaznacz(if g.tryb == "trening" then 1 else nil)
end
local function stopTrening()
	if g.tryb ~= "trening" then return end
	trening:stop()
	g.tryb = "lobby"
	hud:zaznacz(nil)
end
local function wezNotes(id)
	if g.tryb ~= "lobby" and g.tryb ~= "trening" then return end
	stopTrening()
	schowajNotes()
	local m = Rzeczy.notatnik(id, workspace)
	if not m then return end
	notes = { m = m, id = id }
	local nr = table.find(st.notesy, id)
	hud:zaznacz(if nr and nr < Katalog.PASEK then nr + 1 else nil)
	Dzwiek.poziom(1)
end
local function slot(i)
	if g.tryb == "trening" and i == 1 then return stopTrening() end
	if g.tryb ~= "lobby" and g.tryb ~= "trening" then return end
	if i == 1 then
		schowajNotes()
		local w = kamera.CFrame.LookVector
		local kat = trening:start(g.t, g.p, math.atan2(-w.X, -w.Z) - rad(52), st.bramka) -- bokiem do kamery, żeby było widać kopnięcie
		if not kat then return hud:krzycz("NOT ENOUGH SPACE HERE", B.CZERWIEN) end
		g.tryb, g.v = "trening", ZERO
		hud:zaznacz(1)
	else
		local id = st.notesy[i - 1]
		if not id then return end
		if notes and hud.zazn == i then return schowajNotes() end
		wezNotes(id)
	end
end
-- otwarcie notatnika: serwer losuje, kotek przewraca strony, literki układają nazwę skilla
local function otworzNotes()
	local nr = notes and table.find(st.notesy, notes.id)
	if not nr or g.tryb ~= "lobby" then return end
	g.tryb, g.v, g.noteOd, g.noteW = "notatnik", ZERO, g.t, nil
	Interfejs.ekran("notatnik")
	task.spawn(function()
		local ok, w = Stan.akcja("otworzNotatnik", nr)
		if not ok then
			g.tryb = "lobby"
			Interfejs.ekran("lobby")
			schowajNotes()
			return hud:krzycz(tostring(w):upper(), B.CZERWIEN)
		end
		g.noteW = w
		pokaz:notatnik(g.t + 0.35, w, function() return if notes and notes.m.srodek then notes.m.srodek.Position + V3(0, 0.6, 0) else LobbyDane.CF * g.p end, function(zaloz)
			g.tryb = "lobby"
			schowajNotes()
			Interfejs.ekran("lobby")
			g.wracaKam = true
			if zaloz then
				aura:wybuch(g.t)
				task.spawn(Stan.akcja, "zaloz", "skille", w.skill)
				hud:krzycz(Katalog.wg.SKILLE[w.skill].nazwa:upper() .. " EQUIPPED!", Katalog.RZADKOSCI[w.rzadkosc].kolor)
			end
		end)
	end)
end
local function sklepObok() -- "buty" | "bramki" | "notatniki" | nil
	for id, s in LobbyDane.SKLEPY do if ((g.p - s.p) * PLASKO).Magnitude < s.r + 1 then return id end end
	return nil
end
local SKLEP = { buty = "OPEN BOOT SHOP", bramki = "OPEN GOAL SHOP", notatniki = "OPEN NOTEBOOKS" }

---------------------------------------------------------------- kamera lobby: zwykła kamera Robloxa krąży wokół niewidocznego punktu przy głowie kotka
local oko = Instance.new("Part")
oko.Name, oko.Anchored, oko.CanCollide, oko.CanQuery, oko.CanTouch, oko.Transparency, oko.Size = "Oko", true, false, false, false, 1, V3(1, 1, 1)
oko.Parent = workspace
local function kameraLobby(kat) -- kat: z której strony kotka stanie kamera (domyślnie za nim)
	local k = LobbyDane.KAMERA
	kat = kat or g.kat
	kamera.CameraType = Enum.CameraType.Scriptable
	local za = V3(sin(kat), 0, cos(kat))
	kamera.CFrame = LobbyDane.CF * CFrame.lookAt(g.p + za * 24 + Y * 12, g.p + Y * 4.2)
	kamera.FieldOfView = if k then k[3] else 55
	gracz.CameraMinZoomDistance, gracz.CameraMaxZoomDistance = 25, 25 -- na starcie zawsze ta sama odległość
	kamera.CameraSubject, kamera.CameraType = oko, Enum.CameraType.Custom
	task.delay(0.4, function() gracz.CameraMinZoomDistance, gracz.CameraMaxZoomDistance = 12, 44 end)
end

---------------------------------------------------------------- przejścia lobby ↔ strefa
local function doLobby()
	if obroncy then obroncy:pokaz(false) end
	if boisko then boisko:pokaz(false) end
	if bramkarz then bramkarz:pokaz(false) end
	local z = g.strefa
	g.strefa, g.ma, czeka = nil, false, false
	lobby:pokaz(true)
	swiatlo()
	local br = z and LobbyDane.BRAMY[z.id]
	g.p, g.v = if br then (br.cf * CF(0, 0, -9)).Position else LobbyDane.START, ZERO
	g.kat = if br then math.atan2(-br.cf.LookVector.X, -br.cf.LookVector.Z) else LobbyDane.KAT or 0
	aura:schowaj()
	oko.CFrame = LobbyDane.CF * CF(g.p + Y * 4.2)
	kameraLobby(if br then g.kat + pi else nil) -- po powrocie ze strefy kamera stoi od strony placu, nie w bramie
	task.spawn(Stan.akcja, "strefa", nil)
	g.tryb = "lobby"
	Interfejs.ekran("lobby")
end
local function naBoisko(strefa)
	stopTrening()
	schowajNotes()
	local ok, w = Stan.akcja("strefa", strefa.id)
	if not ok then
		hud:krzycz(tostring(w):upper(), B.CZERWIEN)
		return doLobby()
	end
	if boiskoId ~= strefa.id then
		if obroncy then obroncy:usun() end
		if boisko then boisko:usun() end
		boisko, obroncy = nil, nil
		boisko = Boisko.nowe(workspace, strefa.id)
		obroncy = Obroncy.nowe(workspace, strefa.id)
		boiskoId = strefa.id
	end
	local nowy = kot("Obrony", if Skladanka.jest("Obrony", strefa.obrona) then strefa.obrona else "tytan")
	if bramkarz and bramkarz ~= nowy then bramkarz:pokaz(false) end
	bramkarz = nowy
	bramkarz:pokaz(true, workspace)
	boisko:pokaz(true)
	obroncy:reset()
	obroncy:pokaz(true)
	lobby:pokaz(false)
	inni:ustaw(g.t, 0, false)
	if Otwieranie.przygotuj then task.spawn(Otwieranie.przygotuj, strefa.id) end
	g.strefa = strefa
	g.p, g.v, g.kat, g.pp, g.pv, g.ma, g.droga, g.szcz, g.poziom, g.bx, g.bv = Dane.START, ZERO, 0, Dane.PILKA, ZERO, false, 0, 1, 0, 0, 0
	g.fokus = V3(g.p.X * 0.86, 0, g.p.Z)
	g.tryb, g.wejscie = "boisko", g.t
	kamera.CameraType = Enum.CameraType.Scriptable
	Interfejs.ekran("boisko")
	hud:krzycz(strefa.nazwa, Skille.STREFY[strefa.id].b, 1.6)
end
Interfejs.hud.domA:Connect(function()
	if g.tryb == "boisko" and not Interfejs.wOknie() then
		if zaslon(Skille.STREFY.lobby, "LOBBY", doLobby) then g.tryb = "pasy" end
	end
end)

---------------------------------------------------------------- skill na boisku: efekt gra przy kotku i w bramce, ekran zostaje ten sam
local graDzwiek = false
local czasSceny, zanik = 0, nil -- czasSceny: sekundy gry od kopnięcia E
local function kamBoiska() return BC * CFrame.lookAt(g.fokus + V3(0, 13.5, 21), g.fokus + V3(0, 3.4, -8)) end
local function miejsceStrzalu(p) -- za blisko bramki albo z boku kotek najpierw odskakuje na dobre miejsce
	local pk = CI * p.modul.PK
	local d = g.p - V3(pk.X, 0, pk.Z)
	local kat = math.clamp(math.atan2(d.X, d.Z), -KAT_MAX, KAT_MAX)
	local r = math.clamp((d * PLASKO).Magnitude, DYSTANS, 84)
	return V3(math.clamp(pk.X + sin(kat) * r, -Dane.SZER + 1.4, Dane.SZER - 1.4), 0, min(pk.Z + cos(kat) * r, Dane.TYL - 2))
end
local function strzel()
	if g.tryb ~= "boisko" or Interfejs.wOknie() or pas > 0 then return end
	if not g.ma then return hud:krzycz("GET THE BALL FIRST!", B.ZLOTO, 0.9) end
	if not gotowa or gotowa.klucz ~= klucz() or g.t - g.strzalOd < Katalog.STRZAL.odstep + 0.3 then
		czeka = true
		return
	end
	czeka = false
	para = gotowa
	Skladanka.sily(para, Wzory.silaRazem(st), g.strefa.sila)
	g.tryb, g.zamach, g.skad, g.dokad, g.v = "zamach", 0, g.p, miejsceStrzalu(para), ZERO
	g.trwa = 0.30 + 0.022 * (g.dokad - g.p).Magnitude
	g.odp, g.strzalOd = nil, g.t
	aura:wybuch(g.t)
	Dzwiek.poziom(max(1, g.poziom))
	local nabite = g.szcz
	task.spawn(function()
		local ok, w = Stan.akcja("strzal", nabite)
		g.odp = if ok then w else { blad = w }
	end)
end
hud.strzal:Connect(strzel)
local function wejdz()
	g.tryb, czasSceny, g.policzone = "scena", 0, false
	local G = BC * g.p
	para.stan:naBoisku({ G = G, pilka = BC * g.pp, kot = L.pozy(kotek), bramkarz = L.pozy(bramkarz) })
	if para.skill.nastroj ~= "dzien" then boisko:nastroj(para.skill.nastroj or "noc", G, BC * Dane.BRAMKA.Position) end
	bloom.Enabled, para.stan.bloom.Enabled = false, true
	para.stan:wyjdzNaBoisko()
	para.stan:ustaw(0, kamera.CFrame)
	boisko:oddaj(true)
	kotek:pokaz(false)
	bramkarz:pokaz(false)
	obroncy:pokaz(false)
	aura:schowaj()
	hud:bramkarz(nil)
	Interfejs.ekran("scena")
	graDzwiek = pcall(Dzwiek.przygotuj, para.atak, para.obrona, para.gol, para.tempo) -- kłopot z nagraniem nie może zatrzymać strzału
end
local function poStrzale() -- znów zwykłe bieganie, szczęście od zera
	g.tryb, g.droga, g.szcz, g.poziom, g.ma, g.v, g.pv = "boisko", 0, 1, 0, false, ZERO, ZERO
	g.wolnaOd = 0
	obroncy:reset()
	obroncy:pokaz(true)
	kamera.CameraType, kamera.FieldOfView = Enum.CameraType.Scriptable, 50
	Interfejs.ekran("boisko")
end
local function wyjdz() -- koniec sceny: kotek i piłka zostają dokładnie tam, gdzie skończył je skill
	Dzwiek.cisza()
	pokaz:lot(nil)
	local gra = para.stan.gra
	local ko, br = L.pozy(para.stan.kot), L.pozy(para.stan.bramkarz)
	para.stan:schowajSie()
	para.stan.bloom.Enabled, bloom.Enabled = false, true
	boisko:fala(0, 0)
	boisko:oddaj(false)
	swiatlo()
	local kier = CI:VectorToWorldSpace(gra.kier)
	g.kat = math.atan2(-kier.X, -kier.Z)
	g.pp = g.p + V3(-sin(g.kat), 0, -cos(g.kat)) * 2.2 + Y * RP
	g.bieg, g.stopa, g.bx, g.bv = 0, 0, 0.5, 0
	kotek:pokaz(true, workspace)
	buty:pokaz(workspace)
	bramkarz:pokaz(true, workspace)
	zanik = { t = 0, kot = ko, bramkarz = br }
	para = nil
	local w = g.odp
	if w and w.gol and w.pet then
		g.tryb = "otwieranie"
		g.otwOd = g.t
		local z = V3(-sin(g.kat), 0, -cos(g.kat))
		local kotCF = BC * CFrame.lookAlong(g.p, z)
		boisko.pilka.m.Parent, boisko.cien.Parent = nil, nil -- piłkę rysuje teraz kapsuła
		otw = Otwieranie.graj({ wynik = w.pet, pilka = BC * CF(g.pp), kotek = kotCF, kamera = kamera, napis = function(co, dane)
			pokaz:kapsula(co, dane)
			if co ~= "koniec" then Dzwiek.kapsula(co) end
		end })
		Interfejs.ekran("scena")
	else
		poStrzale()
		if w and not w.blad then
			g.smutek = 1.6
			local brak = w.wymagana - w.sila
			hud:krzycz(if brak > 0 then "NEED " .. skrot(brak) .. " MORE POWER!" else "SAVED!", B.CZERWIEN, 2.2)
		end
	end
end
local function poOtwarciu()
	otw = nil
	pokaz:kapsula("koniec")
	boisko.pilka.m.Parent, boisko.cien.Parent = boisko.dom, boisko.dom
	poStrzale()
	g.radosc = 1.4
	local w = g.odp
	if w.pet.gdzie == "zagroda" then
		hud:krzycz("+" .. skrot(w.pet.dochod) .. " PAWS / SEC", B.ZIELEN, 1.8)
	elseif w.pet.gdzie == "plecak" then
		hud:krzycz("PEN IS FULL. PET IN YOUR BAG!", B.ZLOTO, 1.8)
	end
end
Interfejs.pomin:Connect(function()
	if g.tryb == "scena" and czasSceny > 0.6 and pas <= 0 and g.odp then
		pas, pasBarwy, praca = 0.001, para.skill, wyjdz
		Interfejs.podpis("")
	elseif g.tryb == "otwieranie" and otw then
		otw:przyspiesz()
	end
end)

---------------------------------------------------------------- ruch
local function kierunek() -- z klawiatury, gałki albo dotyku, względem kamery; w układzie lobby albo boiska
	local proba = workspace:GetAttribute("Idz") -- do prób
	if proba then return proba end
	if Interfejs.wOknie() then return ZERO end
	local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
	return if h then (if g.strefa then CI else LobbyDane.CF:Inverse()):VectorToWorldSpace(h.MoveDirection) else ZERO
end
local function przodKata(k) return V3(-sin(k), 0, -cos(k)) end
local function wezPilke()
	g.ma, g.chwyt = true, 0
	Dzwiek.dotyk(1)
end
local function pilka(dt, pred)
	local t = g.t
	local przod = przodKata(g.kat)
	local prawo = V3(-przod.Z, 0, przod.X)
	local od = (g.pp - g.p) * PLASKO
	if not g.ma and t > g.wolnaOd and od.Magnitude < 3.1 and g.pp.Y < 3 and g.tryb == "boisko" then wezPilke() end
	local stara = g.pp
	if g.ma then
		g.chwyt = min(1, g.chwyt + dt * 3.2)
		local u = (g.faza / pi) % 1 -- co pół kroku kolejna łapa trąca piłkę: odskakuje i zwalnia, aż kotek ją dogoni
		local nr = math.floor(g.faza / pi)
		if nr ~= g.trafy then
			g.trafy = nr
			if g.bieg > 0.3 or g.stopa > 0.5 then Dzwiek.dotyk(0.5 + 0.5 * g.bieg) end
		end
		local dal = 2.0 + 0.95 * g.bieg * sin(pi * u ^ 0.8)
		local lat = 0.42 * cos(g.faza) * (1 - 0.35 * g.bieg)
		local cel = g.p + przod * dal + prawo * lat + Y * (RP + 0.16 * g.bieg * sin(pi * u))
		g.pp += (cel - g.pp) * (1 - exp(-dt * mix(7, 24, g.chwyt)))
		g.pv = (g.pp - stara) / max(dt, 1e-3)
		-- szczęście rośnie od przebiegniętej drogi
		if g.tryb == "boisko" and g.t - g.strzalOd > Katalog.STRZAL.odstep then -- serwer też liczy bieg dopiero od tej chwili
			g.droga += pred * dt
			g.szcz = Wzory.nabite(g.strefa, g.droga)
		end
	else
		g.pv -= Y * 60 * dt
		local p = g.pp + g.pv * dt
		if p.Y < RP then
			p = V3(p.X, RP, p.Z)
			g.pv = V3(g.pv.X, if g.pv.Y < -3 then -0.55 * g.pv.Y else 0, g.pv.Z)
		end
		if p.Y < RP + 0.02 then g.pv *= V3(exp(-1.5 * dt), 1, exp(-1.5 * dt)) end
		if abs(p.X) > Dane.SZER - 0.9 then p, g.pv = V3(math.clamp(p.X, -Dane.SZER + 0.9, Dane.SZER - 0.9), p.Y, p.Z), g.pv * V3(-0.6, 1, 1) end
		if p.Z > Dane.TYL - 0.9 or p.Z < -Dane.DL + 5 then p, g.pv = V3(p.X, p.Y, math.clamp(p.Z, -Dane.DL + 5, Dane.TYL - 0.9)), g.pv * V3(1, 1, -0.6) end
		g.pp = p
	end
	local dp = (g.pp - stara) * PLASKO
	if dp.Magnitude > 1e-4 then g.obr = CFrame.fromAxisAngle(Y:Cross(dp).Unit, dp.Magnitude / RP) * g.obr end
	boisko:ustawPilke(g.pp, g.obr)
end
local function krokBramkarza(dt)
	local t = g.t
	local celB = math.clamp(g.pp.X * 0.32, -3.6, 3.6) -- drobi w bok za piłką
	local vb = math.clamp((celB - g.bx) * 5, -7, 7)
	g.bv += (vb - g.bv) * (1 - exp(-dt * 8))
	g.bx += g.bv * dt
	g.fazaB += (abs(g.bv) / 2.4) * 2 * pi * dt
	local bp = V3(g.bx, 0, -Dane.DL + 2.4)
	local d = g.pp - bp
	local kat = math.atan2(-d.X, -d.Z)
	kat = pi + math.clamp((kat - pi + pi) % (2 * pi) - pi, -0.6, 0.6)
	bramkarz:ustaw(BC * CF(bp) * KAT(0, kat, 0), {
		t = t + 3, dt = dt, bieg = 0, faza = g.fazaB, bok = math.clamp(-g.bv / 5, -1, 1), broni = 1, ped = ZERO,
		skok = 0.22 * max(0, sin(t * 4.2)) ^ 2 * (1 - min(1, abs(g.bv))),
	})
end
local function krokObroncow(dt)
	local w = obroncy:ustaw(g.t, dt, { p = g.p, v = g.v, pilka = g.pp, ma = g.ma and g.tryb == "boisko" and g.t - g.wejscie > 1.5 })
	if not w or g.tryb ~= "boisko" then return end
	if w.co == "wybita" then
		g.ma, g.pv, g.wolnaOd = false, w.v, g.t + 0.45
		Dzwiek.dotyk(1)
		hud:krzycz("BALL LOOSE!", B.ZLOTO, 0.8)
	elseif w.co == "wykopana" then -- piłka leci na początek strefy, całe szczęście przepada
		local cel = V3(Dane.PILKA.X + (math.random() - 0.5) * 8, RP, Dane.PILKA.Z - 1)
		local T = 0.75 + (cel - g.pp).Magnitude / 60
		g.ma, g.wolnaOd = false, g.t + 0.6
		g.pv = V3((cel.X - g.pp.X) / T, (cel.Y - g.pp.Y) / T + 30 * T, (cel.Z - g.pp.Z) / T)
		if g.szcz > 1.05 then hud:krzycz("STOLEN! LUCK LOST!", B.CZERWIEN, 1.5) else hud:krzycz("STOLEN!", B.CZERWIEN, 1.0) end
		g.droga, g.szcz, g.poziom, g.smutek, czeka = 0, 1, 0, 1.0, false
		Dzwiek.kop(1)
	end
end

local function krok(dt)
	local t = g.t
	local wLobby = not g.strefa
	local C = if wLobby then LobbyDane.CF else BC
	local ch = if g.tryb == "boisko" or g.tryb == "lobby" or g.tryb == "trening" then kierunek() * PLASKO else ZERO
	if ch.Magnitude > 1 then ch = ch.Unit end
	if g.tryb == "trening" then
		if ch.Magnitude > 0.3 then stopTrening() else ch = ZERO end -- ruch przerywa trening
	end
	local PR = Wzory.szybkosc(st)
	g.v += (ch * PR - g.v) * (1 - exp(-dt * (if ch.Magnitude > 0.1 then 9 else 13)))
	local n = g.p + g.v * dt
	local gr = if wLobby then LobbyDane.wypchnij(n, 1.3) else V3(math.clamp(n.X, -Dane.SZER + 1.4, Dane.SZER - 1.4), 0, math.clamp(n.Z, -Dane.DL + 12, Dane.TYL - 2))
	if (gr - n).Magnitude > 1e-3 then -- ślizga się po przeszkodzie
		local w = (gr - n).Unit
		g.v -= w * min(0, g.v:Dot(w))
	end
	g.p = gr * PLASKO
	local odskok, zam, kop = 0, 0, 0
	if g.tryb == "zamach" then -- odskok na miejsce strzału
		local x = min(1, g.zamach / g.trwa)
		g.p = g.skad:Lerp(g.dokad, gladko(0, 1, x))
		odskok = 4 * x * (1 - x) * min(2.2, 0.16 * (g.dokad - g.skad).Magnitude)
	end
	local pred = g.v.Magnitude
	-- obrót: za ruchem, przy strzale do bramki, w treningu do swojej bramki, z notatnikiem do kamery
	local cel = g.kat
	if g.tryb == "zamach" then
		local d = V3(0, 0, Dane.BRAMKA.Z) - g.p
		cel = math.atan2(-d.X, -d.Z)
	elseif g.tryb == "trening" then
		cel = trening.kat
	elseif pred > 1.2 then
		cel = math.atan2(-g.v.X, -g.v.Z)
	end
	local r = (cel - g.kat + pi) % (2 * pi) - pi
	local dk = r * (1 - exp(-dt * 11))
	g.kat += dk
	g.skret += (math.clamp(dk / max(dt, 1e-3) / 6, -1, 1) - g.skret) * (1 - exp(-dt * 8))
	g.bieg += (min(1, pred / 17) - g.bieg) * (1 - exp(-dt * 12))
	g.stopa += ((if g.ma and pred < 2 then 1 else 0) - g.stopa) * (1 - exp(-dt * 8))
	g.faza += (pred / (KROK * max(1, pred / 24)) + 1.15 * g.stopa) * 2 * pi * dt

	if g.tryb == "trening" then
		local w, kopnal, trafil = trening:ustaw(t)
		zam, kop, odskok = w.zamach, w.kop, w.skok
		if kopnal then
			Stan.kop()
			Dzwiek.kop(0.7)
			hud:plus("+" .. skrot(Wzory.zaKopniecie(st)), C * (g.p + V3(0, 5.6, 0)), B.ZLOTO, t)
		end
		if trafil then Dzwiek.dotyk(1) end
	elseif not wLobby then
		pilka(dt, pred)
		krokBramkarza(dt)
		krokObroncow(dt)
	end

	g.radosc, g.smutek, g.tlum = max(0, (g.radosc or 0) - dt), max(0, g.smutek - dt), max(0, g.tlum - dt)
	g.ra += ((if g.radosc > 0 and pred < 3 then 1 else 0) - g.ra) * (1 - exp(-dt * 10))
	g.sm += ((if g.smutek > 0 and pred < 3 then 1 else 0) - g.sm) * (1 - exp(-dt * 7))
	g.tr += ((if notes then 1 else 0) - g.tr) * (1 - exp(-dt * 12))
	local wz = 0
	if not wLobby and not g.ma then
		local d = g.pp - g.p
		if d.Magnitude > 1 then wz = -((math.atan2(-d.X, -d.Z) - g.kat + pi) % (2 * pi) - pi) end
	end
	g.wz += (math.clamp(-wz, -0.8, 0.8) - g.wz) * (1 - exp(-dt * 6))
	local skok = 1.7 * g.ra * abs(sin(t * 6.5)) + odskok
	if kotek then
		kotek:ustaw(C * CF(g.p + Y * buty.wys) * KAT(0, g.kat, 0), {
			t = t, dt = dt, bieg = g.bieg * (1 - max(zam, kop)), faza = g.faza, stopa = g.stopa, skret = g.skret, ped = C:VectorToWorldSpace(g.v),
			zamach = zam, kop = kop, radosc = g.ra, smutek = g.sm, skok = skok, wzrok = g.wz, trzyma = g.tr,
		})
		if zanik then -- z pozy skilla kotek i bramkarz płynnie przechodzą do zwykłego ruchu
			zanik.t += dt
			local x = gladko(0, 0.35, zanik.t)
			L.przenikaj(kotek, zanik.kot, x)
			if bramkarz and zanik.bramkarz then L.przenikaj(bramkarz, zanik.bramkarz, x) end
			if x >= 1 then zanik = nil end
		end
		buty:ustaw(kotek.R)
	end
	if notes and kotek and kotek.R then
		local otwarty, strona = 0, nil
		if g.tryb == "notatnik" then
			local e = t - g.noteOd
			otwarty = gladko(0.05, 0.45, e)
			if e > 0.5 and e < 2.4 then strona = ((e - 0.5) / 0.26) % 1 end
		end
		local lap = (kotek.R.RightHand.Position + kotek.R.LeftHand.Position) / 2
		local przod = C:VectorToWorldSpace(przodKata(g.kat))
		notes.m:ustaw(CFrame.lookAlong(lap + przod * 0.55 + Y * (0.55 + 0.05 * sin(t * 3)), przod) * KAT(0.22, 0, 0), otwarty, strona)
	end
	-- aura rośnie z nabitym szczęściem
	if g.tryb == "otwieranie" then
		aura:schowaj()
		boisko:ustaw(t, min(1, g.tlum))
	elseif not wLobby then
		local u = (g.szcz - 1) / max(0.01, g.strefa.maks - 1)
		local poz = 0
		for i, p in PROGI do if u >= p - 1e-3 then poz = i end end
		if poz > g.poziom then
			aura:wybuch(t)
			Dzwiek.poziom(poz)
			if poz == 3 then hud:krzycz("MAX LUCK!", B.ZLOTO, 1.2) end
		end
		g.poziom, g.u = poz, u
		g.widac += ((if g.ma or g.tryb == "zamach" then 1 else 0.45) - g.widac) * (1 - exp(-dt * 7))
		aura:ustaw(t, C * g.p + V3(0, odskok, 0), u, poz, if poz > 0 then BARWY[poz] else Color3.fromRGB(214, 255, 206), g.widac, kamera.CFrame)
		boisko:ustaw(t, min(1, g.tlum))
		if czeka then
			if not g.ma then czeka = false else strzel() end
		end
	else
		local e = t - (g.wybuch or -9)
		if e < 1.2 then aura:ustaw(t, C * g.p, 0, 0, BARWY[3], 1, kamera.CFrame) elseif g.tryb ~= "pasy" then aura:schowaj() end
	end
end

---------------------------------------------------------------- lobby: sklepy, bramy, rady
local wyslano, radyOd, celStrzalki = 0, 0, nil
local function krokLobby(dt)
	local t = g.t
	lobby:ustaw(t, dt, { gracz = g.p })
	oko.CFrame = LobbyDane.CF * CF(g.p + Y * 4.2)
	if t - wyslano > 0.1 then
		wyslano = t
		Stan.pozycja(g.p, g.kat, g.bieg, if g.tryb == "trening" then 1 elseif g.tr > 0.5 then 2 else 0)
	end
	if g.tryb == "notatnik" then -- spokojna kamera przed kotkiem
		local x = 1 - exp(-dt * 5)
		local przod = przodKata(g.kat)
		local cel = LobbyDane.CF * CFrame.lookAt(g.p + przod * 13 + Y * 7.2, g.p + Y * 7.5) -- kotek niżej, nad nim miejsce na literki
		kamera.CameraType = Enum.CameraType.Scriptable
		kamera.CFrame = kamera.CFrame:Lerp(cel, x)
		kamera.FieldOfView = mix(kamera.FieldOfView, 50, x)
		return
	elseif g.wracaKam then
		g.wracaKam = false
		kameraLobby()
	end
	if g.tryb == "pasy" then return end
	-- wejście w portal bramy
	if g.tryb == "lobby" and pas <= 0 then
		for id, b in LobbyDane.BRAMY do
			if ((g.p - b.p) * PLASKO).Magnitude < 3.6 then
				local s = Katalog.wg.STREFY[id]
				if zaslon(Skille.STREFY[id], s.nazwa, function() naBoisko(s) end) then
					g.tryb, g.v = "pasy", ZERO
					hud:zachec(nil)
				end
				return
			end
		end
	end
	local sk = if g.tryb == "lobby" then sklepObok() else nil
	g.sklep = sk
	hud:zachec(if Interfejs.wOknie() then nil elseif notes then "OPEN NOTEBOOK" elseif sk then SKLEP[sk] else nil)
	if t - radyOd > 0.25 then
		radyOd = t
		local rada
		rada, celStrzalki = Podpowiedzi.lobby(st, g.tryb, notes and notes.id, hud.dotyk)
		hud:rada(rada)
	end
end
hud.uzyj:Connect(function()
	if Interfejs.wOknie() then return end
	if notes then otworzNotes() elseif g.sklep then Interfejs.otworz(g.sklep) end
end)

---------------------------------------------------------------- jedna chwila skilla i otwierania
local NOC, DZIEN = Color3.fromRGB(140, 120, 158), SWIATLO.Ambient
local function skill(dt)
	local T = para.tempo
	local stary = czasSceny
	if stary > T.LOT[2] - 0.05 and not g.odp then -- wynik zna serwer; bez odpowiedzi scena czeka przed samym uderzeniem
		dt = 0
		if g.t - g.strzalOd > 15 then g.odp = { blad = "No answer from the server" } end
	end
	local n = stary + dt
	local s = T.scena(n)
	if graDzwiek then Dzwiek.graj(n) end
	czasSceny = n
	if g.odp and g.odp.blad then -- serwer odmówił: bez wyniku i bez nagrody
		local powod = g.odp.blad
		wyjdz()
		return hud:krzycz(tostring(powod):upper(), B.CZERWIEN)
	end
	local koniec = T.KONIEC
	local x = gladko(0, 0.6, n) * (if para.gol then 1 else 1 - gladko(koniec - 1.0, koniec - 0.05, n))
	kamera.CameraType = Enum.CameraType.Scriptable
	kamera.FieldOfView = mix(50, para.modul.KAMERA[3], x)
	g.fokus = V3(g.p.X * 0.86, 0, g.p.Z)
	kamera.CFrame = kamBoiska():Lerp(para.stan:ujecie(s), x)
	if para.skill.nastroj ~= "dzien" then
		local noc = boisko:fala(300 * math.clamp((s - 0.05) / 1.1, 0, 1) ^ 2, 300 * math.clamp((s - 12.9) / 1.3, 0, 1) ^ 2)
		if noc then
			local k = DZIEN:Lerp(NOC, noc)
			Lighting.Ambient, Lighting.OutdoorAmbient = k, k
		end
	end
	local t0 = os.clock()
	para.stan:ustaw(min(s, T.KONIEC_SCENY or 15.9), kamera.CFrame)
	if para.stan.kot and para.stan.kot.R then buty:ustaw(para.stan.kot.R) end
	g.koszt = mix(g.koszt or 0, (os.clock() - t0) * 1000, 0.1)
	-- w locie piłki szczęście dolicza się od nabitego do nabite × skill; największa liczba pada razem z uderzeniem
	local od, do_ = T.LOT[1], T.LOT[2]
	if n >= od and n < T.NAPIS - 0.08 then -- znika tuż przed napisem GOAL! albo SAVED!
		local u = math.clamp((n - od) / (do_ - od), 0, 1)
		local mn = Katalog.wg.SKILLE[para.atak].szczescie
		local baza = g.szcz
		pokaz:lot(baza * (0.55 + 0.45 * u) * (1 + (mn - 1) * u ^ 1.6), u, B.ZLOTO)
	else
		pokaz:lot(nil)
	end
	if n >= T.NAPIS and not g.policzone then
		g.policzone = true
		if para.gol then g.tlum = 3.2 end
	end
	g.tlum = max(0, g.tlum - dt)
	boisko:ustaw(g.t, min(1, g.tlum))
	if n >= (if para.gol then T.SPOKOJ else koniec) and pas == 0 then wyjdz() end -- po golu od razu kapsuła
end
local function otwieraj(dt)
	local bylo = otw.t or 0
	local koniec = otw:ustaw(dt)
	if not koniec and g.t - g.otwOd > 25 then -- zwierzak się nie zbudował; i tak już jest w zagrodzie
		otw:usun()
		koniec = true
	end
	if koniec then return poOtwarciu() end
	local jest, ch = otw.t or 0, otw.CH
	for _, w in ch and ch.wstrzasy or {} do if bylo < w and jest >= w then Dzwiek.kapsula("drga") end end
	if ch and bylo < ch.otwarcie and jest >= ch.otwarcie then Dzwiek.kapsula("otwarcie") end
	local cf, fov = otw:kamera()
	local x = gladko(0, 0.7, g.t - g.otwOd)
	kamera.CameraType = Enum.CameraType.Scriptable
	kamera.CFrame, kamera.FieldOfView = kamera.CFrame:Lerp(cf, if x < 1 then x else 1), mix(50, fov or 50, x)
end

---------------------------------------------------------------- start
aura = Aura.nowa(workspace)
Dzwiek.cisza()
st = Stan.czekaj()
lobby = Lobby.nowe(workspace)
inni = Inni.nowi(workspace, lobby)
trening = Trening.nowy(workspace)
buty:zaloz(st.but or nil)
ubierz(kot("Ataki", skillId()))
Interfejs.start({
	akcja = function(co, ...)
		local ok, w = Stan.akcja(co, ...)
		if ok and co == "kup" then Dzwiek.kup() end
		return ok, w
	end,
	trzymaj = wezNotes,
	slot = slot,
})
Interfejs.stan(st, st)
Stan.zmiana(function(s, klucze)
	Interfejs.stan(s, klucze)
	if klucze.but ~= nil then
		buty:zaloz(s.but or nil)
		g.wybuch = g.t
		aura:wybuch(g.t)
	end
	if klucze.skill then
		przebierz()
		g.wybuch = g.t
		aura:wybuch(g.t)
	end
	if klucze.bramka and g.tryb == "trening" then trening:model(s.bramka) end
	if klucze.notesy and notes and g.tryb ~= "notatnik" and not table.find(s.notesy, notes.id) then schowajNotes() end
end)
doLobby()
pas = 1.001
task.spawn(robotnik)

---------------------------------------------------------------- pętla: przed kamerą Robloxa, żeby w lobby krążyła wokół świeżej pozycji kotka
RunService:BindToRenderStep("Crycket11", Enum.RenderPriority.Camera.Value - 1, function(dt)
	dt = min(dt, if g.tryb == "scena" then 0.1 else 0.05)
	g.t += dt
	if pas > 0 then
		local byl = pas
		if not g.pracuje then pas += dt / PAS end
		if byl < 1 and pas >= 1 then
			pas = 1.001
			local f = praca
			praca = nil
			if f then
				g.pracuje = true
				task.spawn(function() -- budowa strefy trwa chwilę, pasy czekają
					local ok, blad = xpcall(f, debug.traceback)
					g.pracuje = false
					if not ok then
						warn(blad)
						doLobby()
					end
				end)
			end
		end
		if pas >= 2 then pas = 0 end
		Interfejs.pas(pas, pasBarwy)
	end
	if g.tryb == "scena" then
		skill(dt)
	elseif g.tryb == "otwieranie" then
		krok(dt)
		otwieraj(dt)
	elseif g.strefa then
		if g.tryb == "zamach" then g.zamach += dt end
		local lad = workspace:GetAttribute("Ladunek") -- do prób: od razu tyle drogi
		if lad then
			g.droga = lad * g.strefa.droga
			workspace:SetAttribute("Ladunek", nil)
		end
		krok(dt)
		g.fokus += (V3(g.p.X * 0.86, 0, g.p.Z) - g.fokus) * (1 - exp(-dt * 6))
		if g.tryb ~= "pasy" then
			kamera.CameraType, kamera.FieldOfView = Enum.CameraType.Scriptable, 50
			kamera.CFrame = kamBoiska()
		end
		if g.tryb == "zamach" and g.zamach >= g.trwa then wejdz() end
	else
		local cel = workspace:GetAttribute("Przenies") -- do prób: miejsce w lobby
		if cel then
			stopTrening()
			g.p, g.v = cel, ZERO
			workspace:SetAttribute("Przenies", nil)
		end
		krok(dt)
		krokLobby(dt)
	end
	inni:ustaw(g.t, dt, not g.strefa)
	workspace:SetAttribute("Tryb", g.tryb)
	workspace:SetAttribute("Ma", g.ma)
end)
-- napisy przyklejone do świata: już po ruchu kamery
RunService:BindToRenderStep("Crycket11Napisy", Enum.RenderPriority.Camera.Value + 2, function(dt)
	local t = g.t
	if g.strefa and (g.tryb == "boisko" or g.tryb == "zamach") then
		hud:szczescie(g.szcz, g.strefa.maks, Katalog.wg.SKILLE[skillId()].szczescie)
		hud:bramkarz(BC * V3(g.bx, 7.4, -Dane.DL + 2.4), g.strefa.bramkarz, g.strefa.sila, Wzory.czyGol(st, g.strefa))
		hud:strzalka(if not g.ma and t > g.wolnaOd then BC * (g.pp + Y * 2.4) else nil, t, BC * g.p)
		if g.tryb == "boisko" then hud:rada(if czeka then "GET READY..." else Podpowiedzi.boisko(st, g.strefa, g.u or 0, g.ma, hud.dotyk)) end
	elseif not g.strefa and (g.tryb == "lobby" or g.tryb == "trening") and not Interfejs.wOknie() then
		hud:strzalka(if celStrzalki then LobbyDane.CF * (celStrzalki + Y * 7) else nil, t, LobbyDane.CF * g.p)
	else
		hud:strzalka(nil)
		hud:bramkarz(nil)
	end
	Interfejs.klatka(t, dt)
end)
