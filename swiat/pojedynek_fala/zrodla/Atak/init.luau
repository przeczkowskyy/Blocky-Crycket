--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): POJEDYNEK 2 „Nine Lives” kontra „Tidal Claw” według arkusza (../../arkusz.jpg).
-- Dziewięć ognistych duchów wpada w piłkę, bramkarz wyciąga rękawice do księżyca i zza bramki wyrasta fala, której grzywa jest kocią łapą.
-- Kometa wbija się w łapę, na ekranie przepychają się dwie plansze (Starcie.luau), a potem widać wynik na boisku.
-- Wynik zależy od nazwy modułu (Czas.luau): „…Obrona” albo „…Gol”. Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Czas = require(script.Czas)
local Kot = require(script.Kot)
local Bramkarz = require(script.Bramkarz)
local Bramka = require(script.Bramka)
local Starcie = require(script.Starcie)
local Sceneria = require(script.Sceneria)
local Woda = require(script.Woda)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga

local Atak = {}
Atak.__index = Atak
local GOL = Czas.GOL
Atak.DLUGOSC = Czas.D
Atak.NAZWA, Atak.KOLEJNOSC = if GOL then "Pojedynek 2: GOL" else "Pojedynek 2: OBRONA", if GOL then 13 else 12 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 5.6, 24.5), Vector3.new(1.4, 5.3, 0), 43 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local X, Y, Z, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.zero
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	biel = RGB(255, 246, 214), krem = RGB(255, 226, 140), zloto = RGB(255, 184, 70), pomar = RGB(255, 116, 34), czerw = RGB(240, 54, 30), karmin = RGB(206, 24, 60), mag = RGB(196, 26, 84),
	turk = RGB(70, 226, 230),
}
local U1, KL, KON, PEK, USZY = Czas.U1, Czas.KL, Czas.KON, Czas.PEK, Czas.USZY
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili kometa i łapa się siłują
local TE = if GOL then Czas.U2 else Czas.SM -- koniec komety: siatka albo zgaszona w łapie
local NIGDY = 1e3
local LAP, RZUT, WRACA = Czas.LAP or NIGDY, Czas.RZUT or NIGDY, Czas.WRACA
local PIEC, ZNIKA, WIADRO, OTRZ = Czas.PIEC or NIGDY, Czas.ZNIKA or NIGDY, Czas.WIADRO or NIGDY, Czas.OTRZ or NIGDY
local N9 = 9
local RP = 0.90 -- promień piłki
local LS = 4.4 -- wielkość łapy z wody
local B0 = V3(-5.2, RP + 0.12, 3.2)
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Y)
local HIT = V3(0.3, 3.9, Bramka.tyl(3.9))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local O = V3(B0.X, 0, B0.Z) - R * (0.3 * Kot.SKALA) -- prawa łapa trafia w środek piłki
local STOI = BRAMA * CF(0.5, 0, 0) -- układ bramkarza (jego klucze stoją przy x = 2)
local GDZIE = STOI * V3(2.0, 0, 1.3)
local LAPA0 = V3(-1.2, 0.15, 4.4) -- nadgarstek łapy po uderzeniu, w układzie bramki
local PK = BRAMA * (LAPA0 + V3(0, 3.4, 2.80)) -- tu kometa wbija się w poduszkę
local IMP = if GOL then BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2) else PK + BRAMA.ZVector * 0.4
local ODC = BRAMA * V3(-1.2, 10.9, 2.0) -- odcisk łapy nad bramką
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(rad(Atak.KAMERA[3] / 2))

---------------------------------------------------------------- tor komety: łuk w górę, zawahanie przed falą, uderzenie w łapę (PK) i dalej do siatki
local TOR, KROK, DT, DK = {}, 0.25, 0, 0
do
	local W = { B0 - F * 3 - Y * 1.2, B0, V3(-2.6, 3.6, 2.4), V3(0.9, 7.1, 0.8), V3(4.2, 7.6, -0.7), PK, T, T + (T - PK) }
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
local function kierunek(s) return (tor(min(DT, s + 0.4)) - tor(max(0, s - 0.4))).Unit end
-- czas lotu: podczas siłowania stoi, po pęknięciu fali biegnie dalej
local function tau(t) return if t <= PCHA then min(t, KON) else KON + min(t, TE) - PCHA end
local LOT = { { 2.75, -0.33 }, { U1, 0 }, { 3.45, 0.33 }, { 3.90, 0.62 }, { 4.26, 0.735 }, { 4.62, 0.758 }, { 4.83, 0.87 }, { KON, 1 }, { 5.2, 1.18 } }
local function droga(u) -- mocny start, zawahanie przy 4.3–4.55 (duchy widzą wodę), szarża
	if u <= KON then return DK * math.clamp(klucze(LOT, u, 2), 0, 1) end
	return DK + (DT - DK) * udzial(KON, KON + TE - PCHA, u) ^ 1.25
end
local rece = {} -- gdzie bramkarz trzyma piłkę: chwyt i wyrzut (liczone raz, przy budowie)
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
local UGI = { { TE, 0 }, { TE + 0.10, 1.45 }, { TE + 0.28, 1.95 }, { TE + 0.62, 0.10 }, { TE + 0.90, 0.24 }, { TE + 1.30, 0 } }
local NIES0, NIES1 = 13.85, Czas.WRACA -- mała fala niesie piłkę z bramki pod nogi strzelca (po golu)
local function pilka(t, kto)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.1, 2.7, t)), B0.Z)
	elseif t <= KON then
		return tor(droga(t))
	elseif t <= PCHA then
		return PK + X * (0.05 * sin(t * 61)) + Y * (0.05 * sin(t * 53 + 1)) - BRAMA.ZVector * (0.10 * sin(t * 23))
	elseif GOL then
		if t <= TE then return tor(droga(tau(t))) end
		local function wSiatce(tt)
			local q = tt - TE
			local w = klucze(UGI, min(tt, TE + 0.28), 2)
			local z = HIT.Z + RP - w + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
			return BRAMA * V3(HIT.X - 0.9 * wyjscie(udzial(0.3, 2.2, q), 2), skoki(HIT.Y, 0, 17, RP, max(0, q - 0.26), 0.42), z)
		end
		if t < NIES0 then return wSiatce(t) end
		local x = udzial(NIES0, NIES1, t)
		local e = x * x * (3 - 2 * x)
		local C = V3(B0.X, RP, B0.Z)
		if t < NIES1 then return wSiatce(NIES0):Lerp(C, e) + Y * (1.20 * sin(pi * min(1, x * 1.02)) ^ 0.7 + 0.10 * sin(x * 19) * sin(pi * x)) end
		return C + Y * skoki(0, 2.4, 26, 0, t - NIES1, 0.40)
	end
	if t < LAP then -- wyskakuje z wody i szybuje ku bramkarzowi
		local x = udzial(PCHA, LAP, t)
		return PK:Lerp(rece[1] or PK, x) + Y * (4 * 1.5 * x * (1 - x))
	elseif t <= RZUT then
		return kto:pilka(t)
	end
	local C = V3(B0.X, RP, B0.Z)
	if t < WRACA then
		local x = udzial(RZUT, WRACA, t)
		return (rece[2] or C):Lerp(C, x) + Y * (4 * 2.6 * x * (1 - x))
	end
	return C + Y * (skoki(0, 4.2, 26, 0, t - WRACA, 0.40))
end
local OBR = if GOL
	then { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { TE, 70 }, { TE + 0.25, 72 }, { TE + 1.4, 70 }, { TE + 2.3, 22 * pi }, { NIES0, 22 * pi }, { NIES1 + 0.1, 16 * pi }, { D, 16 * pi } }
	else { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { LAP, 67 }, { RZUT, 67 }, { WRACA, 74.5 }, { 15.7, 24 * pi }, { D, 24 * pi } }

---------------------------------------------------------------- fala: klucze w układzie bramki. Łapa: nadgarstek x, y, z, pochył, przechył, zgięcie palców, wielkość
local LAPA_K = {
	{ 2.90, 2.2, 0.5, -6.4, -10, 0, 86, 0.02 },
	{ 3.30, 1.9, 4.6, -6.4, -16, 6, 84, 0.10 },
	{ 3.62, 1.1, 7.7, -4.8, -10, 12, 66, 0.62 },
	{ 3.98, 0.1, 8.9, -2.8, -2, 16, 14, 1.06 }, -- piana otwiera się w łapę
	{ USZY, -0.1, 9.0, -2.4, 2, 15, 8, 1.00 },
	{ Czas.WSTAJE, 0.5, 10.2, -4.0, -24, 9, -10, 1.03 }, -- odchyla się
	{ KON, LAPA0.X, LAPA0.Y, LAPA0.Z, 7, 0, 30, 1.00 }, -- spada przed bramkę
	{ KON + 0.16, LAPA0.X, LAPA0.Y, LAPA0.Z - 0.25, -5, 0, 14, 1.03 },
	{ KON + 0.45, LAPA0.X, LAPA0.Y, LAPA0.Z, 2, 0, 24, 1.00 },
	{ PEK, LAPA0.X, LAPA0.Y, LAPA0.Z, 2, 0, 24, 1.00 },
}
-- grzbiet fali: trzy punkty między stopą fali a nadgarstkiem
local FALA_K = {
	{ 2.90, 3.4, 0.3, -7.8, 3.0, 0.6, -7.4, 2.5, 0.7, -6.9 },
	{ 3.40, 4.2, 2.4, -8.8, 4.0, 4.4, -8.6, 3.2, 6.0, -7.6 },
	{ 3.98, 4.8, 4.2, -9.4, 4.4, 8.2, -8.4, 2.4, 9.7, -5.8 },
	{ USZY, 4.8, 4.4, -9.4, 4.4, 8.5, -8.2, 2.2, 9.9, -5.4 },
	{ Czas.WSTAJE, 4.7, 4.8, -9.8, 4.8, 9.6, -9.2, 3.0, 11.4, -6.8 },
	{ KON, 4.6, 6.2, -8.6, 3.4, 11.2, -4.6, 0.6, 10.6, 0.6 },
	{ KON + 0.45, 4.6, 6.0, -8.8, 3.4, 10.8, -4.8, 0.6, 10.2, 0.8 },
	{ PEK, 4.6, 6.0, -8.8, 3.4, 10.8, -4.8, 0.6, 10.2, 0.8 },
}
if GOL then -- wrze: puchnie i dygocze, aż pęknie
	table.insert(LAPA_K, { PCHA, LAPA0.X, LAPA0.Y, LAPA0.Z - 0.5, -9, 0, 2, 1.16 })
	table.insert(FALA_K, { PCHA, 4.6, 6.2, -8.8, 3.4, 11.3, -4.8, 0.6, 10.8, 0.8 })
