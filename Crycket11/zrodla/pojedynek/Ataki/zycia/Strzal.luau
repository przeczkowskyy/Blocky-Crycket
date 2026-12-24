--!native
--!optimize 2
-- STRZAŁ „NINE LIVES”: dziewięć ognistych duchów wpada w piłkę, kometa z dziewięcioma ogonami, płonąca łapa na planszy.
-- Po golu łapa wbija piłkę do siatki i zostaje jako odcisk nad bramką, po obronie ogień gaśnie i wyskakują obrażone duchy.
-- Umowa jest w Crycket11/KONTRAKT.md. Z obrony strzał bierze tylko lapy(t) i znacznik WODA (woda: duchy mokną, a piłkę po golu niesie fala).
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local Kot = require(script.Parent.Kot)
local Zycia = require(script.Parent.SiatkiZyc)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local X, Y, Z, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.zero
local M = {}
M.__index = M
local GOL, D, U1, KON, PEK, WRACA = Czas.GOL, Czas.D, Czas.U1, Czas.KON, Czas.PEK, Czas.WRACA
local TAU = 2 * pi
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili kometa siłuje się z obroną
local TE = if GOL then Czas.U2 else Czas.SM -- koniec komety: siatka albo zgaszona w obronie
local USZY = 4.28 -- duchy widzą, co stoi w bramce, i kładą uszy
local PIEC, ZNIKA = if GOL then 12.35 else 1e3, if GOL then 14.30 else 1e3 -- (gol) ognisty odcisk nad bramką i jego gaśnięcie
local N9 = 9
local LS = 4.4 -- wielkość ognistej łapy
local RP, B0, T, F, R, O, PK, HIT, BRAMA, KAM = U.RP, U.B0, U.T, U.F, U.R, U.O, U.PK, U.HIT, U.BRAMA, U.KAM
local IMP = if GOL then BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2) else PK
local ODC = BRAMA * V3(-1.2, 10.9, 2.0) -- odcisk łapy nad bramką
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	biel = RGB(255, 246, 214), krem = RGB(255, 226, 140), zloto = RGB(255, 184, 70), pomar = RGB(255, 116, 34), czerw = RGB(240, 54, 30), karmin = RGB(206, 24, 60), mag = RGB(196, 26, 84),
}
local Obr, WODA -- obrona, wczytana dopiero w `nowy`: kolejność wczytywania zostaje dowolna

---------------------------------------------------------------- tor komety: łuk w górę, zawahanie przed obroną, uderzenie w nią (PK) i dalej do siatki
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
-- czas lotu: podczas siłowania stoi, po golu biegnie dalej
local function tau(t) return if t <= PCHA then min(t, KON) else KON + min(t, TE) - PCHA end
local LOT = { { 2.75, -0.33 }, { U1, 0 }, { 3.45, 0.33 }, { 3.90, 0.62 }, { 4.26, 0.735 }, { 4.62, 0.758 }, { 4.83, 0.87 }, { KON, 1 }, { 5.2, 1.18 } }
local function droga(u) -- mocny start, zawahanie przy 4.3–4.55 (duchy kładą uszy), szarża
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
local NIES0, NIES1 = 13.85, WRACA -- piłka wraca z bramki pod nogi strzelca (po golu)
function M.pilka(t)
	local C = V3(B0.X, RP, B0.Z)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.1, 2.7, t)), B0.Z)
	elseif t <= KON then
		return tor(droga(t))
	elseif t <= PCHA then
		return PK + X * (0.05 * sin(t * 61)) + Y * (0.05 * sin(t * 53 + 1)) - BRAMA.ZVector * (0.10 * sin(t * 23))
	elseif not GOL then -- po WRACA: podskok u nóg strzelca
		return C + Y * (skoki(0, 4.2, 26, 0, t - WRACA, 0.40))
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
		return wSiatce(NIES0):Lerp(C, x * x * (3 - 2 * x)) + Y * (1.20 * sin(pi * min(1, x * 1.02)) ^ 0.7 + 0.10 * sin(x * 19) * sin(pi * x))
	end
	return C + Y * skoki(0, 2.4, 26, 0, t - NIES1, 0.40)
