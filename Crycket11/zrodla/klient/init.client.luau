--!optimize 2
-- CRYCKET 11: pętla gry u klienta. Plac (sklepy, trening, notatniki, zagrody) i trzy pasy z boiskami w jednym ciągu; kotek przechodzi między nimi na nogach.
-- Na boisku: szczęście, obrońcy, strzał skillem → zwierzak. Układ kotka (g.p) to układ pasa, na którym stoi, albo układ lobby na placu (Swiat.luau).
-- Ten plik prowadzi kotka i przełącza tryby; wyniki, monety i losowania liczy serwer (Stan.luau rozmawia z nim).
-- Tryby (g.tryb): lobby → trening | notatnik → lobby; boisko → zamach → scena → otwieranie → boisko; pasy (ekran zasłonięty).
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local StarterGui = game:GetService("StarterGui")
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
local Plac = require(Crycket:WaitForChild("Plac")) -- lobby w dwóch wyglądach: klocki i cukierkowe
local Swiat = require(Crycket:WaitForChild("Swiat"))
local Kamera = require(script:WaitForChild("Kamera"))
local Stan = require(script:WaitForChild("Stan"))
local Aura = require(script:WaitForChild("Aura"))
local Dzwiek = require(script:WaitForChild("Dzwiek"))
local Rzeczy = require(script:WaitForChild("Rzeczy"))
local Notatnik = require(script:WaitForChild("Notatnik"))
local Trening = require(script:WaitForChild("Trening"))
local Inni = require(script:WaitForChild("Inni"))
local Podpowiedzi = require(script:WaitForChild("Podpowiedzi"))
local Obroncy = require(script:WaitForChild("Obroncy"))
local Otwieranie = require(script:WaitForChild("Otwieranie"))
local hud, pokaz, ksiega, B = Interfejs.hud, Interfejs.pokaz, Interfejs.ksiega, Interfejs.B
ksiega.naLitere = Dzwiek.litera
ksiega.naBaner = Dzwiek.poziom -- im rzadszy skill, tym wyżej
pokaz.naTraf = Dzwiek.koniczynka
local gladko, mix = L.gladko, L.mix
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, min, max, abs, exp, rad = math.sin, math.cos, math.pi, math.min, math.max, math.abs, math.exp, math.rad
local ZERO, Y, Z, PLASKO = Vector3.zero, Vector3.yAxis, Vector3.zAxis, V3(1, 0, 1)
local BC, RP = Dane.CF, Dane.RP
local CI = BC:Inverse() -- pas, na którym gra skill, leży zawsze w BC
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
for k, v in SWIATLO do Lighting[k] = v end
local otoczenie, swiatloZ = SWIATLO.Ambient, nil -- barwa zwykłego dnia w miejscu, w którym stoi kotek
local function swiatlo(z) -- z: kotek w układzie lobby; każdy pas ma trochę inne światło
	if swiatloZ and abs(z - swiatloZ) < 1 then return end
	swiatloZ = z
	Lighting.Brightness, otoczenie = Swiat.swiatlo(z)
	Lighting.Ambient, Lighting.OutdoorAmbient = otoczenie, otoczenie
end