else -- zamyka się na komecie, potem opada i rozlewa się po dachu
	for _, w in {
		{ PCHA - 0.30, LAPA0.X, LAPA0.Y, LAPA0.Z - 0.2, -8, 0, 6, 1.03 },
		{ PCHA, LAPA0.X, LAPA0.Y, LAPA0.Z + 0.2, 15, 0, 74, 1.00 },
		{ PCHA + 0.16, LAPA0.X, LAPA0.Y, LAPA0.Z + 0.2, 17, 0, 82, 0.97 },
		{ PCHA + 0.52, LAPA0.X, 0.1, LAPA0.Z + 0.8, 40, 0, 88, 0.02 },
	} do table.insert(LAPA_K, w) end
	for _, w in {
		{ PCHA + 0.10, 4.6, 6.0, -8.8, 3.4, 10.8, -4.8, 0.6, 10.2, 0.8 },
		{ PCHA + 0.62, 3.6, 0.9, -5.4, 2.4, 1.3, -1.6, 0.8, 1.0, 2.2 },
	} do table.insert(FALA_K, w) end
end
local KONIEC_FALI = if GOL then PCHA else PCHA + 0.62
local function lapaCF(t) -- łapa z wody: układ nadgarstka, zgięcie palców, wielkość
	local function k(i) return klucze(LAPA_K, t, i) end
	local drz, wrze = 0, 0
	if t > KON and t < PCHA then drz = 1 end
	if GOL then wrze = gladko(PEK - 0.1, PCHA, t) end
	local cf = BRAMA * CF(k(2) + 0.10 * wrze * sin(t * 71), k(3), k(4) + drz * 0.10 * sin(t * 23))
		* CFrame.Angles(0, 0, rad(k(6) + 1.6 * wrze * sin(t * 53))) * CFrame.Angles(rad(k(5) + drz * 0.8 * sin(t * 47)), 0, 0)
	return cf, k(7) + drz * 2.5 * sin(t * 31), LS * k(8) * (1 + 0.03 * wrze * sin(t * 61))
end
local FP = {}
local function falaPunkty(t)
	local cf, _, sk = lapaCF(t)
	FP[1] = BRAMA * V3(3.4, 0, -7.6)
	for q = 1, 3 do FP[q + 1] = BRAMA * V3(klucze(FALA_K, t, 3 * q - 1), klucze(FALA_K, t, 3 * q), klucze(FALA_K, t, 3 * q + 1)) end
	FP[5] = cf * V3(0, 0.10 * sk, -0.18 * sk)
	return FP
end
local function falaTor(P, u)
	local x = math.clamp(u, 0, 1) * 4
	local i = min(3, x // 1)
	x -= i
	local a, b, c, d = P[max(1, i)], P[i + 1], P[i + 2], P[min(5, i + 3)]
	return 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3)
end

---------------------------------------------------------------- dziewięć żyć
local function T1(i) return 1.32 + 0.08 * i end -- rusza do piłki
local WPAD = 0.86 -- tyle leci
local function T2(i) return if GOL then 13.12 + 0.075 * i else 13.42 + 0.06 * i end -- wraca do strzelca (z odcisku albo spod księżyca)
local function ZAP(i) return 14.90 + 0.075 * i end -- mokry duch znów staje w ogniu
local function orbita(i, t)
	local a = i / N9 * TAU + 5 * TAU * t / D
	local c = O + F * Kot.przod(t) + V3(0, 3.35 + 0.16 * sin(TAU * t / D * 8 + i * 2.1), 0)
	return c + X * (3.65 * cos(a)) + (Y * 0.74 - Z * 0.67) * (3.9 * sin(a))
end
local LAPKI = S.PALCE
local function miejsceOdcisku(i) -- życie rodzi się w jednej z pięciu poduszek
	local k = i % 5
	if k == 0 then return V3(0, -0.2, 0.3) end
	return V3(LAPKI[k][1], LAPKI[k][2], 0.3)
end
local ODC_CF = CFrame.lookAt(ODC, KAM.Position) * CFrame.Angles(0, pi, 0) * CFrame.Angles(0, 0, rad(7))
local ODC_SK = 2.95
-- ogon komety: s = 0 przy piłce, 1 na końcu
local function ogon(i, s, t)
	local d1 = t - U1
	local tt = tau(t)
	local dlug = 0.01 + min(0.95, 0.96 * max(0, d1))
	local s0 = droga(tt)
	local xx = droga(math.clamp(tt - dlug * s, U1, KON + 1))
	if t > KON then xx = min(xx, s0 - 7.5 * s * gladko(KON, KON + 0.3, t)) end -- przy siłowaniu ogień wciąż ciągnie się za piłką
	xx = max(0, xx)
	local pt, n = tor(xx), kierunek(xx)
	local bok = n:Cross(Y).Unit
	local gora = bok:Cross(n)
	local od = min(1, (s0 - xx) / 8) -- ogony rozchodzą się dopiero za piłką
	local f = i / N9 * TAU + 1.5 * d1 + (if i % 2 == 0 then 1.7 else -1.5) * s
	local r = od ^ 1.15 * (1.9 + 1.9 * los(i, 12)) + 0.30 * od * sin(7 * s - t * 9 + i * 2)
	return pt + (bok * cos(f) + gora * sin(f)) * r + Y * (0.5 * od)
end
local function mokryCel(i, t) -- obrażone duchy odpływają w lewo i w górę, kiwając się w kłębach pary
	local a, b = los(i, 201), los(i, 202)
	local q = (i - 0.5) / N9
	local wol = t - PCHA
	return V3(mix(5.2, -7.6, q) - 0.42 * wol, 3.0 + 3.3 * ((i * 4) % N9) / N9 + 0.7 * b + 0.26 * wol + 0.28 * sin(1.9 * t + i * 1.7), 0.4 - 2.2 * a)
end
-- położenie, wielkość, wersja (1 ognisty, 2 uszy po sobie, 3 mokry)
local function duch(i, t, bezMokrych)
	t %= D
	local a = T1(i)
	if t < a then return orbita(i, t), 1, 1 end
	if t < U1 + 0.10 then
		local x = udzial(a, a + WPAD, t)
		local u = x ^ 1.35
		local f = i / N9 * TAU * 2 + 5.4 * u
		local r = 2.5 * (1 - u) ^ 0.75
		local sp = pilka(t) + V3(cos(f) * r, 6.4 * (1 - u) ^ 1.25, sin(f) * r)
		return orbita(i, t):Lerp(sp, gladko(a, a + 0.48, t)), mix(1, 0.62, gladko(a, a + WPAD, t)) * (1 - gladko(a + WPAD - 0.16, a + WPAD, t)), 1
	end
	local z = USZY + 0.018 * ((i * 4) % N9) -- każdy zauważa falę o ułamek później
	if t < TE + (if GOL then 0.12 else 0) then -- biegną na ogonach komety
		local wyl = U1 + 0.16 + 0.035 * i
		local s = mix(0.14, 0.62, ((i * 5) % N9) / (N9 - 1))
		s += 0.16 * gladko(z, z + 0.18, t) * (1 - gladko(4.58, 4.86, t)) -- hamują
		s *= 1 - 0.30 * gladko(4.60, KON, t)
		local strach = if t > z then exp(-9 * (t - z)) else 0
		local koniec = if GOL then 1 - gladko(TE - 0.10, TE + 0.10, t) else 1 - gladko(PCHA - 0.14, PCHA, t)
		local q = ogon(i, s, t)
		local stop = gladko(z - 0.10, z + 0.10, t) * (1 - gladko(4.66, 4.90, t)) -- rozsypują się w wachlarz za piłką, żeby było widać położone uszy
		if stop > 0 then
			local f = mix(0.44, 1.56, ((i * 5) % N9) / (N9 - 1)) * pi
			local r = if i % 2 == 0 then 2.8 else 4.5
			q = q:Lerp(pilka(t) + V3(cos(f) * r * 1.15 - 0.5, sin(f) * r * 0.86, 0.6), stop)
		end
		return q + Y * (0.55 * strach * sin(min(pi, (t - z) * 16))), 0.98 * sprezyscie(udzial(wyl, wyl + 0.34, t)) * (1 - 0.35 * strach) * (1 + 0.55 * stop) * koniec, if t < z then 1 else 2
	end
	local b = T2(i)
	if GOL then
		local zr = ODC_CF * (miejsceOdcisku(i) * ODC_SK)
		if t < b then return zr, 0, 1 end
		local w = gladko(b, b + 1.25, t)
		return zr:Lerp(orbita(i, t), w) + V3(0, 1.9 * sin(pi * w), 3.0 * sin(pi * w)), sprezyscie(udzial(b, b + 0.45, t)), 1
	end
	if bezMokrych then return PK, 0, 3 end
	local wy = PCHA + 0.10 + 0.05 * ((i * 4) % N9) -- wyskakuje z pary
	if t < wy then return PK, 0, 3 end
	local p = PK:Lerp(mokryCel(i, t), wyjscie(udzial(wy, wy + 1.15, t), 3)) + Y * (0.9 * sin(pi * udzial(wy, wy + 0.8, t)))
	if t > b then
		local w = gladko(b, b + 1.35, t)
		p = p:Lerp(orbita(i, t), w)
	end
	local zp = ZAP(i)
	return p, 0.92 * sprezyscie(udzial(wy, wy + 0.40, t)) * (1 + (if t > zp then 0.45 * exp(-7 * (t - zp)) else 0)) / (if t > zp then mix(0.92, 1, 1 - exp(-7 * (t - zp))) else 1), if t < zp then 3 else 1
end
local function moc(t) -- ile żyć jest już w piłce, 0–1
	local m = 0
	for i = 1, N9 do m += gladko(T1(i) + WPAD - 0.14, T1(i) + WPAD + 0.06, t) / N9 end
	return m
end

---------------------------------------------------------------- krople: numer i chwila → położenie, wielkość
local GR = 17
local GLOWA = STOI * V3(3.3, 3.0, -1.5) -- głowa siedzącego bramkarza (dokładniej liczona przy budowie)
local SURF = { { 11.12, 3.1, 0 }, { 11.36, 2.0, 1.00 }, { 11.62, 0.7, 1.42 }, { 11.98, -0.75, 1.02 }, { 12.30, -1.75, 0.40 }, { 12.62, -2.6, 0 } } -- czas, x, wysokość fali pod bramkarzem
local FPK, PSB = nil, nil -- fala i ognista łapa w chwili pęknięcia
local function naFali(u) -- skąd lecą krople, gdy fala znika
	if not FPK then FPK = table.clone(falaPunkty(PCHA)) end
	return falaTor(FPK, u)