end
local OBR = if GOL
	then { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { TE, 70 }, { TE + 0.25, 72 }, { TE + 1.4, 70 }, { TE + 2.3, 22 * pi }, { NIES0, 22 * pi }, { NIES1 + 0.1, 16 * pi }, { D, 16 * pi } }
	else { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { Czas.LAP, 67 }, { Czas.RZUT, 67 }, { WRACA, 74.5 }, { 15.7, 24 * pi }, { D, 24 * pi } }
function M.obrot(t) return CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2) end
M.WSTRZASY = if GOL then { { U1, 0.16 }, { KON, 0.36 }, { TE, 0.30 }, { PIEC, 0.10 } } else { { U1, 0.16 }, { KON, 0.36 } }

---------------------------------------------------------------- dziewięć żyć
local function T1(i) return 1.32 + 0.08 * i end -- rusza do piłki
local WPAD = 0.86 -- tyle leci
local function T2(i) return if GOL then 13.12 + 0.075 * i else 13.42 + 0.06 * i end -- wraca do strzelca (z odcisku albo spod księżyca)
local function ZAP(i) return 14.90 + 0.075 * i end -- zgaszony duch znów staje w ogniu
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
local function obrazony(i, t) -- obrażone duchy odpływają w lewo i w górę, kiwając się
	local a, b = los(i, 201), los(i, 202)
	local q = (i - 0.5) / N9
	local wol = t - PCHA
	return V3(mix(5.2, -7.6, q) - 0.42 * wol, 3.0 + 3.3 * ((i * 4) % N9) / N9 + 0.7 * b + 0.26 * wol + 0.28 * sin(1.9 * t + i * 1.7), 0.4 - 2.2 * a)
end
-- gdy piłki nie niesie woda, z bramki do strzelca przenoszą ją dwa duchy, po jednym z każdej strony
local NOSI = { [1] = -1, [2] = 1 }
local function niesie(i, t) return M.pilka(t) + (R * 0.2 + X) * (1.22 * NOSI[i]) + V3(0, 0.62 + 0.10 * sin(t * 15 + 2 * i), 0.35) end
-- położenie, wielkość, wersja (1 ognisty, 2 uszy po sobie, 3 zgaszony)
local function duch(i, t)
	t %= D
	local a = T1(i)
	if t < a then return orbita(i, t), 1, 1 end
	if t < U1 + 0.10 then
		local x = udzial(a, a + WPAD, t)
		local u = x ^ 1.35
		local f = i / N9 * TAU * 2 + 5.4 * u
		local r = 2.5 * (1 - u) ^ 0.75
		local sp = M.pilka(t) + V3(cos(f) * r, 6.4 * (1 - u) ^ 1.25, sin(f) * r)
		return orbita(i, t):Lerp(sp, gladko(a, a + 0.48, t)), mix(1, 0.62, gladko(a, a + WPAD, t)) * (1 - gladko(a + WPAD - 0.16, a + WPAD, t)), 1
	end
	local z = USZY + 0.018 * ((i * 4) % N9) -- każdy zauważa obronę o ułamek później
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
			q = q:Lerp(M.pilka(t) + V3(cos(f) * r * 1.15 - 0.5, sin(f) * r * 0.86, 0.6), stop)
		end
		return q + Y * (0.55 * strach * sin(min(pi, (t - z) * 16))), 0.98 * sprezyscie(udzial(wyl, wyl + 0.34, t)) * (1 - 0.35 * strach) * (1 + 0.55 * stop) * koniec, if t < z then 1 else 2
	end
	local b = T2(i)
	if GOL then
		local zr = ODC_CF * (miejsceOdcisku(i) * ODC_SK)
		if t < b then return zr, 0, 1 end
		if NOSI[i] and not WODA then
			local w, w2 = gladko(b, NIES0 - 0.04, t), gladko(NIES1 + 0.04, 15.85, t)
			return zr:Lerp(niesie(i, t), w):Lerp(orbita(i, t), w2) + V3(0, 0, 2.2) * sin(pi * w) + Y * (0.9 * sin(pi * w2)), sprezyscie(udzial(b, b + 0.45, t)), 1
		end
		local w = gladko(b, b + 1.25, t)
		return zr:Lerp(orbita(i, t), w) + V3(0, 1.9 * sin(pi * w), 3.0 * sin(pi * w)), sprezyscie(udzial(b, b + 0.45, t)), 1
	end
	local wy = PCHA + 0.10 + 0.05 * ((i * 4) % N9) -- wyskakuje z obrony
	if t < wy then return PK, 0, 3 end
	local p = PK:Lerp(obrazony(i, t), wyjscie(udzial(wy, wy + 1.15, t), 3)) + Y * (0.9 * sin(pi * udzial(wy, wy + 0.8, t)))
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

