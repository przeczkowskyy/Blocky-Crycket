--!native
--!optimize 2
-- STRZAŁ „GALAXY YARN”: nitka z szalika, kłębek, galaktyka na posadzce, warkocze za piłką, łapa z włóczki na planszy, zaciśnięcie nitek na tytanie.
-- Właściciel: agent od strzału (razem z Kot.luau, DaneKota.luau i SiatkiStrzalu.luau). Umowa z init.luau:
--   nowy(dom, sc) → obiekt; ustaw(t, r) gdy widać boisko; schowaj() raz, gdy wjadą plansze; plansza(t, uk, kcf) pod planszami; sila(t) 0–1 do bloom
--   Strzal.pilka(t) → środek piłki; Strzal.obrot(t) → obrót piłki; Strzal.WSTRZASY = {{chwila, siła}} → drgania kamery
local L = require(script.Parent.Klocki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local N = require(script.Parent.SiatkiStrzalu)
local gladko, udzial, wyjscie, mix, klucze, los = L.gladko, L.udzial, L.wyjscie, L.mix, L.klucze, L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, pi, sqrt = math.sin, math.cos, math.abs, math.max, math.min, math.pi, math.sqrt
local X, Y = Vector3.xAxis, Vector3.yAxis
local M = {}
M.__index = M
M.NITKI = true -- strzał leci na nitkach: obrona może zostawić po nim resztki włóczki
local GOL, D, U1, KON, PEK = Czas.GOL, Czas.D, Czas.U1, Czas.KON, Czas.PEK
local PCHA = if GOL then Czas.KR else Czas.SM
local TE = if GOL then Czas.U2 else Czas.SM
local RP, B0, T, F, R, PK, HIT, BRAMA = U.RP, U.B0, U.T, U.F, U.R, U.PK, U.HIT, U.BRAMA

---------------------------------------------------------------- tor piłki: łuk w górę, uderzenie między łapy tytana (PK), po golu dalej do siatki
local TOR, KROK, DT, DK = {}, 0.25, 0, 0
do
	local W = { B0 - F * 3 - Y * 1.2, B0, V3(-2.6, 3.6, 2.4), V3(0.9, 6.6, 1.2), V3(4.2, 6.6, 0.2), PK, T, T + (T - PK) }
	local surowe, dl = {}, { 0 }
	for i = 2, #W - 2 do
		local a, b, c, d = W[i - 1], W[i], W[i + 1], W[i + 2]
		for q = 0, 59 do
			local x = q / 60
			table.insert(surowe, 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3))
		end
	end
	table.insert(surowe, T)
	for i = 2, #surowe do dl[i] = dl[i - 1] + (surowe[i] - surowe[i - 1]).Magnitude end
	DT, DK = dl[#dl], dl[4 * 60 + 1]
	local i = 1
	for q = 0, DT // KROK do
		local s = q * KROK
		while dl[i + 1] < s do i += 1 end
		TOR[q] = surowe[i]:Lerp(surowe[i + 1], (s - dl[i]) / (dl[i + 1] - dl[i]))
	end
	TOR[#TOR + 1] = T
end
local function tor(s)
	local x = math.clamp(s / KROK, 0, #TOR)
	local i = min(#TOR - 1, x // 1)
	return TOR[i]:Lerp(TOR[i + 1], x - i)
end
local function tau(t) return if t <= PCHA then min(t, KON) else KON + min(t, TE) - PCHA end -- podczas siłowania stoi, potem biegnie dalej
local LOT = { { 2.75, -0.33 }, { U1, 0 }, { 3.45, 0.31 }, { 3.90, 0.58 }, { 4.35, 0.76 }, { 4.75, 0.90 }, { KON, 1 }, { 5.2, 1.10 } }
local function droga(u)
	if u <= KON then return DK * math.clamp(klucze(LOT, u, 2), 0, 1) end
	return DK + (DT - DK) * udzial(KON, KON + TE - PCHA, u) ^ 1.25
end
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od posadzki
	for _ = 1, 4 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz)
end
M.UGI = { { TE, 0 }, { TE + 0.10, 1.45 }, { TE + 0.28, 1.95 }, { TE + 0.62, 0.10 }, { TE + 0.90, 0.24 }, { TE + 1.30, 0 } } -- ugięcie siatki
local NIES0, NIES1 = 13.85, Czas.WRACA -- nitka ściąga piłkę z bramki pod nogi strzelca (po golu)
function M.pilka(t)
	local C = V3(B0.X, RP, B0.Z)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.1, 2.7, t)), B0.Z)
	elseif t <= KON then
		return tor(droga(t))
	elseif t <= PCHA then
		return PK + X * (0.05 * sin(t * 61)) + Y * (0.05 * sin(t * 53 + 1)) - BRAMA.ZVector * (0.10 * sin(t * 23))
	elseif not GOL then -- po WRACA: podskok u nóg strzelca
		return C + Y * (skoki(0, 4.2, 26, 0, t - Czas.WRACA, 0.40))
	end
	if t <= TE then return tor(droga(tau(t))) end
	local function wSiatce(tt)
		local q = tt - TE
		local w = klucze(M.UGI, min(tt, TE + 0.28), 2)
		local z = HIT.Z + RP - w + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
		return BRAMA * V3(HIT.X - 0.9 * wyjscie(udzial(0.3, 2.2, q), 2), skoki(HIT.Y, 0, 17, RP, max(0, q - 0.26), 0.42), z)
	end
	if t < NIES0 then return wSiatce(t) end
	if t < NIES1 then
		local x = udzial(NIES0, NIES1, t)
		return wSiatce(NIES0):Lerp(C, x * x * (3 - 2 * x)) + Y * (1.2 * sin(pi * x))
	end
	return C + Y * skoki(0, 2.4, 26, 0, t - NIES1, 0.40)
end
local OBR = if GOL
	then { { 0, 0 }, { 1.0, 0 }, { 1.9, 0.06 }, { 2.7, 3.2 }, { U1, 3.6 }, { U1 + 0.25, 8 }, { KON, 30 }, { PCHA, 62 }, { TE, 70 }, { TE + 0.25, 72 }, { TE + 1.4, 70 }, { TE + 2.3, 22 * pi }, { NIES0, 22 * pi }, { NIES1 + 0.1, 16 * pi }, { D, 16 * pi } }
	else { { 0, 0 }, { 1.0, 0 }, { 1.9, 0.06 }, { 2.7, 3.2 }, { U1, 3.6 }, { U1 + 0.25, 8 }, { KON, 30 }, { PCHA, 62 }, { Czas.LAP, 67 }, { Czas.RZUT, 67 }, { Czas.WRACA, 74.5 }, { 15.7, 24 * pi }, { D, 24 * pi } }
