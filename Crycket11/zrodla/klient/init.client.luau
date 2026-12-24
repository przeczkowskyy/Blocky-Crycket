--!optimize 2
-- CRYCKET 11 (prototyp): z poczekalni kotek wychodzi na boisko, prowadzi piłkę i ładuje moc. Każda jedna trzecia mocy otwiera silniejszy skill,
-- a skill gra na tym samym boisku: strzał, obrona bramkarza, wynik. Ruch liczy ten plik; skille składa Skladanka.luau.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local StarterGui = game:GetService("StarterGui")
local RS = game:GetService("ReplicatedStorage")
local Wspolne = RS:WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local Crycket = RS:WaitForChild("Crycket")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Dane = require(Crycket:WaitForChild("BoiskoDane"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Skladanka = require(Crycket:WaitForChild("Skladanka"))
local Postac = require(Crycket:WaitForChild("Postac"))
local Boisko = require(Crycket:WaitForChild("Boisko"))
local Poczekalnia = require(Crycket:WaitForChild("Poczekalnia"))
local Aura = require(script:WaitForChild("Aura"))
local Dzwiek = require(script:WaitForChild("Dzwiek"))
local Interfejs = require(script:WaitForChild("Interfejs"))
local gladko, mix = L.gladko, L.mix
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, min, max, abs, exp, rad = math.sin, math.cos, math.pi, math.min, math.max, math.abs, math.exp, math.rad
local ZERO, Y = Vector3.zero, Vector3.yAxis
local C, RP = Dane.CF, Dane.RP
local CI = C:Inverse()

local gracz = Players.LocalPlayer
local kamera = workspace.CurrentCamera
for _, x in { "Backpack", "PlayerList", "EmotesMenu", "Health" } do pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType[x], false) end

---------------------------------------------------------------- ustawienia
local PREDKOSC = 17 -- studów na sekundę
local DROGA = 230 -- tyle studów prowadzenia piłki ładuje całą moc (ok. 14 s biegu)
local WMIEJSCU = 0.035 -- a tyle mocy na sekundę daje podbijanie piłki w miejscu
local KROK = 5.6 -- długość pełnego kroku
local KONIEC = 15.72 -- piłka leży już u nóg kotka, a po obronie nic nie zostało: skill oddaje boisko bez cięcia
local OGON, SZYBCIEJ = 13.3, 1.45 -- po wyniku czas biegnie szybciej, żeby gracz prędzej wrócił do gry
local DYSTANS, KAT_MAX = 21, rad(52) -- najbliższe miejsce strzału i największy kąt do bramki; kotek najpierw tam odskakuje
local PAS = 0.42 -- jak długo pasy zakrywają ekran przy pomijaniu skilla

local ataki, obrony = {}, {} -- ataki: według id
for _, s in Skille.ATAKI do if Skladanka.jest("Ataki", s.id) then ataki[s.id] = s end end
for _, s in Skille.OBRONY do if Skladanka.jest("Obrony", s.id) then table.insert(obrony, s) end end
local zal = {} -- skille w gniazdach 1, 2, 3
for i, id in Skille.ZALOZONE do zal[i] = assert(ataki[id], "brak skilla " .. id) end
Interfejs.pas(1, zal[1]) -- pasy zasłaniają ekran, aż szatnia i kotek będą gotowe

---------------------------------------------------------------- świat
local SWIATLO = {
	FogStart = 5000, FogEnd = 10000, ClockTime = 14, GeographicLatitude = 60, Brightness = 1.35,
	Ambient = Color3.fromRGB(158, 146, 168), OutdoorAmbient = Color3.fromRGB(158, 146, 168),
	EnvironmentDiffuseScale = 0, EnvironmentSpecularScale = 0, GlobalShadows = false,
}
local bloom = Instance.new("BloomEffect")
bloom.Name, bloom.Intensity, bloom.Size, bloom.Threshold, bloom.Parent = "BloomBoiska", 0.10, 18, 1.8, Lighting
local function swiatlo(tab) for k, v in tab do Lighting[k] = v end end
swiatlo(SWIATLO)
local boisko = Boisko.nowe(workspace)

local koty = {} -- kotek w stroju każdego skilla i bramkarz w stroju każdej obrony, budowane raz
local function kot(rodzaj, s)
	local klucz = rodzaj .. s.id
	while koty[klucz] == "budowa" do task.wait() end
	if not koty[klucz] then
		koty[klucz] = "budowa"
		koty[klucz] = Postac.nowa(Skladanka.dane(rodzaj, s.id), nil, s.szalik)
	end
	return koty[klucz]
end
local poczekalnia = Poczekalnia.nowa(workspace)
local aura = Aura.nowa(workspace)

---------------------------------------------------------------- stan gry
local g = {
	tryb = "poczekalnia", t = 0, -- poczekalnia → wyjscie → boisko → zamach → scena → boisko
	p = Poczekalnia.START, v = ZERO, kat = pi, faza = 0, skret = 0, bieg = 0, stopa = 0, -- kotek (kat 0 = twarzą do bramki)
	pp = Dane.PILKA, pv = ZERO, obr = CF(), ma = false, chwyt = 0, wolnaOd = 0, trafy = 0, -- piłka
	bx = 0, bv = 0, moc = 0, poziom = 0, gole = 0, obrony = 0, wyj = 0, zjazd = 0, radosc = 0, smutek = 0, tlum = 0,
	siatka = nil, rzut = nil, fokus = Dane.START,
}
local kotek, bramkarz, para -- para: skill, który właśnie gra

---------------------------------------------------------------- przebieranie
local function ubierz(nowy)
	if kotek == nowy then return end
	if kotek then kotek:pokaz(false) end
	kotek = nowy
	if g.tryb ~= "scena" then kotek:pokaz(true, workspace) end
end
local function ubierzBramkarza(nowy)
	if bramkarz == nowy then return end
	if bramkarz then bramkarz:pokaz(false) end
	bramkarz = nowy
	if g.tryb ~= "scena" then bramkarz:pokaz(true, workspace) end
end

local function przebierz(s) -- w stroju skilla s; pierwsza budowa stroju oddaje klatki, więc nie może stać w pętli gry
	local gotowy = koty["Ataki" .. s.id]
	if gotowy and gotowy ~= "budowa" then return ubierz(gotowy) end
	task.spawn(function()
		local k = kot("Ataki", s)
		if g.tryb ~= "scena" and g.tryb ~= "zamach" then ubierz(k) end
	end)
end

---------------------------------------------------------------- trzy skille w pogotowiu: budują się w tle (każdy kilka sekund), z wylosowaną obroną i wynikiem
local pary, zbedne = {}, {} -- pary[i]: gotowy skill z gniazda i
local czeka = nil -- skill wybrany, zanim się przygotował: odpali sam, gdy będzie gotowy
local function nastepny() -- najpierw ten, na który gracz czeka, potem najmocniejszy odblokowany, na końcu reszta po kolei
	for _, i in { czeka or 0, g.poziom, 1, 2, 3 } do
		if i > 0 and not pary[i] then return i end
	end
	return nil
end
local worek = {} -- losowanie bez powtórek: każda z trzech obron pada raz, zanim worek napełni się od nowa
local function losujObrone()
	local w = workspace:GetAttribute("WymusObrone") -- do prób
	for _, s in obrony do if s.id == w then return s end end
	if #worek == 0 then worek = table.clone(obrony) end
	return table.remove(worek, math.random(#worek))
end
local function zbuduj(atak)
	local ob = losujObrone()
	kot("Ataki", atak)
	kot("Obrony", ob)
	local w = workspace:GetAttribute("WymusWynik")
	local gol = if w == "Gol" then true elseif w == "Obrona" then false else math.random() < Skille.SZANSA_GOLA[atak.poziom]
	for proba = 1, 4 do -- brak pamięci na siatki mija po sprzątaniu
		local ok, x = pcall(Skladanka.zbuduj, atak.id, ob.id, gol)
		if ok then
			x.stan.bloom.Enabled = false
			x.skill, x.ob = atak, ob
			x.stan:naBoisku({ G = C * Dane.START })
			x.stan:ustaw(0, kamera.CFrame)
			x.stan:wejdzPoKawalku(workspace)
			return x
		end
		warn("Skill " .. atak.id .. " / " .. ob.id .. " nie zbudował się, próba " .. proba .. ": " .. tostring(x))
		task.wait(proba)
	end
	return nil
end
local function opisz() -- do prób: co jest gotowe
	local w = {}
	for i = 1, 3 do
		local p = pary[i]
		w[i] = if p then p.atak .. "/" .. p.obrona .. "/" .. (if p.gol then "Gol" else "Obrona") else "-"
	end
	workspace:SetAttribute("Gotowa", table.concat(w, " "))
end
local function robotnik()
	while true do
		task.wait()
		if g.tryb == "scena" or g.tryb == "zamach" then continue end -- w czasie skilla nic nie buduje się w tle
		local z = table.remove(zbedne)
		if z then
			Skladanka.zwolnij(z)
			continue
		end
		local i = nastepny()
		if not i then continue end
		local s = zal[i]
		local p = zbuduj(s)
		local gdzie = table.find(zal, s) -- w czasie budowy gracz mógł przełożyć skille
		if p then
			if gdzie and not pary[gdzie] then pary[gdzie] = p else table.insert(zbedne, p) end
		end
		opisz()
	end
end
for _, a in { "WymusObrone", "WymusWynik" } do
	workspace:GetAttributeChangedSignal(a):Connect(function()
		for i = 1, 3 do
			if pary[i] then
				table.insert(zbedne, pary[i])
				pary[i] = nil
			end
		end
		opisz()
	end)
end
-- wkłada skill do gniazda; jeśli był w innym, tamto dostaje skill z tego gniazda
local function zmien(i, s)
	local j = table.find(zal, s)
	if j == i then return end
	if j then
		zal[i], zal[j] = s, zal[i]
		pary[i], pary[j] = pary[j], pary[i]
	else
		if pary[i] then table.insert(zbedne, pary[i]) end
		zal[i], pary[i] = s, nil
	end
	opisz()
	Interfejs.zalozone(zal)
	if g.tryb == "poczekalnia" or g.poziom == i then -- kotek od razu przymierza strój
		przebierz(s)
		aura:wybuch(g.t)
	end
end

---------------------------------------------------------------- skill na boisku: nic nie zmienia ekranu, efekt gra przy kotku i w bramce
local pas = 0 -- pasy przy pomijaniu: 0 pusto → 1 zakryte → 2 pusto
local naZakryciu
local czasSceny, policzone, zanik = 0, false, nil
local function kamBoiska() return C * CFrame.lookAt(g.fokus + V3(0, 13.5, 21), g.fokus + V3(0, 3.4, -8)) end
local function wejdz()
	para = pary[g.skill]
	pary[g.skill] = nil
	g.tryb, czasSceny, policzone = "scena", 0, false
	local G = C * g.p
	para.stan:naBoisku({ G = G, pilka = C * g.pp, kot = L.pozy(kotek), bramkarz = L.pozy(bramkarz) })
	boisko:nastroj(para.skill.nastroj or "noc", G, C * Dane.BRAMKA.Position)
	bloom.Enabled, para.stan.bloom.Enabled = false, true
	para.stan:wyjdzNaBoisko()
	para.stan:ustaw(0, kamera.CFrame)
	boisko:oddaj(true)
	kotek:pokaz(false)
	bramkarz:pokaz(false)
	aura:schowaj()
	Interfejs.cyfra(g.t, nil, 0)
	Dzwiek.przygotuj(para.atak, para.obrona, para.gol)
	Interfejs.ekran("scena")
end
local function wynik() -- w chwili napisu GOAL! albo SAVED!
	policzone = true
	if para.gol then
		g.gole += 1
		g.tlum = 3.2
	else
		g.obrony += 1
	end
	Interfejs.wynik(g.gole, g.obrony)
end
local function wyjdz()
	Dzwiek.cisza()
	if not policzone then wynik() end
	local gra = para.stan.gra
	local ko, br = L.pozy(para.stan.kot), L.pozy(para.stan.bramkarz)
	para.stan:schowajSie()
	para.stan.bloom.Enabled, bloom.Enabled = false, true
	boisko:fala(0, 0)
	boisko:oddaj(false)
	swiatlo(SWIATLO)
	Interfejs.ekran("mecz")
	-- kotek i piłka zostają dokładnie tam, gdzie skończył je skill
	local kier = CI:VectorToWorldSpace(gra.kier)
	g.tryb, g.moc, g.poziom, g.ma, g.v, g.pv = "boisko", 0, 0, false, ZERO, ZERO
	g.kat, g.pp, g.wolnaOd = math.atan2(-kier.X, -kier.Z), CI * (gra.A * gra.B), 0
	g.pp = V3(g.pp.X, RP, g.pp.Z)
	g.bieg, g.stopa, g.bx, g.bv = 0, 0, 0.5, 0
	kotek:pokaz(true, workspace)
	bramkarz:pokaz(true, workspace)
	zanik = { t = 0, kot = ko, bramkarz = br }
	table.insert(zbedne, para)
	para = nil
	opisz()
end
-- za blisko bramki albo z boku kotek najpierw odskakuje na dobre miejsce
local function miejsceStrzalu(p)
	local pk = CI * p.modul.PK
	local d = g.p - V3(pk.X, 0, pk.Z)
	local kat = math.clamp(math.atan2(d.X, d.Z), -KAT_MAX, KAT_MAX)
	local r = max(DYSTANS, (d * V3(1, 0, 1)).Magnitude)
	return V3(math.clamp(pk.X + sin(kat) * r, -Dane.SZER + 1.4, Dane.SZER - 1.4), 0, min(pk.Z + cos(kat) * r, Dane.DL - 2))
end
local function strzel(i)
	if g.tryb ~= "boisko" or g.poziom < i or not g.ma then return end
	local p = pary[i]
	if not p then
		czeka = i
		return
	end
	czeka = nil
	g.skill = i
	g.tryb, g.zamach, g.skad, g.dokad, g.v = "zamach", 0, g.p, miejsceStrzalu(p), ZERO
	g.trwa = 0.30 + 0.022 * (g.dokad - g.p).Magnitude
	ubierz(kot("Ataki", p.skill)) -- strój skilla i obrony wskakuje w błysku aury
	ubierzBramkarza(kot("Obrony", p.ob))
	aura:wybuch(g.t)
	Interfejs.wachlarz(false)
	Dzwiek.poziom(i)
end
-- z poczekalni przez bramę na boisko i z powrotem
local function wyjdzNaBoisko()
	if g.tryb ~= "poczekalnia" then return end
	g.tryb, g.wyj, g.zjazd, g.wyjT = "wyjscie", 0, 0, 0
	Interfejs.ekran("")
end
local function doPoczekalni()
	g.tryb, g.p, g.v, g.kat = "poczekalnia", Poczekalnia.START, ZERO, pi
	g.ma, g.moc, g.poziom, g.wyj, g.zjazd, czeka = false, 0, 0, 0, 0, nil
	g.pp, g.pv = Dane.PILKA, ZERO
	poczekalnia:pokaz(true)
	Interfejs.ekran("poczekalnia")
end
Interfejs.graj:Connect(wyjdzNaBoisko)
Interfejs.dom:Connect(function()
	if g.tryb == "boisko" and pas <= 0 then pas, naZakryciu = 0.001, doPoczekalni end
end)
Interfejs.pomin:Connect(function()
	if g.tryb == "scena" and czasSceny > 0.6 and pas <= 0 then pas, naZakryciu = 0.001, wyjdz end
end)

---------------------------------------------------------------- ruch na boisku
local function kierunek() -- z klawiatury, gałki albo dotyku; już względem kamery
	local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
	local proba = workspace:GetAttribute("Idz") -- do prób
	if proba then return proba end
	if Interfejs.wOknie() then return ZERO end
	return if h then CI:VectorToWorldSpace(h.MoveDirection) else ZERO -- kierunek świata → układ boiska
end
local function przodKata(k) return V3(-sin(k), 0, -cos(k)) end
local function krok(dt)
	local t = g.t
	local wPocz, wychodzi = g.tryb == "poczekalnia", g.tryb == "wyjscie"
	local ch = if g.tryb == "boisko" or wPocz then kierunek() * V3(1, 0, 1) else ZERO
	if wychodzi then -- sam biegnie przez środek bramy, a potem na swoje miejsce
		g.wyjT += dt
		local cel = if g.p.Z > Poczekalnia.Z0 + 3 and abs(g.p.X) > 1.5 then V3(0, 0, Poczekalnia.Z0 + 2) elseif g.p.Z > Dane.DL - 3 then V3(0, 0, Dane.DL - 6) else Dane.START
		ch = ((cel - g.p) * V3(1, 0, 1)).Unit
		if (g.p - Dane.START).Magnitude < 1.6 or g.wyjT > 7 then
			g.tryb = "boisko"
			Interfejs.ekran("mecz")
			Interfejs.krzycz("KICK OFF!", Skille.BARWY[3])
		end
	end
	if ch.Magnitude > 1 then ch = ch.Unit end
	g.v += (ch * PREDKOSC - g.v) * (1 - exp(-dt * (if ch.Magnitude > 0.1 then 9 else 13)))
	local n = g.p + g.v * dt
	local gr
	if wPocz then
		local wBramie = abs(n.X) < Poczekalnia.BRAMA
		gr = V3(math.clamp(n.X, -Poczekalnia.X, Poczekalnia.X), 0, math.clamp(n.Z, if wBramie then Poczekalnia.Z0 - 1 else Poczekalnia.ZMIN, Poczekalnia.ZMAX))
		if gr.Z < Poczekalnia.Z0 + 0.5 then task.defer(wyjdzNaBoisko) end -- sam wszedł w bramę
	elseif wychodzi then
		gr = n * V3(1, 0, 1)
	else
		gr = V3(math.clamp(n.X, -Dane.SZER + 1.4, Dane.SZER - 1.4), 0, math.clamp(n.Z, -Dane.DL + 8, Dane.DL - 2))
	end
	if gr.X ~= n.X then g.v *= V3(0, 1, 1) end
	if gr.Z ~= n.Z then g.v *= V3(1, 1, 0) end
	g.p = gr
	local odskok = 0
	if g.tryb == "zamach" then -- odskok na miejsce strzału
		local x = min(1, g.zamach / g.trwa)
		g.p = g.skad:Lerp(g.dokad, gladko(0, 1, x))
		odskok = 4 * x * (1 - x) * min(2.2, 0.16 * (g.dokad - g.skad).Magnitude)
	end
	local pred = g.v.Magnitude
	-- obrót: za ruchem, a przy odpalaniu skilla do bramki
	local cel = g.kat
	if g.tryb == "zamach" then
		local d = V3(0, 0, Dane.BRAMKA.Z) - g.p
		cel = math.atan2(-d.X, -d.Z)
	elseif pred > 1.2 then
		cel = math.atan2(-g.v.X, -g.v.Z)
	end
	local r = (cel - g.kat + pi) % (2 * pi) - pi
	local dk = r * (1 - exp(-dt * 11))
	g.kat += dk
	g.skret += (math.clamp(dk / max(dt, 1e-3) / 6, -1, 1) - g.skret) * (1 - exp(-dt * 8))
	g.bieg += (min(1, pred / PREDKOSC) - g.bieg) * (1 - exp(-dt * 12))
	local wMiejscu = if g.ma and pred < 2 then 1 else 0
	g.stopa += (wMiejscu - g.stopa) * (1 - exp(-dt * 8))
	g.faza += (pred / KROK + 1.15 * g.stopa) * 2 * pi * dt

	-- piłka
	local przod = przodKata(g.kat)
	local prawo = V3(-przod.Z, 0, przod.X)
	local od = (g.pp - g.p) * V3(1, 0, 1)
	if not g.ma and t > g.wolnaOd and od.Magnitude < 3.1 and g.pp.Y < 3 and g.tryb == "boisko" then
		g.ma, g.chwyt = true, 0
		Dzwiek.dotyk(1)
	end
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
		local cel2 = g.p + przod * dal + prawo * lat + Y * (RP + 0.16 * g.bieg * sin(pi * u))
		local k = mix(7, 24, g.chwyt)
		g.pp += (cel2 - g.pp) * (1 - exp(-dt * k))
		g.pv = (g.pp - stara) / max(dt, 1e-3)
		g.moc = min(1, g.moc + pred * dt / DROGA + WMIEJSCU * g.stopa * dt)
	elseif g.rzut then -- u bramkarza
		local rece = bramkarz and bramkarz.R and CI * ((bramkarz.R.RightHand.Position + bramkarz.R.LeftHand.Position) / 2)
		if rece then g.pp = rece + V3(0, 0.3, 0.7) end
		if t > g.rzut then
			g.rzut = nil
			local cel2 = V3(g.p.X * 0.7, RP, min(g.p.Z - 5, 14))
			local T = 1.0
			g.pv = V3((cel2.X - g.pp.X) / T, (cel2.Y - g.pp.Y) / T + 0.5 * 60 * T, (cel2.Z - g.pp.Z) / T)
		end
	else
		g.pv -= Y * 60 * dt
		local p = g.pp + g.pv * dt
		if p.Y < RP then
			p = V3(p.X, RP, p.Z)
			g.pv = V3(g.pv.X, if g.pv.Y < -3 then -0.55 * g.pv.Y else 0, g.pv.Z)
		end
		if p.Y < RP + 0.02 then g.pv *= V3(exp(-1.5 * dt), 1, exp(-1.5 * dt)) end
		if p.Z > -Dane.DL + 1.5 or abs(p.X) > 6 then -- poza bramką odbija się od płotka
			if abs(p.X) > Dane.SZER - 0.9 then p, g.pv = V3(math.clamp(p.X, -Dane.SZER + 0.9, Dane.SZER - 0.9), p.Y, p.Z), g.pv * V3(-0.6, 1, 1) end
			if p.Z > Dane.DL - 0.9 or p.Z < -Dane.DL + 1.5 then p, g.pv = V3(p.X, p.Y, math.clamp(p.Z, -Dane.DL + 1.5, Dane.DL - 0.9)), g.pv * V3(1, 1, -0.6) end
		else
			p, g.pv = V3(math.clamp(p.X, -5, 5), p.Y, max(p.Z, -35.4)), g.pv * V3(0.9, 1, 0)
		end
		g.pp = p
		if g.powrot and t > g.powrot then -- po golu nowa piłka spada z nieba obok kotka
			g.powrot = nil
			local z = if g.p.X > 0 then -5 else 5
			g.pp, g.pv = V3(g.p.X + z, 15, math.clamp(g.p.Z - 3, -Dane.DL + 9, Dane.DL - 4)), ZERO
			stara = g.pp
		end
	end
	local dp = (g.pp - stara) * V3(1, 0, 1)
	if dp.Magnitude > 1e-4 then g.obr = CFrame.fromAxisAngle(Y:Cross(dp).Unit, dp.Magnitude / RP) * g.obr end
	boisko:ustawPilke(g.pp, g.obr)

	-- siatka bramki faluje po golu
	if g.siatka then
		local e = t - g.siatka.t
		boisko.bramka:ustaw(g.siatka.p, 1.6 * exp(-2.2 * e) * cos(9 * e), 0.35 * exp(-1.6 * e), 9 * e)
		if e > 4 then g.siatka = nil end
	end

	-- bramkarz pilnuje bramki: drobi w bok za piłką
	local celB = math.clamp(g.pp.X * 0.32, -3.6, 3.6)
	local vb = math.clamp((celB - g.bx) * 5, -7, 7)
	g.bv += (vb - g.bv) * (1 - exp(-dt * 8))
	g.bx += g.bv * dt
	g.fazaB = (g.fazaB or 0) + (abs(g.bv) / 2.4) * 2 * pi * dt

	g.radosc, g.smutek, g.tlum = max(0, g.radosc - dt), max(0, g.smutek - dt), max(0, g.tlum - dt)
	local ra = min(1, g.radosc * 3) * (if pred > 3 then 0.0 else 1)
	g.ra = (g.ra or 0) + (ra - (g.ra or 0)) * (1 - exp(-dt * 10))
	g.sm = (g.sm or 0) + ((if g.smutek > 0 and pred < 3 then 1 else 0) - (g.sm or 0)) * (1 - exp(-dt * 7))
	local zam = 0
	local patrzy = (g.pp - g.p)
	local wz = 0
	if not g.ma and patrzy.Magnitude > 1 and not wPocz and not wychodzi then wz = -((math.atan2(-patrzy.X, -patrzy.Z) - g.kat + pi) % (2 * pi) - pi) end
	g.wz = (g.wz or 0) + (math.clamp(-wz, -0.8, 0.8) - (g.wz or 0)) * (1 - exp(-dt * 6))
	if kotek then
		kotek:ustaw(C * CF(g.p) * KAT(0, g.kat, 0), {
			t = t, dt = dt, bieg = g.bieg * (1 - zam), faza = g.faza, stopa = g.stopa, skret = g.skret, ped = C:VectorToWorldSpace(g.v),
			zamach = zam, radosc = g.ra, smutek = g.sm, skok = 1.7 * g.ra * abs(sin(t * 6.5)) + odskok, wzrok = g.wz,
		})
	end
	if bramkarz then
		local bp = V3(g.bx, 0, -Dane.DL + 2.4)
		local d = g.pp - bp
		local kat = math.atan2(-d.X, -d.Z)
		kat = pi + math.clamp((kat - pi + pi) % (2 * pi) - pi, -0.6, 0.6)
		bramkarz:ustaw(C * CF(bp) * KAT(0, kat, 0), {
			t = t + 3, dt = dt, bieg = 0, faza = g.fazaB, bok = math.clamp(-g.bv / 5, -1, 1), broni = if g.rzut then 0.6 else 1, ped = ZERO,
			skok = 0.22 * max(0, sin(t * 4.2)) ^ 2 * (1 - min(1, abs(g.bv))),
		})
	end
	if zanik then -- z pozy skilla kotek i bramkarz płynnie przechodzą do zwykłego ruchu
		zanik.t += dt
		local x = gladko(0, 0.35, zanik.t)
		if kotek then L.przenikaj(kotek, zanik.kot, x) end
		if bramkarz and zanik.bramkarz then L.przenikaj(bramkarz, zanik.bramkarz, x) end
		if x >= 1 then zanik = nil end
	end
	-- poziom mocy: każda jedna trzecia otwiera kolejne gniazdo, a kotek przebiera się w strój tego skilla
	local poz = 0
	for i, p in Skille.PROGI do if g.moc >= p - 1e-4 then poz = i end end
	if poz > g.poziom then
		g.poziom = poz
		przebierz(zal[poz])
		aura:wybuch(t)
		Dzwiek.poziom(poz)
	end
	if czeka then
		if not g.ma then czeka = nil elseif pary[czeka] then strzel(czeka) end
	end
	local naBoisku = g.tryb == "boisko" or g.tryb == "zamach"
	g.widac = (g.widac or 0) + ((if not naBoisku then 0 elseif g.ma or g.tryb == "zamach" then 1 else 0.45) - (g.widac or 0)) * (1 - exp(-dt * 7))
	aura:ustaw(t, C * g.p + V3(0, odskok, 0), g.moc, g.poziom, if g.poziom > 0 then Skille.BARWY[g.poziom] else Color3.fromRGB(214, 206, 255), g.widac, kamera.CFrame)
	Interfejs.cyfra(t, if naBoisku then C * g.p + V3(0, 5.6 + odskok + 1.7 * g.ra * abs(sin(t * 6.5)), 0) else nil, g.poziom)
	poczekalnia:ustaw(t)
	boisko:ustaw(t, min(1, g.tlum))
end
local function kameraGry(dt)
	local cel = V3(g.p.X * 0.86, 0, g.p.Z)
	g.fokus += (cel - g.fokus) * (1 - exp(-dt * (if g.tryb == "wyjscie" then 30 else 6)))
	kamera.CameraType = Enum.CameraType.Scriptable
	kamera.FieldOfView = 50
	if g.tryb == "poczekalnia" then
		g.kamP = (g.kamP or g.p):Lerp(g.p, 1 - exp(-dt * 3))
		kamera.CFrame = C * Poczekalnia.kamera(g.kamP)
		return
	end
	if g.zjazd >= 1 then
		kamera.CFrame = kamBoiska()
		return
	end
	-- wyjście: kamera rusza za kotkiem przez bramę, a za nią wznosi się do zwykłego widoku
	g.wyj = min(1, g.wyj + dt / 0.9)
	if g.p.Z < 25 then g.zjazd = min(1, g.zjazd + dt / 1.1) end
	local za = CFrame.lookAt(V3(g.p.X * 0.8, 6.0, g.p.Z + 12), V3(g.p.X * 0.9, 3.6, g.p.Z - 9))
	local cf = Poczekalnia.kamera(g.kamP or g.p):Lerp(za, gladko(0, 1, g.wyj))
	kamera.CFrame = (C * cf):Lerp(kamBoiska(), gladko(0, 1, g.zjazd))
	if (CI * kamera.CFrame.Position).Z < Poczekalnia.Z0 - 0.5 or g.zjazd > 0.5 then poczekalnia:pokaz(false) end
end
-- jedna chwila skilla: kamera płynnie odchodzi od zwykłego widoku i na koniec do niego wraca
local NOC, DZIEN = Color3.fromRGB(140, 120, 158), SWIATLO.Ambient
local function skill(dt)
	local t = czasSceny
	local n = t + dt * (if t > OGON then SZYBCIEJ else 1)
	if t < OGON then Dzwiek.graj(n) end
	czasSceny = n
	local x = gladko(0, 1.0, n) * (1 - gladko(KONIEC - 2.0, KONIEC - 0.05, n))
	kamera.FieldOfView = mix(50, para.modul.KAMERA[3], x)
	g.fokus = V3(g.p.X * 0.86, 0, g.p.Z)
	kamera.CFrame = kamBoiska():Lerp(para.stan:ujecie(n), x)
	local noc = boisko:fala(300 * math.clamp((n - 0.05) / 1.1, 0, 1) ^ 2, 300 * math.clamp((n - 12.9) / 1.3, 0, 1) ^ 2)
	if noc then
		local k = DZIEN:Lerp(NOC, noc)
		Lighting.Ambient, Lighting.OutdoorAmbient = k, k
	end
	local t0 = os.clock()
	para.stan:ustaw(min(n, 15.9), kamera.CFrame)
	g.koszt = mix(g.koszt or 0, (os.clock() - t0) * 1000, 0.1)
	workspace:SetAttribute("Koszt", g.koszt) -- do prób: ile ms zajmuje policzenie jednej chwili
	if n >= para.modul.NAPIS and not policzone then wynik() end
	g.tlum = max(0, g.tlum - dt)
	boisko:ustaw(g.t, min(1, g.tlum))
	workspace:SetAttribute("CzasSceny", n)
	if n >= KONIEC and pas == 0 then wyjdz() end
end

---------------------------------------------------------------- start i pętla
Interfejs.moce(function(id) return string.format("%.1fK", Skladanka.moc(id) / 1000) end)
Interfejs.zalozone(zal)
Interfejs.wynik(0, 0)
Interfejs.start({ strzel = strzel, zmien = zmien })
Interfejs.ekran("poczekalnia")
Dzwiek.cisza()
ubierz(kot("Ataki", zal[1]))
ubierzBramkarza(kot("Obrony", obrony[math.random(#obrony)]))
opisz()
pas = 1.001
task.spawn(robotnik)
RunService:BindToRenderStep("Crycket11", Enum.RenderPriority.Camera.Value + 1, function(dt)
	dt = min(dt, if g.tryb == "scena" and Dzwiek.slychac(czasSceny) then 1 else 0.05)
	g.t += dt
	if pas > 0 then -- skośne pasy przy pomijaniu: w pół drogi wraca gra
		local byl = pas
		pas += dt / PAS
		if byl < 1 and pas >= 1 then
			pas = 1.001
			local f = naZakryciu
			naZakryciu = nil
			Interfejs.pas(1, zal[1])
			if f then f() end
		end
		if pas >= 2 then pas = 0 end
		Interfejs.pas(pas, zal[1])
	end
	if g.tryb == "scena" then
		skill(dt)
	else
		if g.tryb == "zamach" then
			g.zamach += dt
		end
		local lad = workspace:GetAttribute("Ladunek") -- do prób
		if lad then
			g.moc = lad
			workspace:SetAttribute("Ladunek", nil)
		end
		krok(dt)
		kameraGry(dt)
		if g.tryb == "zamach" and g.zamach >= g.trwa then wejdz() end
	end
	Interfejs.odswiez({ t = g.t, dt = dt, moc = g.moc, poziom = g.poziom, pilka = g.ma, czeka = czeka })
	workspace:SetAttribute("Tryb", g.tryb)
end)