---------------------------------------------------------------- dym: przy zgaszeniu komety (nie w wodzie, tam jest para obrony) i po kłębku za każdym zgaszonym duchem
local DYM = {}
if not GOL then
	for i = 1, N9 do
		local wy = PCHA + 0.55 + 0.05 * ((i * 4) % N9)
		DYM[i] = { wy, obrazony(i, wy + 0.2) + V3(0.75, -0.15, -0.5), V3(0.9, 0.5, 0), 0.42 + 0.2 * los(i, 153), 1.5 }
	end
	for i = 1, 8 do
		local a, b, c = los(i, 141), los(i, 142), los(i, 143)
		DYM[N9 + i] = { PCHA + 0.02 + 0.03 * i * b, PK + V3(2.0 * (a - 0.7), 1.6 * (b - 0.3), 0.6), V3(-8.0 + 7 * a, 2.5 + 5.0 * b, 1.0 * c), 0.62 + 0.62 * c, 0.75 + 0.50 * b }
	end
end

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.52, 0, 0.52, 1 }, kr = { 0, 0.52, 0.92, 0.52, 0 }, mieszaj = 0.45 }
local TASMA = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.78, 0.96, 0.78, 0 }, mieszaj = 0.30 }
local NZAR, NISK = 24, 90
function M.nowy(dom, sc)
	Obr = require(script.Parent.Obrona)
	WODA = Obr.WODA == true
	local s = setmetatable({ sc = sc }, M)
	local o = sc.kotwica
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
	-- DUCHY: ognisty, przestraszony i zgaszony
	s.duchy = {}
	for w = 1, if GOL then 2 else 3 do s.duchy[w] = kopie(if w == 3 and not WODA then Zycia.zgaszony() else S.duch(w), "Duch" .. w .. "_", N9) end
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

	-- DYM za zgaszonymi duchami; w wodzie to para
	s.dym = {}
	if not GOL then
		local kl = { Zycia.klab(1, WODA), Zycia.klab(5, WODA), Zycia.klab(9, WODA) }
		for i = 1, if WODA then N9 else #DYM do s.dym[i] = siatka(kl[(i + 2) % 3 + 1]:Clone(), "Dym" .. i) end
		for _, w in kl do w:Destroy() end
	end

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
	s.plamy = kopie(S.plama(), "Plama", 3)
	s.chm = kopie(S.chmura(200, 1), "Chmura", 2)
	local wk2 = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	s.zar, s.tlo = {}, {}
	for i = 1, NZAR do s.zar[i] = siatka(wk2[i % 3 + 1]:Clone(), "Zar" .. i) end
	for i = 1, 14 do s.tlo[i] = siatka(wk2[i % 3 + 1]:Clone(), "ZarTla" .. i) end
	for _, w in wk2 do w:Destroy() end
	s.noga = Wstega.nowa(o, 10, { { w = 3.6, k0 = K.czerw, k1 = K.karmin, a = 0.5, z = -0.3 }, { w = 1.8, k0 = K.zloto, k1 = K.pomar, a = 0.7 }, { w = 0.7, k0 = K.biel, k1 = K.krem, a = 1, z = 0.2, j = 1.3 } })
	s.blask = {}
	for i, c in { K.krem, K.pomar, K.czerw, K.krem, K.pomar, K.zloto } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.blaskD = {}
	for i = 1, N9 do s.blaskD[i] = Smuga.nowa(o, K.pomar, K.pomar, -0.3, true, 1) end
	s.iskry = {}
	for i = 1, NISK do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.zloto, K.pomar, K.krem, K.czerw })[i % 4 + 1], 0.1, false, 1.4) end
	s.lampy = {}
	for i = 1, 2 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(255, 150, 70), false, 0, 14, a
		s.lampy[i] = { a = a, l = l }
	end
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function pelny(x, w, r, cf) -- bryła nieprzezroczysta: rośnie i maleje, nigdy nie blednie
	x.m.Transparency = if w then 0 else 1
	if w then x.m.Size, x.m.CFrame = x.b * r, L.W(cf) end