function M.obrot(t) return CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2) end
M.WSTRZASY = if GOL then { { U1, 0.16 }, { KON, 0.36 }, { TE, 0.30 } } else { { U1, 0.16 }, { KON, 0.36 } }

---------------------------------------------------------------- pomocnicze krzywe
local TAU = 2 * pi
local W = U.WLOCZKA
local ROZ, LILA, BLEKIT = N.ROZ, N.LILA, N.BLEKIT
local BIALY = Color3.new(1, 1, 1)
local WRACA = Czas.WRACA
local Obr -- Obrona.luau, wczytana dopiero w `nowy` (obrona nie zna strzału, ale kolejność wczytywania zostaje dowolna)
local function wyp(t, a, b, c, d) return gladko(a, b, t) * (1 - gladko(c, d, t)) end
local function katmull(P, u) -- gładka krzywa przez punkty P[1..n], u = 0..n−1
	local n = #P
	local i = math.clamp(u // 1, 0, n - 2)
	local x = u - i
	local b, c = P[i + 1], P[i + 2]
	local a, d = P[i] or b * 2 - c, P[i + 3] or c * 2 - b
	return 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3)
end

---------------------------------------------------------------- nitka z szalika i pętla w powietrzu
-- Droga nitki: szalik (0) → łapa (1) → wielka pętla → nad piłkę (7) → zwoje wokół piłki (11). Widać okno od `a` do `b`.
local U_PILKA, U_KON = 7, 11
local OKNO_B = { { 0.60, 0.90 }, { 0.74, 1.0 }, { 0.80, 1.02 }, { 1.00, 1.75 }, { 1.12, 1.80 }, { 1.30, 2.45 }, { 1.38, 2.55 }, { 1.56, 3.8 }, { 1.82, 7.0 }, { 2.08, 9.2 }, { 2.36, U_KON }, { 2.8, U_KON } }
local PUSZCZA = 1.92 -- łapa puszcza nitkę, a kotek bierze rozbieg
local OKNO_A = { { PUSZCZA, 0 }, { 2.12, 1.1 }, { 2.44, 5.6 }, { 2.76, U_KON }, { 2.8, U_KON } }
local KAT0 = math.rad(142)
local function petla(A, H, C, t)
	local function kol(i) return V3(0.16 * sin(t * 2.7 + i * 1.7), 0.18 * sin(t * 2.3 + i * 2.1), 0.14 * sin(t * 3.1 + i)) end
	local ob = mix(1.1, 2.3, gladko(1.82, 2.7, t))
	local function zwoje(v) -- ciasna spirala: nitka obiega piłkę coraz bliżej
		local a = KAT0 + v * ob * TAU
		local ro = mix(1.95, RP + 0.10, gladko(0, 1, v))
		return C + V3(cos(a) * ro, mix(0.5, 0, v) + 0.42 * v * sin(a + 1.3), sin(a) * ro)
	end
	local P = { A, H, V3(-6.9, 6.0, 4.7) + kol(1), V3(-5.3, 8.0, 3.7) + kol(2), V3(-2.9, 7.4, 3.0) + kol(3), V3(-2.2, 5.0, 3.2) + kol(4), V3(-4.3, 3.2, 4.7) + kol(5), zwoje(0) }
	return function(u) return if u <= U_PILKA then katmull(P, max(0, u)) else zwoje((u - U_PILKA) / (U_KON - U_PILKA)) end
end
local function obokPetli(k, u, t) -- nitki w wiązce biegną obok siebie i krzyżują się
	local am = 0.46 * gladko(1.05, 2.6, u) * (1 - 0.72 * gladko(6.0, 8.0, u))
	local th = TAU * k / 4 + 1.55 * u - 2.4 * t
	return V3(cos(th), sin(th), 0.7 * sin(th + 1)) * am
end
local function zwis(A, s, t) -- krótki luźny koniec przy szaliku: widać go zawsze, więc pętla efektu się domyka
	local w = TAU / D
	return A + V3(0.30 * s + 0.16 * s * s * sin(t * w * 11 + 2 * s), -0.95 * s, 0.34 * s + 0.12 * s * s * sin(t * w * 14 + 1))
end

-- lasso po golu: szalik (0) → łapa (1) → piłka (2) i z powrotem; po obronie nitka wraca między POW0 a POW1
local LASSO = { { 12.60, 0.95 }, { 13.05, 1.0 }, { 13.34, 1.55 }, { 13.74, 2.0 }, { WRACA, 2.0 }, { 15.40, 1.0 }, { 15.75, 0.95 } }
local POW0, POW1 = 14.50, 15.62
local GASNIE = RGB(196, 62, 84) -- zgaszona nitka ma barwę szalika

---------------------------------------------------------------- warkocze za piłką
local function sciezka(d) -- d: droga od miejsca kopnięcia; ujemna wije się po posadzce, więc warkocze wyciągają się z galaktyki
	if d >= 0 then return tor(d) end
	local x = -d
	local a, ro = KAT0 + 0.8 + x / 1.5, min(3.0, 0.26 * x)
	return V3(B0.X + cos(a) * ro, mix(B0.Y, 0.16, gladko(0, 1.4, x)), B0.Z + sin(a) * ro)
end
local DLUG = { 15.0, 12.2, 13.8, 10.6 }
local function ogon(k, d, t, glowa, sila)
	local am = gladko(0, 2.0, d) * min(1.55, 0.36 + 0.115 * d) * sila
	local th = TAU * k / 4 + 0.58 * d - 5.5 * t
	local p = sciezka(glowa - d) + R * (0.85 * am * cos(th)) + Y * (am * sin(th)) + Y * (0.42 * sila * gladko(1, 6, d) * sin(0.72 * d - 6 * t))
	return if p.Y < 0.14 then V3(p.X, 0.14, p.Z) else p
end