---------------------------------------------------------------- stan gry
local st -- stan z serwera (Stan.teraz)
local g = {
	tryb = "pasy", t = 0,
	p = LobbyDane.START, v = ZERO, kat = LobbyDane.KAT or 0, faza = 0, skret = 0, bieg = 0, stopa = 0, ra = 0, sm = 0, wz = 0, tr = 0, -- kotek (kat 0 = twarzą do −Z)
	pp = Dane.PILKA, pv = ZERO, obr = CF(), ma = false, chwyt = 0, wolnaOd = 0, trafy = 0, -- piłka
	droga = 0, poziom = 0, tlum = 0, smutek = 0, widac = 0, szcz = 1, wejscie = 0,
	strzalOd = -99, -- chwila ostatniego strzału
	nr = 0, strefa = nil, -- pas, na którym stoi kotek (0 = plac) i jego wpis z Katalogu
}
local lobby, inni, trening, aura
local pola = {} -- [nr] = { nr, strefa, boisko, obroncy, kot = bramkarz, bx, bv, faza }: gotowe pasy
local boisko, obroncy, bramkarz -- te z pasa, na którym jest kotek
local kotek, para -- para: skill, który właśnie gra
local buty = Rzeczy.buty()
local notes -- notatnik kotka: { m = model, id, n = scena czytania (Notatnik.luau) albo nil, gdy niesie go pod pachą }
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
local function uklad() return if g.nr > 0 then Swiat.pas(g.nr) else Swiat.lobby() end
local function przesuniecie() return V3(0, 0, if g.nr > 0 then Swiat.Z[g.nr] else 0) end -- punkt pasa + to = punkt lobby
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
local function wrog() -- z kim będzie następny pojedynek; na placu: najdalszy bramkarz, którego gracz już pokona (nil: jeszcze żadnego)
	if g.strefa or not pola[#Katalog.STREFY] then return g.strefa end -- zanim stanie cały świat, nic więcej się nie buduje
	for nr = #Katalog.STREFY, 1, -1 do
		if Wzory.czyGol(st, Katalog.STREFY[nr]) then return Katalog.STREFY[nr] end
	end
	return nil
end
local proba -- pokaz z panelu admina: { atak, obrona, gol, pet }; gra bez serwera, więc bez nagród i bez zmian w postępie
local function klucz() -- jaka para jest teraz potrzebna
	if proba then return proba.atak .. "|" .. proba.obrona .. "|" .. tostring(proba.gol), proba.atak, proba.obrona, proba.gol end
	local s = st and wrog()
	if not s then return nil end
	local w = workspace:GetAttribute("WymusWynik") -- do prób
	local gol = if w == "Gol" then true elseif w == "Obrona" then false else Wzory.czyGol(st, s)
	local ob = if Skladanka.jest("Obrony", s.obrona) then s.obrona else "tytan"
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
		if g.tryb == "scena" or g.tryb == "zamach" or g.tryb == "otwieranie" or g.tryb == "notatnik" then continue end -- w czasie skilla nic nie buduje się w tle
		if g.nr > 0 and not g.ma and g.t - g.wejscie < 2.5 then continue end -- kto tylko przebiega przez pas, temu nic nie budujemy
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
		if notes.n then notes.n:usun() else notes.m:usun() end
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
		local kat = trening:start(g.t, g.p, Kamera.kat() - rad(52), st.bramka) -- bokiem do kamery, żeby było widać kopnięcie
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
-- otwarcie notatnika: kotek czyta go jak książkę, kamera staje za nim; serwer losuje, znaki siadają na banerze skilla
local function wolneNaKsiazke(p) return (Swiat.wypchnij(p, 0.8) - p).Magnitude < 0.05 end
local function otworzNotes()
	local nr = notes and table.find(st.notesy, notes.id)
	if not nr or g.tryb ~= "lobby" then return end
	g.tryb, g.v, g.katN = "notatnik", ZERO, Notatnik.kierunek(g.p, g.kat, wolneNaKsiazke)
	Interfejs.ekran("notatnik")
	Kamera.scena()
	local n = Notatnik.graj({ m = notes.m })
	notes.n = n
	task.spawn(function()
		local ok, w = Stan.akcja("otworzNotatnik", nr)
		if not ok then
			n:zamknij()
			return hud:krzycz(tostring(w):upper(), B.CZERWIEN)
		end
		ksiega:notatnik(g.t + n:wynik(w), w, function() return n:skad() end, function(zaloz)
			n:zamknij()
			if zaloz then
				aura:wybuch(g.t)
				task.spawn(Stan.akcja, "zaloz", "skille", w.skill)
				hud:krzycz(Katalog.wg.SKILLE[w.skill].nazwa:upper() .. " EQUIPPED!", Katalog.RZADKOSCI[w.rzadkosc].kolor)
			end
		end)
	end)
end
local function poNotatniku() -- książka zniknęła z łapek
	g.tryb, g.tr = "lobby", 0
	schowajNotes()
	Interfejs.ekran("lobby")
	Kamera.wroc(Swiat.lobby() * g.p, g.kat)
end
local function sklepObok() -- "buty" | "bramki" | "notatniki" | nil
	for id, s in LobbyDane.SKLEPY do if ((g.p - s.p) * PLASKO).Magnitude < s.r + 1 then return id end end
	return nil
end
local SKLEP = { buty = "OPEN BOOT SHOP", bramki = "OPEN GOAL SHOP", notatniki = "OPEN NOTEBOOKS" }

---------------------------------------------------------------- pasy: kotek przechodzi z placu na łąkę, z łąki na pustynię, z pustyni na candy
local function budujPas(nr) -- oddaje klatki
	local s = Katalog.STREFY[nr]
	local b, o = Boisko.nowe(workspace, s.id), Obroncy.nowe(workspace, s.id)
	local k = kot("Obrony", if Skladanka.jest("Obrony", s.obrona) then s.obrona else "tytan")
	k:pokaz(true, workspace)
	Swiat.dodaj(o.dom) -- daleki pas stoi bez ruchu, więc przy przesunięciu świata musi pojechać razem z nim
	Swiat.dodaj(k.dom)
	pola[nr] = { nr = nr, strefa = s, boisko = b, obroncy = o, kot = k, bx = 0, bv = 0, faza = nr }
end
local function pilkaOdNowa() -- piłka wraca na początek pasa, szczęście od zera
	g.pp, g.pv, g.ma, g.wolnaOd = Dane.PILKA, ZERO, false, 0
	g.droga, g.szcz, g.poziom, g.u, czeka = 0, 1, 0, 0, false
end
local function przejdz(nr, p) -- p: kotek w układzie lobby
	local stary = pola[g.nr]
	if stary then
		pilkaOdNowa()
		stary.boisko:ustawPilke(g.pp, g.obr)
		stary.boisko:czynne(false)
		stary.obroncy:reset()
	end
	g.nr, g.strefa = nr, if nr > 0 then Katalog.STREFY[nr] else nil
	g.p, proba = p - przesuniecie(), nil
	pilkaOdNowa()
	aura:schowaj()
	if nr > 0 then
		stopTrening()
		schowajNotes()
		g.sklep, g.cenaMiejsca = nil, nil
		hud:zachec(nil)
		local s = pola[nr]
		boisko, obroncy, bramkarz = s.boisko, s.obroncy, s.kot
		boisko:czynne(true)
		obroncy:reset()
		if Otwieranie.przygotuj then task.spawn(Otwieranie.przygotuj, s.strefa.id) end
		g.tryb, g.wejscie = "boisko", g.t
		Interfejs.ekran("boisko")
		hud:krzycz(s.strefa.nazwa, Skille.STREFY[s.strefa.id].b, 1.6)
	else
		g.tryb = "lobby"
		Interfejs.ekran("lobby")
	end
	task.spawn(Stan.akcja, "strefa", g.strefa and g.strefa.id)
end
-- granica pasa z zapasem, żeby kotek stojący na linii nie przeskakiwał tam i z powrotem; na pas, który się jeszcze buduje, nie da się wejść
local function pilnujGranic(stare)
	local p = g.p + przesuniecie()
	local nr = Swiat.gdzie(p)
	if nr == g.nr or Swiat.gdzie(p + Z * (if nr > g.nr then 1.5 else -1.5)) ~= nr then return end
	if nr > 0 and not pola[nr] then
		g.p, g.v = stare, ZERO
		return hud:krzycz("LOADING...", B.BLEKIT, 0.6)
	end
	przejdz(nr, p)
end
-- Skill gra zawsze w tym samym miejscu świata, więc gdy gracz bierze piłkę na innym pasie, przesuwa się cały świat. Na ekranie nic się nie zmienia.
local function kotwicz()
	if g.nr == 0 or Swiat.nr == g.nr or not g.ma or g.tryb ~= "boisko" then return end
	local v = Swiat.kotwicz(g.nr)
	if v.Magnitude < 1e-3 then return end
	Kamera.przesun(v)
	local function szalik(k)
		for _, s in k and k.konce or {} do for i, q in s.p do s.p[i] = q + v end end
	end
	for _, k in koty do if type(k) == "table" then szalik(k) end end
	for _, k in inni.koty do szalik(k.post) end
end
local function doLobby() -- z przycisku HOME, pod pasami
	if para then return end
	przejdz(0, LobbyDane.START)
	g.v, g.kat = ZERO, LobbyDane.KAT or 0
	Kamera.postaw(Swiat.lobby() * g.p, g.kat)
end
Interfejs.hud.domA:Connect(function()
	if g.tryb == "boisko" and not Interfejs.wOknie() then
		if zaslon(Skille.STREFY.lobby, "LOBBY", doLobby) then g.tryb = "pasy" end
	end
end)

---------------------------------------------------------------- skill na boisku: efekt gra przy kotku i w bramce, ekran zostaje ten sam
local graDzwiek = false
local czasSceny, zanik = 0, nil -- czasSceny: sekundy gry od kopnięcia E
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
	if not gotowa or gotowa.klucz ~= klucz() or Swiat.nr ~= g.nr or g.t - g.strzalOd < Katalog.STRZAL.odstep + 0.3 then
		czeka = true
		return
	end
	czeka = false
	para = gotowa
	local moja = Wzory.silaRazem(st)
	if proba then moja = if para.gol then max(moja, math.ceil(1.25 * g.strefa.sila)) else min(moja, math.floor(0.8 * g.strefa.sila)) end -- liczby na planszach mają pasować do wyniku
	Skladanka.sily(para, moja, g.strefa.sila)
	g.tryb, g.zamach, g.skad, g.dokad, g.v = "zamach", 0, g.p, miejsceStrzalu(para), ZERO
	g.trwa = 0.30 + 0.022 * (g.dokad - g.p).Magnitude
	g.odp, g.strzalOd = nil, g.t
	aura:wybuch(g.t)
	Dzwiek.poziom(max(1, g.poziom))
	graDzwiek = pcall(Dzwiek.przygotuj, para.atak, para.obrona, para.gol, para.tempo, g.trwa) -- już przy odskoku, żeby wolny telefon zdążył; kłopot z nagraniem nie może zatrzymać strzału
	if proba then
		g.odp = { gol = para.gol, sila = moja, wymagana = g.strefa.sila, pet = proba.pet }
		return
	end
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
	hud:bramkarze(nil)
	hud:krzycz("", nil, 0) -- napis z boiska nie zostaje na scenie
	Kamera.scena()
	local kier = CI:VectorToWorldSpace(para.stan.gra.kier)
	g.katStrzalu, g.kamOd, g.fovOd = math.atan2(-kier.X, -kier.Z), kamera.CFrame, kamera.FieldOfView
	Interfejs.ekran("scena")
end
local function poStrzale() -- znów zwykłe bieganie, szczęście od zera
	g.tryb, g.droga, g.szcz, g.poziom, g.ma, g.v, g.pv = "boisko", 0, 1, 0, false, ZERO, ZERO
	g.wolnaOd = 0
	obroncy:reset()
	obroncy:pokaz(true)
	Interfejs.ekran("boisko")
	if proba then
		proba = nil
		przebierz() -- z powrotem w strój własnego skilla
	end
end
local function otworzKapsule(pet) -- pet: wynik z serwera albo z panelu admina; kotek i piłka już stoją
	g.tryb, g.otwOd, g.klasa = "otwieranie", g.t, Wzory.klasa(pet.id, pet.wariant, pet.rozmiar)
	local klasa = g.klasa
	boisko.pilka.m.Parent, boisko.cien.Parent = nil, nil -- piłkę rysuje teraz kapsuła
	otw = Otwieranie.graj({ wynik = pet, pilka = BC * CF(g.pp), kotek = BC * CFrame.lookAlong(g.p, V3(-sin(g.kat), 0, -cos(g.kat))), kamera = kamera, napis = function(co, dane)
		pokaz:kapsula(co, dane, Katalog.wg.PETY[pet.id].strefa)
		if co ~= "koniec" then Dzwiek.kapsula(co, klasa) end
	end })
	Interfejs.ekran("scena")
end
local function wyjdz() -- koniec sceny: kotek i piłka zostają dokładnie tam, gdzie skończył je skill
	Dzwiek.cisza()
	pokaz:lot(nil)
	local ko, br = L.pozy(para.stan.kot), L.pozy(para.stan.bramkarz)
	para.stan:schowajSie()
	para.stan.bloom.Enabled, bloom.Enabled = false, true
	boisko:fala(0, 0)
	boisko:oddaj(false)
	swiatloZ = nil -- skill mógł zmienić światło na nocne
	g.kat = g.katStrzalu
	g.pp = g.p + V3(-sin(g.kat), 0, -cos(g.kat)) * 2.2 + Y * RP
	g.bieg, g.stopa = 0, 0
	pola[g.nr].bx, pola[g.nr].bv = 0.5, 0
	kotek:pokaz(true, workspace)
	buty:pokaz(workspace)
	bramkarz:pokaz(true, workspace)
	zanik = { t = 0, kot = ko, bramkarz = br }
	para = nil
	local w = g.odp
	if w and w.gol and w.pet then
		otworzKapsule(w.pet)
	else
		poStrzale()
		Kamera.wroc(BC * g.p, g.kat)
		if w and not w.blad and not w.gol then
			g.smutek = 1.6
			local brak = w.wymagana - w.sila
			hud:krzycz(if brak > 0 then "NEED " .. skrot(brak) .. " MORE POWER!" else "SAVED!", B.CZERWIEN, 2.2)
		end
	end
end
local function poOtwarciu()
	otw:usun()
	otw = nil
	pokaz:kapsula("koniec")
	boisko.pilka.m.Parent, boisko.cien.Parent = boisko.dom, boisko.dom
	poStrzale()
	Kamera.wroc(BC * g.p, g.kat)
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

---------------------------------------------------------------- panel admina: każda animacja na życzenie, pod zasłoną pasów
local function wolnyDoPokazu() return not para and not otw and pas <= 0 and (g.tryb == "boisko" or g.tryb == "lobby" or g.tryb == "trening") and pola[#Katalog.STREFY] ~= nil end
local function naPokaz(nr) -- kotek z piłką przed bramką tego pasa; pasy zasłaniają ekran
	przejdz(nr, V3(2, 0, -6 + Swiat.Z[nr]))
	g.v, g.kat = ZERO, 0
	g.pp, g.ma, g.chwyt, g.droga = g.p + V3(0, RP, -2.2), true, 1, g.strefa.droga
	kotwicz()
	Kamera.postaw(Swiat.pas(nr) * g.p, 0)
end
local function petPokazu(p)
	return p and { id = p.id, wariant = p.wariant, rozmiar = p.rozmiar, szansa = Wzory.szansa(p.id, p.wariant, p.rozmiar), dochod = Wzory.dochod(p.id, p.wariant, p.rozmiar), nowy = false } or nil
end
local Pokazy = {}
function Pokazy.strzal(x)
	if not wolnyDoPokazu() then return false, "WAIT A SECOND, THE WORLD IS STILL LOADING" end
	local nr = 2 -- obrona bez własnego pasa gra na pustyni
	for i, s in Katalog.STREFY do if s.obrona == x.obrona then nr = i end end
	return zaslon(Skille.A[x.atak], Katalog.wg.SKILLE[x.atak].nazwa:upper(), function()
		naPokaz(nr)
		proba = { atak = x.atak, obrona = x.obrona, gol = x.gol, pet = petPokazu(x.pet) }
		czeka = true -- strzał padnie sam, gdy pasy odjadą; do tej chwili obrońcy nie zabiorą piłki
		ubierz(kot("Ataki", x.atak))
		if x.pet then Otwieranie.przygotuj(Katalog.wg.PETY[x.pet.id].strefa) end
		local od = os.clock()
		while not (gotowa and gotowa.klucz == klucz()) and os.clock() - od < 25 do task.wait() end
		if gotowa and gotowa.klucz == klucz() then return end
		proba, czeka = nil, false
		hud:krzycz("COULD NOT BUILD THIS ONE", B.CZERWIEN, 2)
	end)
end
function Pokazy.kapsula(p)
	if not wolnyDoPokazu() then return false, "WAIT A SECOND, THE WORLD IS STILL LOADING" end
	local strefa = Katalog.wg.STREFY[Katalog.wg.PETY[p.id].strefa]
	return zaslon(Skille.STREFY[strefa.id], Katalog.wg.PETY[p.id].nazwa:upper(), function()
		naPokaz(strefa.nr)
		Otwieranie.przygotuj(strefa.id)
		obroncy:pokaz(false)
		hud:bramkarze(nil)
		Kamera.scena()
		g.odp = { gol = true, pet = petPokazu(p) }
		otworzKapsule(g.odp.pet)
	end)
end
function Pokazy.notatnik(skill) -- ten naprawdę losuje: serwer dokłada notatnik, a wypada z niego wybrany skill
	if not wolnyDoPokazu() then return false, "WAIT A SECOND, THE WORLD IS STILL LOADING" end
	local id
	for _, n in Katalog.NOTATNIKI do if not id and n.szanse[skill] then id = n.id end end
	if not id then return false, "NO NOTEBOOK HAS THIS SKILL" end
	local function czytaj()
		if not Stan.akcja("proba", { notatnik = id, wymusSkill = skill }) then return end
		for _ = 1, 40 do
			if table.find(st.notesy, id) then break end
			task.wait(0.05)
		end
		wezNotes(id)
		if notes then otworzNotes() end
	end
	if g.nr == 0 then
		task.spawn(czytaj)
		return true
	end
	return zaslon(Skille.STREFY.lobby, "LOBBY", function()
		doLobby()
		task.delay(0.5, czytaj)
	end)
end

---------------------------------------------------------------- ruch
local function kierunek() -- z klawiatury, gałki albo dotyku, względem kamery; plac i pasy mają tę samą orientację
	local proba = workspace:GetAttribute("Idz") -- do prób
	if proba then return proba end
	if Interfejs.wOknie() then return ZERO end
	local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
	return if h then CI:VectorToWorldSpace(h.MoveDirection) else ZERO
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
			g.droga += Wzory.ladowanie(pred) * dt -- szybszy kotek ładuje szczęście szybciej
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
		if p.Z > Dane.TYL - 0.9 then p, g.pv = V3(p.X, p.Y, Dane.TYL - 0.9), g.pv * V3(1, 1, -0.6) end
		if p.Z < -Dane.DL + 5 then g.pv = V3(g.pv.X, g.pv.Y, max(g.pv.Z, 16)) end -- zza bramki piłka sama wraca na boisko
		g.pp = p
	end
	local dp = (g.pp - stara) * PLASKO
	if dp.Magnitude > 1e-4 then g.obr = CFrame.fromAxisAngle(Y:Cross(dp).Unit, dp.Magnitude / RP) * g.obr end
	boisko:ustawPilke(g.pp, g.obr)
end
local function krokBramkarza(s, dt, cel) -- s: pas; cel: piłka w jego układzie
	local t = g.t
	local celB = math.clamp(cel.X * 0.32, -3.6, 3.6) -- drobi w bok za piłką
	local vb = math.clamp((celB - s.bx) * 5, -7, 7)
	s.bv += (vb - s.bv) * (1 - exp(-dt * 8))
	s.bx += s.bv * dt
	s.faza += (abs(s.bv) / 2.4) * 2 * pi * dt
	local bp = V3(s.bx, 0, -Dane.DL + 2.4)
	local d = cel - bp
	local kat = math.atan2(-d.X, -d.Z)
	kat = pi + math.clamp((kat - pi + pi) % (2 * pi) - pi, -0.6, 0.6)
	s.kot:ustaw(Swiat.pas(s.nr) * CF(bp) * KAT(0, kat, 0), {
		t = t + 3 * s.nr, dt = dt, bieg = 0, faza = s.faza, bok = math.clamp(-s.bv / 5, -1, 1), broni = 1, ped = ZERO,
		skok = 0.22 * max(0, sin(t * 4.2 + s.nr)) ^ 2 * (1 - min(1, abs(s.bv))),
	})
end
-- pasy, na których gracza nie ma, ale je widać: bramkarz czeka, obrońcy chodzą po swoim, co druga klatka
local SPOKOJ = { p = V3(0, 0, 400), v = ZERO, pilka = Dane.PILKA, ma = false }
local WIDAC = 175 -- dalej stoją
local nrKlatki = 0
local function pozostalePasy(dt)
	nrKlatki += 1
	local z = g.p.Z + przesuniecie().Z
	for nr, s in pola do
		if nr == g.nr or (nrKlatki + nr) % 2 == 0 then continue end
		if s.stoi and abs(Swiat.Z[nr] - z) > WIDAC then continue end -- raz musi stanąć na swoim miejscu, choćby był daleko
		s.stoi = s.obroncy.gotowe
		krokBramkarza(s, 2 * dt, V3(3 * sin(g.t * 0.5 + nr), 1, 30))
		s.obroncy.C = Swiat.pas(nr)
		s.obroncy:ustaw(g.t, 2 * dt, SPOKOJ)
		s.boisko:ustaw(g.t, 0)
	end
end
local function krokObroncow(dt)
	obroncy.C = Swiat.pas(g.nr)
	local w = obroncy:ustaw(g.t, dt, { p = g.p, v = g.v, pilka = g.pp, ma = g.ma and not czeka and g.tryb == "boisko" and g.t - g.wejscie > 1.5 }) -- kto już strzelił i czeka na skill, temu nikt nie zabierze piłki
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
	local C = uklad()
	local stare = g.p
	local ch = if g.tryb == "boisko" or g.tryb == "lobby" or g.tryb == "trening" then kierunek() * PLASKO else ZERO
	if ch.Magnitude > 1 then ch = ch.Unit end
	if g.tryb == "trening" then
		if ch.Magnitude > 0.3 then stopTrening() else ch = ZERO end -- ruch przerywa trening
	end
	local PR = Wzory.szybkosc(st)
	g.v += (ch * PR - g.v) * (1 - exp(-dt * (if ch.Magnitude > 0.1 then 9 else 13)))
	local n = g.p + g.v * dt
	local gr = Swiat.wypchnij(n + przesuniecie(), 1.3) - przesuniecie()
	if (gr - n).Magnitude > 1e-3 then -- ślizga się po przeszkodzie
		local w = (gr - n).Unit
		g.v -= w * min(0, g.v:Dot(w))
	end
	g.p = gr * PLASKO
	if g.tryb == "boisko" or g.tryb == "lobby" then
		pilnujGranic(stare)
		C, wLobby = uklad(), g.nr == 0
	end
	local odskok, zam, kop = 0, 0, 0
	if g.tryb == "zamach" then -- odskok na miejsce strzału
		local x = min(1, g.zamach / g.trwa)
		g.p = g.skad:Lerp(g.dokad, gladko(0, 1, x))
		odskok = 4 * x * (1 - x) * min(2.2, 0.16 * (g.dokad - g.skad).Magnitude)
	end
	local pred = g.v.Magnitude
	-- obrót: za ruchem, przy strzale do bramki, w treningu do swojej bramki, z notatnikiem tam, gdzie jest miejsce
	local cel = g.kat
	if g.tryb == "zamach" then
		local d = V3(0, 0, Dane.BRAMKA.Z) - g.p
		cel = math.atan2(-d.X, -d.Z)
	elseif g.tryb == "trening" then
		cel = trening.kat
	elseif g.tryb == "notatnik" then
		cel = g.katN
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
		krokBramkarza(pola[g.nr], dt, g.pp)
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
		local cf = C * CF(g.p + Y * buty.wys) * KAT(0, g.kat, 0)
		local czyta = if notes and notes.n then notes.n:ustaw(t, dt, cf) else nil
		if czyta then skok += czyta.skok end
		kotek:ustaw(cf, {
			t = t, dt = dt, bieg = g.bieg * (1 - max(zam, kop)), faza = g.faza, stopa = g.stopa, skret = g.skret, ped = C:VectorToWorldSpace(g.v),
			zamach = zam, kop = kop, radosc = g.ra, smutek = g.sm, skok = skok, wzrok = g.wz,
			niesie = if czyta then czyta.niesie else g.tr, czyta = czyta and czyta.czyta, lapy = czyta and czyta.lapy, glowa = czyta and czyta.glowa,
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
		if notes.n then
			notes.n:rysuj()
			kamera.CFrame, kamera.FieldOfView = notes.n:kamera()
			if notes.n.koniec then poNotatniku() end
		else
			notes.m:niesiony(kotek.R)
		end
	end
	-- aura rośnie z nabitym szczęściem
	if g.tryb == "otwieranie" then
		aura:schowaj()
		boisko:ustaw(t, min(1, g.tlum))
	elseif g.tryb == "pasy" then
		aura:schowaj()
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

---------------------------------------------------------------- plac: sklepy, zagroda, rady
local radyOd, celStrzalki = 0, nil
local wyslano = 0
local function wyslijPozycje() -- inni gracze widzą kotka na placu i na pasach
	if g.t - wyslano < 0.1 then return end
	wyslano = g.t
	local co = if g.tryb == "trening" then 1 elseif g.tr > 0.5 then 2 elseif g.tryb == "zamach" or g.tryb == "scena" then 4 elseif g.ma then 3 else 0
	Stan.pozycja(g.p + przesuniecie(), g.kat, g.bieg, co)
end
local function mojaZagroda() -- przed swoją zagrodą: następne miejsce i jego cena; nil, gdy kotek stoi gdzie indziej albo zagroda jest już największa
	local z = LobbyDane.ZAGRODY[st.nrZagrody]
	if not z or not z.ulepsz or ((g.p - z.ulepsz.p) * PLASKO).Magnitude > z.ulepsz.r + 1 then return nil end
	return Wzory.cenaMiejsca(st.miejsca)
end
local function krokLobby()
	local t = g.t
	if g.tryb == "notatnik" or g.tryb == "pasy" then return end
	local sk = if g.tryb == "lobby" then sklepObok() else nil
	local cena = if g.tryb == "lobby" and not sk then mojaZagroda() else nil
	g.sklep, g.cenaMiejsca = sk, cena
	if Interfejs.wOknie() then
		hud:zachec(nil)
	elseif notes then
		hud:zachec("OPEN NOTEBOOK")
	elseif sk then
		hud:zachec(SKLEP[sk])
	elseif cena then
		hud:zachec("PEN SLOT " .. st.miejsca + 1, cena)
	else
		hud:zachec(nil)
	end
	if t - radyOd > 0.25 then
		radyOd = t
		local rada
		rada, celStrzalki = Podpowiedzi.lobby(st, g.tryb, notes and notes.id, hud.dotyk)
		hud:rada(rada)
	end
end
local function powieksz() -- jeszcze jedno miejsce w zagrodzie
	if g.kupuje then return end
	if st.monety < g.cenaMiejsca then return hud:krzycz("NEED " .. skrot(math.ceil(g.cenaMiejsca - st.monety)) .. " MORE PAWS", B.CZERWIEN) end
	g.kupuje = true
	task.spawn(function()
		local ok, w = Stan.akcja("zagroda", "powieksz")
		g.kupuje = false
		if not ok then return hud:krzycz(tostring(w):upper(), B.CZERWIEN) end
		Dzwiek.kup()
		g.radosc = 0.9
		hud:krzycz("YOUR PEN NOW FITS " .. w.miejsca .. " PETS!", B.ZIELEN, 1.6)
	end)
end
hud.uzyj:Connect(function()
	if Interfejs.wOknie() then return end
	if notes then otworzNotes() elseif g.sklep then Interfejs.otworz(g.sklep) elseif g.cenaMiejsca then powieksz() end
end)

---------------------------------------------------------------- jedna chwila skilla i otwierania
local NOC = Color3.fromRGB(140, 120, 158)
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
	local od, fov = g.kamOd, g.fovOd -- skąd patrzył gracz; po obronie kamera kończy już za kotkiem
	if n > koniec / 2 then od, fov = Kamera.za(BC * g.p, g.katStrzalu), Kamera.FOV end
	kamera.FieldOfView = mix(fov, para.modul.KAMERA[3], x)
	kamera.CFrame = od:Lerp(para.stan:ujecie(s), x)
	if para.skill.nastroj ~= "dzien" then
		local noc = boisko:fala(300 * math.clamp((s - 0.05) / 1.1, 0, 1) ^ 2, 300 * math.clamp((s - 12.9) / 1.3, 0, 1) ^ 2)
		if noc then
			local k = otoczenie:Lerp(NOC, noc)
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
		pokaz:lot(baza * mn, u, B.ZLOTO, para.stan.poz, baza)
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
	if not koniec and g.t - g.otwOd > 25 then koniec = true end -- zwierzak się nie zbudował; i tak już jest w zagrodzie
	if koniec then return poOtwarciu() end
	local jest, ch = otw.t or 0, otw.CH
	for _, w in ch and ch.wstrzasy or {} do if bylo < w and jest >= w then Dzwiek.kapsula("drga", g.klasa) end end
	if ch and bylo < ch.otwarcie and jest >= ch.otwarcie then Dzwiek.kapsula("otwarcie", g.klasa) end
	local cf, fov = otw:kamera()
	local x = gladko(0, 0.7, g.t - g.otwOd)
	kamera.CameraType = Enum.CameraType.Scriptable
	kamera.CFrame, kamera.FieldOfView = kamera.CFrame:Lerp(cf, if x < 1 then x else 1), mix(50, fov or 50, x)
end

---------------------------------------------------------------- start
aura = Aura.nowa(workspace)
Dzwiek.cisza()
st = Stan.czekaj()
lobby = Plac.nowe(workspace)
lobby:mojaZagroda(st.nrZagrody)
budujPas(1) -- ten widać od razu; pozostałe dwa budują się w tle
task.spawn(function() for nr = 2, #Katalog.STREFY do budujPas(nr) end end)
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
	admin = if st.admin then { strzal = Pokazy.strzal, kapsula = Pokazy.kapsula, notatnik = Pokazy.notatnik, stan = function() return st end, proba = function(x) return Stan.akcja("proba", x) end } else nil,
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
						g.tryb = "lobby"
						doLobby()
					end
				end)
			end
		end
		if pas >= 2 then pas = 0 end
		Interfejs.pas(pas, pasBarwy)
	end
	local cel = workspace:GetAttribute("Przenies") -- do prób: miejsce w układzie lobby, także na pasach
	if cel then
		workspace:SetAttribute("Przenies", nil)
		stopTrening()
		g.v = ZERO
		local nr = Swiat.gdzie(cel)
		if nr ~= g.nr and (nr == 0 or pola[nr]) then przejdz(nr, cel) else g.p = cel - przesuniecie() end
	end
	kotwicz()
	if g.tryb == "scena" then
		skill(dt)
	else
		if g.tryb == "zamach" then g.zamach += dt end
		local lad = workspace:GetAttribute("Ladunek") -- do prób: od razu tyle drogi
		if lad and g.strefa then
			g.droga = lad * g.strefa.droga
			workspace:SetAttribute("Ladunek", nil)
		end
		krok(dt)
		if g.tryb == "otwieranie" then otwieraj(dt) end
		if g.nr == 0 then krokLobby() end
		if g.tryb == "zamach" and g.zamach >= g.trwa then wejdz() end
	end
	Kamera.klatka(uklad() * g.p, dt)
	pozostalePasy(dt)
	local p = g.p + przesuniecie()
	if g.nr <= 1 then lobby:ustaw(g.t, dt, { gracz = p }) end
	Swiat.ustaw(p, dt)
	if g.tryb ~= "scena" then swiatlo(p.Z) end
	inni:ustaw(g.t, dt, if g.tryb ~= "scena" then p else nil)
	wyslijPozycje()
	workspace:SetAttribute("Tryb", g.tryb)
	workspace:SetAttribute("Ma", g.ma)
	workspace:SetAttribute("CzasSceny", if g.tryb == "scena" then czasSceny else 0)
end)
-- siła nad bramkarzami, których widać z tego miejsca
local listaSil = {}
local function zaSklepem(p) -- z placu napis widać tylko w przejściu między sklepami, nie przez ich dachy
	local L = Swiat.lobby()
	local a, b = L:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position), L:PointToObjectSpace(p)
	return a.Z > -36 and b.Z < -36 and math.abs(a.X + (b.X - a.X) * (a.Z + 36) / (a.Z - b.Z)) > 26
end
local function sily()
	table.clear(listaSil)
	local z = g.p.Z + przesuniecie().Z
	for nr, s in pola do
		local d = z - (Swiat.Z[nr] - Dane.DL) -- jak daleko przed kotkiem stoi ten bramkarz
		if d > -20 and d < 150 then
			local p = Swiat.pas(nr) * V3(s.bx, 7.2, -Dane.DL + 2.4)
			if not zaSklepem(p) then table.insert(listaSil, { p = p, nazwa = s.strefa.bramkarz, sila = s.strefa.sila, ma = Wzory.czyGol(st, s.strefa) }) end
		end
	end
	return listaSil
end
-- napisy przyklejone do świata: już po ruchu kamery
RunService:BindToRenderStep("Crycket11Napisy", Enum.RenderPriority.Camera.Value + 2, function(dt)
	local t = g.t
	local C = uklad()
	local swobodnie = not Interfejs.wOknie() and (g.tryb == "boisko" or g.tryb == "zamach" or g.tryb == "lobby" or g.tryb == "trening")
	hud:bramkarze(if swobodnie then sily() else nil)
	if g.strefa and (g.tryb == "boisko" or g.tryb == "zamach") then
		hud:szczescie(g.szcz, g.strefa.maks, Katalog.wg.SKILLE[skillId()].szczescie, Wzory.ladowanie(Wzory.szybkosc(st)) / Katalog.GRACZ.szybkosc)
		hud:strzalka(if not g.ma and t > g.wolnaOd then C * (g.pp + Y * 2.4) else nil, t, C * g.p)
		if g.tryb == "boisko" then hud:rada(if czeka then "GET READY..." else Podpowiedzi.boisko(st, g.strefa, g.u or 0, g.ma, hud.dotyk)) end
	elseif not g.strefa and (g.tryb == "lobby" or g.tryb == "trening") and not Interfejs.wOknie() then
		hud:strzalka(if celStrzalki then C * (celStrzalki + Y * 7) else nil, t, C * g.p)
	else
		hud:strzalka(nil)
	end
	Interfejs.klatka(t, dt)
end)