end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function okruch(x, cf, dl, gr)
	if dl < 0.02 then
		x.m.Transparency = 1
		return
	end
	x.m.Transparency = 0.02
	x.m.Size, x.m.CFrame = V3(x.b.X * gr, x.b.Y * dl, x.b.Z * gr), L.W(cf)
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

-- ognista łapa: środek dłoni w `cf`; `pod` może zabrać poduszkę w inne miejsce (odcisk nad bramką)
function M:_lapaOgnia(cf, sk, cialo, rozst, pod)
	if widac(self.dlon, cialo) then self.dlon.m.Size, self.dlon.m.CFrame = self.dlon.b * sk, L.W(cf) end
	for i, k in self.palce do
		local l = LAPKI[i]
		if widac(k, cialo) then
			k.m.Size = k.b * (sk * l[4])
			k.m.CFrame = L.W(cf * CF(V3(l[1] * rozst, l[2] * rozst, 0.03) * sk) * CFrame.Angles(0, 0, rad(l[3])))
		end
	end
	for i = 0, 4 do
		local k = if i == 0 then self.podu else self.opus[i]
		local l = if i == 0 then { 0, -0.17, 0, 1.12 } else LAPKI[i]
		local mr = if i == 0 then 1 else rozst
		local zl = cf * CF(V3(l[1] * mr, l[2] * mr, 0.27) * sk) * CFrame.Angles(0, 0, rad(l[3]))
		local kr, w, q = cialo, sk * l[4] * 0.80, zl
		if pod then kr, w, q = pod(i, l, zl) end
		if widac(k, kr) then k.m.Size, k.m.CFrame = k.b * w, L.W(q) end
	end
end
-- ogień wokół ognistej łapy; `wiatr` to kierunek, w który go zwiewa
function M:_ogienLapy(cf, sk, m, wiatr, t, oko)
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

-- Plansza strzelca: płonąca łapa napiera na krawędź.
function M:plansza(t, uk, kcf)
	local cf, sk, jest = U.lapaNaPlanszy(-1, t, uk, kcf, Czas)
	sk *= 0.957
	self:_lapaOgnia(cf, sk, if jest then 0.96 else 0, 1 - 0.10 * uk.zryw, nil)
	self:_ogienLapy(cf, sk, if jest then 1 else 0, kcf:VectorToWorldSpace(V3(-0.95, 0.45, 0)), t, kcf.Position)
end

local function blysk(d, szybko) return if d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end