---------------------------------------------------------------- zwoje na przedramionach tytana
local ZWOJE = 4.25
local function zwoj(nad, k, q, luz)
	local z = ZWOJE * q
	local a = z * TAU + (k // 3) * pi + 0.7 * k
	local c, s = cos(a), sin(a)
	local ro = (nad.bok + 0.17 + luz) / (abs(c) ^ 5 + abs(s) ^ 5) ^ 0.2 -- zaokrąglony kwadrat: nitka leży na pudle, a nie w powietrzu
	return nad.cf * V3(c * ro, (mix(-0.40, 0.34, q) + 0.035 * sin(z * 2.6 + k)) * nad.dl, s * ro)
end
local LUZNE = { V3(-1.5, -0.5, 1.5), V3(1.7, -0.6, 1.3), V3(-1.1, 1.1, 1.0), V3(1.3, 1.2, 0.9) } -- dokąd wystają luźne końce

---------------------------------------------------------------- paczka: nitki wokół tułowia tytana (gol)
local PACZKA = { { "y", -2.1, 0.10 }, { "y", -0.55, -0.12 }, { "y", 0.85, 0.09 }, { "x", -1.75, 0 }, { "x", 1.85, 0 } }
local function obwod(d, s, luz, wyk) -- punkt pętli w układzie tułowia; zaczyna i kończy się z tyłu; wyk: 7 leży na pudle, 2 to koło
	local a = -pi / 2 + s * TAU
	local c, q = cos(a), sin(a)
	local n = 1 / (abs(c) ^ wyk + abs(q) ^ wyk) ^ (1 / wyk)
	local w = Obr.BRYLA
	if d[1] == "y" then return V3(c * n * (w.X / 2 + luz), d[2] + d[3] * w.X * c, q * n * (w.Z / 2 + luz)) end
	return V3(d[2], c * n * (w.Y / 2 + luz), q * n * (w.Z / 2 + luz))
end

---------------------------------------------------------------- budowa
-- światło kłębka → zasięg, jasność: już w locie przygasa i zostaje słabe do końca siłowania, żeby karton tytana został kartonem
local function lampa(t)
	local a, b, c = gladko(3.25, 4.05, t), if GOL then gladko(TE - 0.10, TE + 0.25, t) else 0, gladko(15.8, 15.98, t)
	return mix(mix(mix(15, 7.5, a), 10, b), 15, c), mix(mix(mix(1.3, 0.6, a), 0.9, b), 1.3, c)
end
local BLYSK = { { U1, 2.1 }, { KON, 0.8 }, { if GOL then PCHA else 99, 0.8 }, { if GOL then TE else 99, 1.4 } }
local GW = 18 -- gwiazdek w każdej z dwóch pul: strumień (pętla, lot) i wybuchy
function M.nowy(dom, sc)
	Obr = require(script.Parent.Obrona)
	local s = setmetatable({ sc = sc, nitki = {}, gw = {}, petle = {}, lapa = {}, kl = -1 }, M)
	local o = sc.kotwica
	local function czesc(m, nazwa)
		m.Name, m.Parent = nazwa, dom
		return { m = m, b = m.Size, p = m.Transparency }
	end
	local pr = N.Przedza.nowa(100)
	local BARWY = {
		function(x) return N.miks(ROZ, LILA, 0.55 * gladko(0.55, 1, x)) end,
		function(x) return N.miks(ROZ, LILA, 0.35 + 0.65 * gladko(0.2, 0.7, x)) end,
		function(x) return N.miks(LILA, BLEKIT, gladko(0.05, 0.45, x)) end,
		function(x) return N.miks(BLEKIT, LILA, 0.5 * gladko(0.6, 1, x)) end,
	}
	for k = 1, 4 do s.nitki[k] = pr:nitka(112, BARWY[k]) end
	s.wl = pr:gotowe("Wloczka", dom)
	local kp = N.Przedza.nowa(1.6, Vector3.zero)
	kp.lok = true
	s.klebek = kp:nitka(N.ZWOJE * 30, function(x) return N.miks(N.miks(ROZ, LILA, 0.4 * wyp(x, 0.05, 0.15, 0.25, 0.33)), BLEKIT, 0.85 * wyp(x, 0.50, 0.56, 0.60, 0.66)) end)
	s.klM = kp:gotowe("Klebek", dom)
	if GOL then
		local pp = N.Przedza.nowa(100)
		s.paczka = {}
		for i = 1, #PACZKA do s.paczka[i] = pp:nitka(88, function(x) return if i % 3 == 2 then N.miks(LILA, BLEKIT, 0.5 + 0.5 * sin(x * 9)) else N.miks(ROZ, LILA, 0.3 + 0.3 * sin(x * 7 + i)) end) end
		pp:gotowe("Paczka", dom)
	end
	s.gal = { czesc(N.galaktyka(1), "Galaktyka"), czesc(N.galaktyka(2), "Galaktyka") }
	s.luna = czesc(N.lunaPosadzki(), "LunaPosadzki")
	s.petle[1], s.petle[2] = czesc(N.petla(ROZ), "PetlaNitki"), czesc(N.petla(BLEKIT), "PetlaNitki")
	local g = N.gwiazdka()
	for i = 1, 2 * GW do s.gw[i] = czesc(if i == 1 then g else g:Clone(), "Gwiazdka") end
	for i, m in N.lapa() do s.lapa[i] = czesc(m, "LapaZWloczki") end
	s.blask = L.Wstega.nowa(o, 12, { { w = 1, k0 = W.mag, k1 = W.fiolet, a = 0.55, j = 1.3, z = -0.4 }, { w = 0.42, k0 = W.roz, k1 = W.blekit, a = 0.55, j = 1.3, z = -0.3 } })
	s.halo = { L.Smuga.nowa(o, W.mag, W.mag, -0.6, true, 1.4), L.Smuga.nowa(o, W.jasny, W.jasny, -0.5, true, 1.2) }
	s.rozblysk = L.Smuga.nowa(o, W.jasny, W.jasny, 0.4, true, 1.6)
	s.dlonB = L.Smuga.nowa(o, W.roz, W.roz, 0.2, true, 1.4)
	s.lampaZ = L.zaczep(o)
	local l = Instance.new("PointLight") -- różowe światło kłębka na kotku i na kartonie
	l.Color, l.Range, l.Brightness, l.Shadows, l.Parent = W.roz, 15, 0, false, s.lampaZ
	s.lampa = l
	s:schowaj()
	return s
end
local function przezr(c, k) -- k: krycie 0–1
	local p = if k < 0.004 then 1 else 1 - (1 - c.p) * k
	if c.m.Transparency ~= p then c.m.Transparency = p end
	return k >= 0.004
end
function M:schowaj()
	for _, n in self.nitki do n:schowaj() end
	if self.paczka then for _, n in self.paczka do n:schowaj() end end
	self.klebek:schowaj()
	self.kl = -1
	for _, tab in { self.gal, self.petle, self.gw, self.lapa, { self.luna } } do for _, c in tab do przezr(c, 0) end end
	self.blask:schowaj()
	for _, b in { self.halo[1], self.halo[2], self.rozblysk, self.dlonB } do b:schowaj() end
	self.lampa.Brightness = 0
end

---------------------------------------------------------------- jedna chwila
local GRUB = { 0.150, 0.115, 0.130, 0.095 }
local function konce(s, a, b) return gladko(0, a, s) * (1 - gladko(1 - b, 1, s)) end

-- Cztery nitki: pętla → warkocze → zwoje na łapach → (gol) warkocze do siatki → lasso → szalik. Zwraca środek wiązki do poświaty.
function M:_nitki(t, r)
	local kot, Nk = self.sc.kot, self.nitki
	local A, H = kot:punkty(t)
	local uz = {}
	local function pokaz(k, f, g, faza)
		uz[k] = true
		Nk[k]:pokaz(f, g, faza)
	end
	local srodek, sz, kr = nil, 0, 0 -- wiązka dla poświaty
	local zar = 1 -- 0: nitka zgaszona, w barwie szalika; 1: świeci

	if t < 2.80 then -- pętla
		if t > PUSZCZA then A, H = kot:punkty(PUSZCZA) end -- od tej chwili kotek biegnie, a nitka już go nie trzyma
		local C = M.pilka(t)
		local dr = petla(A, H, C, t)
		local a, b = klucze(OKNO_A, t, 2), klucze(OKNO_B, t, 2)
		zar = gladko(0.52, 0.80, t)
		local w = gladko(0.58, 0.74, t) -- od zwisu do łapy
		local wisi = 1 - gladko(1.33, 1.50, t) -- wyciągnięty koniec zwisa z łapy, a po pstryknięciu wylatuje w górę
		for k = 1, 4 do
			local ak, bk = if k == 1 then a else max(a, 1), b - 0.16 * (k - 1) * gladko(1.3, 1.6, t)
			if t < 2.76 and bk - ak > 0.05 and (k == 1 or t > 1.30) then
				local gr = GRUB[k] * (if k == 1 then mix(0.72, 1, gladko(1.2, 1.6, t)) else gladko(1.30, 1.50, t))
				local pocz = if k == 1 and a <= 0 then 0 else 0.07
				pokaz(k, function(s)
					local u = mix(ak, bk, s)
					local p = dr(u) + obokPetli(k, u, t)
					if wisi > 0 and u > 1 then
						local x = u - 1
						p = p:Lerp(H + V3(0.10 * x + 0.28 * x * sin(t * 13 - 1.6 * x), -1.02 * x, 0.22 * x + 0.10 * x * sin(t * 11 + k)), wisi)
					end
					return if k == 1 and w < 1 then zwis(A, s, t):Lerp(p, w) else p
				end, function(s) return gr * (if pocz > 0 then gladko(0, pocz, s) else 1) * (1 - 0.9 * gladko(0.90, 1, s)) end, -7 * t)
			end
		end
		local b0 = max(a, 1)
		if b - b0 > 0.3 then srodek, sz, kr = function(s) return dr(mix(b0, min(b, 9), s)) end, 2.1, wyp(t, 1.44, 1.66, 2.40, 2.70) end
	elseif t >= U1 and t <= (if GOL then 13.3 else Czas.WIEKO) and not (t > Czas.ZD + 0.1 and t < PEK - 0.05) then
		local glowa = if t <= KON then droga(t) else DK
		local rosnie = gladko(U1, U1 + 0.45, t)
		local e0 = t - PCHA
		local nad = if t > 4.9 then Obr.nadgarstki(if GOL then min(t, PCHA + 0.02) else t) else nil
		if nad and not GOL and t > PCHA then -- zwoje jadą z łapami do pudła i kurczą się razem z nimi
			local ma = 1 - 0.55 * gladko(PCHA + 0.02, PCHA + 0.26, t)
			for _, w in nad do w.bok *= ma w.dl *= ma end
		end
		local pil = M.pilka(min(t, PCHA))
		if not GOL and e0 > 0 then -- piłka idzie z łapami do pudła, więc początek nitek też
			local a0, a1 = Obr.lapy(PCHA), Obr.lapy(t)
			pil += (a1[1].Position + a1[2].Position - a0[1].Position - a0[2].Position) / 2
		end
		local e = t - PCHA
		local zan = if GOL then 1 else 1 - gladko(0.02, 0.30, e) -- obrona: nitki znikają w składającym się pudle
		local ZWIJA = { { 11.95, 12.58 }, { 12.20, 13.08 }, { 12.30, 13.20 }, { 12.35, 13.25 } } -- nitka 1 i 2 kończą wcześniej, bo potem grają lasso
		local gl2, dp = 0, Vector3.zero
		if GOL and e > 0 then gl2, dp = droga(tau(t)), M.pilka(t) - tor(droga(tau(t))) end
		for k = 1, 4 do
			local dl2 = 1 - gladko(ZWIJA[k][1], ZWIJA[k][2], t)
			local ww = gladko(4.97 + 0.02 * k, 5.45 + 0.02 * k, t)
			local na = nad and nad[if k % 2 == 1 then 1 else 2]
			local cs = 0.84 * ww
			local kon_ = na and zwoj(na, k, ww, 0)
			local kLuz = LUZNE[k]
			local mm0 = if GOL and e > 0 then e else nil
			local function f(s)
				local p
				if mm0 and mm0 > 0.55 then
					p = Vector3.zero
				elseif na and s < cs then
					p = zwoj(na, k, s / 0.84, 0.30 * (1 - ww) + 0.05 * sin(t * 31 + k * 2 + s * 20) * (1 - gladko(5.5, 6.0, t)))
					if s < 0.05 then p = pil:Lerp(p, gladko(0, 0.05, s)) end
				else
					local x = if cs < 1 then (s - cs) / (1 - cs) else 0
					p = ogon(k, x * DLUG[k] * rosnie, t, glowa, 1)
					if na and ww > 0 then
						local wx = V3(sin(t * 9 + x * 4 + k), sin(t * 11 + x * 5 + 2 * k), cos(t * 8 + x * 4 + k)) * (0.42 * x)
						local luz = kon_ + kLuz * (1.35 * x) - Y * (0.5 * x * x) + wx
						p = p:Lerp(luz, ww)
						if ww < 1 then p += (kon_ - (tor(glowa) :: any):Lerp(kon_, ww)) * ((1 - gladko(0, 0.55, x)) * gladko(0, 0.12, ww)) end
					end
				end
				if mm0 then -- tytan pękł: zwoje puszczają i ciągną się za piłką przez środek rozsypki aż do siatki
					local m = gladko(0.02, 0.42, mm0 - 0.12 * s)
					local d = s * (15 + 1.3 * k) * dl2
					local q = ogon(k, d, t, gl2, 1.25) + dp * (1 - gladko(0, 1.6, d))
					local opad = gladko(11.80, 12.65, t - 0.25 * s) * gladko(0.4, 2.2, d) -- potem opadają na posadzkę
					q = V3(q.X, mix(q.Y, 0.15 + 0.05 * k, opad), q.Z)
					p = p:Lerp(q, m)
				end
				return p
			end
			if zan > 0.12 and dl2 > 0.02 then
				local gr = GRUB[k] * mix(1.25, 1.3, ww * (if mm0 then 1 - gladko(0, 0.4, e) else 1)) * zan * gladko(0, 0.15, dl2)
				pokaz(k, f, function(s) return gr * gladko(0, 0.02, s) * mix(1 - 0.72 * gladko(0.25, 1, s), 1 - gladko(0.86, 1, s), if mm0 then ww * (1 - gladko(0, 0.4, e)) else ww) end, -9 * t)
			end
		end
		if t < 5.45 then
			srodek, sz = function(s) return sciezka(glowa - s * 12 * rosnie) end, 3.0
			kr = gladko(U1 + 0.02, U1 + 0.35, t) * (1 - gladko(4.95, 5.35, t))
		elseif GOL and e > 0 then
			srodek, sz = function(s) return ogon(2, s * 13 * (1 - gladko(ZWIJA[2][1], ZWIJA[2][2], t)), t, gl2, 0.4) + dp * (1 - s) end, 2.4
			kr = wyp(t, PCHA + 0.05, PCHA + 0.35, 11.7, 12.5) * 0.85
		end
	end

	if t > 12.6 then -- koniec pętli: nitka wraca do szalika
		if GOL and t < 15.75 then -- lasso po piłkę: szalik (0) → łapa (1) → piłka (2)
			local b = klucze(LASSO, t, 2)
			local w = gladko(12.84, 13.0, t) * (1 - gladko(15.44, 15.70, t))
			local C = M.pilka(t)
			local luk = 3.4 * wyp(t, 13.30, 13.50, 13.62, 13.92) + 0.22 * sin(t * 26) * math.exp(-3 * abs(t - 13.95)) - 0.35 * wyp(t, 14.6, 14.95, 15.0, 15.3)
			local krag = 1 - gladko(13.24, 13.38, t) -- przed rzutem koniec nitki zatacza koło nad głową
			local function dr(u)
				if u <= 1 then return A:Lerp(H, max(0, u)) - Y * (0.35 * u * (1 - u) * 4 * (1 - gladko(13.7, 13.9, t))) end
				local x = u - 1
				local p = H:Lerp(C, x) + Y * (4 * x * (1 - x) * luk) + V3(0, sin(x * 13 - t * 16), cos(x * 11 - t * 14)) * (0.22 * x * (1 - x) * 4 * (1 - gladko(13.75, 14.0, t)))
				if krag > 0 then
					local a = x * 16 - t * 15
					p = p:Lerp(H + V3(cos(a) * 1.5 * gladko(0, 0.25, x), 2.1 * gladko(0, 0.22, x) + 0.2 * sin(a), sin(a) * 1.2 * gladko(0, 0.25, x)), krag)
				end
				return p
			end
			zar = 1 - gladko(15.40, 15.74, t)
			for k = 1, 2 do
				local od = if k == 1 then 0 else 1
				if b - od > 0.03 and (k == 1 or t > 13.1) then
					local gr = (if k == 1 then 0.108 else 0.075) * gladko(12.62, 12.90, t) * (if k == 2 then gladko(13.1, 13.35, t) else 1)
					pokaz(k, function(s)
						local u = mix(od, b, s)
						local p = dr(u)
						if k == 2 then
							local th = u * 24 - 9 * t
							p += V3(0.2 * cos(th), sin(th), cos(th)) * (0.17 * konce(s, 0.05, 0.05))
						end
						return if k == 1 and w < 1 then zwis(A, s, t):Lerp(p, w) else p
					end, function(s) return gr * (1 - 0.9 * gladko(if b > 1.95 then 0.995 else 0.90, 1, s)) * (if k == 2 then gladko(0, 0.04, s) else 1) end, -14 * t)
				end
			end
			if b > 1.2 and krag < 0.9 then srodek, sz, kr = function(s) return dr(mix(1, b, s)) end, 0.9, 0.75 * wyp(t, 13.4, 13.6, 14.95, 15.25) end
		elseif not GOL and t > POW0 and t < POW1 + 0.05 then -- po obronie: nitka uwalnia się z pudła i pełznie do szalika jak wąż
			local P = { BRAMA * V3(0.4, 1.6, 5.7), V3(7.4, 0.35, 4.6), V3(4.3, 0.25, 2.2), V3(1.0, 0.25, 5.2), V3(-2.2, 0.25, 2.6), V3(-5.4, 0.35, 5.6), V3(-7.6, 1.3, 6.4), A }
			local a, b = 7 * udzial(POW0 + 0.20, POW1, t) ^ 1.15, 7 * udzial(POW0, POW1 - 0.16, t) ^ 1.05
			for k = 2, 3 do
				pokaz(k, function(s)
					local u = mix(a, b, s)
					local th = u * 5.2 - 9 * t + k * pi
					return katmull(P, u) + V3(0.4 * sin(th), 0.55 * abs(sin(u * 2.4 - 5 * t)) + 0.10 * cos(th), 0.24 * cos(th)) * (konce(s, 0.12, 0.10) * (1 - gladko(6.3, 7, u)))
				end, function(s) return GRUB[k] * konce(s, 0.35, 0.05) * min(1, (b - a) * 2) end, -14 * t)
			end
			srodek, sz, kr = function(s) return katmull(P, mix(b, a, s)) end, 1.3, 0.7 * wyp(t, POW0, POW0 + 0.2, POW1 - 0.3, POW1)
		end
		if not uz[1] and t > (if GOL then 15.7 else POW1 - 0.45) then -- luźny koniec znów zwisa z szalika
			local gr = GRUB[1] * 0.72 * (if GOL then 1 else gladko(POW1 - 0.42, POW1 - 0.05, t))
			zar = if GOL then 0 else 1 - gladko(POW1 - 0.05, 15.96, t)
			pokaz(1, function(s) return zwis(A, s, t) end, function(s) return gr * (1 - 0.9 * gladko(0.90, 1, s)) end, -7 * t)
		end
	end
	for k = 1, 4 do if not uz[k] then Nk[k]:schowaj() end end
	self.wl.Color = GASNIE:Lerp(BIALY, zar)
	if srodek and kr > 0.004 then
		self.blask:pokaz(srodek, function(s) return sz * (0.45 + 0.55 * konce(s, 0.15, 0.30)), kr * konce(s, 0.10, 0.45) end)
	else
		self.blask:schowaj()
	end
	return H
end

function M:_paczka(t)
	if not self.paczka then return end
	local e = t - PCHA
	if t < PEK - 0.06 or e > 0.95 then
		for _, n in self.paczka do n:schowaj() end
		return
	end
	local cf = Obr.tulow(min(t, PCHA))
	for i, d in PACZKA do
		local x = gladko(PEK - 0.05 + 0.045 * i, PEK + 0.26 + 0.045 * i, t) -- nitka obiega tułów
		local zac = gladko(PCHA - 0.26, PCHA - 0.04, t) -- i zaciska się
		local ee = max(0, e)
		local wyl = wyjscie(min(1, ee / 0.9), 2.4)
		local luz = mix(1.15, 0.12, zac) + 0.05 * sin(t * 60 + i) * zac * (1 - min(1, ee * 20)) + 3.4 * wyl
		local g = 0.46 * gladko(0, 0.75, ee) -- po pęknięciu pętla otwiera się i ucieka na boki
		local gr = mix(0.19, 0.27, zac) * mix(1, 0.62, gladko(0, 0.25, ee)) * (1 - gladko(0.30, 0.92, ee))
		local al = 0.114 * (1 - zac) + 1.25 * wyl -- pęknięta nitka wije się miękko, zamiast lecieć jak drążek
		local wyk = mix(7, 2, gladko(0, 0.22, ee))
		self.paczka[i]:pokaz(function(s)
			local q = mix(g, 1 - g, s) * (if ee > 0 then 1 else x)
			local p = obwod(d, q, luz, wyk)
			p += V3(sin(q * 17 + i + t * 6), sin(q * 13 + 2 * i + t * 7), sin(q * 15 + 3 * i - t * 5)) * al
			local w = cf * p - Y * (3.2 * ee * ee)
			return if w.Y < 0.16 then V3(w.X, 0.16, w.Z) else w
		end, function(s) return gr * (if ee > 0 then konce(s, 0.10, 0.10) else 1 - 0.85 * gladko(0.95, 1, s)) end, 6 * t)
	end
end

function M:_klebek(t, r)
	local q = if t < U1 then gladko(1.84, 2.72, t) elseif GOL then mix(1, 0.26, gladko(12.25, 13.2, t)) * (1 - gladko(15.02, 15.44, t)) else 1
	local gr = 0.120 * (if GOL then 1 else 1 - gladko(PCHA + 0.02, Czas.WIEKO - 0.08, t))
	if q < 0.004 or gr < 0.002 then
		self.klebek:schowaj()
		self.kl = -1
		return
	end
	self.klM.CFrame = L.W(CF(r.p) * M.obrot(t))
	local stan = math.floor(q * 2000) + gr * 1e5 // 1 * 4096
	if stan == self.kl then return end -- gotowy kłębek tylko się obraca, wierzchołki stoją
	self.kl = stan
	self.klebek:pokaz(function(s) return N.naKlebku(q * s, RP + 0.035) end, function(s) return gr * (1 - 0.9 * gladko(0.97, 1, s)) end, 0)
end

-- Gwiazdki: pierwsza pula sypie się z pętli, potem z lotu; druga to wybuchy przy uderzeniach i kołowanie nad posadzką.
function M:_gwiazdki(t, r)
	local rot = r.naKamere.Rotation
	local function poloz(i, p, w, k)
		local c = self.gw[i]
		if not przezr(c, if w > 0.008 then k or 1 else 0) then return end
		c.m.Size = c.b * w
		c.m.CFrame = L.W(CF(p) * rot * CFrame.Angles(0.35 * sin(t * 3 + i), 0.45 * sin(t * 2.6 + 2 * i), los(i, 7) * TAU + t * (los(i, 8) - 0.5) * 5))
	end
	local PA = self.sc.kot
	for i = 1, GW do
		local a, b, c = los(i, 1), los(i, 2), los(i, 3)
		local p, w = Vector3.zero, 0
		if t < 3.0 then -- z pętli
			local t0 = 1.40 + 0.052 * i
			local x = (t - t0) / (0.75 + 0.3 * a)
			if x > 0 and x < 1 then
				local A0, H0 = PA:punkty(min(t0, PUSZCZA))
				p = petla(A0, H0, B0, t0)(mix(1.6, 7.6, b)) + V3(a - 0.5, 0.6 * (c - 0.2), b - 0.5) * (1.9 * wyjscie(x, 2)) - Y * (0.8 * x * x)
				w = sin(pi * x) ^ 0.7 * mix(0.13, 0.27, c)
			end
		elseif t > U1 and t < 6.2 then -- z warkoczy
			local t0 = U1 + 0.04 + 1.86 * (i - 1) / GW
			local x = (t - t0) / (0.80 + 0.35 * a)
			if x > 0 and x < 1 then
				local th = TAU * b
				p = ogon(i % 4 + 1, 1.2 + 2.2 * c, t0, droga(t0), 1) + (R * cos(th) + Y * sin(th)) * (1.5 * wyjscie(x, 2)) - Y * (1.1 * x * x) - F * (0.8 * x)
				w = sin(pi * x) ^ 0.7 * mix(0.14, 0.30, c)
			end
		elseif GOL and t > PCHA and t < TE + 1.6 then
			local t0 = PCHA + 0.03 + 0.5 * i / GW
			local x = (t - t0) / (0.9 + 0.4 * a)
			if x > 0 and x < 1 then
				p = tor(droga(tau(t0))) + V3(b - 0.5, c - 0.35, a - 0.5) * (5.2 * wyjscie(x, 2)) - Y * (1.6 * x * x)
				w = sin(pi * x) ^ 0.7 * mix(0.16, 0.34, c)
			end
		elseif t > 13.4 and t < WRACA + 0.5 and GOL then -- przy ściąganiu piłki
			local t0 = 13.75 + 1.15 * i / GW
			local x = (t - t0) / 0.6
			if x > 0 and x < 1 then
				p = M.pilka(t0) + V3(a - 0.5, 0.3 + 0.8 * b, c - 0.5) * (1.6 * wyjscie(x, 2))
				w = sin(pi * x) * mix(0.10, 0.20, c)
			end
		end
		if p.Y < 0.12 then p = V3(p.X, 0.12, p.Z) end
		poloz(i, p, w)
	end
	for i = 1, GW do
		local n = i + GW
		local a, b, c = los(n, 1), los(n, 2), los(n, 3)
		local p, w = Vector3.zero, 0
		if t < U1 + 0.02 then -- krążą nad galaktyką
			local x = gladko(1.95 + 0.03 * i, 2.35 + 0.03 * i, t) * (1 - gladko(U1 - 0.10, U1 + 0.02, t))
			local th, ro = TAU * i / GW + t * mix(1.6, 3.2, a), mix(1.7, 4.4, b)
			p = V3(B0.X + cos(th) * ro, 0.35 + 1.5 * c * gladko(1.9, 3.0, t) + 0.12 * sin(t * 4 + i), B0.Z + sin(th) * ro)
			w = x * mix(0.09, 0.20, c)
		else
			local C, t0, zas = B0, U1, 2.6
			if GOL and t >= TE then
				C, t0, zas = T, TE, 6.2
			elseif t >= KON then
				C, t0, zas = PK, KON, 6.0
			end
			local x = (t - t0 - 0.02 * a) / (if t0 == U1 then 0.7 else 0.85 + 0.45 * a)
			if x > 0 and x < 1 then
				local th = TAU * (i + 0.6 * b) / GW
				local ku = (R * cos(th) + Y * (sin(th) + 0.15)) * mix(0.45, 1, c) + (if t0 == U1 then F * 0.4 else BRAMA.ZVector * mix(0.1, 0.8, a))
				p = C + ku * (zas * wyjscie(x, 3)) - Y * (1.9 * x * x)
				w = min(1, x * 9) * (1 - x) ^ 0.6 * mix(0.16, 0.36, b)
			end
		end
		if p.Y < 0.12 then p = V3(p.X, 0.12, p.Z) end
		poloz(n, p, w)
	end
end

function M:ustaw(t, r)
	local d2 = t - TE
	local gol = GOL and d2 >= 0
	local br = self.sc.bramka
	br:ustaw(HIT, if gol then klucze(M.UGI, t, 2) else 0, if gol then 0.26 * min(1, d2 * 12) * math.exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)) else 0, d2 * 13)
	br:swiec(if gol then min(1, d2 * 14) * math.exp(-0.9 * d2) * (1 - gladko(1.4, 2.4, d2)) else 0, W.roz)
	for _, c in self.lapa do przezr(c, 0) end
	local H = self:_nitki(t, r)
	self:_paczka(t)
	self:_klebek(t, r)
	self:_gwiazdki(t, r)

	-- galaktyka na posadzce, a przy uderzeniach jej krótki, stojący błysk za piłką
	local obr, kryc, prom, cf = t * 2.1, 0, 1, nil
	if t < 4.2 then
		kryc = gladko(1.70, 2.15, t) * (1 - gladko(U1 + 0.05, U1 + 0.80, t))
		prom = 5.4 * (0.12 + 0.88 * wyjscie(udzial(1.65, 2.75, t), 3)) * (1 + 0.28 * wyjscie(udzial(U1, U1 + 0.8, t), 2))
		cf = CF(B0.X, 0.05, B0.Z)
	else
		local t0 = if gol then TE elseif t >= KON and t < 6.2 then KON else nil
		if t0 then
			local e = t - t0
			local P0 = if gol then BRAMA * (HIT + V3(0, 0, 0.35)) else PK
			kryc = min(1, e * 16) * (1 - gladko(0.10, if gol then 1.0 else 0.55, e))
			prom = (if gol then 4.6 else 5.6) * (0.2 + 0.8 * wyjscie(min(1, e / 0.5), 3))
			cf = if gol then CFrame.lookAlong(P0, BRAMA.ZVector) * CFrame.Angles(-pi / 2, 0, 0) else CF(P0) * r.kcf.Rotation * CFrame.Angles(pi / 2, 0, 0)
			obr = e * 5
		end
	end
	for i, g in self.gal do
		if przezr(g, if cf then kryc * (if i == 1 then 1 else 0.9) else 0) then
			g.m.Size = g.b * (prom * (if i == 1 then 1 else 0.82))
			g.m.CFrame = L.W(cf * CF(0, 0.02 * i, 0) * CFrame.Angles(0, -obr * (if i == 1 then 1 else 1.7) + i, 0))
		end
	end
	local naPos = t < 4.2
	if przezr(self.luna, if cf then kryc * (if naPos then 0.95 else 0.55) else 0) then
		self.luna.m.Size = self.luna.b * (prom * (if naPos then 1.05 else 0.9))
		self.luna.m.CFrame = L.W(cf * CF(0, if naPos then -0.02 else -0.05, 0))
	end

	-- pętle włóczki rozchodzą się od kopnięcia, uderzenia i bramki
	for i, c in self.petle do
		local k = 0
		for _, z in { { U1, B0, 3.4 }, { KON, PK, 5.2 }, { if GOL then TE else 99, T, 4.4 } } do
			local e = t - z[1] - 0.05 * (i - 1)
			if e > 0 and e < 0.55 then
				local x = e / 0.55
				k = 1 - gladko(0.35, 1, x)
				c.m.Size = c.b * mix(0.7, z[3] * (if i == 1 then 1 else 0.72), wyjscie(x, 3))
				c.m.CFrame = L.W(CFrame.lookAlong(z[2], if z[1] == U1 then F + Y * 0.45 else BRAMA.ZVector + Y * 0.25) * CFrame.Angles(pi / 2, 0, 0) * CFrame.Angles(0.25 * (i - 1), t * (if i == 1 then 3 else -4), 0))
			end
		end
		przezr(c, k)
	end

	-- piłka: różowy odcień, poświata, światło
	local sw = if t < U1 then gladko(1.55, 2.75, t) elseif GOL then mix(1, 0.35, gladko(11.9, 13.1, t)) * (1 - gladko(WRACA, 15.5, t)) else 1 - gladko(PCHA + 0.05, Czas.WIEKO, t)
	self.sc.pilka.m.Color = BIALY:Lerp(RGB(255, 188, 238), sw)
	local bl = 0
	for _, z in { { U1, 0.7 }, { KON, 1 }, { if GOL then PCHA else 99, 0.8 }, { if GOL then TE else 99, 1 } } do
		local e = t - z[1]
		if e > -0.03 and e < 1 then bl = max(bl, z[2] * min(1, (e + 0.03) * 24) * math.exp(-6.5 * max(0, e))) end
	end
	r.przod(self.halo[1], r.p, 2.7 + 0.12 * sin(t * 9), 0.62 * sw, -1.2)
	r.przod(self.halo[2], r.p, 1.55 + 0.05 * sin(t * 13), 0.50 * sw, -1.0)
	r.przod(self.rozblysk, r.p, 1.4 + 2.6 * bl, 0.85 * bl, 1.0)
	local kd = wyp(t, 0.60, 0.80, 1.86, 1.98) + (if GOL then wyp(t, 13.0, 13.3, 15.2, 15.5) else 0)
	r.przod(self.dlonB, H, 0.62 + 0.05 * sin(t * 17), 0.34 * kd, 0.6)
	self.lampaZ.CFrame = L.W(CF(if kd > sw then H else r.p + V3(0, 0.9, 1.2)))
	local bs = 0
	for _, z in BLYSK do
		local e = t - z[1]
		if e > -0.03 and e < 1 then bs = max(bs, z[2] * min(1, (e + 0.03) * 24) * math.exp(-6.5 * max(0, e))) end
	end
	local zasieg, jasnosc = lampa(t)
	self.lampa.Range = zasieg
	self.lampa.Brightness = max(0.45 * kd, jasnosc * sw) + bs