end
local function kropla(i, t)
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	local function rzut(p0, v, d, zycie, w)
		if d <= 0 or d >= zycie then return nil end
		local p = p0 + v * ((1 - exp(-1.1 * d)) / 1.1) - V3(0, GR / 2 * d * d, 0)
		if p.Y < 0.05 then return nil end
		return p, w * min(1, d * 16) * (1 - gladko(0.62 * zycie, zycie, d))
	end
	if i <= 14 then -- mokre rękawice
		local f = (i + a) / 14 * TAU
		return rzut(GDZIE + V3(0, 3.0, 0) + BRAMA.ZVector * 1.3, V3(cos(f) * (3 + 4 * b), sin(f) * (2.5 + 3 * b) + 3.0, 2 * (c - 0.3)), t - KL, 0.6 + 0.4 * c, 0.18 + 0.22 * e)
	elseif i <= 40 then -- kapie z łapy, póki stoi
		local okr = 0.75 + 0.5 * a
		local cykl = t / okr + b
		local nr, y = math.floor(cykl), cykl % 1
		local ur = (nr - b) * okr
		if ur < 3.55 or ur > PCHA - 0.1 then return nil end
		local x, h = los(nr, i * 1.3), los(nr, i * 1.3 + 0.5)
		local cf, _, sk = lapaCF(ur)
		return rzut(cf * (V3(1.7 * (x - 0.5), 0.5 + 0.7 * h, -0.05) * sk), V3(2.0 * (x - 0.2), 0.6 * h, 1.0), y * okr, okr, 0.20 + 0.26 * e)
	elseif i <= 80 then -- uderzenie: krople lecą w prawo; potem pękająca albo opadająca fala
		if t < PCHA - 1 then
			local n = (BRAMA.XVector * (0.25 + 1.0 * a) + Y * (0.15 + 1.0 * b) + BRAMA.ZVector * (0.7 * c)).Unit
			return rzut(PK + n * 1.2, n * (8 + 11 * e), t - KON - 0.05 * b, 0.65 + 0.45 * a, 0.28 + 0.46 * los(i, 105) ^ 2)
		end
		local p0 = naFali(0.12 + 0.86 * a)
		local f = c * TAU
		local n = V3(cos(f) * 1.1, 0.35 + 0.9 * sin(f), 0.9 * (e - 0.35)).Unit
		local sila = if GOL then 7 + 12 * b else 3 + 5 * b
		return rzut(p0 + n * 1.2, n * sila + Y * 3, t - PCHA - (if GOL then 0.05 else 0.35) * e, 1.0 + 0.6 * e, (if GOL then 0.42 else 0.30) + 0.62 * los(i, 105) ^ 2)
	elseif i <= 108 then
		local q = (i - 81) / 27
		if GOL then -- wiadro rozpryskuje się na głowie
			local f = (i + a) / 28 * TAU
			return rzut(GLOWA + V3(cos(f) * 0.8, 0.1, sin(f) * 0.7), V3(cos(f) * (3 + 4 * b), 2.5 + 4 * c, sin(f) * (3 + 4 * b)), t - WIADRO - 0.03 * c, 0.75 + 0.35 * c, 0.24 + 0.34 * e)
		end
		local t0 = 11.36 + 0.95 * q -- bryzg spod surfującego bramkarza
		return rzut(STOI * V3(klucze(SURF, t0, 2) + 0.9, 0.35 + klucze(SURF, t0, 3) * 0.7, 2.0 + 1.6 * (a - 0.3)), BRAMA:VectorToWorldSpace(V3(2 + 4 * b, 3 + 4.5 * c, 3 * (e - 0.4))), t - t0, 0.7, 0.18 + 0.28 * e)
	end
	local q = (i - 109) / 23
	if GOL then -- otrzepuje się: krople lecą dookoła
		local t0 = OTRZ + 0.06 + 0.66 * q
		local f = q * 5 * TAU + a
		return rzut(GLOWA + V3(cos(f) * 0.9, 0.7 * (b - 0.6), sin(f) * 0.8), V3(cos(f) * (6 + 4 * b), 1.5 + 3 * c, sin(f) * (6 + 4 * b)), t - t0, 0.55 + 0.25 * c, 0.16 + 0.20 * e)
	end
	-- deszcz pereł nad bramką
	local d = t - PCHA - 0.35 - 1.35 * a
	local zy = 1.7 + 0.4 * c
	if d <= 0 or d >= zy then return nil end
	local p0 = BRAMA * V3(15 * (q - 0.5), 11 + 4 * c, -1 + 7 * e)
	return V3(p0.X + 0.5 * d * (b - 0.5), skoki(p0.Y, 0, 19, 0.16, d, 0.34), p0.Z), (0.22 + 0.16 * e) * min(1, d * 12) * (1 - gladko(zy - 0.4, zy, d)), true
end
local NK = 132

-- wielkie krople: odrywają się od dachu i płyną ku księżycowi; gdy fala ginie, lecą z niej bryły wody
local NB = 26
local function bryla(i, t)
	local a, b, c, e = los(i, 121), los(i, 122), los(i, 123), los(i, 124)
	if t < 6.4 then
		local d = t - Czas.MOON - 0.10 - 1.25 * a
		if d <= 0 then return nil end
		local x, z = mix(-9.5, 17, (i - 0.5) / NB) + 0.8 * sin(d * 1.6 + i), mix(-6.5, 6.5, b)
		local y = 0.10 + 1.15 * d + 0.75 * d * d
		return V3(x, y, z), (0.11 + 0.17 * c) * sprezyscie(udzial(0, 0.5, d)) * (1 - gladko(KON - 0.05 + 0.3 * e, KON + 0.25 + 0.3 * e, t)), 1 + 0.10 * sin(d * 7 + i)
	end
	local d = t - PCHA + (if GOL then 0.10 - 0.05 * e else -0.10 - 0.32 * a)
	local zy = 1.2 + 0.6 * c
	if d <= 0 or d >= zy then return nil end
	local p0 = naFali(0.10 + 0.88 * (i - 0.5) / NB)
	local f = b * TAU
	local v = if GOL then V3(cos(f) * (5 + 10 * e), 1 + 11 * c, 1 + 7 * a) else V3(cos(f) * 2.4, 1.5 * c, 1 + 3 * a)
	local h = (1 - exp(-0.9 * d)) / 0.9
	local r = (if GOL then 0.46 else 0.34) + (if GOL then 0.85 else 0.62) * e * e
	return V3(p0.X + v.X * h, skoki(p0.Y, v.Y, 19, r * 0.7, d, 0.22), p0.Z + v.Z * h), r * min(1, d * 14) * (1 - gladko(zy - 0.45, zy, d)), 1 + 0.16 * sin(d * 15 + i) * exp(-1.5 * d)
end

-- para: {kiedy, skąd, dokąd się rozchodzi, wielkość, życie}
local PARA = {}
do
	local function p(t0, sk, v, w, zy) table.insert(PARA, { t0, sk, v, w, zy }) end
	for i = 1, 9 do -- syk po uderzeniu
		local a, b, c = los(i, 131), los(i, 132), los(i, 133)
		p(KON + 0.02 + 0.055 * (i - 1), PK + V3(1.6 * (a - 0.5), 1.4 * (b - 0.5), 0.5), V3(-3.6 + 6.5 * a, 2.0 + 4.4 * b, 1.6 * c), 0.85 + 0.75 * c, 0.95 + 0.6 * b)
	end
	for i = 1, 11 do -- zgaszona kometa albo pęknięta fala
		local a, b, c = los(i, 141), los(i, 142), los(i, 143)
		if GOL then
			p(PCHA - 0.22 + 0.12 * a, naFali(0.08 + 0.88 * (i - 0.5) / 11), V3(16 * (a - 0.5), 0.5 + 7.5 * b, 5 * (c - 0.3)), 1.9 + 1.4 * c, 1.05 + 0.75 * b)
		else
			p(PCHA + 0.02 + 0.03 * i * b, PK + V3(2.4 * (a - 0.75), 2 * (b - 0.4), 0.3), V3(-9.0 + 7 * a, 2.0 + 5.0 * b, 0.6 * c), 0.85 + 0.80 * c, 0.75 + 0.55 * b)
		end
	end
	if GOL then
		for i = 1, 4 do local a = los(i, 151) p(PEK - 0.12 + 0.12 * i, PK + V3(3 * (a - 0.5), 2.5 * los(i, 152), 0.2), V3(-1 + 3 * a, 3.5, 0.5), 0.75 + 0.4 * a, 0.8) end
	else
		for i = 1, N9 do -- za każdym mokrym duchem leci kłębek
			local wy = PCHA + 0.55 + 0.05 * ((i * 4) % N9)
			p(wy, mokryCel(i, wy + 0.2) + V3(0.75, -0.15, -0.5), V3(0.9, 0.5, 0), 0.42 + 0.2 * los(i, 153), 1.5)
		end
	end