---------------------------------------------------------------- jedna chwila
local POD_PLANSZA = { "dym", "iskry", "blask", "blaskD", "jPil", "jWyb", "jOdc", "tasmy", "ogony", "zar", "tlo", "luki", "chm", "fale" }
function M:schowaj()
	for _, n in POD_PLANSZA do
		for _, k in self[n] do
			if k.m then k.m.Transparency = 1 else k:schowaj() end
		end
	end
	for _, w in self.duchy do for _, k in w do k.m.Transparency = 1 end end
	for _, l in self.lampy do l.l.Brightness = 0 end
	self.noga:schowaj()
end
local PSB -- (gol) ognista łapa w chwili przebicia obrony
-- Gdzie strzał napiera: jedna wielka łapa obrony (oba układy te same) prowadzi ognistą łapę, a między dwiema stoi ona przodem do kamery.
local function napiera(t, twarz)
	local l = Obr.lapy(t)
	if (l[1].Position - l[2].Position).Magnitude < 0.01 then return l[1] end
	return CF((l[1].Position + l[2].Position) / 2) * twarz
end
function M:ustaw(t, r)
	local kcf, prawo, p, naKamere, przod = r.kcf, r.prawo, r.p, r.naKamere, r.przod
	local d1, d2, dk = t - U1, t - TE, t - KON
	local x = droga(tau(t))
	local en = moc(t)
	local grzeje = en * (1 - gladko(U1, U1 + 0.15, t)) -- ogień w stojącej piłce
	local leci = gladko(U1, U1 + 0.08, t) * (1 - (if GOL then gladko(TE, TE + 0.25, t) else gladko(TE - 0.06, TE + 0.06, t)))

	-- 0. PIŁKA I BRAMKA
	do
		self.sc.pilka.m.Color = Color3.new(1, 1, 1):Lerp(RGB(255, 206, 120), max(grzeje, leci) * 0.8)
		local gol, br = GOL and d2 >= 0, self.sc.bramka
		br:ustaw(HIT, if gol then klucze(M.UGI, t, 2) else 0, if gol then 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)) else 0, d2 * 13)
		br:swiec(if gol then exp(-2.2 * d2) * (1 - gladko(1.5, 2.2, d2)) + 0.25 * gladko(PIEC - 0.1, PIEC, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t)) else 0, RGB(255, 169, 84))
	end

	-- 1. DZIEWIĘĆ ŻYĆ i ich wstęgi
	for i = 1, N9 do
		local q, sk, wer = duch(i, t)
		local a, b = los(i, 11), los(i, 12)
		for w, tab in self.duchy do
			local k = tab[i]
			if widac(k, if w == wer and sk > 0.02 then 1 else 0) then
				local smutny = w == 3
				k.m.Size = k.b * (1.18 * sk * (1 + (if smutny then 0.03 else 0.05) * sin(TAU * t / D * 18 + i)))
				k.m.CFrame = L.W(CF(q) * naKamere * CFrame.Angles((if smutny then 0.16 else 0) + 0.12 * sin(TAU * t / D * 10 + i * 1.7), 0.42 * sin(TAU * t / D * 6 + i * 1.3) * (if wer == 2 then 0.35 else 1), (if smutny then 0.20 else 0.16) * sin(TAU * t / D * 11 + i * 2.3)))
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
		if widac(self.pKrag, m * (0.70 + 0.30 * en)) then self.pKrag.m.Size, self.pKrag.m.CFrame = self.pKrag.b * roz, L.W(c * CFrame.Angles(0, t * 0.5, 0)) end
		for i = 0, 4 do
			local k = self.pLapa[i]
			local ml = m * gladko(0.3 + 0.12 * i, 0.8 + 0.12 * i, t)
			if widac(k, ml * puls) then
				local w = if i == 0 then V3(0, 0, 0.18) else V3(LAPKI[i][1] * 0.86, 0, -LAPKI[i][2] * 0.86)
				k.m.Size = k.b * (roz * 0.62 * (if i == 0 then 1 else LAPKI[i][4]) * mix(0.6, 1, ml))
				k.m.CFrame = L.W(c * CF(w * roz * 0.62 + V3(0, 0.01 + 0.004 * i, 0)) * CFrame.Angles(0, if i == 0 then 0 else rad(LAPKI[i][3]), 0))
			end
		end
		for i, k in self.pZar do
			local zap = gladko(T1(i) + WPAD - 0.12, T1(i) + WPAD + 0.10, t)
			if widac(k, m * zap) then
				local f = i / N9 * TAU + t * 0.5
				k.m.Size = k.b * (roz * mix(0.9, 0.42, zap))
				k.m.CFrame = L.W(c * CF(cos(f) * roz * 0.885, 0.03, sin(f) * roz * 0.885) * CFrame.Angles(0, -f - pi / 2, 0))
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
		self.noga:pokaz(function(q) return self.sc.kot:but(max(U1 - 0.26, min(t, U1 + 0.24) - 0.22 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.80 * (1 - 0.7 * q), nm * (1 - q) ^ 0.8
		end)
	end
	for i, k in self.luki do
		local y = (d1 - 0.07 * (i - 1)) / (0.62 + 0.10 * i)
		if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.25) * 0.95) then
			local h = wyjscie(y, 4)
			k.m.Size = k.b * (1.2 + (2.2 + 0.95 * i) * h)
			k.m.CFrame = L.W(wzdluz(B0 + V3(0, 0.8 + 0.25 * i, 0) + F * ((0.4 + 1.55 * i) * h), (F + V3(0, 0.12, 0)).Unit) * CFrame.Angles(0, -pi / 2 + 0.5 - 1.1 * h + 0.35 * i, 0))
		end
	end
	for i, k in self.chm do
		local st = (if i == 1 then U1 elseif GOL then TE else KON) + 0.01
		local y = udzial(st, st + 1.0, t)
		if widac(k, if y <= 0 then 0 else min(1, y * 26) * (1 - gladko(0.30, 1, y))) then
			k.m.Size = k.b * (0.8 + (if i == 1 then 5.5 elseif GOL then 8.0 else 6.0) * wyjscie(y, 3.4)) * V3(1, 0.85, 0.85)
			k.m.CFrame = L.W(CF((if i == 1 then B0 + F * (4.5 * wyjscie(y, 3)) elseif GOL then IMP else PK - X * (3 * wyjscie(y, 3))) + V3(0, 0.6 - 0.8 * y * y, 0)) * CFrame.Angles(0.3 * i, i + 0.6 * wyjscie(y, 2), 0))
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

	-- 5. UDERZENIA: ogień w lewo, po golu z siatki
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
					k.m.CFrame = L.W(wzdluz(tor(x0) + kierunek(x0) * (1.2 * h), kierunek(x0)))
				else
					k.m.Size = k.b * (1 + ((if gol then 9.5 else 7.0) - 2.2 * i) * h)
					k.m.CFrame = L.W(wzdluz(cel, (ku + V3(0.18 * i, 0.1, 0)).Unit))
				end
			end
		end
	end
	for i, k in self.dym do
		local d = DYM[i]
		local y = (t - d[1]) / d[5]
		local w = if y <= 0 or y >= 1 then 0 else d[4] * wyjscie(min(1, y * 2.6), 2.6) * (1 - gladko(0.42, 1, y))
		pelny(k, w > 0.03, w, CF(d[2] + d[3] * (0.62 * wyjscie(math.clamp(y, 0, 1), 2.4)) + Y * (1.1 * y * y)) * CFrame.Angles(0.4 * (i + 20), 1.3 * (i + 20) + 0.9 * y, 0.5 * y))
	end

	-- 6. PO GOLU: ognista łapa prześwieca przez obronę, wbija piłkę i zostaje jako odcisk nad bramką
	if GOL then
		local jest = t > PEK - 0.1
		local lot = udzial(PCHA, TE, t) ^ 1.25
		local bx = CFrame.fromMatrix(ZERO, Y:Cross((KAM.Position - IMP).Unit).Unit, Y)
		local ps = napiera(min(t, PCHA), bx)
		if not PSB then
			PSB = napiera(PCHA, bx)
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

	-- 7. ŁUNY NA POSADZCE, ŻAR W POWIETRZU, ISKRY
	do
		local krazy = 1 - gladko(1.9, 2.9, t) + (if GOL then gladko(14.0, 15.2, t) else gladko(15.0, 15.7, t))
		local kx = O + F * Kot.przod(t)
		local plon = if GOL then max(if d2 < 0 then 0 else exp(-1.8 * d2), 0.7 * gladko(PIEC - 0.1, PIEC, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t))) else 0
		for i, d in {
			{ V3(p.X, 0.044, p.Z + 0.6), 4.2 + 2.0 * leci, 0.75 * max(grzeje, 0.8 * leci) }, { V3(IMP.X, 0.046, IMP.Z + 1.0), 11, 0.8 * plon }, { V3(kx.X, 0.048, kx.Z + 0.8), 6.0, 0.36 * krazy },
		} do
			local k = self.plamy[i]
			if widac(k, d[3]) then k.m.Size, k.m.CFrame = V3(k.b.X, k.b.Y, k.b.Z * 1.25) * d[2], L.W(CF(d[1])) end
		end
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
		-- uderzenie w obronę: w lewo; po golu z siatki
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


	-- 8. POŚWIATY I ŚWIATŁO
	local Q = self.blask
	local wyb1, wybK = blysk(d1, 10), blysk(dk, 6)
	local wybG = if GOL then blysk(d2, 6) else 0
	local pcha = gladko(KON, KON + 0.1, t) * (1 - gladko(PCHA - 0.05, PCHA + 0.05, t))
	przod(Q[1], p, 1.9 + 0.12 * sin(t * 13), 0.62 * max(grzeje, leci), -0.9)
	przod(Q[2], p, 3.6 + 0.2 * sin(t * 9), 0.40 * max(grzeje, leci), -1.0)
	przod(Q[3], B0 + F * 0.5, 1.0 + 2.4 * wyb1, if d1 > -0.05 and d1 < 0.7 then 0.85 * wyb1 else 0, 1.2)
	przod(Q[4], PK, 1.8 + 3.4 * wybK + 0.3 * sin(t * 31) * pcha, max(if dk > -0.05 then 0.95 * wybK else 0, 0.60 * pcha), 1.4)
	przod(Q[5], IMP, 2.0 + 4.0 * wybG, if GOL and d2 > -0.05 and d2 < 1 then 0.9 * wybG else 0, 1.6)
	przod(Q[6], ODC, 6.5, if GOL then 0.42 * gladko(PIEC - 0.1, PIEC + 0.05, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t)) + 0.4 * (if t > PIEC then exp(-5 * (t - PIEC)) else 0) else 0, -1.2)
	self.lampy[1].a.CFrame, self.lampy[1].l.Brightness = L.W(CF(p + V3(0, 0.3, 1.8))), 1.1 * max(grzeje, leci)
	self.lampy[2].a.CFrame, self.lampy[2].l.Brightness = L.W(CF(ODC + V3(0, -2, 3))), if GOL then 1.0 * gladko(PIEC - 0.1, PIEC, t) * (1 - gladko(ZNIKA, ZNIKA + 0.6, t)) + 1.4 * (if d2 > -0.05 then wybG else 0) else 0
end

function M:sila(t)
	local d1, dk, d2 = t - U1, t - KON, t - TE
	local leci = gladko(U1, U1 + 0.08, t) * (1 - (if GOL then gladko(TE, TE + 0.25, t) else gladko(TE - 0.06, TE + 0.06, t)))
	return max(if d1 > -0.05 then blysk(d1, 10) else 0, 0.35 * leci, if dk > -0.05 then blysk(dk, 6) else 0, if GOL and d2 > -0.05 then blysk(d2, 6) else 0)
end
return M