end

-- Pod planszami: łapa z włóczki napiera na krawędź, a z nadgarstka wiją się luźne nitki.
function M:plansza(t, uk, kcf)
	local jest = uk and uk.eA and t > Czas.WALKA - 0.45 and t < PEK
	local cf, sk, widac
	if jest then
		cf, sk, widac = U.lapaNaPlanszy(-1, t, uk, kcf, Czas)
		cf += (kcf.RightVector * 0.16 - kcf.UpVector * 0.20) * sk -- trochę mniejsza i niżej: widać całe palce i twarz strzelca
		sk *= 0.82
	end
	for _, c in self.lapa do
		if przezr(c, if widac then 1 else 0) then
			c.m.Size, c.m.CFrame = c.b * sk, cf
		end
	end
	for k = 1, 4 do
		if widac and k < 4 then
			local gr = ({ 0.052, 0.040, 0.046 })[k] * sk
			self.nitki[k]:pokaz(function(s)
				local a = s * TAU * 1.7 + k * 2.1 + 0.35 * sin(t * 3 + k)
				local o = gladko(0.42, 1, s) -- od zwojów na nadgarstku w wolne powietrze
				local ro = mix(0.70, 0.95, o) + 0.05 * sin(t * 5 + 6 * s + k)
				local y = mix(-0.55 - 0.12 * k, -1.75, gladko(0, 0.6, s))
				local p = V3(cos(a) * ro, y, sin(a) * ro * 0.8)
				local q = V3(-1.1 - 2.2 * o - 0.25 * k, -1.2 + 0.85 * sin(s * 5.5 - t * 4.2 + 1.9 * k) * o + 0.55 * (k - 2) * o, 0.35 + 0.35 * sin(s * 6 - t * 3 + k))
				return cf * (p:Lerp(q, o) * sk)
			end, function(s) return gr * konce(s, 0.04, 0.35) end, -8 * t)
		else
			self.nitki[k]:schowaj()
		end
	end
	self.wl.Color = BIALY
	for i = 1, GW do -- kilka gwiazdek unosi się przy łapie
		local c = self.gw[i]
		local x = (t * 0.55 + los(i, 4)) % 1
		if przezr(c, if widac and i <= 9 then 1 else 0) then
			local w = sin(pi * x) * mix(0.05, 0.11, los(i, 5)) * sk
			c.m.Size = c.b * max(0.002, w)
			c.m.CFrame = CF(cf * (V3(-0.5 - 2.4 * los(i, 1), mix(-1.6, 1.0, los(i, 2)) + 0.5 * x, 0.55 + 0.4 * los(i, 3)) * sk)) * kcf.Rotation * CFrame.Angles(0, 0.4 * sin(t * 3 + i), t * (los(i, 8) - 0.5) * 4 + i)
		end
	end
end

function M:sila(t)
	local s = if t < U1 then 0.45 * gladko(1.4, 2.75, t) else 0
	if t >= U1 and t < PEK then s = 0.45 + 0.35 * math.exp(-5 * (t - U1)) + (if t >= KON then 0.5 * math.exp(-4 * (t - KON)) else 0) end
	if t >= PEK then
		if GOL then
			s = 0.5 + 0.3 * gladko(PCHA - 0.3, PCHA, t)
			if t > PCHA then s = 0.5 + 0.35 * math.exp(-4 * (t - PCHA)) end
			if t > TE then s = 0.95 * math.exp(-1.6 * (t - TE)) + 0.12 * (1 - gladko(14.8, 15.6, t)) end
		else
			s = 0.5 * (1 - gladko(PCHA, Czas.WIEKO, t))
		end
	end
	return s
end
return M