end

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.52, 0, 0.52, 1 }, kr = { 0, 0.52, 0.92, 0.52, 0 }, mieszaj = 0.45 }
local TASMA = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.78, 0.96, 0.78, 0 }, mieszaj = 0.30 }
local NKEP, NZAR, NISK, NJ = 24, 24, 90, 13
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicPojedynek2"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local function kopie(wz, nazwa, n)
		local t = {}
		for i = 1, n do t[i] = siatka(wz:Clone(), nazwa .. i) end
		wz:Destroy()
		return t
	end
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(O, F, R)
	s.bramkarz = Bramkarz.nowy(dom, Kot.SKALA)
	s.bramkarz:ustaw_miejsce(STOI)
	if GOL then
		local ps = s.bramkarz:_poza(WIADRO)
		GLOWA = ps.Head * V3(0, 1.45 * Kot.SKALA, 0)
	else
		rece[1], rece[2] = s.bramkarz:pilka(LAP), s.bramkarz:pilka(RZUT)
	end
	s.bramka = Bramka.nowa(dom, BRAMA)
	for _, r in s.bramka.slupki do -- odbicie bramki w posadzce
		local m = r.p:Clone()
		m.Name, m.CFrame, m.Parent = "BramkaOdbicie", Sceneria.odbij(r.p.CFrame), dom
	end
	s.pilka = siatka(S.pilka(), "Pilka")

	-- KSIĘŻYC: turkusowa tarcza tuż przed kremową ze scenerii, z własnym odbiciem
	do
		local ks = CFrame.lookAt(V3(17, 42, -172), V3(1, 5, 24)) * CFrame.Angles(0, pi, 0) * CF(0, 0, 1.5)
		local m = S.ksiezyc(RGB(206, 255, 244), RGB(120, 214, 212), RGB(70, 230, 226), "KsiezycWody")
		s.ksiezyc = kopie(m, "KsiezycWody", 2)
		for q, x in s.ksiezyc do
			x.m.Size, x.m.CFrame = x.b * 17.3, if q == 1 then ks else Sceneria.odbij(ks)
		end
	end

	-- DUCHY: ognisty, przestraszony i mokry
	s.duchy = {}
	for w = 1, if GOL then 2 else 3 do s.duchy[w] = kopie(S.duch(w), "Duch" .. w .. "_", N9) end
	s.ogony = {} -- wstęga każdego życia: na orbicie jego ślad, w locie jeden z dziewięciu ogonów
	for i = 1, N9 do
		local c = ({ K.pomar, K.czerw, K.karmin })[i % 3 + 1]
		s.ogony[i] = Wstega.nowa(o, 9, {
			{ w = 3.6, k0 = c, k1 = K.mag, a = 0.62, z = -0.4, le = 0.55 },
			{ w = 1.9, k0 = K.zloto, k1 = c, a = 0.85, z = -0.2, le = 0.6 },
			{ w = 0.42, k0 = K.krem, k1 = K.pomar, a = 0.95, j = 1.2, le = 0.8 },
		})
	end
	s.pKrag = siatka(S.kragPieczeci(), "PieczecKrag")
	s.pLapa = { [0] = siatka(S.odcisk(0), "PieczecPoduszka") }
	for i, m in kopie(S.odcisk(1), "PieczecPalec", 4) do s.pLapa[i] = m end
	s.pZar = kopie(S.odcisk(1), "PieczecZycie", N9)

	-- OGNISTA ŁAPA: na planszy strzelca, a po golu na boisku
	s.dlon, s.podu = siatka(S.dlon(), "LapaDlon"), siatka(S.poduszka(), "LapaPoduszka")
	s.palce, s.opus = kopie(S.palec(), "LapaPalec", 4), {}
	for i = 1, 4 do s.opus[i] = siatka(S.opuszek(i), "LapaOpuszek" .. i) end

	-- FALA I ŁAPA Z WODY
	s.fala = Woda.cialo(dom)
	s.wDlon, s.wPalce = siatka(Woda.dlon(), "WodaDlon"), kopie(Woda.palec(), "WodaPalec", 4)
	s.kepki = {}
	local wk = { Woda.kepka(1), Woda.kepka(6) }
	for i = 1, NKEP do s.kepki[i] = siatka(wk[i % 2 + 1]:Clone(), "Piana" .. i) end
	for _, w in wk do w:Destroy() end
	local kl = { Woda.klab(1), Woda.klab(5), Woda.klab(9) }
	s.para = {}
	for i = 1, #PARA do s.para[i] = siatka(kl[i % 3 + 1]:Clone(), "Para" .. i) end
	for _, w in kl do w:Destroy() end
	s.bryly = kopie(Woda.kula(), "Bryla", NB)
	s.lzy = kopie(Woda.lza(), "Lza", NJ)
	s.grzbiet = siatka(Woda.grzbiet(), "MalaFala")
	if GOL then s.wiadro, s.czapka = siatka(s.bryly[1].m:Clone(), "Wiadro"), siatka(Woda.czapka(), "WodaNaGlowie") end
	local wz = { S.kropla(RGB(44, 200, 212), RGB(244, 255, 255)), S.kropla(RGB(150, 234, 240), RGB(255, 255, 255)), Woda.perla() }
	s.krople = {}
	for i = 1, NK do s.krople[i] = siatka(wz[if i > 108 and not GOL then 3 elseif i % 3 == 0 then 2 else 1]:Clone(), "Kropla" .. i) end
	for _, w in wz do w:Destroy() end
	s.kregi = kopie(S.kragWody(0.16), "KragWody", 9)
	s.tafla, s.kaluza = siatka(S.kaluza(), "Tafla"), siatka(S.kaluza(), "Kaluza")

	-- PŁOMIENIE: osobne siatki dla rzeczy, które ruszają się w innym czasie
	local OG = { { K.czerw, K.zloto }, { K.karmin, K.pomar }, { K.pomar, K.krem }, { K.mag, K.czerw } }
	local function jezyki(siec, n, tab, pkt, profil)
		local t = {}
		for i = 1, n do
			local b = tab[i % #tab + 1]
			t[i] = siec:piorun(pkt or 8, S.E(b[1]), S.E(b[2]), false, profil or PROFIL)
		end
		return t
	end
	local s1, s2, s3 = L.Siec.nowa(100, V3(0, 0, -60)), L.Siec.nowa(100, (KAM * CF(0, 0, -6.6)).Position), L.Siec.nowa(100, V3(0, 0, -58))
	s.jPil = jezyki(s1, 12, OG)
	s1:gotowe("OgienPilki", dom)
	s.jLap = jezyki(s2, 26, OG)
	s2:gotowe("OgienLapy", dom)
	s.jWyb, s.jOdc = jezyki(s3, 20, OG), jezyki(s3, if GOL then 20 else 0, OG)
	s3:gotowe("OgienWybuchu", dom)
	local siecT = L.Siec.nowa(100, V3(0, 0, -66)) -- płomienne taśmy dziewięciu ogonów
	s.tasmy = {}
	for i = 1, N9 do
		local b = ({ { K.pomar, K.krem }, { K.czerw, K.zloto }, { RGB(255, 90, 30), RGB(255, 200, 90) } })[i % 3 + 1]
		s.tasmy[i] = siecT:piorun(16, S.E(b[1]), S.E(b[2]), false, TASMA, S.E(RGB(206, 28, 62)))
		s.tasmy[i].pelny = true
	end
	siecT:gotowe("Tasmy", dom)

	s.luki = {}
	for i = 1, 3 do s.luki[i] = siatka(S.luk(i), "Luk" .. i) end
	s.fale = kopie(S.falaOgnia(), "FalaOgnia", 4)
	s.plamy, s.plamaW = kopie(S.plama(), "Plama", 3), siatka(S.plamaWody(), "PlamaWody")
	s.chm = kopie(S.chmura(200, 1), "Chmura", 2)
	local wk2 = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	s.zar, s.tlo = {}, {}
	for i = 1, NZAR do s.zar[i] = siatka(wk2[i % 3 + 1]:Clone(), "Zar" .. i) end
	for i = 1, 14 do s.tlo[i] = siatka(wk2[i % 3 + 1]:Clone(), "ZarTla" .. i) end
	for _, w in wk2 do w:Destroy() end
	s.noga = Wstega.nowa(o, 10, { { w = 3.6, k0 = K.czerw, k1 = K.karmin, a = 0.5, z = -0.3 }, { w = 1.8, k0 = K.zloto, k1 = K.pomar, a = 0.7 }, { w = 0.7, k0 = K.biel, k1 = K.krem, a = 1, z = 0.2, j = 1.3 } })
	s.blask = {}
	for i, c in { K.krem, K.pomar, K.czerw, K.krem, K.pomar, K.zloto, K.turk, K.turk, RGB(226, 255, 252) } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.blaskD = {}
	for i = 1, N9 do s.blaskD[i] = Smuga.nowa(o, K.pomar, K.pomar, -0.3, true, 1) end
	s.iskry = {}
	for i = 1, NISK do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.zloto, K.pomar, K.krem, K.czerw })[i % 4 + 1], 0.1, false, 1.4) end
	s.lampy = {}
	for i = 1, 3 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = if i == 3 then RGB(110, 236, 236) else RGB(255, 150, 70), false, 0, 14, a
		s.lampy[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	s.starcie = Starcie.nowe(dom, s.kot, s.bramkarz, KAM)
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function pelny(x, w, r, cf) -- bryła nieprzezroczysta: rośnie i maleje, nigdy nie blednie
	x.m.Transparency = if w then 0 else 1
	if w then x.m.Size, x.m.CFrame = x.b * r, cf end
end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function okruch(x, cf, dl, gr)
	if dl < 0.02 then
		x.m.Transparency = 1
		return
	end
	x.m.Transparency = 0.02
	x.m.Size, x.m.CFrame = V3(x.b.X * gr, x.b.Y * dl, x.b.Z * gr), cf
end
-- język ognia: fala biegnie od podstawy ku czubkowi
local function jezyk(j, A, kier, dl, szer, kr, faza, t, ku)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local u = kier:Cross(ku)
	u = if u.Magnitude > 0.05 then u.Unit else X
	local pkt = {}
	for q = 0, 8 do
		local s = q / 8
		pkt[q] = A + kier * (dl * s) + u * (dl * 0.17 * s ^ 0.9 * sin(5.0 * s - t * 9.5 + faza)) + Y * (dl * 0.12 * s * s)
	end
	j:pokaz(pkt, szer, function(s) return kr * (1 - s) ^ 0.7 * min(1, 0.35 + s * 5), (1 - s) ^ 0.6 * (0.75 + 0.45 * sin(pi * min(1, s * 1.6))) end)
end

function Atak:_lapaWody(jest, cf, sk, zg, rozst)
	pelny(self.wDlon, jest, sk, cf)
	for i, k in self.wPalce do
		local p = Woda.PALCE[i]
		pelny(k, jest, sk * p[4], if jest then cf * CF(p[1] * sk * rozst, p[2] * sk, 0.02 * sk) * CFrame.Angles(0, 0, rad(p[3] * rozst)) * CFrame.Angles(rad(zg), 0, 0) else cf)
	end
end
-- ognista łapa: środek dłoni w `cf`; `pod(i)` może zabrać poduszkę w inne miejsce (odcisk nad bramką)
function Atak:_lapaOgnia(cf, sk, cialo, rozst, pod)
	if widac(self.dlon, cialo) then self.dlon.m.Size, self.dlon.m.CFrame = self.dlon.b * sk, cf end
	for i, k in self.palce do
		local l = LAPKI[i]
		if widac(k, cialo) then
			k.m.Size = k.b * (sk * l[4])
			k.m.CFrame = cf * CF(V3(l[1] * rozst, l[2] * rozst, 0.03) * sk) * CFrame.Angles(0, 0, rad(l[3]))
		end
	end
	for i = 0, 4 do
		local k = if i == 0 then self.podu else self.opus[i]
		local l = if i == 0 then { 0, -0.17, 0, 1.12 } else LAPKI[i]
		local mr = if i == 0 then 1 else rozst
		local zl = cf * CF(V3(l[1] * mr, l[2] * mr, 0.27) * sk) * CFrame.Angles(0, 0, rad(l[3]))
		local kr, w, q = cialo, sk * l[4] * 0.80, zl
		if pod then kr, w, q = pod(i, l, zl) end
		if widac(k, kr) then k.m.Size, k.m.CFrame = k.b * w, q end
	end
end
-- ogień wokół ognistej łapy; `wiatr` to kierunek, w który go zwiewa
function Atak:_ogienLapy(cf, sk, m, wiatr, t, oko)
	local ku = (oko - cf.Position).Unit
	for i, j in self.jLap do
		if m < 0.01 then
			j:schowaj()
		else
			local a, b, c = los(i, 51), los(i, 52), los(i, 53)
			local f = mix(0.10, 1.32, (i - 0.5) / 26) * pi + 0.15 * a -- od czubków palców przez tył do nadgarstka
			local od = cf.RightVector * cos(f) + cf.UpVector * sin(f)
			local r = (0.95 + 0.12 * b) * sk * (0.80 + 0.20 * sin(f))
			jezyk(j, cf.Position + od * (r * 0.86) - ku * (0.10 * sk), (od * 0.45 + wiatr).Unit, m * sk * (0.55 + 0.75 * b), (0.62 + 0.5 * c) * sk / 4.7, 0.85 * m, a * 9 + i, t, ku)
		end
	end
end

-- Plansze: płonąca łapa strzelca napiera na łapę z wody.
function Atak:_naPlanszach(t, uk, kcf)
	local M, ks = uk.M, uk.ks
	local jest = t > Czas.WALKA - 0.42 and t < PEK
	local wj = 1 - udzial(Czas.WALKA - 0.42, Czas.WALKA, t) ^ 2 -- wpadają z obu stron i zderzają się na krawędzi
	local n = uk.walka * (0.010 * sin(t * 43) + 0.007 * sin(t * 71 + 1))
	local e = max(0, t - Czas.WALKA)
	local odb = 0.10 * exp(-7 * e) * sin(26 * e)
	local gl = 4.7 + 2.4 * wj ^ 0.6
	do
		local sk = 0.90 * ks
		local cf = CF(M(uk.eA - 0.36 * ks - 1.7 * wj - odb + n, 0.33 + n, gl)) * kcf.Rotation * CFrame.Angles(0, rad(40), 0) * CFrame.Angles(rad(4 + 5 * uk.zryw), 0, rad(-7 + 2 * sin(t * 5)))
		self:_lapaOgnia(cf, sk, if jest then 0.96 else 0, 1 - 0.10 * uk.zryw, nil)
		self:_ogienLapy(cf, sk, if jest then 1 else 0, kcf:VectorToWorldSpace(V3(-0.95, 0.45, 0)), t, kcf.Position)
	end
	do
		local sk = 0.98 * ks
		local cf = CF(M(uk.eB + 0.36 * ks + 1.7 * wj + odb + n, 0.33 - n, gl)) * kcf.Rotation * CFrame.Angles(0, rad(-40), 0) * CFrame.Angles(rad(4 + 5 * uk.zryw), 0, rad(7 + 2 * sin(t * 4.3 + 1))) * CF(0, -0.92 * sk, 0)
		self:_lapaWody(jest, cf, sk, 16 + 14 * uk.zryw + 4 * sin(t * 6), 1.0)
	end
end

---------------------------------------------------------------- jedna chwila
local POD_PLANSZA = { "krople", "bryly", "para", "kepki", "iskry", "blask", "blaskD", "jPil", "jWyb", "jOdc", "lzy", "tasmy", "ogony", "zar", "tlo", "luki", "chm", "fale" }
function Atak:_schowajBoisko()
	for _, n in POD_PLANSZA do
		for _, k in self[n] do
			if k.m then k.m.Transparency = 1 else k:schowaj() end
		end
	end
	for _, w in self.duchy do for _, k in w do k.m.Transparency = 1 end end
	for _, l in self.lampy do l.l.Brightness = 0 end
	self.noga:schowaj()
	self.fala:schowaj()
end
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or KAM
	L.kamera(kcf.Position)
	local uk = self.starcie:ustaw(t, kcf, TG)
	local zakryte = Starcie.zakryte(t)
	if zakryte ~= self.bylo then -- pod planszami boisko stoi; krople i błyski mogłyby wyjść przed nie
		self.bylo = zakryte
		if zakryte then self:_schowajBoisko() end
	end
	if zakryte then
		self:_naPlanszach(t, uk, kcf)
		local sila = max(0.25 * uk.zryw, 0.30 * exp(-6 * (t - Czas.ZD)))
		self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.10 + 0.16 * sila, 18 + 8 * sila, 1.8
		return
	end

	local prawo = kcf.RightVector
	local d1, d2, dk, dp = t - U1, t - TE, t - KON, t - PCHA
	local p = pilka(t, self.bramkarz)
	local x = droga(tau(t))
	local en = moc(t)
	local naKamere = CFrame.lookAlong(ZERO, -(kcf.Position - V3(0, 5, 0)).Unit) -- +Z patrzy w kamerę
	local function przod(b, q, r, k, bliz)
		local ku = kcf.Position - q
		local m = ku.Magnitude
		b:dysk(q + ku * (bliz / m), prawo, r * (m - bliz) / m, k)
	end
	local grzeje = en * (1 - gladko(U1, U1 + 0.15, t)) -- ogień w stojącej piłce
	local leci = gladko(U1, U1 + 0.08, t) * (1 - (if GOL then gladko(TE, TE + 0.25, t) else gladko(TE - 0.06, TE + 0.06, t)))
	local wcf, wzg, wsk = lapaCF(t)
	local jestFala = t > Czas.FALA and t < KONIEC_FALI
	local ros = gladko(Czas.FALA, 3.85, t) * (if GOL then 1 else 1 - gladko(PCHA + 0.12, KONIEC_FALI, t))
	local przyplyw = gladko(Czas.MOON, Czas.MOON + 0.70, t) * (1 - gladko(14.20, 15.20, t))

	-- 0. KOTKI, PIŁKA, BRAMKA, KSIĘŻYC
	self.kot:ustaw(t)
	self.bramkarz:ustaw(t)
	do
		self.pilka.m.Transparency = 0
		self.pilka.m.Size, self.pilka.m.CFrame = self.pilka.b * (2 * RP), CF(p) * CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		self.pilka.m.Color = Color3.new(1, 1, 1):Lerp(RGB(255, 206, 120), max(grzeje, leci) * 0.8)
		local gol = GOL and d2 >= 0
		self.bramka:ustaw(HIT, if gol then klucze(UGI, t, 2) else 0, if gol then 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)) else 0, d2 * 13)
		self.bramka:swiec(if gol then exp(-2.2 * d2) * (1 - gladko(1.5, 2.2, d2)) + 0.25 * gladko(PIEC - 0.1, PIEC, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t)) else 0)
		self.ksiezyc[1].m.Transparency = if przyplyw < 0.01 then 1 else 1 - 0.98 * przyplyw
		self.ksiezyc[2].m.Transparency = 1 - 0.28 * przyplyw
	end

	-- 1. DZIEWIĘĆ ŻYĆ i ich wstęgi
	for i = 1, N9 do
		local q, sk, wer = duch(i, t)
		local a, b = los(i, 11), los(i, 12)
		for w, tab in self.duchy do
			local k = tab[i]
			if widac(k, if w == wer and sk > 0.02 then 1 else 0) then
				local mokry = w == 3
				k.m.Size = k.b * (1.18 * sk * (1 + (if mokry then 0.03 else 0.05) * sin(TAU * t / D * 18 + i)))
				k.m.CFrame = CF(q) * naKamere * CFrame.Angles((if mokry then 0.16 else 0) + 0.12 * sin(TAU * t / D * 10 + i * 1.7), 0.42 * sin(TAU * t / D * 6 + i * 1.3) * (if wer == 2 then 0.35 else 1), (if mokry then 0.20 else 0.16) * sin(TAU * t / D * 11 + i * 2.3))
			end
		end
		przod(self.blaskD[i], q, 1.25 * sk, if wer == 3 then 0 else 0.40 * min(1, sk), -0.4)

		local t1, t2 = T1(i), if GOL then T2(i) else ZAP(i)
		local wLocie = t >= U1 and t < TE + 0.6
		local w, ta = self.ogony[i], self.tasmy[i]
		if wLocie then
			local kr = gladko(U1 + 0.02, U1 + 0.18, t) * (1 - (if GOL then gladko(TE + 0.02, TE + 0.55, t) else gladko(TE - 0.05, TE + 0.12, t)))
			if kr < 0.01 then
				ta:schowaj()
				w:schowaj()
			else
				local pkt = {}
				for q2 = 0, 16 do pkt[q2] = ogon(i, q2 / 16, t) end
				ta:pokaz(pkt, 0.62 + 0.30 * a, function(s)
					return kr * gladko(-0.03, 0.12, s) * (1 - s) ^ 0.45, sin(pi * min(1, 0.08 + 0.92 * s)) ^ 0.8 * (1 + 0.22 * sin(9 * s - t * 8 + i))
				end)
				w:pokaz(function(s) return ogon(i, s, t) end, function(s)
					s = math.clamp(s, 0, 1)
					return (1.55 + 0.6 * a) * sin(pi * min(1, 0.10 + 0.90 * s)) ^ 0.75, 0.50 * kr * gladko(-0.05, 0.08, s) * (1 - s) ^ 0.7
				end)
			end
		else
			ta:schowaj()
			local dlug, kr = 0, 0
			if t < U1 then
				dlug = 0.03 + 0.38 * (1 - gladko(t1 + WPAD - 0.10, t1 + WPAD + 0.16, t))
				kr = 0.85 * (1 - gladko(t1 + WPAD - 0.10, t1 + WPAD + 0.12, t))
			else
				dlug = 0.03 + 0.38 * gladko(t2, t2 + 0.6, t)
				kr = 0.85 * gladko(t2 + 0.06, t2 + 0.36, t)
			end
			if kr < 0.01 then
				w:schowaj()
			else
				local od = if t < U1 then -9 else t2
				w:pokaz(function(s) return (duch(i, max(od, t - 0.03 - dlug * s))) end, function(s)
					s = math.clamp(s, 0, 1)
					return 0.46 * (1 - 0.72 * s) * (0.5 + 0.5 * gladko(0, 0.2, s)), kr * gladko(0.04, 0.24, s) * (1 - s) ^ 0.6
				end)
			end
		end
	end

	-- 2. PIECZĘĆ Z ŁAPĄ pod piłką; każde życie zapala jeden odcisk na kręgu
	do
		local m = gladko(0.2, 1.0, t) * (1 - gladko(U1 + 0.02, U1 + 0.42, t))
		local roz = 2.75 * (0.6 + 0.4 * gladko(0.2, 1.2, t)) * (1 + 0.9 * wyjscie(udzial(U1, U1 + 0.42, t), 3))
		local puls = 0.82 + 0.18 * sin(t * 5)
		local c = CF(B0.X, 0.06, B0.Z + 0.7)
		if widac(self.pKrag, m * (0.70 + 0.30 * en)) then self.pKrag.m.Size, self.pKrag.m.CFrame = self.pKrag.b * roz, c * CFrame.Angles(0, t * 0.5, 0) end
		for i = 0, 4 do
			local k = self.pLapa[i]
			local ml = m * gladko(0.3 + 0.12 * i, 0.8 + 0.12 * i, t)
			if widac(k, ml * puls) then
				local w = if i == 0 then V3(0, 0, 0.18) else V3(LAPKI[i][1] * 0.86, 0, -LAPKI[i][2] * 0.86)
				k.m.Size = k.b * (roz * 0.62 * (if i == 0 then 1 else LAPKI[i][4]) * mix(0.6, 1, ml))
				k.m.CFrame = c * CF(w * roz * 0.62 + V3(0, 0.01 + 0.004 * i, 0)) * CFrame.Angles(0, if i == 0 then 0 else rad(LAPKI[i][3]), 0)
			end
		end
		for i, k in self.pZar do
			local zap = gladko(T1(i) + WPAD - 0.12, T1(i) + WPAD + 0.10, t)
			if widac(k, m * zap) then
				local f = i / N9 * TAU + t * 0.5
				k.m.Size = k.b * (roz * mix(0.9, 0.42, zap))
				k.m.CFrame = c * CF(cos(f) * roz * 0.885, 0.03, sin(f) * roz * 0.885) * CFrame.Angles(0, -f - pi / 2, 0)
			end
		end
	end

	-- 3. OGIEŃ PIŁKI
	do
		local n = if t > U1 then kierunek(x) else Y
		local moj = max(grzeje, leci)
		local stoi = 1 - gladko(U1 - 0.02, U1 + 0.12, t)
		for i, j in self.jPil do
			local a, b, c = los(i, 21), los(i, 22), los(i, 23)
			local f = i / 12 * TAU + a
			local ku = (kcf.Position - p).Unit
			local od = (prawo * cos(f) + Y * sin(f)) * 0.86 + ku * (0.5 * (c - 0.3))
			local kier = ((Y * 1.0 + od * 0.55) * stoi + (-n + od * 0.42) * (1 - stoi)).Unit
			jezyk(j, p + od * (RP * 0.72) - V3(0, 0.25 * stoi, 0), kier, moj * mix(2.2 + 1.7 * b, 2.3 + 2.0 * b, 1 - stoi) * (0.85 + 0.15 * sin(t * 8 + i * 2)), 0.52 + 0.26 * c, 0.95 * min(1, moj * 1.4), a * TAU + i, t, ku)
		end
	end

	-- 4. KOPNIĘCIE: ognisty sierp za nogą, płomienne łuki, okruchy żaru
	local nm = gladko(U1 - 0.24, U1 - 0.12, t) * (1 - gladko(U1 + 0.22, U1 + 0.60, t))
	if nm < 0.01 then
		self.noga:schowaj()
	else
		self.noga:pokaz(function(q) return self.kot:but(max(U1 - 0.26, min(t, U1 + 0.24) - 0.22 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.80 * (1 - 0.7 * q), nm * (1 - q) ^ 0.8
		end)
	end
	for i, k in self.luki do
		local y = (d1 - 0.07 * (i - 1)) / (0.62 + 0.10 * i)
		if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.25) * 0.95) then
			local h = wyjscie(y, 4)
			k.m.Size = k.b * (1.2 + (2.2 + 0.95 * i) * h)
			k.m.CFrame = wzdluz(B0 + V3(0, 0.8 + 0.25 * i, 0) + F * ((0.4 + 1.55 * i) * h), (F + V3(0, 0.12, 0)).Unit) * CFrame.Angles(0, -pi / 2 + 0.5 - 1.1 * h + 0.35 * i, 0)
		end
	end
	for i, k in self.chm do
		local st = (if i == 1 then U1 elseif GOL then TE else KON) + 0.01
		local y = udzial(st, st + 1.0, t)
		if widac(k, if y <= 0 then 0 else min(1, y * 26) * (1 - gladko(0.30, 1, y))) then
			k.m.Size = k.b * (0.8 + (if i == 1 then 5.5 elseif GOL then 8.0 else 6.0) * wyjscie(y, 3.4)) * V3(1, 0.85, 0.85)
			k.m.CFrame = CF((if i == 1 then B0 + F * (4.5 * wyjscie(y, 3)) elseif GOL then IMP else PK - X * (3 * wyjscie(y, 3))) + V3(0, 0.6 - 0.8 * y * y, 0)) * CFrame.Angles(0.3 * i, i + 0.6 * wyjscie(y, 2), 0)
		end
	end
	for i, k in self.zar do -- żar: przy kopnięciu do przodu, przy uderzeniu w lewo, po golu z siatki
		local a, b, c, e = los(i, 31), los(i, 32), los(i, 33), los(i, 34)
		local grupa = if i <= 10 then 1 else 2
		local dd = if grupa == 1 then d1 elseif GOL and t > PCHA - 1 then d2 else dk
		local y = dd / (0.9 + 0.9 * b)
		if y <= 0 or y >= 1 then
			okruch(k, CFrame.identity, 0, 0)
		else
			local z, f = c * 1.5 - 0.4, a * TAU
			local s = sqrt(max(0, 1 - z * z))
			local pchn = if grupa == 1 then F * 0.8 elseif GOL and t > PCHA - 1 then BRAMA.ZVector * 0.7 else V3(-1.3, 0.4, 0.5)
			local kier = (V3(cos(f) * s, z, sin(f) * s) + pchn).Unit
			local h = (1.6 + 5 * e + 6 * b) * (1 - exp(-3.6 * y))
			local dl = (0.45 + 1.1 * e * e) * min(1, y * 14) * (1 - gladko(0.45, 1, y))
			okruch(k, wzdluz((if grupa == 1 then B0 elseif GOL and t > PCHA - 1 then IMP else PK) + kier * (1.2 + h) - V3(0, 2.0 * y * y, 0), kier) * CFrame.Angles(2.2 * y * a, 4 * y, 2 * y * c), dl, dl * 0.34)
		end
	end

	-- 5. FALA: gruby strumień zza bramki, na końcu łapa z piany
	if jestFala and ros > 0.01 then
		local P = falaPunkty(t)
		local wrze = if GOL then gladko(PEK - 0.1, PCHA, t) else 0
		local plask = if GOL then 0 else gladko(PCHA + 0.15, KONIEC_FALI, t)
		self.fala:pokaz(function(u) return falaTor(P, u) end, function(u)
			local r = mix(0.30, 1, ros) * (1 + 0.10 * wrze * (1 + 0.6 * sin(t * 37 + u * 14)))
			return mix(5.0, 2.35, gladko(0, 0.92, u)) * r * (1 + 0.25 * plask) * min(1, ros * 5), mix(2.4, 1.15, gladko(0, 1, u)) * r * (1 - 0.6 * plask) * min(1, ros * 5)
		end, BRAMA.XVector, t)
	else
		self.fala:schowaj()
	end
	self:_lapaWody(jestFala and wsk > 0.14, wcf, wsk, wzg, 1 + 0.10 * gladko(3.7, 4.0, t) * (1 - gladko(4.6, KON, t)))
	for i, k in self.kepki do -- piana: dziewięć kęp u stóp fali, reszta płynie po niej w górę
		local a, b = los(i, 41), los(i, 42)
		if not jestFala or ros < 0.02 then
			k.m.Transparency = 1
		elseif i <= 9 then
			local f = mix(-0.15, 1.15, (i - 1) / 8) * pi
			local r = (0.95 + 0.55 * a) * ros * (1 + 0.12 * sin(t * 7 + i * 2))
			pelny(k, r > 0.03, r, CF(BRAMA * V3(3.4 + cos(f) * 5.0 * mix(0.4, 1, ros), 0.30 * r, -7.6 + sin(f) * 2.4 * mix(0.4, 1, ros))) * CFrame.Angles(0, i, 0.2 * sin(t * 5 + i)))
		else
			local u = ((i - 9) / (NKEP - 9) + 0.55 * t) % 1
			local r = (0.34 + 0.42 * b) * sin(pi * math.clamp(u * 1.05, 0, 1)) ^ 0.6 * gladko(3.1, 3.7, t) * (if GOL then 1 else 1 - gladko(PCHA, PCHA + 0.4, t))
			if r > 0.03 then
				pelny(k, true, r, CF(self.fala:punkt(u * 0.92 + 0.02, (0.02 + 0.96 * ((i * 5) % 11) / 10) * pi, -0.10)) * CFrame.Angles(a * 6, t * 2 + i, b * 6))
			else
				k.m.Transparency = 1
			end
		end
	end

	-- 6. WODA NA DACHU: tafla, kręgi, wielkie krople, mała fala, wiadro
	do
		local r = 13.5 * wyjscie(udzial(Czas.MOON, 4.4, t), 2.4) * (1 - gladko(14.20, 15.45, t) ^ 1.3)
		if widac(self.tafla, if r < 0.1 then 0 else 0.62) then
			self.tafla.m.Size, self.tafla.m.CFrame = self.tafla.b * r * V3(1.15, 1, 0.80), CF((BRAMA * V3(-1.5, 0, 2.5)) * V3(1, 0, 1) + V3(0, 0.035, 0)) * CFrame.Angles(0, 0.10 * sin(t * 1.3), 0)
		end
		local kr2 = if GOL then { WIADRO, WIADRO + 0.14, GLOWA, 5.5 } else { 11.40, 12.34, STOI * V3(-1.7, 0, 2), 5.0 }
		for i, d in {
			{ KL, GDZIE, 6.5, 1.1 }, { KL + 0.16, GDZIE, 9.0, 1.3 }, { Czas.MOON + 0.35, GDZIE, 11.0, 1.6 }, { Czas.MOON + 0.80, GDZIE, 12.0, 1.7 }, { KON, PK, 9.0, 1.1 }, { KON + 0.12, PK, 6.0, 1.0 },
			{ PCHA, PK, if GOL then 12.0 else 9.5, 1.3 }, { kr2[1], if GOL then kr2[3] else STOI * V3(1.4, 0, 2), kr2[4], 1.0 }, { kr2[2], kr2[3], kr2[4] * 0.7, 1.0 },
		} do
			local k = self.kregi[i]
			local y = (t - d[1]) / d[4]
			if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 10) * (1 - gladko(0.35, 1, y)) * 0.95) then
				k.m.Size = k.b * (d[3] * (0.08 + 0.92 * wyjscie(y, 2.6))) * V3(1, 1, 0.82)
				k.m.CFrame = CF(d[2] * V3(1, 0, 1) + V3(0, 0.055 + 0.004 * i, 0)) * CFrame.Angles(0, i + 0.4 * t, 0)
			end
		end
	end
	for i, k in self.bryly do
		local q, r, wyd = bryla(i, t)
		if q and r > 0.015 then
			k.m.Transparency = 0
			k.m.Size, k.m.CFrame = k.b * r * V3(1 / sqrt(wyd), wyd, 1 / sqrt(wyd)), CF(q)
		else
			k.m.Transparency = 1
		end
	end
	do -- mała fala: niesie bramkarza po obronie albo piłkę po golu
		local k = self.grzbiet
		if GOL then
			local y = udzial(NIES0 - 0.15, NIES1 + 0.35, t)
			local h = sin(pi * y) ^ 0.6 * (if y > 0 and y < 1 then 1 else 0)
			pelny(k, h > 0.03, 1, CF())
			if h > 0.03 then
				local st = (V3(B0.X, 0, B0.Z) - (BRAMA * V3(-0.6, 0, -1)) * V3(1, 0, 1)).Unit
				k.m.Size = V3(k.b.X * 2.6, k.b.Y * 1.35 * h, k.b.Z * 1.8)
				k.m.CFrame = CFrame.lookAlong(V3(p.X, 0.02, p.Z) - st * 0.55, -st)
			end
		else
			local h = klucze(SURF, t, 3)
			pelny(k, h > 0.03, 1, CF())
			if h > 0.03 then
				k.m.Size = V3(k.b.X * 3.1, k.b.Y * (h + 0.10), k.b.Z * mix(3.4, 2.5, min(1, h)))
				k.m.CFrame = CFrame.lookAlong(STOI * V3(klucze(SURF, t, 2) - 0.45, 0.02, 1.9), BRAMA.XVector) -- grzywa patrzy w lewo, tam płynie bramkarz
			end
		end
	end
	if GOL then
		local w0 = WIADRO - 0.42
		local y = udzial(w0, WIADRO, t)
		pelny(self.wiadro, y > 0 and y < 1, 1, CF())
		if y > 0 and y < 1 then
			local r = 0.95 * sprezyscie(min(1, y * 2.6))
			local wyd = 1 + 0.55 * y * y
			self.wiadro.m.Size = self.wiadro.b * r * V3(1 / sqrt(wyd), wyd, 1 / sqrt(wyd))
			self.wiadro.m.CFrame = CF(GLOWA + V3(0, 0.5 + 8.6 * (1 - y ^ 2.1), 0.1))
		end
		local kap = gladko(WIADRO - 0.02, WIADRO + 0.05, t) * (1 - gladko(OTRZ + 0.05, OTRZ + 0.35, t))
		pelny(self.czapka, kap > 0.03, 1, CF())
		if kap > 0.03 then
			local d = max(0, t - WIADRO)
			local sk = Kot.SKALA
			self.czapka.m.Size = self.czapka.b * sk * V3(kap ^ 0.3, (0.75 + 0.35 * gladko(0, 0.6, d) + 0.25 * exp(-8 * d) * sin(24 * d)) * kap, kap ^ 0.3)
			self.czapka.m.CFrame = self.bramkarz.glowaCF * CF(0, 1.56 * sk, 0.06 * sk)
		end
	end
	do
		local r = if GOL then 2.6 * wyjscie(udzial(WIADRO, WIADRO + 0.5, t), 3) * (1 - gladko(14.35, 15.1, t)) else 0
		if widac(self.kaluza, if r < 0.05 then 0 else 0.95) then self.kaluza.m.Size, self.kaluza.m.CFrame = self.kaluza.b * r * V3(1.1, 1, 0.82), CF(GLOWA.X - 0.2, 0.10, GLOWA.Z + 0.6) end
	end

	-- 7. UDERZENIA: ogień w lewo, strugi wody, para
	do
		local gol = GOL and t > PCHA - 1
		local cel, dd = if gol then IMP else PK, if gol then d2 else dk
		local ku = (kcf.Position - cel).Unit
		for i, j in self.jWyb do
			local a, b = los(i, 71), los(i, 72)
			local m = if dd <= 0 then 0 else min(1, dd * 16) * (1 - gladko(0.18 + 0.25 * a, 0.75 + 0.35 * b, dd))
			local f = (i + 0.7 * a) / 20 * TAU
			local kier = if gol then (prawo * cos(f) + Y * sin(f) + ku * 0.2).Unit else (prawo * (-0.75 + 0.62 * cos(f)) + Y * (0.95 * sin(f)) + ku * 0.35).Unit
			jezyk(j, cel + kier * (1.2 + (if gol then 5.5 else 3.6) * wyjscie(udzial(0, 0.8, dd), 3)), kier, (2.2 + 3.4 * b) * m ^ 0.5, 0.75 + 0.4 * a, m, a * 9, t, ku)
		end
		for i, k in self.fale do -- 1–2 przodem do kamery, 3–4 na torze lotu
			local naTorze = i > 2
			local t0 = if naTorze then U1 + 0.10 + 0.16 * (i - 3) elseif gol then TE + 0.12 * (i - 1) else KON + 0.10 * (i - 1)
			local y = (t - t0) / (if naTorze then 0.8 else 0.9)
			if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.22) * 0.8) then
				local h = wyjscie(y, 3.4)
				if naTorze then
					local x0 = droga(t0)
					k.m.Size = k.b * (0.9 + (2.2 + 0.5 * (i - 3)) * h)
					k.m.CFrame = wzdluz(tor(x0) + kierunek(x0) * (1.2 * h), kierunek(x0))
				else
					k.m.Size = k.b * (1 + ((if gol then 9.5 else 7.0) - 2.2 * i) * h)
					k.m.CFrame = wzdluz(cel, (ku + V3(0.18 * i, 0.1, 0)).Unit)
				end
			end
		end
		-- korona rozbryzgu: grube łzy wody wylatują promieniście i opadają łukiem
		local wC, wD, wS, wZ -- środek, czas, wielkość, życie
		if GOL and t > WIADRO - 0.2 then
			wC, wD, wS, wZ = GLOWA + Y * 0.2, t - WIADRO, 1.25, 0.62
		elseif t > PCHA - 1 then
			wC, wD, wS, wZ = BRAMA * V3(0.2, 5.6, 3.0), if GOL then dp + 0.03 else -1, 3.4, 1.05
		else
			wC, wD, wS, wZ = PK - BRAMA.ZVector * 0.2, dk, 2.0, 0.80
		end
		local praw = t < PCHA - 1 -- przy pierwszym uderzeniu woda leci w prawo, ogień w lewo
		local ku2 = (kcf.Position - wC).Unit
		for i, k in self.lzy do
			local a, b, c, e = los(i, 81), los(i, 82), los(i, 83), los(i, 84)
			local cz = wD - 0.05 * a
			local zy = (0.75 + 0.45 * b) * wZ
			local y = cz / zy
			if y <= 0 or y >= 1 then
				k.m.Transparency = 1
				continue
			end
			local f = (if praw then mix(-0.35, 1.75, (i - 0.5) / NJ) else mix(-0.25, pi + 0.25, (i - 0.5) / NJ)) + 0.5 * (a - 0.5)
			local kier = (prawo * (cos(f) * 1.2) + Y * (sin(f) * 0.95 + 0.15) + ku2 * (0.9 * (c - 0.15))).Unit
			local v0, op = wS * (2.6 + 2.8 * e), 2.6
			local h = (1 - exp(-op * cz)) / op
			local q = wC + kier * (0.25 * wS + v0 * h) - Y * (5.5 * cz * cz)
			local v = kier * (v0 * exp(-op * cz)) - Y * (11 * cz)
			local st = v.Unit
			local dol = -Y - st * -Y:Dot(st)
			dol = if dol.Magnitude > 0.15 then dol.Unit else st:Cross(ku2).Unit
			local gr = wS * (0.42 + 0.50 * b * b) * min(1, y * 9) * (1 - gladko(0.62, 1, y))
			local dl = gr * (0.85 + 0.075 * min(12, v.Magnitude))
			k.m.Transparency = 0
			k.m.Size, k.m.CFrame = V3(k.b.X * gr, k.b.Y * dl, k.b.Z * gr), CFrame.fromMatrix(q, st:Cross(dol), st, dol)
		end
	end
	for i, k in self.para do
		local d = PARA[i]
		local y = (t - d[1]) / d[5]
		local r = if y <= 0 or y >= 1 then 0 else d[4] * wyjscie(min(1, y * 2.6), 2.6) * (1 - gladko(0.42, 1, y))
		pelny(k, r > 0.03, r, CF(d[2] + d[3] * (0.62 * wyjscie(math.clamp(y, 0, 1), 2.4)) + Y * (1.1 * y * y)) * CFrame.Angles(0.4 * i, 1.3 * i + 0.9 * y, 0.5 * y))
	end

	-- 8. PO GOLU: ognista łapa prześwieca przez wodę, wbija piłkę i zostaje jako odcisk nad bramką
	if GOL then
		local jest = t > PEK - 0.1
		local ps = wcf * CF(0, 0.80 * wsk, 0.58 * wsk)
		local lot = udzial(PCHA, TE, t) ^ 1.25
		local bx = CFrame.fromMatrix(ZERO, Y:Cross((KAM.Position - IMP).Unit).Unit, Y)
		if not PSB then
			local c0, _, s0 = lapaCF(PCHA)
			PSB = c0 * CF(0, 0.80 * s0, 0.58 * s0)
		end
		local fcf = if t < PCHA then ps else PSB:Lerp(CF(IMP - F * 0.9) * bx, gladko(0, 1, lot))
		local spala = gladko(TE + 0.25, TE + 0.95, t)
		local cialo = (if t < PCHA then 0.72 * gladko(PEK - 0.05, PCHA - 0.05, t) * (0.85 + 0.15 * sin(t * 39)) else 0.94) * (1 - gladko(TE + 0.32, TE + 0.95, t))
		local sk = LS * mix(0.80, 1.04, gladko(PCHA, TE, t)) * (1 + 0.28 * spala) * (1 + (if d2 > 0 then 0.12 * exp(-7 * d2) * sin(26 * d2) else 0))
		local odcf = ODC_CF * CFrame.Angles(0, 0, 0.05 * sin(t * 2.2)) + V3(0, 0.25 * sin(t * 1.7), 0)
		local zapal = if t > PIEC then exp(-5 * (t - PIEC)) else 0
		self:_lapaOgnia(fcf, sk, if jest then cialo else 0, mix(0.9, 1.05, gladko(PEK, PCHA, t)), function(i, l, zl)
			local a = los(i + 1, 41)
			local w = gladko(TE + 0.36 + 0.05 * i, PIEC - 0.16 + 0.04 * i, t)
			local g = gladko(ZNIKA + 0.05 * i, ZNIKA + 0.55 + 0.05 * i, t)
			local kr = if not jest then 0 elseif t < PCHA then min(1, 1.3 * cialo) else 1 - g
			local zo = odcf * CF(V3(l[1], l[2], 0) * ODC_SK) * CFrame.Angles(0, 0, rad(l[3]) + 0.05 * sin(t * 3 + a * 9))
			return kr, mix(LS, ODC_SK, w) * l[4] * mix(0.80, 1.08, w) * (1 + 0.06 * sin(t * 6 + a * 9) * w + 0.22 * zapal) * (1 - 0.55 * g), zl:Lerp(zo, w) + V3(0, 0.8, 1.2) * sin(pi * w)
		end)
		self:_ogienLapy(fcf, sk, if jest then gladko(PCHA - 0.1, PCHA + 0.1, t) * (1 - gladko(TE + 0.25, TE + 0.8, t)) else 0, (Y * 0.3 - F * 0.9), t, kcf.Position)
		local ku = (kcf.Position - odcf.Position).Unit
		for i, j in self.jOdc do
			local a, b, c = los(i, 61), los(i, 62), los(i, 63)
			local m = gladko(PIEC - 0.10 + 0.12 * a, PIEC + 0.12 + 0.2 * a, t) * (1 - gladko(ZNIKA - 0.2 + 0.4 * b, ZNIKA + 0.35 + 0.35 * b, t))
			local f = i / 20 * TAU + 0.3 * a
			local od = odcf.RightVector * (cos(f) * 1.02) + odcf.UpVector * (sin(f) * 0.98 + 0.12)
			jezyk(j, odcf.Position + od * (ODC_SK * 0.92) - ku * 0.6, (od * 0.5 + Y * 0.9).Unit, m * (2.0 + 2.2 * b) * (1 + 0.5 * zapal), 0.46 + 0.28 * c, 0.92 * m, a * 9 + i, t, ku)
		end
	else
		self:_lapaOgnia(CF(), 1, 0, 1, nil)
		for _, j in self.jLap do j:schowaj() end
	end

	-- 9. KROPLE
	for i, k in self.krople do
		local q, w, okragla = kropla(i, t)
		if not q or w < 0.02 then
			k.m.Transparency = 1
		else
			k.m.Transparency = 0
			if okragla then
				k.m.Size, k.m.CFrame = k.b * w, CF(q)
			else
				local wst = kropla(i, t - 0.012)
				local q2 = wst or kropla(i, t + 0.012)
				local v = if not q2 then Y elseif wst then q - q2 else q2 - q
				local pr = v.Magnitude / 0.012
				k.m.Size = V3(k.b.X * w, k.b.Y * w * (1 + 0.040 * min(20, pr)), k.b.Z * w)
				k.m.CFrame = wzdluz(q, if pr > 0.1 then -v.Unit else Y) -- czubek ciągnie się z tyłu
			end
		end
	end

	-- 10. ŁUNY NA POSADZCE, ŻAR W POWIETRZU, ISKRY
	do
		local krazy = 1 - gladko(1.9, 2.9, t) + (if GOL then gladko(14.0, 15.2, t) else gladko(15.0, 15.7, t))
		local kx = O + F * Kot.przod(t)
		local plon = if GOL then max(if d2 < 0 then 0 else exp(-1.8 * d2), 0.7 * gladko(PIEC - 0.1, PIEC, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t))) else 0
		for i, d in {
			{ V3(p.X, 0.044, p.Z + 0.6), 4.2 + 2.0 * leci, 0.75 * max(grzeje, 0.8 * leci) }, { V3(IMP.X, 0.046, IMP.Z + 1.0), 11, 0.8 * plon }, { V3(kx.X, 0.048, kx.Z + 0.8), 6.0, 0.36 * krazy },
		} do
			local k = self.plamy[i]
			if widac(k, d[3]) then k.m.Size, k.m.CFrame = V3(k.b.X, k.b.Y, k.b.Z * 1.25) * d[2], CF(d[1]) end
		end
		local m = V3(wcf.X, 0.050, wcf.Z):Lerp((BRAMA * V3(2, 0.050, -4)), 0.4)
		if widac(self.plamaW, 0.85 * ros * (if jestFala then 1 else 0)) then self.plamaW.m.Size, self.plamaW.m.CFrame = self.plamaW.b * 13 * V3(1.1, 1, 0.8), CF(m) end
	end
	for i, k in self.tlo do -- kilka iskier żaru zawsze unosi się nad boiskiem
		local a, b, c = los(i, 91), los(i, 92), los(i, 93)
		local y = (t / D * (2 + i % 2) + a) % 1
		local dl = (0.16 + 0.20 * c) * sin(pi * y) ^ 0.6
		okruch(k, CF((b - 0.5) * 32 + 1.6 * sin(TAU * y + a * 9), 0.6 + 9 * los(i, 94) + 3.4 * y, 2 - 13 * c) * CFrame.Angles(TAU * y * 2 + a, a * 6, TAU * y), dl, dl * 0.42)
	end
	local function iskra(i, tt)
		local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
		if i <= 20 then -- ładowanie: spiralą do piłki
			local y = (tt - 1.7 - 0.9 * a) / (0.38 + 0.18 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU + 2.6 * y * y
			local r = (3.2 + 2.0 * e) * (1 - y ^ 1.6) + 0.6
			return V3(B0.X, B0.Y, B0.Z) + V3(cos(f) * r, 0.2 + abs(sin(f)) * r * 0.8, (b - 0.5) * r), sin(pi * y), 0.17
		elseif i <= 40 then -- kopnięcie: stożek do przodu
			local y = (tt - U1 - 0.04 * a) / (0.4 + 0.5 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU
			local h = (5 + 9 * e) * (1 - exp(-3.4 * y))
			return B0 + (F * (0.75 + 0.4 * a) + (R * cos(f) + V3(0, abs(sin(f)), 0)) * (0.25 + 0.95 * b)).Unit * h, (1 - y) ^ 1.2 * min(1, y * 14), 0.24
		elseif i <= 60 then -- sypią się z komety
			local t0 = U1 + 0.1 + (KON - U1 - 0.15) * (i - 40.5) / 20
			local y = (tt - t0) / (0.6 + 0.7 * b)
			if y <= 0 or y >= 1 then return nil end
			local x0 = droga(t0)
			local n = kierunek(x0)
			local bok = n:Cross(Y).Unit
			local f = c * TAU
			return tor(x0) + (bok * cos(f) + Y * sin(f)) * (0.7 + 2.4 * e * wyjscie(y, 2)) + n * (3.4 * wyjscie(y, 2)) - V3(0, 2.2 * y * y, 0), (1 - y) * min(1, y * 10), 0.20
		end
		-- uderzenie w łapę: w lewo; po golu z siatki
		local gol = GOL and tt > PCHA - 1
		local y = (tt - (if gol then TE else KON) - 0.06 * a) / (0.6 + 0.8 * b)
		if y <= 0 or y >= 1 then return nil end
		local f = c * TAU
		local h = (5 + 8 * los(i, 105)) * (1 - exp(-3.2 * y))
		return (if gol then IMP else PK) + (V3(cos(f), sin(f) * 0.9 + 0.2, (e - 0.2) * 0.9) + (if gol then ZERO else V3(-1.1, 0.2, 0.3))).Unit * h - V3(0, 2.4 * y * y, 0), (1 - y) ^ 1.2 * min(1, y * 14), 0.28
	end
	for i, b in self.iskry do
		local q, kr, w = iskra(i, t)
		local q2 = if q then iskra(i, t - 0.035) else nil
		if q and q2 then b:pokaz(q2, q, w * 0.3, w, 0, kr) else b:schowaj() end
	end

	-- 11. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local function blysk(d, szybko) return if d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
	local wyb1, wybK, wybP, klasn = blysk(d1, 10), blysk(dk, 6), blysk(dp, 7), blysk(t - KL, 7)
	local wybG = if GOL then blysk(d2, 6) else 0
	local wybL = blysk(t - LAP, 6)
	local pcha = gladko(KON, KON + 0.1, t) * (1 - gladko(PCHA - 0.05, PCHA + 0.05, t))
	przod(Q[1], p, 1.9 + 0.12 * sin(t * 13), 0.62 * max(grzeje, leci), -0.9)
	przod(Q[2], p, 3.6 + 0.2 * sin(t * 9), 0.40 * max(grzeje, leci), -1.0)
	przod(Q[3], B0 + F * 0.5, 1.0 + 2.4 * wyb1, if d1 > -0.05 and d1 < 0.7 then 0.85 * wyb1 else 0, 1.2)
	przod(Q[4], PK, 1.8 + 3.4 * wybK + 0.3 * sin(t * 31) * pcha, max(if dk > -0.05 then 0.95 * wybK else 0, 0.60 * pcha), 1.4)
	przod(Q[5], IMP, 2.0 + 4.0 * wybG, if GOL and d2 > -0.05 and d2 < 1 then 0.9 * wybG else 0, 1.6)
	przod(Q[6], ODC, 6.5, if GOL then 0.42 * gladko(PIEC - 0.1, PIEC + 0.05, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t)) + 0.4 * (if t > PIEC then exp(-5 * (t - PIEC)) else 0) else 0, -1.2)
	przod(Q[7], GDZIE + V3(0, 3.1, 0) + BRAMA.ZVector * 1.2, 1.2 + 2.4 * klasn, if t > KL - 0.05 and t < KL + 1 then 0.95 * klasn else 0, 0.6)
	przod(Q[8], if GOL then BRAMA * V3(-0.6, 5.0, 4.0) else PK, 2.4 + 5.0 * wybP, if dp > -0.05 and dp < 1 then 0.85 * wybP else 0, 1.6)
	przod(Q[9], rece[1] or PK, 1.0 + 2.8 * wybL, if not GOL and t > LAP - 0.05 and t < LAP + 1 then 0.95 * wybL else 0, 1.3)
	self.lampy[1].a.CFrame, self.lampy[1].l.Brightness = CF(p + V3(0, 0.3, 1.8)), 1.1 * max(grzeje, leci)
	self.lampy[2].a.CFrame, self.lampy[2].l.Brightness = CF(ODC + V3(0, -2, 3)), if GOL then 1.0 * gladko(PIEC - 0.1, PIEC, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t)) + 1.4 * (if d2 > -0.05 then wybG else 0) else 0
	self.lampy[3].a.CFrame = CF(GDZIE + V3(0, 3.4, 0) + BRAMA.ZVector * 3)
	self.lampy[3].l.Brightness = 0.7 * ros * (if jestFala then 1 else 0) + (if t > KL - 0.05 then 0.9 * klasn else 0) + (if not GOL and t > LAP - 0.05 then wybL else 0)
	local sila = max(if d1 > -0.05 then wyb1 else 0, 0.35 * leci, if dk > -0.05 then wybK else 0, if t > KL - 0.05 then 0.5 * klasn else 0, if dp > -0.05 then 0.8 * wybP else 0, if GOL and d2 > -0.05 then wybG else 0)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.12 + 0.18 * sila, 20 + 9 * sila, 1.7
