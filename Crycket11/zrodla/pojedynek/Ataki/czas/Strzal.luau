--!native
--!optimize 2
-- STRZAŁ „ZERO HOUR”: klik zegarka zatrzymuje czas → złote echa kotka kopią zamrożoną piłkę → wybija dwunasta i wszystkie kopnięcia odpalają naraz:
-- tunel zegarów, a wskazówka goni piłkę i wbija ją w obronę jak młot, po jednym uderzeniu na każde tyknięcie.
-- Gol: dwunaste tyknięcie przebija obronę, wskazówka rozbija wielki zegar za bramką, a drugi klik cofa czas (zegar się składa, piłka wraca tą samą drogą).
-- Obrona: zegar staje minutę przed dwunastą, wskazówka odpada i leży na boisku.
-- Umowa jest w Crycket11/KONTRAKT.md. Z obrony strzał bierze tylko znacznik WODA (piłkę po golu niesie mała fala, więc leci nisko).
local L = require(script.Parent.Klocki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local Kot = require(script.Parent.Kot)
local S = require(script.Parent.SiatkiCzasu)
local Zegar = require(script.Parent.Zegar)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, X, Y, ZERO = 2 * pi, Vector3.xAxis, Vector3.yAxis, Vector3.zero
local M = {}
M.__index = M
local GOL, D, U1, KON = Czas.GOL, Czas.D, Czas.U1, Czas.KON
local PCHA = if GOL then Czas.KR else Czas.SM -- koniec siłowania
local TE = if GOL then Czas.U2 else Czas.SM
local RP, T, F, R, PK, HIT, BRAMA, O = U.RP, U.T, U.F, U.R, U.PK, U.HIT, U.BRAMA, U.O
local KLIK, KLIK2 = 0.80, 13.00 -- zatrzymanie czasu i (gol) cofnięcie
local TK = { 1.18, 1.52, 1.86, 2.20, U1 } -- tyknięcia; cztery pierwsze to kopnięcia ech, piąte to dwunasta
local DOTYK = 2.68 -- łapa kładzie się na piłce
local U3 = TE + 0.34 -- (gol) włócznia w tarczy zegara
local TI = {} -- tyknięcia siłowania: dwunaste to przebicie obrony; po obronie nie wybija nigdy
for i = 1, if GOL then 12 else 11 do TI[i] = KON + (PCHA - KON) * i / 12 end
local RT = 5.2 -- promień tarczy na boisku
local B0 = V3(U.B0.X, RP + 0.92, U.B0.Z) -- zatrzymana piłka wisi na wysokości kopnięcia
local ZIEM = V3(B0.X, 0, B0.Z)
local ZLOTO = RGB(255, 214, 130)

-- wskazówka zegara: 0° = kierunek strzału, czyli dwunasta
local function kat(t)
	local k = -150
	for _, c in TK do k += 30 * sprezyscie(udzial(c - 0.05, c + 0.16, t)) end
	for _, c in TI do k += 30 * sprezyscie(udzial(c - 0.05, c + 0.16, t)) end
	if GOL then return k - 510 * gladko(KLIK2 + 0.2, 14.7, t) end
	local e = t - PCHA
	if e > 0 then -- drga na „za minutę dwunasta” i opada bezwładnie na szóstą
		k += 10 * exp(-6 * e) * sin(30 * e)
		local x = max(0, e - 0.35)
		k -= 150 * gladko(0, 0.35, x) * (1 - exp(-1.5 * x) * cos(5.2 * x))
	end
	return k
end

---------------------------------------------------------------- tory: lista punktów mierzona długością
local function krzywa(W, okno) -- W: pierwszy i ostatni punkt tylko prowadzą; zwraca tor(s), długość, kierunek(s), długości w punktach W
	local sur, dl, wez = {}, { 0 }, {}
	for i = 2, #W - 2 do
		local a, b, c, d = W[i - 1], W[i], W[i + 1], W[i + 2]
		wez[i - 1] = #sur + 1
		for q = 0, 39 do
			local x = q / 40
			table.insert(sur, 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3))
		end
	end
	table.insert(sur, W[#W - 1])
	for i = 2, #sur do dl[i] = dl[i - 1] + (sur[i] - sur[i - 1]).Magnitude end
	local cala = dl[#dl]
	local K = 0.25
	local tab, i = {}, 1
	local n = math.ceil(cala / K)
	for q = 0, n do
		local s = min(cala, q * K)
		while i < #sur - 1 and dl[i + 1] < s do i += 1 end
		tab[q] = sur[i]:Lerp(sur[i + 1], math.clamp((s - dl[i]) / (dl[i + 1] - dl[i]), 0, 1))
	end
	local function f(s)
		if s >= cala then return tab[n] end
		local x = max(0, s / K)
		local j = min(n - 1, x // 1)
		return tab[j]:Lerp(tab[j + 1], if j == n - 1 then (x - j) * K / (cala - j * K) else x - j)
	end
	for q, nr in wez do wez[q] = dl[nr] end
	return f, cala, function(s) return (f(min(cala, s + okno)) - f(max(0, s - okno))).Unit end, wez
end
local tor, DT, kierunek, WEZ
do
	local function p(x, wys, bok) return B0:Lerp(PK, x) + Y * wys + R * bok end -- lekki łuk w górę i w bok: zza kotka widać cały tunel
	tor, DT, kierunek, WEZ = krzywa({ B0 - F * 4, B0, p(0.25, 1.3, 0.9), p(0.5, 2.1, 1.3), p(0.76, 1.5, 0.8), PK, T, T + (T - PK) }, 0.5)
end
local DK = WEZ[5] -- droga do obrony
local DIR0 = kierunek(DK - 0.6) -- kierunek wbijania piłki w scenie
local DIR, BOK, GORA = DIR0, nil, nil -- i na boisku: zależy od tego, skąd strzela gracz
local function celuj()
	DIR = (PK - L.P(PK - DIR0 * 8)).Unit
	BOK = DIR:Cross(Y).Unit
	GORA = BOK:Cross(DIR)
end
celuj()

-- rusza z wszystkich kopnięć naraz, przed obroną (już w kadrze kamery) czas zwalnia, a potem piłka uderza
local LOT = { { 2.9, -0.17 }, { U1, 0 }, { 3.42, 0.36 }, { 3.85, 0.66 }, { 4.25, 0.79 }, { 4.60, 0.85 }, { 4.83, 0.92 }, { KON, 1 }, { 5.1, 1.06 } }
local function droga(t) -- gdzie na torze jest piłka; w siłowaniu stoi
	if t <= KON or not GOL then return DK * math.clamp(klucze(LOT, t, 2), 0, 1) end
	return DK + (DT - DK) * udzial(PCHA, TE, t) ^ 1.25
end
local function kiedy(s) -- kiedy piłka mija punkt toru
	local a, b = U1, KON
	for _ = 1, 24 do
		local c = (a + b) / 2
		if droga(c) < s then a = c else b = c end
	end
	return a
end

---------------------------------------------------------------- (gol) czas świata: biegnie, staje przy drugim kliknięciu i cofa się
local WSTECZ = { { 12.6, 12.6 }, { KLIK2, 12.90 }, { 13.22, 12.90 }, { 13.84, TE + 0.20 }, { 14.92, TE - 1 }, { 15.5, TE - 1 } }
local function swiat(t) return if not GOL or t <= 12.6 then t else klucze(WSTECZ, t, 2) end
local WSTECZ_Z = { { 12.6, 12.6 }, { KLIK2, 12.90 }, { 13.22, 12.90 }, { 14.05, 12.1 }, { 14.60, U3 }, { 15.35, U3 - 1.15 }, { 15.9, U3 - 1.15 } } -- to samo dla zegara i włóczni
local function swiatZ(t) return if not GOL or t <= 12.6 then t else klucze(WSTECZ_Z, t, 2) end

---------------------------------------------------------------- piłka
local WODA = false
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od ziemi
	for _ = 1, 4 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz)
end
local UGI = { { TE, 0 }, { TE + 0.10, 1.45 }, { TE + 0.28, 1.95 }, { TE + 0.62, 0.10 }, { TE + 0.90, 0.24 }, { TE + 1.30, 0 } } -- ugięcie siatki
local function mlot(t) -- ile wskazówka jest cofnięta przed uderzeniem (0–1) i jak świeże jest ostatnie uderzenie (1 → 0)
	local cof, uderz = 0, 0
	for _, c in TI do
		cof = max(cof, gladko(c - 0.34, c - 0.12, t) * (1 - udzial(c - 0.09, c, t) ^ 2))
		if t >= c then uderz = max(uderz, exp(-9 * (t - c))) end
	end
	return cof, uderz
end
local function pcha(t) -- przesunięcie piłki w siłowaniu: drży, a każde uderzenie wbija ją trochę głębiej
	local jest = gladko(KON, KON + 0.15, t) * (1 - gladko(PCHA - 0.06, PCHA, t))
	if jest <= 0 then return ZERO end
	local w = 0
	for _, c in TI do
		local e = t - c
		if e > 0 and e < 1 then w += 0.20 * exp(-7 * e) * min(1, e * 30) end
	end
	return (DIR * (w - 0.04) + X * (0.035 * sin(t * 61)) + Y * (0.035 * sin(t * 53 + 1))) * jest
end
local function wSiatce(u)
	local q = u - TE
	local w = klucze(UGI, min(u, TE + 0.28), 2)
	local z = HIT.Z + RP - w + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
	return BRAMA * V3(HIT.X - 0.9 * wyjscie(udzial(0.3, 2.2, q), 2), skoki(HIT.Y, 0, 17, RP, max(0, q - 0.26), 0.42), z)
end
local function nisko(y, t) -- (gol) powrót: tor schodzi do trawy, a z małą falą leci tuż nad nią
	y = mix(y, RP, gladko(14.90, 15.50, t))
	return if WODA then RP + (y - RP) * (1 - 0.62 * gladko(13.25, 13.75, t)) else y
end
function M.pilka(t)
	if t <= U1 then
		local dr = 0 -- każde echo szarpie piłkę, ale czas jej nie puszcza
		for i = 1, 4 do
			local e = t - TK[i]
			if e > 0 then dr += 0.09 * exp(-11 * e) * sin(52 * e + i) * min(1, e * 30) end
		end
		dr += 0.035 * sin(t * 95) * gladko(DOTYK, DOTYK + 0.3, t) * (1 - gladko(U1 - 0.05, U1, t))
		return V3(B0.X, mix(RP, B0.Y, gladko(0.82, 1.20, t)), B0.Z) + F * dr
	elseif t <= KON then
		return tor(droga(t))
	elseif t <= PCHA then
		return PK + pcha(t)
	elseif not GOL then -- po WRACA: podskok u nóg strzelca
		return V3(B0.X, RP, B0.Z) + Y * skoki(0, 4.2, 26, 0, t - Czas.WRACA, 0.40)
	end
	if t <= TE then return tor(droga(t)) end
	local u = swiat(t)
	local p = if u >= TE then wSiatce(u) else tor(DT * max(0, u - (TE - 1)) ^ 1.25)
	return V3(p.X, nisko(p.Y, t), p.Z)
end
local OBR = if GOL
	then { { 0, 0 }, { U1, 0 }, { U1 + 0.25, 4 }, { KON, 30 }, { PCHA, 66 }, { TE, 24 * pi }, { TE + 0.25, 24 * pi + 2 }, { TE + 1.6, 24 * pi - 1 } }
	else { { 0, 0 }, { U1, 0 }, { U1 + 0.25, 4 }, { KON, 30 }, { PCHA, 66 }, { Czas.LAP, 69 }, { Czas.RZUT, 69 }, { Czas.WRACA, 76 }, { 15.7, 26 * pi }, { D, 26 * pi } }
function M.obrot(t)
	local u = if GOL and t > TE then swiat(t) else t
	local k = if GOL and t > TE and u < TE then 24 * pi - 8 * pi * (TE - u) else klucze(OBR, u, 2)
	return CFrame.fromAxisAngle(R, -k) * CFrame.Angles(0.35, 0.5, 0.2)
end
M.WSTRZASY = { { KLIK, 0.06 }, { TK[1], 0.04 }, { TK[2], 0.05 }, { TK[3], 0.06 }, { TK[4], 0.08 }, { U1, 0.20 }, { KON, 0.36 } }
for _, c in TI do table.insert(M.WSTRZASY, { c, 0.08 }) end
if GOL then for _, w in { { TE, 0.30 }, { U3, 0.26 }, { KLIK2, 0.08 } } do table.insert(M.WSTRZASY, w) end end

---------------------------------------------------------------- włócznia ze wskazówki: czubek, kierunek, długość
local WSK = 4.4 -- długość wskazówki na posadzce
local OSTRZE0 = V3(B0.X, 0.12, B0.Z) + F * WSK
local CEL = Zegar.CFR * V3(0, 0, 0.3)
local BZ = -Zegar.STRONA -- wpada w tarczę z góry i od strony bramki, bokiem do kamery
local NAD, ZA = Zegar.CFR * V3(5.6 * BZ, 2.9, 6.0), Zegar.CFR * V3(-6.0 * BZ, -3.0, -6.0)
local STYK = RP + 0.10 -- czubek dotyka piłki
local S0 = PK - DIR0 * STYK
local torZ, DZ, kierZ = krzywa({ S0 + DIR0 * 2 - Y * 4, S0, S0 - DIR0 * 1.6 + Y * 4.2 - BRAMA.XVector * (0.6 * BZ), NAD, CEL, ZA }, 2.6) -- (gol) od obrony w zegar
local torP, DP, kierP = krzywa({ OSTRZE0 - F * 4, OSTRZE0, ZIEM + F * 8 - R * 2.5 + Y * 5.5, (ZIEM + NAD) / 2 + Y * 7, NAD, CEL, ZA }, 2.6) -- (gol) powrót z zegara na tarczę przy strzelcu
local KONCOWY = kierZ(DZ)
local function wlocznia(t, tz) -- tz: czas świata zegara
	local q = t - U1
	if t < PCHA then
		local a = gladko(0, 0.45, q)
		local s = droga(t) - mix(2.4, STYK, gladko(KON - 0.30, KON + 0.06, t))
		local ki = if q < 0.2 then CFrame.Angles(0, -rad(kat(t)), 0) * F else F -- na trawie dobija jeszcze do dwunastej
		local cz = (V3(B0.X, 0.12, B0.Z) + ki * WSK):Lerp(tor(max(0, s)), a)
		ki = ki:Lerp(kierunek(max(0.6, min(s, DK - 0.6))), a)
		ki = ki:Lerp(DIR0, gladko(KON - 0.3, KON + 0.05, t)).Unit
		if t > KON - 0.3 then cz = cz:Lerp(S0, gladko(KON - 0.05, KON + 0.08, t)) + pcha(t) end
		local dl = mix(WSK, 7.2, gladko(0.25, 1.5, q))
		return cz + Y * max(0, 0.15 - (cz.Y - ki.Y * dl)), ki, dl -- tylny koniec nie wchodzi w ziemię
	elseif t < U3 then
		local x = udzial(PCHA, U3, t)
		local s = DZ * x ^ 1.3
		return torZ(s), DIR0:Lerp(kierZ(s), gladko(0, 0.42, x)).Unit, mix(7.2, 11, gladko(0, 0.8, x))
	elseif tz >= U3 then
		return CEL + KONCOWY * (2.2 * (1 - exp(-5 * (tz - U3)))), KONCOWY, 11
	end
	local x = 1 - udzial(U3 - 1.15, U3, tz) -- wraca
	local s = DP * (1 - x)
	return torP(s), KONCOWY:Lerp(kierP(s), gladko(0, 0.2, x)):Lerp(F, gladko(0.72, 1, x)).Unit, mix(11, WSK, gladko(0.1, 1, x))
end
local function polozWlocznie(t, tz, przylega, plask) -- → ustawienie na boisku i długość; przylega: 0 leży na trawie, 1 leci
	local cz, kier, dl = wlocznia(t, tz)
	-- długa bryła nie może się wygiąć: czubek i nasada przekładają się osobno, więc leży wzdłuż prawdziwego toru piłki
	local a, b = L.P(cz), L.P(cz - kier * dl)
	local k = (a - b).Unit
	local x = if t < PCHA then gladko(KON - 0.3, KON + 0.05, t) elseif t < U3 then 1 - gladko(PCHA, PCHA + 0.3, t) else 0
	a += (DIR0 - DIR) * (STYK * x)
	if t < PCHA then a -= k * (1.5 * (mlot(t))) end
	b = a - k * dl
	if przylega < 1 then
		local trawa = L.W(CFrame.lookAlong(cz - kier * dl, kier))
		b, k = trawa.Position:Lerp(b, przylega), trawa.LookVector:Lerp(k, przylega).Unit
	end
	return CFrame.lookAlong(b, k, Y:Lerp((L.gdzieKamera() - b - k * dl).Unit, plask)), dl
end
-- (obrona) wskazówka odbija się od obrony, koziołkuje i pada obok bramki: ustawienie prosto na boisku i długość
local ODPADA = BRAMA * CFrame.lookAlong(V3(-6.6, 0, 3.4), V3(-0.85, 0, 0.5)) -- gdzie leży
local LEZY = 1.12 -- po tylu sekundach uderza o ziemię
local function odpada(e)
	local dl = mix(7.2, 5.0, gladko(0, 0.9, e))
	local C0 = PK - DIR * (STYK + 0.4 * 7.2)
	local x = min(1, e / LEZY)
	local p = C0:Lerp(ODPADA.Position, 1 - (1 - x) ^ 1.25)
	local wys = (0.16 - C0.Y) / LEZY + 10 * LEZY
	local y = if e < LEZY then C0.Y + wys * e - 10 * e * e else 0.16 + skoki(0, 3.0, 22, 0, e - LEZY, 0.35)
	local obr = CFrame.lookAlong(ZERO, DIR, (L.gdzieKamera() - PK).Unit):Lerp(ODPADA.Rotation, gladko(0, 0.95, x)) * CFrame.Angles(-TAU * gladko(0, 0.94, x), 0, 0)
	return CF(p.X, y, p.Z) * obr * CF(0, 0, 0.6 * dl), dl
end

---------------------------------------------------------------- iskry: numer, chwila → położenie, wielkość, prędkość
local NI = 104
local IMP = BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2)
local MIJA = {}
for i = 1, 18 do MIJA[i] = kiedy(DK * i / 19) end
local function rzut(p0, v, d, zycie, wl, g)
	if d <= 0 or d >= zycie then return nil end
	local h = (1 - exp(-1.5 * d)) / 1.5
	local p = p0 + v * h - V3(0, g / 2 * d * d, 0)
	if p.Y < 0.06 then return nil end
	return p, wl * min(1, d * 16) * min(1, (p.Y - 0.06) * 2) * (1 - gladko(0.62 * zycie, zycie, d)), v * exp(-1.5 * d) - V3(0, g * d, 0)
end
local function iskra(i, t, u)
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	if i <= 30 then -- z każdego kopnięcia sześć iskier; zastygają w powietrzu, a przed dwunastą wpadają w piłkę
		local d = t - (if i > 24 then DOTYK else TK[(i - 1) // 6 + 1])
		if d <= 0 or t > U1 then return nil end
		local f, h = (i + a) * 2.4, 0.15 + 0.85 * b
		local n = V3(cos(f) * (1 - 0.5 * h), h, sin(f) * (1 - 0.5 * h)).Unit
		local x = gladko(DOTYK - 0.05 + 0.2 * a, U1 - 0.02, t)
		return B0 + n * ((1.5 + 2.4 * c) * (1 - exp(-6 * d)) * (1 - x) + 0.6), (0.30 + 0.34 * e) * min(1, d * 14) * (1 - 0.6 * x), n
	elseif i <= 54 then -- wachlarz: dwunasta, uderzenie w obronę, koniec siłowania
		if t < KON then
			local n = (F * (0.35 + 0.9 * a) + Y * (0.15 + 0.95 * b) + R * (c - 0.5) * 1.6).Unit
			return rzut(B0 + n * 0.8, n * (12 + 20 * e), t - U1 - 0.04 * c, 0.6 + 0.7 * b, 0.42 + 0.40 * e, 9)
		end
		local f = (i + b) * 2.4
		local n = (BOK * cos(f) + GORA * sin(f) + DIR * (if t >= PCHA and GOL then 0.2 + 0.8 * a else -0.9 * a)).Unit
		return rzut(PK + n * 0.9, n * (7 + 13 * e), t - (if t < PCHA then KON else PCHA) - 0.04 * c, 0.6 + 0.7 * b, 0.40 + 0.40 * e, 9)
	elseif i <= 72 then -- gubi je piłka w locie
		local s = DK * (i - 54) / 19
		return rzut(tor(s), kierunek(s) * (4 + 6 * b) + Y * (2.2 + 3 * a) + R * ((if i % 2 == 0 then 1 else -1) * (2 + 4 * c)), t - MIJA[i - 54], 0.7 + 0.6 * e, 0.34 + 0.34 * e, 6)
	elseif t < PCHA then -- siłowanie: sypią się spod kół zegara
		if t < KON then return nil end
		local cykl = (t - KON) * 1.5 + a
		local nr, y = cykl // 1, cykl % 1
		if nr == 0 or KON + (nr + 1 - a) / 1.5 > PCHA then return nil end -- tylko pełne przeloty: nic nie pojawia się ani nie znika w pół drogi
		local f = los(nr * 7 + i, 105) * TAU
		local er, et = BOK * cos(f) + GORA * sin(f), GORA * cos(f) - BOK * sin(f)
		return PK - DIR * (0.5 + b) + er * (1.2 + 1.7 * y) + et * (2.8 * y) - Y * (1.4 * y * y), sin(pi * y) ^ 0.7 * (0.24 + 0.24 * e), er * 2.5 + et * 4 - Y * (4 * y)
	elseif GOL then -- gol; żyją długo, więc przy drugim kliknięciu jeszcze wiszą w powietrzu i wracają do bramki
		local f = c * TAU
		local n = (BRAMA.ZVector * (0.5 + 0.8 * a) + BRAMA.XVector * (cos(f) * 0.95) + Y * (sin(f) * 0.8 + 0.45)).Unit
		return rzut(IMP + n, n * (8 + 15 * e), u - TE - 0.06 * b, 1.6 + 1.6 * a, 0.36 + 0.42 * e, 5)
	end
	return nil
end

---------------------------------------------------------------- echa: skąd kopią (w bok, w górę, w przód od piłki), obrót ku piłce i przechył
local ECHA = { { -2.5, 0, -0.5, 62, 0 }, { -2.3, 3.5, 0.6, 40, 10 }, { 2.3, 3.5, 0.6, -40, 10 }, { 2.7, 0, -0.5, -62, 0 } }
local function echoX(i) -- sztywne przestawienie całej pozy: punkt kopnięcia zostaje między echem a piłką
	local d = ECHA[i]
	return CF(B0 + R * d[1] + Y * d[2] + F * d[3]) * CFrame.Angles(0, rad(-d[4]), 0) * CFrame.fromAxisAngle(R, rad(d[5])) * CF(-B0)
end

---------------------------------------------------------------- pierścienie tunelu: droga po torze, promień, obroty na sekundę, kiedy mija je piłka
local TUNEL = {}
for i = 1, 7 do
	local s = 3.2 + (DK - 5.6) * (i - 1) / 6
	TUNEL[i] = { s = s, r = mix(2.7, 1.9, (i - 1) / 6), o = (if i % 2 == 0 then -1 else 1) * (0.35 + 0.25 * los(i, 91)), t = kiedy(s) }
end
local OSIE = {} -- obręcze wokół piłki: oś i promień
for i = 1, 5 do OSIE[i] = { CFrame.Angles(los(i, 95) * 6, los(i, 96) * 6, i * 1.3), 1.32 + 0.17 * i, if i % 2 == 0 then 1 else -1 } end
local NL = 20 -- liście i gołębie: wiszą w powietrzu, dopóki czas stoi
local LISC = { S.E(RGB(246, 150, 54)), S.E(RGB(232, 112, 50)), S.E(RGB(250, 186, 80)), S.E(RGB(84, 168, 170)) } -- trzy jesienne barwy i jedna zatrzymana
local WIATR = { { -0.5, -0.5 }, { 0, 0 }, { 0.78, 0.78 }, { 1.0, 0.88 }, { U1 - 0.05, 0.88 }, { U1 + 0.35, 1.5 }, { 5, 4.4 } }
local PTAKI = { { -5.5, 6.6, 1.0, 1.3 }, { -2.8, 8.0, 4.5, 1.45 }, { 4.6, 7.2, 5.5, 1.2 } } -- w bok, w górę, w przód od piłki, wielkość

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.45, 0, 0.45, 1 }, kr = { 0, 0.72, 1, 0.72, 0 }, mieszaj = 0.45 }
local NF = 12 -- fale: klik, cztery kopnięcia, dwunasta, uderzenie w obronę, koniec siłowania, drugi klik, bramka i dwie na zmianę dla tyknięć
function M.nowy(dom, sc)
	WODA = require(script.Parent.Obrona).WODA == true
	local s = setmetatable({ sc = sc, moc = 0, wid = true }, M)
	local o = sc.kotwica
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local function wiele(m, nazwa, n)
		local w = {}
		for i = 1, n do w[i] = siatka(if i == 1 then m else m:Clone(), nazwa) end
		return w
	end
	s.echa = {}
	for i = 1, #ECHA do
		s.echa[i] = Kot.nowy(dom, Kot.SKALA, s.echa[1], nil, true)
		s.echa[i]:ustaw_miejsce(O, F, R)
	end
	s.szwy = siatka(S.szwy(), "PilkaSzwy")
	s.minutowa, s.godzinowa = siatka(S.wskazowka(false), "Wlocznia"), siatka(S.wskazowka(true), "WskazowkaGodzinowa")
	s.zegar = Zegar.nowy(dom, s.minutowa.m, s.godzinowa.m)
	s.luny = wiele(S.luna(), "Luna", 3)
	s.podloga, s.plama = siatka(S.tarczaPodlogi(), "TarczaNaBoisku"), siatka(S.plama(), "PlamaCzasu")
	s.tunel = wiele(S.pierscien(0.24, 0.10, true), "Pierscien", #TUNEL)
	s.obrecze = wiele(S.obrecz(0.028), "Obrecz", #OSIE)
	local kop, wie = S.zegarek()
	s.zegarek, s.wieczko = siatka(kop, "Zegarek"), siatka(wie, "Wieczko")
	s.fale = wiele(S.fala(0.06), "Fala", NF)
	s.liscie = wiele(S.lisc(), "Lisc", NL)
	local tu, sk = S.ptak()
	s.ptaki = {}
	for i = 1, #PTAKI do s.ptaki[i] = { siatka(tu:Clone(), "Ptak"), siatka(sk:Clone(), "Skrzydlo"), siatka(sk:Clone(), "Skrzydlo") } end
	tu:Destroy()
	sk:Destroy()
	s.iskry = wiele(S.iskra(), "Iskra", NI)

	-- języki światła. Zmieniona siatka wysyła się do karty graficznej w całości, więc osobno trzymamy to, co rusza się w innym czasie
	local ZL, JA, PO = S.E(RGB(238, 158, 44)), S.E(RGB(255, 240, 190)), S.E(RGB(255, 206, 110))
	local siec
	local function jezyki(n, pkt, a, b, koniec)
		local t = {}
		for i = 1, n do t[i] = siec:piorun(pkt, a, b, false, PROFIL, koniec) end
		return t
	end
	local function nowaSiec() siec = L.Siec.nowa(100, V3(0, 0, 2)) end
	nowaSiec() -- łańcuszek rusza się zawsze, więc jest sam
	s.lancuszek = siec:piorun(10, ZL, PO, false, PROFIL)
	siec:gotowe("Lancuszek", dom)
	nowaSiec()
	s.jLuk, s.jWir = jezyki(#ECHA, 14, ZL, JA), jezyki(6, 16, ZL, JA)
	siec:gotowe("SwiatloZamach", dom)
	nowaSiec()
	s.jOgon, s.jPed = jezyki(7, 20, ZL, JA, ZL), jezyki(16, 4, ZL, JA)
	s.jKop, s.jGol = jezyki(16, 5, ZL, JA), jezyki(18, 5, ZL, JA)
	siec:gotowe("SwiatloLot", dom)
	if GOL then
		nowaSiec()
		s.jProm, s.jSlad = jezyki(14, 5, PO, JA, PO), jezyki(24, 8, ZL, JA)
		siec:gotowe("SwiatloTarcza", dom)
		s.slad = {} -- ślady lecą za kawałkami tarczy, najpierw za dużymi
		for _, k in s.zegar.k do
			if k.rodzaj == "plyta" and #s.slad < 16 or k.rodzaj == "zebatka" then table.insert(s.slad, k) end
		end
	end

	s.blask = {}
	for i, c in { RGB(255, 190, 80), RGB(255, 236, 190), RGB(255, 214, 130), RGB(255, 236, 190), RGB(255, 206, 110), RGB(255, 246, 220), RGB(255, 236, 190), RGB(255, 200, 100) } do
		s.blask[i] = L.Smuga.nowa(o, c, c, if i == 5 then -1 else 0.5, true, 1)
		s.blask[i].b.LightEmission = 0.35 -- samo dodawanie światła znika na jasnym tle
	end
	s.lampy = {}
	for i = 1, 3 do -- piłka, uderzenia, wielki zegar
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(255, 206, 120), false, 0, if i == 1 then 12 else 15, a
		s.lampy[i] = { a = a, l = l }
	end
	s:schowaj()
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	local p = if w < 0.01 then 1 elseif w >= 2 then 0 else 1 - 0.98 * min(1, w) -- 2: zwykła, nieprzezroczysta bryła
	if x.m.Transparency ~= p then x.m.Transparency = p end
	return w >= 0.01
end
local function wyb(d, g) return if d < -0.05 then 0 elseif d < 0 then gladko(-0.05, 0, d) else exp(-d * g) end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
-- prosty promień światła: cienki na końcach
local function promien(j, n, A, kier, od, dl, szer, kr)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local pkt = {}
	for q = 0, n do pkt[q] = A + kier * (od + dl * q / n) end
	j:pokaz(pkt, szer, function(s) return kr * min(1, 0.3 + s * 6), (1 - s) ^ 0.7 end)
end
local function oko(p) return L.kameraSceny(p, CF(L.gdzieKamera())).Position end -- gdzie stoi kamera, gdy patrzeć z okolicy punktu p
local function dysk(b, q, wielkosc, k, bliz) -- miękka poświata przy dowolnym punkcie; `bliz`: o ile wysunięta ku kamerze
	if k < 0.004 then return b:schowaj() end
	local ku = oko(q) - q
	local m = ku.Magnitude
	b:dysk(q + ku * (bliz / m), Y:Cross(ku).Unit, wielkosc * (m - bliz) / m, k)
end

function M:schowaj()
	if not self.wid then return end
	self.wid = false
	for _, e in self.echa do e:echo(0, nil, 0) end
	for _, x in { self.szwy, self.minutowa, self.godzinowa, self.podloga, self.plama, self.zegarek, self.wieczko } do widac(x, 0) end
	for _, tab in { self.luny, self.tunel, self.obrecze, self.fale, self.liscie, self.iskry } do for _, x in tab do widac(x, 0) end end
	for _, p in self.ptaki do for _, x in p do widac(x, 0) end end
	self.zegar:schowaj()
	self.lancuszek:schowaj()
	for _, tab in { self.jLuk, self.jWir, self.jOgon, self.jPed, self.jKop, self.jGol, self.jProm or {}, self.jSlad or {} } do for _, j in tab do j:schowaj() end end
	for _, b in self.blask do b:schowaj() end
	for _, l in self.lampy do l.l.Brightness = 0 end
end
function M:plansza() end

---------------------------------------------------------------- 1. zegarek w łapie, łańcuszek i złote echa
function M:_zegarek(t)
	local K = Kot.SKALA
	local lapa, bio = self.sc.kot.lapa, self.sc.kot.bio
	local jest = gladko(0, 0.30, t) * (1 - gladko(15.45, 15.68, t)) -- poza skillem kotek go nie nosi
	local hip = bio * CF(-0.62 * K, 0.10 * K, -0.42 * K)
	local dl = lapa * V3(0, -0.10 * K, -0.30 * K)
	local ku = ((oko(dl) - dl).Unit * 0.62 + (bio * V3(0, 2.4 * K, -0.4 * K) - dl).Unit * 0.38).Unit
	local schow = gladko(1.02, 1.36, t) * (1 - gladko(4.50, 5.00, t))
	local cf = (CFrame.lookAlong(dl, -ku) * CF(0, 0.16 * K, 0)):Lerp(hip * CFrame.Angles(0, pi, 0), schow)
	local wst = 1 - gladko(0, 0.10, abs(t - KLIK)) -- wciśnięcie
	if GOL then wst = max(wst, 1 - gladko(0, 0.12, abs(t - KLIK2))) end
	local d = K * mix(0.86, 0.46, schow) * (1 - 0.06 * wst) * jest
	local otw = gladko(0.20, 0.40, t) * (1 - gladko(1.02, 1.18, t)) + gladko(4.95, 5.20, t) * (1 - gladko(15.40, 15.52, t))
	for i, x in { self.zegarek, self.wieczko } do
		if widac(x, if jest > 0.02 then 2 else 0) then
			x.m.Size = x.b * d
			x.m.CFrame = L.W(if i == 1 then cf else cf * CF(0, 0.5 * d, 0.07 * d) * CFrame.Angles(-rad(128) * otw, 0, 0) * CF(0, -0.5 * d, 0))
		end
	end
	if jest > 0.02 then
		local A, B = cf * V3(0, 0.74 * d, 0), bio * V3(-0.10 * K, 0.18 * K, -0.52 * K)
		local pkt = {}
		for q = 0, 10 do pkt[q] = A:Lerp(B, q / 10) - Y * (0.34 * K * sin(pi * q / 10) * (1 - 0.7 * schow)) end
		self.lancuszek:pokaz(pkt, 0.055 * K, function(x) return jest, 1 + 0.45 * sin(x * 60) end)
	else
		self.lancuszek:schowaj()
	end
	return cf.Position
end

function M:_echa(t)
	for i, e in self.echa do
		local x = t - TK[i]
		local zlacz = gladko(2.36 + 0.03 * i, 2.66, t) -- wszystkie cztery wpadają w prawdziwego kotka
		if x < -0.24 or t > 2.70 then
			e:echo(0, nil, 0)
		else
			local kr = gladko(-0.22, -0.02, x) * (1 - gladko(0.55, 1, zlacz)) * 0.62 + 0.30 * exp(-14 * abs(x))
			local kt = mix(2.72, 3.10, udzial(-0.24, 0.02, x)) + 0.05 * (1 - exp(-3 * max(0, x)))
			e:echo(mix(kt, Kot.czas(t), zlacz), echoX(i):Lerp(CFrame.identity, zlacz), kr)
		end
		local j = self.jLuk[i] -- łuk światła od łapy echa do piłki
		local y = (x + 0.03) / 0.46
		if y <= 0 or y >= 1 then
			j:schowaj()
		else
			local A, pkt = e.X * e.stopa, {}
			local bok = (B0 - A):Cross(oko(B0) - B0)
			bok = (if bok.Magnitude > 1e-3 then bok.Unit else Y) * (if i % 2 == 0 then 1 else -1)
			local c0, c1 = gladko(0.35, 1, y), wyjscie(min(1, y * 2.6), 2)
			for q = 0, 14 do
				local s = mix(c0, c1, q / 14)
				pkt[q] = A:Lerp(B0, s) + bok * (1.1 * sin(pi * s))
			end
			j:pokaz(pkt, 0.34, function(s) return zanik(y, 0.5), 0.3 + 0.7 * s end)
		end
	end
end

---------------------------------------------------------------- 2. boisko pod zegarem: plama, tarcza, wskazówka godzinowa, fale
local FALE = { { KLIK, 1.0, 17, 0 }, { TK[1], 0.6, RT, 0 }, { TK[2], 0.6, RT, 0 }, { TK[3], 0.6, RT, 0 }, { TK[4], 0.6, RT, 0 }, { U1, 0.9, 18, 0 }, { KON, 0.7, 8.5, 1 }, { PCHA, 0.8, 9.5, 1 }, { if GOL then KLIK2 else 99, 1.1, 15, 0 }, { if GOL then TE else 99, 0.7, 6.5, 2 } }
function M:_boisko(t, sr)
	local puls = 0
	for _, c in TK do if t > c and t < U1 + 1 then puls += exp(-7 * (t - c)) end end
	local jest, obr, miejsce, prom = 0, 0, ZIEM, RT
	if t < 4.2 then -- przy strzelcu
		jest = gladko(KLIK + 0.04, KLIK + 0.42, t) * (1 - gladko(U1 + 0.12, U1 + 0.65, t))
		prom = RT * (0.35 + 0.65 * jest) * (1 + 0.025 * puls + 0.30 * gladko(U1, U1 + 0.65, t))
		obr = 1.8 * (1 - gladko(KLIK + 0.04, KLIK + 0.42, t))
	elseif t < PCHA + 0.6 then -- pod siłowaniem: odlicza uderzenia
		jest = gladko(KON - 0.35, KON + 0.10, t) * (1 - gladko(PCHA + 0.05, PCHA + 0.50, t))
		miejsce, prom = V3(PK.X, 0, PK.Z), 4.4 * (0.35 + 0.65 * jest) * (1 + 0.35 * gladko(PCHA, PCHA + 0.5, t))
		obr = 1.8 * (1 - gladko(KON - 0.35, KON + 0.10, t))
		local _, u = mlot(t)
		puls = u
	elseif GOL then -- na końcu cofania piłka wraca na środek tarczy
		jest = gladko(14.10, 14.60, t) * (1 - gladko(15.05, 15.55, t))
		prom, obr = RT * (0.35 + 0.65 * jest), -1.8 * (1 - jest)
	end
	local k = self.podloga
	if widac(k, jest * (0.80 + 0.2 * min(1, puls))) then
		k.m.Size = k.b * prom
		k.m.CFrame = L.W(CFrame.lookAlong(miejsce + Y * 0.105, F) * CFrame.Angles(0, obr, 0))
	end
	local g = self.godzinowa -- przy strzelcu pokazuje godzinę, pod siłowaniem przeskakuje o jedną przy każdym uderzeniu
	if widac(g, if jest > 0.05 then 2 else 0) then
		g.m.Size = g.b * V3(1.25, 1, 1) * (prom * 0.52 * jest)
		g.m.CFrame = L.W(CFrame.lookAlong(miejsce + Y * 0.14, F) * CFrame.Angles(0, -rad(if t > 4.2 and t < PCHA + 0.6 then kat(t) else kat(t) / 12 - 0.4), 0))
	end
	local pl = self.plama -- zatrzymany czas: ciemna, morska plama rośnie od zegarka i zapada się, gdy wybija dwunasta
	local wp = if t < 4.2 then gladko(KLIK, KLIK + 0.55, t) * (1 - gladko(U1, U1 + 0.45, t)) else 0
	if widac(pl, wp * 0.85) then
		pl.m.Size = pl.b * (9.0 * wyjscie(udzial(KLIK, KLIK + 0.8, t), 3) * (1 - 0.85 * gladko(U1, U1 + 0.45, t)))
		pl.m.CFrame = L.W(CF(ZIEM + Y * 0.092))
	end
	for i, f in self.fale do
		local d = FALE[i]
		local kiedyT, zy, R1, gdzie
		if d then
			kiedyT, zy, R1, gdzie = d[1], d[2], d[3], d[4]
		else -- tyknięcia siłowania na zmianę
			kiedyT, zy, R1, gdzie = 99, 0.55, 4.6, 1
			for n, c in TI do if n % 2 == i - 11 and t >= c and c < PCHA - 0.01 then kiedyT = c end end
		end
		local y = (t - kiedyT) / zy
		if widac(f, if y <= 0 or y >= 1 then 0 else min(1, y * 12) * (1 - gladko(0.35, 1, y)) * 0.9) then
			local rr = R1 * (0.06 + 0.94 * wyjscie(y, 2.4))
			f.m.Size = f.b * V3(rr, 1, rr)
			if gdzie == 0 then
				local q = if i == 1 or i == 9 then sr else B0
				f.m.CFrame = L.W(CF(q.X, 0.12 + 0.003 * i, q.Z))
			elseif d then -- uderzenia stoją w poprzek strzału
				local q = if gdzie == 1 then PK - DIR * 0.4 else IMP
				f.m.CFrame = L.W(CFrame.lookAlong(q, if gdzie == 1 then DIR else BRAMA.ZVector) * CFrame.Angles(pi / 2, 0, 0))
			else
				f.m.CFrame = L.W(CF(PK.X, 0.12 + 0.003 * i, PK.Z))
			end
		end
	end
end

---------------------------------------------------------------- 3. obręcze, wir, tunel
function M:_obrecze(t, p, uderz)
	local e0 = t - PCHA
	for i, k in self.obrecze do
		local os, c = OSIE[i], if i <= 4 then TK[i] else U1 - 0.02
		local kr, r, ob, poz = 0, os[2], nil, p
		if t < KON - 0.3 then -- jedna z każdego kopnięcia; o dwunastej wystrzeliwują za piłką i rozchodzą się
			local x = sprezyscie(udzial(c - 0.02, c + 0.28, t))
			ob = os[1] * CFrame.Angles(0, os[3] * (1.6 * min(t, U1) + 2.4 * gladko(c, c + 0.5, t)), 0)
			r *= (0.4 + 0.6 * x) * (1 - 0.26 * gladko(DOTYK, U1, t))
			kr = x
			if t > U1 then
				local e = max(0, t - U1 - 0.055 * i)
				local s = droga(t - 0.055 * i)
				poz = tor(s)
				ob = ob:Lerp(CFrame.lookAlong(ZERO, kierunek(max(0.5, s))), gladko(0, 0.12, t - U1))
				r *= 1 + 1.1 * wyjscie(udzial(0, 0.75, e), 2)
				kr *= 1 - gladko(0.35, 0.85, e)
			end
		elseif t < PCHA + 0.7 then -- siłowanie: krążą wokół piłki i ściskają się przy każdym uderzeniu
			local x = sprezyscie(udzial(KON - 0.06 + 0.05 * i, KON + 0.26 + 0.05 * i, t))
			ob = os[1] * CFrame.Angles(0, os[3] * (2.6 * t + 0.35 * uderz), 0)
			r *= 0.92 * (0.4 + 0.6 * x) * (1 - 0.16 * uderz)
			kr = x
			if e0 > 0 then
				poz = PK
				if GOL then
					r *= 1 + 1.9 * wyjscie(udzial(0, 0.6, e0), 3)
					kr *= 1 - gladko(0.10, 0.60, e0)
				else
					r *= 1 - 0.75 * gladko(0, 0.35, e0)
					kr *= 1 - gladko(0.12, 0.35, e0)
				end
			end
		elseif GOL then -- cofanie: znów niosą piłkę
			local x = sprezyscie(udzial(13.26 + 0.05 * i, 13.62 + 0.05 * i, t))
			ob = os[1] * CFrame.Angles(0, -os[3] * 2.6 * t, 0)
			r *= (0.4 + 0.6 * x) * (1 - 0.35 * gladko(14.95, 15.4, t))
			kr = x * (1 - gladko(14.92 + 0.03 * i, 15.30 + 0.03 * i, t))
		end
		if widac(k, kr) then
			k.m.Size = k.b * V3(r, r, 1.2)
			k.m.CFrame = L.W(ob.Rotation + poz)
		end
	end
	for i, j in self.jWir do -- energia zwija się w piłkę, gdy łapa już na niej leży
		local a, b = los(i, 21), los(i, 22)
		local y = (t - (2.52 + 0.03 * i)) / 0.36
		if y <= 0 or y >= 1.5 then
			j:schowaj()
		else
			local o = CFrame.Angles(a * 6, b * 6, i)
			local function Q(q)
				q = math.clamp(q, 0, 1)
				local f, rr = 5.2 * q, 0.75 + (2.9 + 0.9 * a) * (1 - q) ^ 1.3
				return p + o * V3(cos(f) * rr, 0.5 * sin(3 * q), sin(f) * rr)
			end
			local pkt = {}
			for q = 0, 16 do
				local w = Q(y - 0.5 * q / 16)
				pkt[q] = V3(w.X, max(0.2, w.Y), w.Z)
			end
			j:pokaz(pkt, 0.22, function(s)
				local q = y - 0.5 * s
				return if q <= 0 or q >= 1 then 0 else min(1, q * 7) * min(1, (1 - q) * 9), 1 - 0.7 * s end)
		end
	end
	for i, k in self.tunel do -- tunel zegarów: czeka na piłkę, rozbłyska i rozchodzi się, gdy przez niego przelatuje
		local d = TUNEL[i]
		local cf, r, kr, blask
		if i <= 2 and t > KON - 0.12 then -- dwa pierwsze wracają jako koła przekładni za piłką: przeskakują przy każdym uderzeniu
			local x = sprezyscie(udzial(KON - 0.10, KON + 0.26, t))
			local e = max(0, e0)
			kr = min(1, x) * (if GOL then 1 - gladko(0.05, 0.42, e) else 1 - gladko(0.02, 0.32, e))
			r = (if i == 1 then 1.85 else 2.65) * max(0.02, x) * (1 + 0.05 * uderz) * (if GOL then 1 + 1.3 * wyjscie(udzial(0, 0.5, e), 2.5) else 1 - 0.6 * gladko(0, 0.32, e))
			cf = CFrame.lookAlong(PK - DIR * ((if i == 1 then 0.55 else 1.5) + (if e0 < 0 then 0 else 1.5 * gladko(0, 0.4, e))), DIR) * CFrame.Angles(0, 0, (if i == 1 then -1 else 1) * (rad(kat(min(t, PCHA))) + 0.5 * (t - KON)) + 2 * (1 - x))
			blask = uderz
		else
			local x = sprezyscie(udzial(2.30 + 0.05 * i, 2.62 + 0.05 * i, t))
			local e = t - d.t + 0.03
			kr = min(1, x) * (1 - gladko(0.10, 0.62, e)) * (if e > 0 then 1 else 0.90)
			r = d.r * max(0.02, x) * (1 + (if e > 0 then 0.60 * wyjscie(udzial(0, 0.62, e), 2.5) else 0))
			cf = CFrame.lookAlong(tor(d.s), kierunek(d.s)) * CFrame.Angles(0, 0, d.o * t * 2 + 2.2 * (1 - x) + (if e > 0 then d.o * 6 * e else 0))
			blask = exp(-8 * abs(e))
		end
		if widac(k, kr) then
			k.m.Size = k.b * V3(r, r, 1.6)
			k.m.CFrame = L.W(cf)
			k.m.Color = RGB(214, 206, 200):Lerp(RGB(255, 255, 255), blask)
		end
	end
end

---------------------------------------------------------------- 4. wskazówka: najpierw na tarczy, potem włócznia
function M:_wlocznia(t, tz)
	local k = self.minutowa
	local q = t - U1
	local jest = gladko(KLIK + 0.12, KLIK + 0.46, t) * (if GOL then 1 - gladko(15.10, 15.58, t) else 1 - gladko(14.15, 14.60, t))
	if not widac(k, if jest > 0.02 then 2 else 0) then return end
	local gr = gladko(0.05, 0.6, q) * (if GOL then 1 - gladko(14.8, 15.3, t) else 1)
	local dl, cf
	if q <= 0 then
		dl = WSK
		cf = L.W(CFrame.lookAlong(V3(B0.X, 0.12, B0.Z), F) * CFrame.Angles(0, -rad(kat(t)), 0))
	elseif not GOL and t > PCHA then
		cf, dl = odpada(t - PCHA)
	else
		cf, dl = polozWlocznie(t, tz, gladko(0, 0.5, q) * (if GOL then 1 - gladko(14.5, 15.3, t) else 1),
			gladko(0, 0.30, q) * (if GOL then 1 - gladko(14.75, 15.25, t) else 1)) -- w locie jest płasko do kamery
		local d3 = t - U3
		if GOL and d3 > 0 and t < KLIK2 then cf *= CFrame.Angles(rad(2.2) * exp(-6 * d3) * sin(44 * d3), 0, 0) end -- wbita jeszcze drży
	end
	k.m.Size = k.b * V3(mix(1.2, 2.0, gr), mix(1, 2.2, gr), 1) * (dl * jest)
	k.m.CFrame = cf
end

---------------------------------------------------------------- 5. smugi i promienie
local function ostatnie(t) -- ostatnie uderzenie siłowania: numer i ile temu
	local nr, e = 0, 99
	for n, c in TI do if t >= c then nr, e = n, t - c end end
	return nr, e
end
function M:_swiatlo(t, p, u, uderz)
	local q = t - U1
	local wstecz = GOL and t > KLIK2 + 0.2
	local zn = if wstecz then -1 else 1
	local pr = if wstecz then min(1, abs(swiat(t + 0.01) - swiat(t - 0.01)) / 0.02) else 1
	local sB, leci
	if wstecz then
		sB = min(DT, DT * max(0, u - (TE - 1)) ^ 1.25)
		leci = pr * (1 - gladko(TE, TE + 0.2, u)) * gladko(0, 1.5, sB)
	else
		sB = droga(t)
		leci = if q <= 0 then 0 elseif t < PCHA then mix(1, 0.62 + 0.3 * uderz, gladko(KON - 0.1, KON + 0.4, t)) elseif GOL then 1 - gladko(0, 0.32, t - TE) else 1 - gladko(0, 0.22, t - PCHA)
	end
	local kreci = 5 * math.clamp(t - KON, 0, PCHA - KON)
	local odch = if leci > 0.01 then p - (if wstecz then V3(tor(sB).X, nisko(tor(sB).Y, t), tor(sB).Z) else tor(sB)) else ZERO
	local kurcz = mix(1, 0.62, gladko(KON - 0.1, KON + 0.5, t) * (1 - gladko(PCHA, PCHA + 0.2, t)))
	for i, j in self.jOgon do
		local a, b = los(i, 31), los(i, 32)
		local dl = (4.5 + 6.5 * a) * min(1, q * 5) * (if wstecz then 1 else min(1, max(0.2, (DT - sB) / 4 + 0.4))) * kurcz
		local kr = leci * (if i <= 2 then 1 else 0.85)
		if kr < 0.01 or dl < 0.1 then
			j:schowaj()
			continue
		end
		local pkt = {}
		for n = 0, 20 do
			local d = 0.2 + dl * n / 20
			local s = sB - zn * d
			local pp, ki = tor(math.clamp(s, 0, DT)), kierunek(math.clamp(s, 0.6, DT - 0.6))
			if wstecz then pp = V3(pp.X, nisko(pp.Y, t), pp.Z) end
			local f = i / 7 * TAU + s * 0.55 - kreci
			local r = (if i <= 2 then 0.12 else 0.62 + 0.42 * b) * min(1, 0.55 + n / 12)
			local w = ki:Cross(Y).Unit
			pkt[n] = pp + w * (cos(f) * r) + w:Cross(ki) * (sin(f) * r) + odch * (1 - gladko(0, 3, d))
		end
		j:pokaz(pkt, if i <= 2 then 0.62 else 0.15 + 0.13 * b, function(s)
			local ss = sB - zn * dl * s
			return kr * (1 - s) ^ 0.6 * (if ss < 0 or ss > DT then 0 else 1), 1 - 0.75 * s end)
	end
	local nr, ti = ostatnie(t)
	for i, j in self.jKop do -- dwunasta: gwiazda promieni w poprzek strzału; w siłowaniu mniejsza przy każdym uderzeniu
		local a, b = los(i, 41), los(i, 42)
		if t < KON then
			local y = (q - 0.02 * a) / (0.34 + 0.22 * b)
			if y <= 0 or y >= 1 then
				j:schowaj()
			else
				local f = (i + 0.6 * a) / 16 * TAU
				local kier = (R * cos(f) + Y * sin(f) + F * (0.35 + 0.6 * b)).Unit
				promien(j, 5, B0, kier, 0.7 + 3.4 * wyjscie(y, 2), (1.6 + 3.2 * b) * sin(pi * min(1, y * 1.1 + 0.08)), 0.18 + 0.16 * a, zanik(y, 0.4))
			end
		else
			local c, d = los(i + 17 * nr, 43), los(i + 17 * nr, 44)
			local y = ti / (0.26 + 0.18 * d)
			if nr == 0 or y <= 0 or y >= 1 or t >= PCHA then
				j:schowaj()
			else
				local f = (i + 0.8 * c + 0.37 * nr) / 16 * TAU
				local kier = (BOK * cos(f) + GORA * sin(f) - DIR * (0.15 + 0.5 * d)).Unit
				promien(j, 5, PK, kier, 1.0 + 1.9 * wyjscie(y, 2), (1.0 + 2.0 * d) * sin(pi * min(1, y * 1.1 + 0.08)), 0.15 + 0.13 * c, zanik(y, 0.35))
			end
		end
	end
	for i, j in self.jPed do -- linie pędu nad trawą, równolegle do strzału
		local a, b, c = los(i, 45), los(i, 46), los(i, 47)
		local y = (q - 0.05 - 0.55 * a) / 0.50
		if y <= 0 or y >= 1 then
			j:schowaj()
		else
			local A = ZIEM + F * (1.5 + 16 * y + 3 * b) + R * (-4.5 + 9.5 * c) + Y * (0.25 + 5.2 * b * b)
			promien(j, 4, A, -F, 0, min(1.5 + 16 * y, 4 + 5 * a), 0.07 + 0.09 * b, sin(pi * y) ^ 0.7 * 0.9)
		end
	end
	local ch, zy, gdzie = KON, 0.42, 1 -- wbicie w obronę, przebicie, bramka
	if GOL and t >= TE then ch, gdzie = TE, 2 elseif t >= PCHA then ch, zy = PCHA, 0.22 end
	for i, j in self.jGol do
		local a, b = los(i, 51), los(i, 52)
		local y = (t - ch - 0.04 * a) / (zy + (if zy > 0.3 then 0.30 else 0.12) * b)
		if y <= 0 or y >= 1 then
			j:schowaj()
		else
			local f = (i + 0.6 * a) / 18 * TAU
			local kier = if gdzie == 2 then (BRAMA.XVector * cos(f) + Y * sin(f) + BRAMA.ZVector * (0.35 + 0.5 * b)).Unit else (BOK * cos(f) + GORA * sin(f) - DIR * (0.25 + 0.5 * b)).Unit
			promien(j, 5, if gdzie == 2 then IMP else PK, kier, 0.8 + 3.6 * wyjscie(y, 2.4), (2.0 + 4.2 * b) * sin(pi * min(1, y * 1.1 + 0.08)), 0.22 + 0.20 * a, zanik(y, 0.4))
		end
	end
end

---------------------------------------------------------------- 6. wielki zegar za bramką: pęka od włóczni, stoi w powietrzu, składa się z powrotem
function M:_zegar(t, tz)
	local d3 = if GOL then tz - U3 else -1
	local jest = gladko(1.95, 2.65, t) * (if GOL then 1 - gladko(14.75, 15.50, t) else 1 - gladko(13.60, 14.40, t))
	self.zegar:ustaw(d3, jest, kat(t), kat(t) / 12 - 0.4, t)
	if not GOL then return d3 end
	local wstecz = t > KLIK2 + 0.2
	local zn = if wstecz then -1 else 1
	local pr = if t < 12.6 then 1 else min(1, abs(swiatZ(t + 0.01) - swiatZ(t - 0.01)) / 0.02)
	local C0 = Zegar.C
	local ku = (oko(C0) - C0).Unit
	for i, j in self.jProm do
		local a, b = los(i, 61), los(i, 62)
		local kr = if d3 <= 0 then 0 else gladko(0, 0.10, d3) * mix(0.12, 0.95, exp(-2.6 * d3)) * (0.75 + 0.25 * sin(3 * tz + i))
		if kr < 0.02 then
			j:schowaj()
		else
			local f = (i + 0.7 * a) / 14 * TAU + 0.10 * d3
			local kier = Zegar.CFR.XVector * cos(f) + Y * sin(f)
			local dl = (7 + 9 * b) * wyjscie(udzial(0, 0.45, d3), 3)
			local pkt = {}
			for q = 0, 5 do pkt[q] = C0 + ku * 0.9 + kier * (0.6 + dl * q / 5) end
			j:pokaz(pkt, 1.1 + 0.9 * a, function(s) return kr * (1 - s) ^ 1.2, 0.25 + 1.2 * s end)
		end
	end
	for i, j in self.jSlad do -- złote ślady za kawałkami; kierunek zależy od biegu czasu
		local k = self.slad[i]
		local kr = if not k or d3 <= k.op + 0.02 then 0 else min(1, pr * 1.3) * (if wstecz then 0.95 else 0.75 * (1 - gladko(0.5, 1.1, d3)))
		if kr < 0.02 then
			j:schowaj()
		else
			local pkt = {}
			for q = 0, 8 do pkt[q] = Zegar.miejsce(k, max(0, d3 - zn * (if wstecz then 0.62 else 0.30) * pr * q / 8)) - ku * 0.3 end
			j:pokaz(pkt, 0.24, function(s) return kr * (1 - s) ^ 0.7, 1 - 0.6 * s end)
		end
	end
	return d3
end

---------------------------------------------------------------- 7. iskry, liście, gołębie
function M:_drobiazgi(t, u)
	for i, k in self.iskry do
		local q, wl, v = iskra(i, t, u)
		if widac(k, if q and wl > 0.02 then 2 else 0) then
			local sz = v.Magnitude
			k.m.Size = V3(k.b.X * wl, k.b.Y * wl * (0.8 + 0.09 * min(22, sz)), k.b.Z * wl)
			k.m.CFrame = L.W(CF(q) * CFrame.fromRotationBetweenVectors(Y, if sz > 0.05 then v.Unit else Y))
		end
	end
	local jest = gladko(0, 0.45, t) * (1 - gladko(U1 + 0.35, U1 + 1.1, t)) -- dwunasta porywa je razem z podmuchem
	if t > U1 + 1.2 then
		for _, k in self.liscie do widac(k, 0) end
		for _, z in self.ptaki do for _, k in z do widac(k, 0) end end
		return
	end
	local wi = klucze(WIATR, t, 2)
	local zasieg = 26 * udzial(KLIK, KLIK + 0.9, t)
	local function stan(q) -- 0: żyje, 1: zatrzymany (fala koloru idzie od zegarka)
		return gladko(-1.5, 1.5, zasieg - 1.6 - (q - ZIEM).Magnitude) * (1 - gladko(U1, U1 + 0.35, t))
	end
	for i, k in self.liscie do
		local a, b, c, e = los(i, 71), los(i, 72), los(i, 73), los(i, 74)
		if widac(k, if jest > 0.02 then 2 else 0) then
			local q = ZIEM + R * (-8.5 + 17 * (i - 0.5 + 0.7 * (a - 0.5)) / NL) + Y * (1.1 + 6.5 * b) + F * (-4 + 15 * c)
				+ (F * (1.5 + 1.3 * e) + Y * (-0.45 - 0.35 * a) + R * (0.8 * (b - 0.5))) * wi + V3(0.35 * sin(wi * 2.1 + a * 9), 0.30 * sin(wi * 2.7 + b * 9), 0)
			q = V3(q.X, max(0.2, q.Y), q.Z)
			k.m.Size = k.b * ((0.80 + 0.50 * c) * jest)
			k.m.CFrame = L.W(CF(q) * CFrame.Angles(a * 6 + wi * (1.2 + 1.6 * b), b * 6 + wi * (c - 0.5) * 4, c * 6 + wi * 1.4))
			k.m.Color = LISC[i % 3 + 1]:Lerp(LISC[4], stan(q))
		end
	end
	for i, z in self.ptaki do
		local d = PTAKI[i]
		local v = F * 2.6 + R * (if i == 3 then 0.9 else -0.7) + Y * 0.45
		local q = ZIEM + R * d[1] + Y * (d[2] + 0.22 * sin(wi * 7 + i)) + F * d[3] + v * wi
		local cf = CFrame.lookAlong(q, v)
		local al = rad(12 + 46 * sin(wi * 13 + i * 1.9))
		local w = d[4] * jest
		local kol = RGB(255, 250, 244):Lerp(RGB(150, 204, 204), stan(q))
		for h, x in z do
			if widac(x, if jest > 0.02 then 2 else 0) then
				x.m.Color = kol
				x.m.Size = x.b * w
				x.m.CFrame = L.W(if h == 1 then cf elseif h == 2 then cf * CF(0.08 * w, 0.05 * w, 0) * CFrame.Angles(0, 0, al) else cf * CF(-0.08 * w, 0.05 * w, 0) * CFrame.Angles(0, 0, pi - al))
			end
		end
	end
end

---------------------------------------------------------------- 8. poświaty i światło
function M:_poswiaty(t, p, sr, d3, uderz, moc)
	local Q = self.blask
	local w0, w1, wk, wp, w2 = wyb(t - DOTYK, 9), wyb(t - U1, 7), wyb(t - KON, 7), wyb(t - PCHA, 7), if GOL then wyb(t - TE, 7) else 0
	if GOL then wp *= 1 - gladko(0.15, 0.33, t - PCHA) end -- gaśnie, zanim błysk przeskoczy do bramki
	local w3 = if GOL then wyb(d3, 4) else 0
	local ud = max(wk, wp, 0.45 * uderz * (if t < PCHA then 1 else 0))
	dysk(Q[1], p, 1.9 + 0.12 * sin(t * 6) + 0.5 * uderz, 0.60 * moc, -0.9)
	dysk(Q[2], B0, 0.8 + 1.0 * w0, 0.8 * w0, 1.0)
	dysk(Q[3], B0 + F * 0.4, 1.2 + 3.4 * w1, 0.95 * w1, 1.2)
	local gdzie = if GOL and t >= TE - 0.05 then IMP else PK
	dysk(Q[4], gdzie, 1.2 + 3.2 * max(ud, w2), 0.90 * max(ud, w2), 1.6)
	dysk(Q[5], Zegar.C, 6.5 + 3 * w3, if d3 > 0 then min(1, d3 * 14) * (0.60 + 0.40 * w3) else 0, -1.2) -- światło ze środka pękniętej tarczy
	dysk(Q[6], Zegar.C, 2.4 + 5.6 * w3, if d3 > 0 then 0.35 * min(1, d3 * 14) + 0.65 * w3 else w3, 1.8)
	local kl = max(wyb(t - KLIK, 5), if GOL then wyb(t - KLIK2, 5) else 0)
	dysk(Q[7], sr, 0.5 + 1.3 * kl, 0.95 * kl, 0.7)
	dysk(Q[8], sr, 1.0 + 2.6 * (1 - kl), 0.5 * kl, 0.7)
	for i, k in self.luny do
		local c, r, kr = Zegar.C, 0, 0
		if i == 1 then
			if d3 > 0 then r, kr = 6.5 + 5.5 * w3 + 0.3 * sin(5 * t), min(1, d3 * 14) * (0.62 + 0.38 * w3) end
		elseif i == 2 then
			c, r, kr = gdzie, 1.4 + 3.4 * max(ud, w2), max(0.85 * wk, 0.85 * wp, w2)
		elseif t > U1 - 0.05 and t < 5 then
			c, r, kr = B0 + F * 0.6, 1.2 + 3.2 * w1, w1
		end
		if widac(k, kr) then
			local ku = (oko(c) - c).Unit
			k.m.Size = k.b * V3(r, r, 1)
			k.m.CFrame = L.W(CFrame.lookAlong(c + ku * (if i == 1 then -0.9 elseif i == 2 then 1.2 else 0.4), -ku))
		end
	end
	local LA = self.lampy
	LA[1].a.CFrame, LA[1].l.Brightness = L.W(CF(p + Y * 1.4)), 0.75 * moc + 0.8 * w1
	LA[2].a.CFrame, LA[2].l.Brightness = L.W(CF(if gdzie == PK then PK - DIR * 2.5 else IMP + BRAMA.ZVector * 3)), 1.5 * max(ud, w2)
	LA[3].a.CFrame = L.W(CF(Zegar.C + Zegar.CFR.ZVector * 5))
	LA[3].l.Brightness = 1.2 * w3 + 1.1 * gladko(1.95, 2.65, t) * (if GOL then 1 - gladko(14.6, 15.4, t) else 1 - gladko(13.5, 14.3, t))
	self.moc = max(0.6 * w0, w1, wk, 0.45 * uderz * (if t < PCHA then 1 else 0), wp, w2, w3, 0.40 * moc, 0.5 * kl)
end

function M:ustaw(t, r)
	self.wid = true
	celuj()
	local u, tz, p = swiat(t), swiatZ(t), r.p
	local _, uderz = mlot(t)
	-- jak mocno świeci piłka: przybywa z każdym kopnięciem, trzyma w locie i w siłowaniu
	local moc = 0
	for i = 1, 4 do moc += 0.2 * gladko(TK[i] - 0.02, TK[i] + 0.08, t) end
	moc += 0.2 * gladko(DOTYK - 0.02, DOTYK + 0.1, t)
	if GOL then moc *= mix(1, 0.35, gladko(TE + 0.3, TE + 1.2, t) * (1 - gladko(13.1, 13.5, t))) * (1 - gladko(14.95, 15.5, t)) else moc *= 1 - gladko(PCHA, PCHA + 0.45, t) end
	local szw = self.szwy
	if widac(szw, moc * (0.80 + 0.08 * sin(t * 10) + 0.12 * uderz)) then
		szw.m.Size, szw.m.CFrame = szw.b * (2.012 * RP), L.W(CF(p) * M.obrot(t))
	end
	local d2 = u - TE
	local br = self.sc.bramka
	if GOL and t >= TE and d2 > 0 then
		br:ustaw(HIT, klucze(UGI, u, 2), 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.2, 1.6, d2)), d2 * 13)
		br:swiec(0.65 * gladko(0, 0.12, d2) * (1 - gladko(0.6, 1.5, d2)), ZLOTO)
	else
		br:ustaw(HIT, 0, 0, 0)
		br:swiec(0, ZLOTO)
	end
	local sr = self:_zegarek(t)
	self:_echa(t)
	self:_boisko(t, sr)
	self:_obrecze(t, p, uderz)
	self:_wlocznia(t, tz)
	self:_swiatlo(t, p, u, uderz)
	local d3 = self:_zegar(t, tz)
	self:_drobiazgi(t, u)
	self:_poswiaty(t, p, sr, d3, uderz, moc)
end
function M:sila(t) return self.moc end
return M