end

-- Kamera stoi; odjeżdża, gdy rośnie fala, drga przy uderzeniach, a na rozstrzygnięcie łagodnie dojeżdża do bramki. Działa tylko w Play.
local WSTRZASY = if GOL
	then { { U1, 0.16 }, { KON, 0.36 }, { PCHA, 0.36 }, { TE, 0.30 }, { PIEC, 0.10 }, { WIADRO, 0.12 } }
	else { { U1, 0.16 }, { KON, 0.36 }, { PCHA, 0.34 }, { LAP, 0.12 } }
local function drgania(t)
	local x, y = 0, 0
	for _, d in WSTRZASY do
		local e = t - d[1]
		if e > 0 and e < 1.2 then
			x += d[2] * exp(-7 * e) * sin(38 * e)
			y += d[2] * exp(-6 * e) * sin(46 * e + 0.6) - d[2] * exp(-6 * e) * sin(0.6) * (1 - min(1, e * 20))
		end
	end
	return x, y
end
function Atak:pylDo(_, t)
	if not game:GetService("RunService"):IsRunning() then return end
	t %= D
	local x, y = drgania(t)
	workspace.CurrentCamera.CFrame = Atak.ujecie(t) * CF(x, y, 0) * CFrame.Angles(0, 0, 0.012 * x)
end
function Atak.ujecie(t)
	local dj = gladko(PEK - 1.2, PEK, t) * (1 - gladko(13.6, 15.0, t))
	local fal = gladko(2.75, 3.85, t) * (1 - gladko(PEK - 1.2, PEK, t)) -- miejsce na falę
	local fal2 = gladko(PEK - 1.2, PEK, t) * (1 - gladko(PCHA + 0.15, PCHA + 1.0, t)) * 0.75
	local zb = if GOL then 0.42 * gladko(12.25, 12.8, t) * (1 - gladko(13.45, 14.2, t)) else gladko(11.10, 11.72, t) * (1 - gladko(12.45, 13.45, t))
	local f = fal + fal2
	-- na węższym ekranie (16:9, tablet) kamera cofa się, żeby duchy przy strzelcu i bramka mieściły się w kadrze
	local vp = workspace.CurrentCamera.ViewportSize
	local tyl = 13.5 * math.clamp(2.16 / (Starcie.ASP or vp.X / max(1, vp.Y)) - 1, 0, 0.8)
	return CFrame.lookAt(Atak.KAMERA[1] + V3(2.0, 0.2, -3.2) * dj + V3(-0.6, 1.0, 4.0) * f + (if GOL then V3(1.5, 0.4, -3.4) else V3(3.4, -0.5, -5.6)) * zb, Atak.KAMERA[2] + V3(2.4, 0.1, 0) * dj + V3(0.5, 2.0, 0) * f + (if GOL then V3(1.1, 1.15, 0) else V3(3.0, -0.2, 0)) * zb) * CF(0, 0, tyl)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
