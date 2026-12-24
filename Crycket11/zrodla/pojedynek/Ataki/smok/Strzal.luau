--!native
--!optimize 2
-- STRZAŁ „INKBORN DRAGON”: kropla i kałuża tuszu, piłka nasiąka, jedno pociągnięcie pędzla zmienia się w smoka, który robi pętlę i uderza w obronę.
-- Wygląd z pojedynku „Inkborn Dragon” kontra „Lucky Fortress”. Bez warstwy kreskówkowej: tło jest tu jasnym papierem (Sceneria.luau).
-- Umowa z init.luau jak w ../../KONTRAKT.md. O obronę pyta tylko przez `tulow` i `BRYLA` (cień na posadzce).
local L = require(script.Parent.Klocki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local S = require(script.Parent.SiatkiStrzalu)
local Kot = require(script.Parent.Kot)
local Cielsko = require(script.Parent.Cielsko)
local Sceneria = require(script.Parent.Sceneria)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Smuga = L.Smuga
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Czas.D
local X, Y, Z, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.zero
local M = {}
M.__index = M
local GOL = Czas.GOL
local U1, KL, KON, PEK = Czas.U1, Czas.KL, Czas.KON, Czas.PEK
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili smok i obrona się siłują
local TE = if GOL then Czas.U2 else Czas.SM -- koniec smoka: siatka albo zgnieciony przez obronę
local PIEC, STRZ, ZNIKA = 12.35, 13.04, 13.75 -- gol: pieczęć wbija się nad bramką, kotek strzepuje tusz z łapy, pieczęć schnie
local HS = 4.3 -- wielkość głowy smoka
local LB = 27 -- długość ciała
local RP, B0, BRAMA, HIT, T, F, R, O, PK, KAM = U.RP, U.B0, U.BRAMA, U.HIT, U.T, U.F, U.R, U.O, U.PK, U.KAM
local IMP = if GOL then BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2) else PK + BRAMA.ZVector * 0.4
local ODC = BRAMA * V3(-3.4, 9.7, 3.4) -- pieczęć nad bramką, od strony boiska

---------------------------------------------------------------- tor smoka: łuk, pętla, uderzenie w obronę (PK) i dalej do siatki; mierzony długością
local TOR, NOR, KROK, DT, DK = {}, {}, 0.25, 0, 0
do
	local W = { B0 - F * 3, B0, V3(-0.9, 2.3, 1.2), V3(2.6, 4.6, -1.2), V3(4.6, 8.2, -2.4), V3(2.2, 11.6, -2.2), V3(-2.8, 11.6, -1.3), V3(-5.6, 9.0, -0.6), V3(-3.4, 6.4, -0.4), V3(2.0, 4.9, -0.9), PK, T, T + (T - PK) }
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
	DT, DK = dl[#dl], dl[9 * 60 + 1]
	local i = 1
	for q = 0, DT // KROK do
		local s = q * KROK
		while dl[i + 1] < s do i += 1 end
		TOR[q] = surowe[i]:Lerp(surowe[i + 1], (s - dl[i]) / (dl[i + 1] - dl[i]))
	end
	TOR[#TOR + 1] = T
	for q = 0, #TOR do
		local st = TOR[min(#TOR, q + 2)] - TOR[max(0, q - 2)]
		NOR[q] = (KAM.Position - TOR[q]):Cross(st).Unit -- grzbiet smoka: po lewej stronie lotu, patrząc z kamery
	end
end
local DE = if GOL then DT else DK -- gdzie kończy się droga smoka
local function zTablicy(tab, s)
	local x = math.clamp(s / KROK, 0, #TOR)
	local i = min(#TOR - 1, x // 1)
	return tab[i]:Lerp(tab[i + 1], x - i)
end
local function tor(s) return zTablicy(TOR, s) end
local function kierunek(s) return (tor(min(DT, s + 0.4)) - tor(max(0, s - 0.4))).Unit end
local function lot(t) -- droga piłki: mocny start, wolniejsza pętla, uderzenie w łapę; po jej pęknięciu dalej do bramki
	local x = udzial(U1, KON, t)
	local s = DK * mix(x, 0.5 + 0.5 * (2 * x - 1) ^ 3, 0.34)
	if GOL and t > PCHA then s += (DT - DK) * udzial(PCHA, TE, t) ^ 1.25 end
	return s
end
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od posadzki; zwraca wysokość i chwilę pierwszego uderzenia
	local t1
	for _ = 1, 4 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		t1 = t1 or l
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz), t1
end
local UGI = { { TE, 0 }, { TE + 0.10, 1.45 }, { TE + 0.28, 1.95 }, { TE + 0.62, 0.10 }, { TE + 0.90, 0.24 }, { TE + 1.30, 0 } }
function M.pilka(t)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.1, 2.5, t)), B0.Z)
	elseif t <= KON then
		return tor(lot(t))
	elseif t <= PCHA then
		return PK + X * (0.05 * sin(t * 61)) + Y * (0.05 * sin(t * 53 + 1)) + kierunek(DK) * (0.10 * sin(t * 23))
	elseif GOL then
		if t <= TE then return tor(lot(t)) end
		if t < 14.9 then -- siatka łapie piłkę, potem opad i niskie odbicia; na końcu piłka tonie w kałuży tuszu
			local q = t - TE
			local w = klucze(UGI, min(t, TE + 0.28), 2)
			local z = HIT.Z + RP - w + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
			return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), skoki(HIT.Y, 0, 17, RP, max(0, q - 0.26), 0.42) - 2.1 * gladko(14.07, 14.67, t), z)
		end
		return V3(B0.X, mix(-1.2, RP, sprezyscie(udzial(15.0, 15.6, t))), B0.Z)
	end
	return V3(B0.X, RP, B0.Z) + Y * (skoki(0, 4.2, 26, 0, t - Czas.WRACA, 0.40)) -- po obronie odbija się u nóg strzelca
end
local pilka = M.pilka
local OBR = if GOL
	then { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { TE, 70 }, { TE + 0.25, 72 }, { TE + 1.4, 70 }, { TE + 2.4, 22 * pi }, { D, 22 * pi } }
	else { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { Czas.LAP, 67 }, { Czas.RZUT, 67 }, { Czas.WRACA, 74.5 }, { 15.7, 24 * pi }, { D, 24 * pi } }
function M.obrot(t) return CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2) end
M.WSTRZASY = if GOL then { { U1, 0.16 }, { KON, 0.30 }, { TE, 0.34 }, { PIEC, 0.13 } } else { { U1, 0.16 }, { KON, 0.30 } }

---------------------------------------------------------------- smok
local function ozywa(t) return gladko(U1 + 0.30, U1 + 0.85, t) end -- pociągnięcie pędzla zmienia się w smoka
local function kark(t) -- droga karku po torze; za piłką zostaje miejsce na głowę
	local za = mix(0.8, 1.02 * HS + 2.1, ozywa(t))
	if t <= TE then return lot(t) - za end
	return DE - za + (if GOL then 40 else 75) * (t - TE)
end
local PEDZEL = { { 0, 0.42 }, { 0.10, 1.15 }, { 0.38, 1.95 }, { 0.72, 1.55 }, { 1, 0.75 } }
local SMOK = { { 0, 1.10 }, { 0.10, 1.26 }, { 0.32, 1.86 }, { 0.62, 1.40 }, { 0.88, 0.52 }, { 1, 0.06 } }
local function glowaCF(t)
	local s = kark(min(t, TE)) + 0.45 * HS + 26 * max(0, t - TE)
	local p = tor(min(s, DE - 0.6))
	local n = zTablicy(NOR, min(s, DE))
	local napor = if t > KON and t <= PCHA then 1 else 0
	p += n * ((0.30 * sin(-t * 9 + 0.4) * ozywa(t) * (1 - 0.7 * napor)) * (1 - gladko(TE - 0.35, TE, t))) + kierunek(DK) * (napor * 0.16 * sin(t * 23))
	local cel = if t < TE then (if t <= PCHA then pilka(t) else tor(lot(t))) else tor(DE) + kierunek(DE) * 3
	-- przy narodzinach głowa wyprzedza piłkę: wtedy patrzy wzdłuż toru, inaczej obracałaby się w jednej klatce
	local tk = kierunek(min(s, DE))
	local ku = cel - p
	return CFrame.lookAlong(p, tk:Lerp(ku.Unit, gladko(0.3, 1.8, ku:Dot(tk))), n) * CFrame.Angles(rad(3 * sin(t * 6)), rad(-9), rad(4 * sin(t * 5 + 1)))
end

---------------------------------------------------------------- krople: numer i chwila → położenie, wielkość
local DLON = {}
local KRAG = 23 -- tyle świata wokół bramki broni się przed papierem
local G = 15
local function kropla(i, t)
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	local function rzut(p0, v, d, zycie, w)
		if d <= 0 or d >= zycie then return nil end
		local p = p0 + v * ((1 - exp(-1.1 * d)) / 1.1) - V3(0, G / 2 * d * d, 0)
		if p.Y < 0.05 then return nil end
		return p, w * min(1, d * 16) * (1 - gladko(0.62 * zycie, zycie, d))
	end
	if i <= 8 then -- pierwsza kropla rozpryskuje się na piłce
		local f = (i + a) / 8 * TAU
		return rzut(B0 + V3(0, 0.9, 0), V3(cos(f) * (2 + 2 * b), 2.6 + 2.4 * c, sin(f) * (2 + 2 * b)), t - 1.0, 0.9, 0.16 + 0.12 * e)
	elseif i <= 36 then -- kopnięcie: wachlarz za pociągnięciem pędzla
		local n = (F * (0.55 + 0.7 * a) + Y * (0.35 + 1.0 * b) + R * (c - 0.45) * 0.9).Unit
		return rzut(B0 + n * 0.8, n * (9 + 14 * e), t - U1 - 0.05 * c, 0.75 + 0.55 * b, 0.26 + 0.46 * e * e)
	elseif i <= 62 then -- odrywają się od ciała w locie
		local t0 = U1 + 0.14 + (KON - U1 - 0.22) * (i - 36.5) / 26
		local s = max(0, lot(t0) - 0.6 - 2.5 * a)
		local z = if i % 2 == 0 then 1 else -1
		return rzut(tor(s) + zTablicy(NOR, s) * (z * 1.3), kierunek(s) * (5 + 7 * b) + zTablicy(NOR, s) * (z * (3 + 5 * c)) + Z * (4 * (e - 0.3)), t - t0, 0.7 + 0.5 * e, 0.22 + 0.42 * los(i, 105) ^ 2)
	elseif i <= 100 then -- uderzenie w łapę, a potem wielki rozbryzg na końcu drogi smoka
		local f = c * TAU
		local n = (BRAMA.ZVector * (0.45 + 0.7 * a) + X * (cos(f) * 0.95) + Y * (sin(f) * 0.8 + 0.40)).Unit
		if t < PCHA - 1 then return rzut(PK + n * 0.8, n * (6 + 10 * e), t - KON - 0.06 * b, 0.6 + 0.4 * a, 0.18 + 0.36 * los(i, 105) ^ 2) end
		return rzut(IMP + n * 1.5, n * (8 + 15 * e), t - TE - 0.10 * b, 0.95 + 0.6 * a, 0.28 + 0.62 * los(i, 105) ^ 2)
	elseif i <= 110 then -- strzepnięte z łapy
		if not GOL then return nil end
		local q = (i - 101) / 9
		return rzut(DLON[1 + q * 9 // 1] or B0, V3(-3.2 - 3.4 * q + a, 4.4 - 5.0 * q + 1.4 * b, 3.0 * (c - 0.2)), t - STRZ - 0.10 * q, 0.95, 0.15 + 0.17 * e)
	end
	-- czerwone spod pieczęci
	local f = (i - 110 + a) / 14 * TAU
	return rzut(ODC + V3(cos(f) * 3.6, sin(f) * 3.4, 0.2), V3(cos(f) * (3 + 4 * b), sin(f) * (3 + 4 * b) + 2, 2 * e), t - PIEC, 0.9 + 0.3 * c, 0.16 + 0.24 * e)
end
local NK = if GOL then 124 else 100

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.90, 1, 0.90, 0 }, mieszaj = 0.30 }
local SLUPKI, OCZKA = { RGB(250, 246, 240), RGB(214, 206, 202) }, RGB(205, 183, 160) -- w tym świecie bramka jest ciepła, nie niebieskawa
function M.nowy(dom, sc)
	local s = setmetatable({ dom = dom, sc = sc }, M)
	s.obrona = require(script.Parent.Obrona)
	local o = sc.kotwica
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	s.swiat = Sceneria.zywa
	if GOL and #DLON == 0 then -- skąd lecą krople przy strzepnięciu
		for q = 0, 9 do
			sc.kot:ustaw(STRZ + 0.010 * q)
			DLON[q + 1] = sc.kot.dlon
		end
	end
	for _, r in sc.bramka.slupki do r.k = if r.p.Size.Y > 0.3 then SLUPKI[1] else SLUPKI[2] end
	s.zar = -1
	s.pilkaT, s.szwy = siatka(S.pilka(2), "PilkaTusz"), siatka(S.pilka(3), "PilkaSzwy")

	s.cialo = Cielsko.nowe(dom)
	s.glowa = {}
	for nazwa, m in S.smok() do s.glowa[nazwa] = siatka(m, "Smok_" .. nazwa) end

	-- języki tuszu i złota: jedna siatka, środek bliżej kamery niż ciało, więc rysują się na nim
	local CZ, SR, JA, CY, ZL = S.E(S.TUSZ), S.E(S.SREDNI), S.E(S.SZARY), S.E(S.CYNOBER), S.E(S.ZLOTO)
	local ZJ = S.E(RGB(255, 236, 170))
	local siec = L.Siec.nowa(100, V3(0, 0, 6))
	local function jezyki(n, pkt, a, b, koniec)
		local t = {}
		for i = 1, n do t[i] = siec:piorun(pkt, a, if i % 3 == 0 then b:Lerp(JA, 0.5) else b, false, PROFIL, koniec) end
		return t
	end
	s.jGol, s.jGolC = jezyki(20, 17, CZ, SR), jezyki(5, 17, CY, S.E(RGB(250, 120, 70)))
	s.jKop, s.jWir, s.jWlos = jezyki(16, 8, CZ, SR), jezyki(6, 18, CZ, SR), jezyki(30, 8, CZ, SR)
	s.jGrz = jezyki(26, 10, CZ, SR)
	s.jWas = jezyki(4, 18, CZ, CZ)
	s.jStrz = jezyki(2, 10, CZ, SR)
	s.zlote = jezyki(4, 22, ZL, ZJ)
	s.zygzak = jezyki(if GOL then 7 else 0, 12, ZL, ZJ)
	siec:gotowe("Tusz", dom)

	s.kregi = {}
	for i, d in { { 1.3, 0.34, 0.30 }, { 3.1, 0.22, 0.34 }, { 4.7, 0.30, 0.38 }, { 6.2, 0.18, 0.40 }, { 2.2, 0.40, 0.42 }, { 5.5, 0.30, 0.46 }, { 0.7, 0.26, 0.50 } } do s.kregi[i] = siatka(S.krag(d[1], d[2], S.TUSZ, d[3]), "Krag" .. i) end
	local kal = S.plama(S.TUSZ, 1, true)
	s.kaluza = { siatka(kal, "Kaluza1"), siatka(kal:Clone(), "Kaluza2") }
	local cien = S.plama(RGB(70, 58, 66), 0.42, false)
	s.cienie = { siatka(cien, "Cien1"), siatka(cien:Clone(), "Cien2"), siatka(cien:Clone(), "Cien3"), siatka(cien:Clone(), "Cien4"), siatka(cien:Clone(), "Cien5") }
	s.kleks = { siatka(S.kleks(2.3, S.CYNOBER), "KleksCzerwony"), siatka(S.kleks(5.9, S.TUSZ), "Kleks1"), siatka(S.kleks(8.1, S.TUSZ), "Kleks2") }
	s.mgly = {}
	for i = 1, 7 do s.mgly[i] = siatka(S.mgla(i * 1.7, RGB(92, 86, 92), 0.62), "Mgielka" .. i) end
	s.pieczec = {}
	if GOL then
		local cz, tl = S.pieczec()
		s.pieczec = { siatka(tl, "PieczecPapier"), siatka(cz, "PieczecCzerwien") }
	end


	local wz = { S.kropla(RGB(22, 20, 25), RGB(236, 230, 236)), S.kropla(RGB(206, 44, 28), RGB(255, 196, 170)) }
	s.krople = {}
	for i = 1, NK do s.krople[i] = siatka(wz[if i > 110 or i > 62 and i <= 100 and i % 6 == 0 then 2 else 1]:Clone(), "Kropla" .. i) end
	s.pierwsza = {}
	for i = 1, 4 do s.pierwsza[i] = siatka(wz[1]:Clone(), "Pierwsza" .. i) end
	for _, w in wz do w:Destroy() end

	s.blask = {}
	for i, c in { RGB(236, 64, 30), RGB(255, 120, 60), RGB(255, 236, 200), RGB(255, 90, 40), RGB(255, 214, 130) } do
		s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1)
		s.blask[i].b.LightEmission = 0.25 -- na jasnym tle samo dodawanie światła znika w bieli
	end
	s.lampy = {}
	for i = 1, 2 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(255, 90, 50), false, 0, 12, a
		s.lampy[i] = { a = a, l = l }
	end
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
-- język tuszu: gruby u nasady, zawinięty, fala biegnie ku czubkowi
local function jezyk(j, n, A, kier, dl, szer, kr, zwiniecie, faza, t, ku, opad)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local u = kier:Cross(ku)
	u = if u.Magnitude > 0.05 then u.Unit else X
	local pkt = {}
	for q = 0, n do
		local s = q / n
		pkt[q] = A + kier * (dl * (s - 0.18 * abs(zwiniecie) * s * s)) + u * (dl * (zwiniecie * s * s + 0.07 * s * sin(5 * s - t * 6 + faza))) - Y * ((opad or 0) * dl * s * s)
	end
	j:pokaz(pkt, szer, function(s) return kr * min(1, 0.4 + s * 6), (1 - s) ^ 0.75 * (0.8 + 0.5 * sin(pi * min(1, s * 1.5))) end)
end

-- Smok: ciało, włoski, łuski, głowa, grzywa i wąsy. Ta sama siatka lata nad boiskiem i warczy na planszy strzelca.
-- d: jest (krycie ciała), oz (0 pociągnięcie pędzla, 1 smok), tor(u), szer(u), gl, hs, kat (rozwarcie paszczy), sk (skala włosków), wid(u), widoczna, zl
function M:_smok(d, t, kam)
	local C, jest, oz, sk = self.cialo, d.jest, d.oz, d.sk
	if jest > 0 then C:licz(d.tor, d.szer, kam) end
	C:rysuj(jest, oz * (0.86 + 0.14 * sin(t * 6)))
	for i, j in self.jWlos do -- luźne włoski pędzla po obu brzegach, na smoku grzebień
		local a, b, c = los(i, 31), los(i, 32), los(i, 33)
		if jest < 0.01 then
			j:schowaj()
		else
			local z = if i % 3 == 0 then -1 else 1
			local u0 = 0.05 + 0.86 * (i - 0.5) / 30
			local du = (0.05 + 0.06 * b) * mix(3.4, 1, oz)
			local pkt = {}
			for q = 0, 8 do
				local s = q / 8
				pkt[q] = C:punkt(u0 + du * s, z * (0.80 + (0.35 + 0.75 * c) * mix(0.20, 1, oz) * s ^ 1.3 + 0.10 * sin(4 * s - t * 10 + a * 9) * s), 0.04 * sk)
			end
			local wid = d.wid(u0)
			j:pokaz(pkt, (0.16 + 0.17 * b) * (1.2 - 0.6 * u0) * sk, function(s) return jest * wid * (if i % 2 == 0 then oz else 1) * min(1, s * 7), (1 - s) ^ 0.7 end)
		end
	end
	for i, j in self.zlote do -- złote żyłki w tuszu
		local a = los(i, 41)
		local kr = jest * d.zl
		if kr < 0.01 then
			j:schowaj()
		else
			local pkt = {}
			local u0, u1 = 0.05 + 0.10 * a + 0.08 * i, 0.55 + 0.10 * i
			for q = 0, 22 do
				local s = q / 22
				pkt[q] = C:punkt(mix(u0, u1, s), -0.55 + 0.30 * i + 0.12 * L.szumPioruna(q, i * 3.7), 0.06 * sk)
			end
			j:pokaz(pkt, (0.055 + 0.045 * a) * sk, function(s) return kr * sin(pi * s) ^ 0.5, 0.35 + 0.65 * abs(sin(7 * s + i)) end)
		end
	end
	local gl, hs, widoczna = d.gl, d.hs, d.widoczna
	local zu = gl * CF(V3(0, -0.10, 0.18) * hs) * CFrame.Angles(rad(-d.kat), 0, 0) * CF(V3(0, 0.10, -0.18) * hs)
	for nazwa, k in self.glowa do
		k.m.Transparency = if widoczna then 0 else 1
		if widoczna then k.m.Size, k.m.CFrame = k.b * hs, L.W(if nazwa:find("zuchwa") then zu else gl) end
	end
	local pelna = if widoczna then gladko(0.35, 0.8, hs / (HS * sk)) else 0
	for i, j in self.jGrz do
		if not widoczna or jest < 0.01 then
			j:schowaj()
		else
			local a, b, c = los(i, 51), los(i, 52), los(i, 53)
			local f = (i - 0.5) / 26 * TAU
			local w = V3(cos(f) * 0.27, 0.06 + sin(f) * 0.25, 0.24 + 0.22 * a) -- nasada wokół potylicy
			local dl = (0.55 + 0.75 * b) * (1 + 0.35 * max(0, sin(f)))
			local pkt = {}
			for q = 0, 10 do
				local s = q / 10
				local od = 1 + (0.9 + 0.7 * c) * s ^ 1.2
				local zg = gl * (V3(w.X * od, w.Y * od + 0.05 * sin(5 * s - t * 10 + a * 9) * s, w.Z + dl * s) * hs)
				local nc = C:punkt(0.24 * dl * s, math.clamp(w.Y * od * 3.0, -1.9, 1.9) + 0.14 * sin(5 * s - t * 10 + a * 9) * s, 0.35 * w.X * hs)
				pkt[q] = zg:Lerp(nc, 0.85 * gladko(0.15, 1, s))
			end
			j:pokaz(pkt, (0.052 + 0.050 * c) * hs, function(s) return min(1, 0.5 + s * 5) * pelna, (1 - s) ^ 0.7 * (0.7 + 0.5 * sin(pi * min(1, s * 1.6))) end)
		end
	end
	for i, j in self.jWas do
		if not widoczna then
			j:schowaj()
		else
			local z = if i % 2 == 0 then 1 else -1
			local dol = i > 2
			local pkt = {}
			for q = 0, 18 do
				local s = q / 18
				local fa = sin(6.0 * s - t * 7 + i * 1.3) * s
				pkt[q] = if dol
					then zu * (V3(z * (0.10 + 0.22 * s), -0.18 - 0.30 * sin(2.4 * s) - 0.08 * fa, -0.46 + 1.15 * s) * hs)
					else gl * (V3(z * (0.13 + 0.34 * s ^ 0.7), 0.02 + 0.52 * sin(2.7 * s) + 0.12 * fa, -0.66 - 0.36 * sin(pi * min(1, 1.9 * s)) + 1.55 * s ^ 1.5) * hs)
			end
			j:pokaz(pkt, (if dol then 0.022 else 0.030) * hs, function(s) return pelna, 1 - 0.65 * s end)
		end
	end
end

function M:schowaj() -- pod planszami boisko stoi; krople i błyski mogłyby wyjść przed nie
	for _, k in self.krople do k.m.Transparency = 1 end
	for _, b in self.blask do b:schowaj() end
	for _, l in self.lampy do l.l.Brightness = 0 end
	for _, g in { self.jGol, self.jGolC, self.jKop, self.jWir, self.jStrz, self.zygzak } do for _, j in g do j:schowaj() end end
end

-- Plansza: głowa smoka po stronie strzelca napiera na krawędź.
function M:plansza(t, uk, kcf)
	local M, ks = uk.M, uk.ks
	local jest = t > Czas.WALKA - 0.42 and t < PEK
	local wj = 1 - udzial(Czas.WALKA - 0.42, Czas.WALKA, t) ^ 2 -- wpadają z obu stron i zderzają się na krawędzi
	local n = uk.walka * (0.010 * sin(t * 43) + 0.007 * sin(t * 71 + 1))
	local odb = 0.10 * exp(-7 * max(0, t - Czas.WALKA)) * sin(26 * max(0, t - Czas.WALKA))
	do
		local ex = uk.eA + 0.09 - 1.7 * wj - odb + n
		local gx, gy, gd = ex - 0.38 * ks, 0.31 + n, 5.0 + 2.6 * wj ^ 0.6 -- wlatuje zza kotka
		local kier = kcf:VectorToWorldSpace(V3(0.93, -0.05, 0.34).Unit)
		local gl = CFrame.lookAlong(M(gx, gy, gd), kier, kcf.UpVector) * CFrame.Angles(rad(2 * sin(t * 6)), 0, rad(3 * sin(t * 5)))
		local W = { V3(gx - 0.16, gy + 0.02, gd + 0.2), V3(gx - 0.55, gy + 0.24, max(gd + 0.2, 5.9)), V3(gx - 1.05, gy + 0.50, max(gd + 0.2, 6.7)), V3(gx - 1.60, gy + 0.28, 7.2), V3(gx - 2.10, gy - 0.25, 7.6), V3(gx - 2.70, gy - 0.80, 7.8) }
		local P = {}
		for i, w in W do P[i] = M(w.X, w.Y, w.Z) end
		self:_smok({
			jest = if jest then 1 else 0, oz = 1, sk = 0.33, zl = 0.35, gl = gl, hs = 1.42 * ks, widoczna = jest,
			kat = 27 + 7 * sin(t * 17) + 6 * uk.zryw,
			tor = function(u) -- gładka krzywa przez punkty
				local x = math.clamp(u, 0, 1) * (#P - 1)
				local i = min(#P - 2, x // 1)
				x -= i
				local a, b, c, d = P[max(1, i)], P[i + 1], P[i + 2], P[min(#P, i + 3)]
				local p = 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3)
				return p + kcf.UpVector * (0.10 * sin(u * 11 - t * 8) * gladko(0, 0.2, u))
			end,
			szer = function(u) return 0.40 * klucze(SMOK, u, 2) + 0.05 end,
			wid = function() return 1 end,
		}, t, kcf.Position)
	end
end

-- Bramka przejmuje barwy tego świata: ciepła biel, a po golu nasiąka tuszem.
function M:_bramka(x)
	x = math.floor(x * 50 + 0.5) / 50
	if x == self.zar then return end
	self.zar = x
	local br = self.sc.bramka
	for _, r in br.slupki do r.p.Color = r.k:Lerp(RGB(70, 64, 70), x) end
	br.siatka.Color = OCZKA:Lerp(RGB(96, 88, 92), x)
end

---------------------------------------------------------------- jedna chwila
function M:ustaw(t, r)
	local kcf, prawo, naKamere = r.kcf, r.prawo, r.naKamere
	local d1, d2, dk = t - U1, t - TE, t - KON
	local p = r.p
	local tuszP = gladko(1.65, 2.45, t) * (if GOL then 1 - gladko(TE + 0.9, TE + 1.5, t) else 1 - gladko(TE, TE + 0.30, t)) -- piłka nasiąknięta tuszem

	-- 0. ŚWIAT: papier rozlewa się od piłki, bramkarz trzyma wokół bramki krąg zwykłych barw
	do
		local dal = Sceneria.DALEKO or 60
		local rp = if t < 1.08 then -20 else dal * udzial(1.08, 2.60, t) ^ 2.1
		local rk
		if GOL then
			rk = mix(-20, KRAG, gladko(KL, KL + 1.0, t)) - (KRAG + 20) * gladko(PCHA, PCHA + 0.30, t)
			if t > TE + 0.12 then rk = -20 + (dal + 20) * udzial(TE + 0.12, TE + 1.75, t) ^ 1.45 end
			if t > TE + 1.75 then rp, rk = -20, -20 end
		else
			rk = mix(-20, KRAG, gladko(KL, KL + 1.0, t))
			if t > TE then rk = KRAG + (dal - KRAG) * udzial(TE, TE + 1.8, t) ^ 1.6 end
			if t > TE + 1.8 then rp, rk = -20, -20 end
		end
		if rp < 0 then rk = -20 end
		if self.swiat then self.swiat:ustaw(rp, rk) end
	end

	-- 1. PIŁKA nasiąknięta tuszem, bramka, cienie
	do
		local a, b, c = self.sc.pilka, self.pilkaT, self.szwy
		local cf = a.m.CFrame
		a.m.Transparency = if tuszP > 0.995 then 1 else 0
		b.m.Transparency = if tuszP < 0.005 then 1 else 1 - tuszP
		b.m.Size, b.m.CFrame = b.b * (2.012 * RP), cf -- piłka stoi już na boisku
		local puls = 0.86 + 0.14 * sin(t * 9)
		if widac(c, tuszP ^ 2 * puls) then c.m.Size, c.m.CFrame = c.b * (2.012 * RP), cf end
		local kx = O + F * Kot.przod(t)
		local kosci, _, _, _ = self.sc.bramkarz:_poza(t)
		local mied = kosci.LowerTorso
		local br, tu = self.obrona.BRYLA, self.obrona.tulow(t) -- obrona rzuca cień, gdy stoi nad posadzką
		local jl = gladko(0, 0.35 * br.Y, tu.Y) * exp(-0.30 * max(0, tu.Y - 0.5 * br.Y - 0.8)) * gladko(3.3, 3.7, t) * (1 - (if GOL then gladko(PCHA, PCHA + 0.1, t) else gladko(14.2, 14.6, t)))
		for i, d in {
			{ V3(kx.X, 0, kx.Z), 2.5, 1 }, { V3(p.X, 0, p.Z), 1.55, exp(-0.30 * max(0, p.Y - RP)) * (if p.Y < 0 then 0 else gladko(0, RP, p.Y)) }, { BRAMA * V3(0, 0, -1.6), 6.4, 0.55 },
			{ mied.Position * V3(1, 0, 1), 2.5 + 0.9 * abs(mied.RightVector.Y), exp(-0.35 * max(0, mied.Y - 1.1)) }, { tu.Position * V3(1, 0, 1), 0.72 * max(br.X, br.Z), jl },
		} do
			local k = self.cienie[i]
			if widac(k, d[3]) then
				k.m.Size = k.b * d[2] * V3(1.15, 1, if i == 3 or i == 5 then 0.55 else 0.8)
				k.m.CFrame = L.W((if i == 3 or i == 5 then BRAMA.Rotation else CFrame.identity) + d[1] + V3(0, 0.030 + 0.002 * i, 0))
			end
		end
		local gol = GOL and d2 >= 0
		self.sc.bramka:ustaw(HIT, if gol then klucze(UGI, t, 2) else 0, if gol then 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)) else 0, d2 * 13)
		self:_bramka(if gol then 0.55 * gladko(0, 0.12, d2) * (1 - gladko(0.5, 1.5, d2)) else 0)
	end

	-- 2. PIERWSZA KROPLA, kałuża i kręgi na posadzce
	for i, k in self.pierwsza do
		local op = 0.05 * (i - 1)
		local r = gladko(0.12 + op, 0.50 + op, t)
		local y = max(0, (t - 0.50 - op) / 0.50)
		local h = 9.4 + 0.55 * (i - 1) - 7.5 * y * y
		if r < 0.02 or h < 1.75 then
			k.m.Transparency = 1
		else
			local w = ({ 0.92, 0.30, 0.20, 0.13 })[i] * r
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * w * (1 - 0.25 * min(1, y)), k.b.Y * w * (1 + 0.8 * min(1, y)), k.b.Z * w * (1 - 0.25 * min(1, y)))
			k.m.CFrame = L.W(CF(B0.X, h, B0.Z))
		end
	end
	do
		local sprysk = 1 + 0.35 * wyjscie(udzial(U1, U1 + 0.4, t), 3)
		local r1 = 2.0 * gladko(0.98, 2.6, t) * sprysk * (1 - gladko(U1 + 0.45, U1 + 1.35, t))
		local r2 = 0
		if GOL then
			r1 += 1.45 * gladko(14.60, 15.0, t) * (1 - gladko(15.30, 15.9, t))
			r2 = 1.75 * gladko(13.55, 14.05, t) * (1 - gladko(14.60, 15.15, t))
		end
		self.koniec = self.koniec or (if GOL then pilka(13.9) else B0)
		for i, d in { { B0, r1, 0.75 }, { self.koniec, r2, 0.75 } } do
			local k = self.kaluza[i]
			if widac(k, if d[2] < 0.03 then 0 else 0.97) then
				k.m.Size, k.m.CFrame = k.b * d[2] * V3(1, 1, d[3]), L.W(CF(d[1].X, 0.045, d[1].Z + 0.15) * CFrame.Angles(0, i, 0))
			end
		end
		for i, k in self.kregi do
			local st = ({ 1.02, 1.32, 1.70, 2.15, U1, KON, TE + 0.06 })[i]
			local zy = if i <= 4 then 2.4 else ({ 1.5, 1.0, if GOL then 1.7 else 0.9 })[i - 4]
			local y = (t - st) / zy
			local kr = if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.45, 1, y)) * (if i <= 4 then 1 - gladko(U1 + 0.1, U1 + 0.7, t) else 1)
			if widac(k, 0.95 * kr) then
				local r = if i <= 4 then 0.7 + (4.6 + 0.3 * i) * wyjscie(y, 1.9) else ({ 9.0, 6.5, if GOL then 10.5 else 7.5 })[i - 4] * (0.10 + 0.90 * wyjscie(y, 3.2))
				k.m.Size = k.b * r * V3(1, 1, 0.80)
				k.m.CFrame = L.W(CF((if i <= 5 then B0 elseif i == 6 then PK else IMP) * V3(1, 0, 1) + V3(0, 0.050 + 0.003 * i, 0)) * CFrame.Angles(0, i * 1.3 + 0.35 * t, 0))
			end
		end
	end

	-- 3. TUSZ SIĘ ZBIERA: wstęgi wstają z kałuży, okrążają nogę i wpadają w piłkę
	for i, j in self.jWir do
		local a, b = los(i, 21), los(i, 22)
		local y = (t - 1.12 - 0.20 * i) / 0.95 -- czoło wstęgi 0–1, ogon 0,6 za nim
		if y <= 0 or y >= 1.6 then
			j:schowaj()
		else
			local f0 = i * 2.4 + a
			local function Q(q)
				q = math.clamp(q, 0, 1)
				local f = f0 - 5.6 * q
				local r = (1.7 + 0.5 * b) * (1 - q) ^ 0.55 + 0.25
				local sr = B0 + F * (1.9 * sin(pi * min(1, 1.15 * q))) + Z * 0.5
				return V3(sr.X + cos(f) * r, 0.08 + (2.6 + 2.1 * a) * sin(pi * q ^ 0.85) + (B0.Y + 0.3) * q, sr.Z + sin(f) * r * 0.8)
			end
			local pkt = {}
			for q = 0, 18 do pkt[q] = Q(y - 0.6 * q / 18) end
			j:pokaz(pkt, 0.34 + 0.20 * b, function(s)
				local q = y - 0.6 * s
				return if q <= 0 or q >= 1 then 0 else min(1, q * 9) * min(1, (1 - q) * 9), 0.35 + 0.65 * sin(pi * min(1, 0.1 + 0.9 * s))
			end)
		end
	end

	-- 4. JEDNO POCIĄGNIĘCIE → SMOK
	do
		local oz = ozywa(t)
		local sK = kark(t)
		local dlug = min(LB, max(0.05, sK))
		local jest = if d1 <= 0.02 or sK - dlug > DE - 0.5 then 0 else gladko(0.02, 0.07, d1)
		local hs = HS * sprezyscie(udzial(U1 + 0.40, U1 + 0.88, t)) * (1 - gladko(TE + 0.03, TE + 0.24, t))
		local faza = t * 9
		self.gl, self.hs = glowaCF(t), hs
		self:_smok({
			jest = jest, oz = oz, sk = 1, gl = self.gl, hs = hs, widoczna = hs > 0.05 and t > U1 and t < TE + 0.3,
			zl = gladko(0.05, 0.20, d1) * (1 - 0.85 * oz) * (1 - gladko(TE - 0.2, TE, t)),
			kat = (6 + 27 * gladko(U1 + 0.70, U1 + 1.15, t) + 5 * sin(t * 7) * oz) * (1 - 0.45 * gladko(KON - 0.10, KON + 0.04, t)),
			tor = function(u)
				local a = sK - u * dlug
				local q = tor(math.clamp(a, 0, DE))
				local fala = 0.55 * oz * gladko(0, 0.22, u) * (1 - gladko(DE - 9, DE - 2, a)) * gladko(0, 5, a)
				return if fala > 0.001 then q + zTablicy(NOR, math.clamp(a, 0, DE)) * (fala * sin(u * 13 - faza)) else q
			end,
			szer = function(u)
				local a = sK - u * dlug
				local w = mix(klucze(PEDZEL, u, 2) * min(1, dlug / 9 + 0.25), klucze(SMOK, u, 2), oz)
				return w * (0.30 + 0.70 * gladko(-0.5, 4, a)) * (1 - gladko(DE - 2.4, DE - 0.2, a)) + 0.001
			end,
			wid = function(u) return 1 - gladko(DE - 3.5, DE - 1.0, sK - u * dlug) end,
		}, t, kcf.Position)
	end

	-- 5. KOPNIĘCIE: języki tuszu z kałuży
	do
		local ku = (kcf.Position - B0).Unit
		for i, j in self.jKop do
			local a, b, c = los(i, 61), los(i, 62), los(i, 63)
			local x = (i - 0.5) / 16 * 2 - 1
			local y = (d1 - 0.03 * a) / (0.62 + 0.35 * b)
			local m = if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.45, 1, y))
			local kier = (F * (x * 1.15) + Y * (0.55 + 0.5 * a) + R * (0.35 * (c - 0.3))).Unit
			jezyk(j, 8, V3(B0.X, 0.1, B0.Z) + F * (x * 1.3), kier, (1.8 + 3.2 * b) * wyjscie(math.clamp(y, 0, 1), 3) * m ^ 0.4, 0.42 + 0.35 * c, m, 0.22 * (if x > 0 then -1 else 1), a * 9, t, ku, 0.18 * max(0, y))
		end
	end

	-- 6. UDERZENIE W OBRONĘ (KON) i KONIEC SMOKA (TE): kleks, języki tuszu, złote pęknięcia
	do
		local pierwsze = t < PCHA - 1
		local cel, dt, sk = if pierwsze then PK + BRAMA.ZVector * 0.5 else IMP, if pierwsze then dk else d2, if pierwsze then 0.55 elseif GOL then 1 else 0.72
		local zycie = if pierwsze then 0.78 elseif GOL then 1 else 0.50 -- w obronie tusz znika, zanim bramkarz złapie piłkę
		local ku = (kcf.Position - cel).Unit
		for i, k in self.kleks do
			local op = ({ 0.05, 0, 0.09 })[i]
			local y = (d2 - op) * (if GOL then 1 else 1.7)
			local kr = if y <= 0 then 0 else min(1, y * 22) * (1 - gladko(0.36 + 0.06 * i, 0.86 + 0.06 * i, y))
			if widac(k, kr) then
				local r = ({ 5.4, 9.2, 6.6 })[i] * (if GOL then 1 else 0.70) * (0.12 + 0.88 * wyjscie(udzial(0, 0.55, y), 4)) * (1 + 0.10 * y)
				k.m.Size = k.b * r
				k.m.CFrame = L.W(CF(IMP + ku * (-1.4 + 0.5 * i) + V3(({ 1.0, 0, -1.2 })[i], ({ 1.0, 0, 0.6 })[i] - 0.8 * y * y, 0)) * CFrame.lookAlong(ZERO, -ku) * CFrame.Angles(0, 0, i * 1.9 + 0.25 * wyjscie(udzial(0, 0.6, y), 3)))
			end
		end
		local function wieniec(tab, n0, dl0, dl1, sz) -- korona rozbryzgu: strugi w górę i na boki, zawijają się i opadają
			local pkt = {}
			for i, j in tab do
				local a, b, c, e = los(i + n0, 71), los(i + n0, 72), los(i + n0, 73), los(i + n0, 74)
				local cz = dt - 0.16 * a * sk
				local y = cz / ((0.95 + 0.45 * b) * zycie)
				if y <= 0 or y >= 1 then
					j:schowaj()
					continue
				end
				local f = -0.45 + (pi + 0.90) * (i - 0.5 + 2.2 * (a - 0.5)) / #tab -- od prawej, przez górę, do lewej
				local kier = (prawo * (cos(f) * 1.25) + Y * (sin(f) * 0.95 + 0.10) + ku * (0.9 * (c - 0.2))).Unit
				local bok = kier:Cross(ku).Unit * (if cos(f) > 0 then 1 else -1) -- zawija się na zewnątrz i w dół
				local dl = (dl0 + dl1 * b) * wyjscie(y, 3.2) * sk
				local skret = (0.9 + 2.8 * e) * (0.35 + 0.65 * y)
				local odr = 0.50 * gladko(0.30, 1, y) -- struga odrywa się od środka i leci dalej
				local P0, kat = cel + kier * (dl * odr) + V3(0, -0.6, 0), 0.25 * sin(a * 9 + cz * 4)
				for q = 0, 17 do -- łuk o rosnącej krzywiźnie, więc koniec skręca się w haczyk
					local x = q / 17
					pkt[q] = P0 - Y * (4.2 * cz * cz * (0.2 + 0.8 * x))
					kat += skret * (0.25 + 2.0 * x * x) / 17
					P0 += (kier * cos(kat) + bok * sin(kat)) * (dl * (1 - odr) / 17)
				end
				local m = min(1, y * 12) * (1 - gladko(0.55, 1, y))
				local chud = 1 - 0.55 * gladko(0.2, 0.9, y)
				j:pokaz(pkt, sz * (0.55 + 0.9 * c) * (0.4 + 0.6 * sk), function(x)
					local kula = exp(-((x - 0.91) / 0.06) ^ 2)
					return m * min(1, 0.4 + x * 6), ((1 - x) ^ 0.8 * chud * (1 + 0.25 * sin(8 * x + a * 9)) + (0.35 + 0.35 * e) * kula) * min(1, (1 - x) * 16)
				end)
			end
		end
		wieniec(self.jGol, 0, 5.0, 8.5, 0.95)
		wieniec(self.jGolC, 50, 6.0, 7.0, 0.55)
		for i, j in self.zygzak do
			local a, b = los(i, 81), los(i, 82)
			local y = (dt - 0.04 - 0.05 * a) / 0.62
			if y <= 0 or y >= 1 or pierwsze then
				j:schowaj()
			else
				local f = (i + 0.6 * a) / 7 * TAU
				local dl = (4.2 + 3.6 * b) * wyjscie(min(1, y * 2.4), 3) * (0.3 + 0.7 * sk)
				local A = cel + ku * 1.2
				j:pokaz(L.zygzak(A, A + (prawo * cos(f) + Y * sin(f)) * dl, i * 5.3, 0.55, t, 12), 0.14, function(s) return zanik(y, 0.35) * (1 - 0.4 * s), 1 - 0.7 * s end)
			end
		end
	end
	for i, k in self.mgly do -- rozwodniony tusz
		local d = ({
			{ B0 + V3(1.5, 1.4, -1), U1 + 0.03, 1.5, 4.6 }, { V3(3.4, 8.6, -3.0), U1 + 0.65, 1.5, 4.2 }, { V3(-2.6, 10.8, -2.6), U1 + 0.95, 1.5, 4.0 },
			{ IMP + V3(-2, 2, 1), TE + 0.02, 1.9, 8.0 }, { IMP + V3(2, 4, 0), TE + 0.12, 2.2, 7.0 }, { IMP + V3(-5, 0.5, 2.5), TE + 0.18, 2.0, 5.5 },
			{ if GOL then ODC + V3(1.5, -2.5, -0.8) else PK + V3(-2, 1, 0), if GOL then ZNIKA + 0.05 else KON, 1.2, 4.6 },
		})[i]
		local slabo = not GOL and i > 3 and i < 7
		local y = (t - d[2]) / (d[3] * (if slabo then 0.45 else 1))
		if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 7) * (1 - gladko(0.25, 1, y)) * (if slabo then 0.5 else 0.85)) then
			k.m.Size = k.b * (d[4] * (0.35 + 0.65 * wyjscie(y, 2.6)))
			k.m.CFrame = L.W(naKamere * CFrame.Angles(0, 0, i * 0.8 + 0.3 * y) + d[1] + V3(0.8 * y, 0.9 * y, 0))
		end
	end

	-- 7. PIECZĘĆ po golu: spada na papier powietrza, drga i zostaje, potem schnie
	if GOL then
		local e = t - PIEC
		local kr = gladko(-0.13, -0.02, e) * (1 - gladko(ZNIKA, ZNIKA + 0.62, t))
		local sk = 4.15 * (1 + 0.85 * (1 - udzial(-0.15, 0, e)) ^ 1.5) * (1 + (if e > 0 then 0.06 * exp(-9 * e) * sin(34 * e) else 0)) * (1 + 0.05 * gladko(ZNIKA, ZNIKA + 0.62, t))
		local cf = CFrame.lookAt(ODC, KAM.Position) * CFrame.Angles(0, pi, 0) * CFrame.Angles(0, rad(-6), rad(6 + (if e > 0 then 3 * exp(-8 * e) * sin(30 * e) else 0) + 0.6 * sin(t * 1.6))) + V3(0, 0.10 * sin(t * 1.9), 0)
		for i, k in self.pieczec do
			if widac(k, kr * (if i == 1 then 0.92 else 1)) then
				k.m.Size = V3(k.b.X * sk, k.b.Y * sk, k.b.Z)
				k.m.CFrame = L.W(cf * CF(0, 0, 0.25 * i))
			end
		end
	end

	-- 8. KROPLE
	for i, k in self.krople do
		local q, w = kropla(i, t)
		if not q or w < 0.02 then
			k.m.Transparency = 1
		else
			local wst = kropla(i, t - 0.012)
			local q2 = wst or kropla(i, t + 0.012)
			local v = if not q2 then Y elseif wst then q - q2 else q2 - q
			local pr = v.Magnitude / 0.012
			local wyd = 1 + 0.045 * min(22, pr)
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * w, k.b.Y * w * wyd, k.b.Z * w)
			k.m.CFrame = L.W(wzdluz(q, if pr > 0.1 then -v.Unit else Y)) -- czubek ciągnie się z tyłu
		end
	end
	for i, j in self.jStrz do -- smuga tuszu za łapą
		local y = (t - STRZ + 0.04 - 0.05 * i) / 0.42
		if y <= 0 or y >= 1 or not DLON[1] then
			j:schowaj()
		else
			local pkt = {}
			for q = 0, 10 do
				local s = q / 10
				local d = 0.46 * y * (1 - 0.75 * s)
				pkt[q] = DLON[3] + V3(-6.5 * d, (3.8 - 1.2 * i) * d - 5.5 * d * d, 1.4 * d)
			end
			j:pokaz(pkt, 0.17, function(s) return zanik(y, 0.35), 0.35 + 0.65 * sin(pi * s) end)
		end
	end

	-- 9. POŚWIATY I ŚWIATŁO
	local Q = self.blask
	local ku = (kcf.Position - p).Unit
	local function blysk(d, szybko) return if d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
	local wyb1, wyb2 = blysk(d1, 10), blysk(d2, 7)
	local pcha = gladko(KON, KON + 0.1, t) * (1 - gladko(PCHA, PCHA + 0.1, t))
	Q[1]:dysk(p - ku * 0.9, prawo, 1.75 + 0.10 * sin(t * 6), 0.52 * tuszP * (1 - 0.6 * pcha))
	Q[2]:dysk(self.gl * (V3(0.30, 0.15, -0.17) * self.hs), prawo, 0.24 * self.hs, if self.hs > 0.2 and t > U1 then 0.60 * ozywa(t) else 0) -- żar oka
	Q[3]:dysk(B0 + F * 0.5 + ku * 1.2, prawo, 1.0 + 2.2 * wyb1, if d1 > -0.05 and d1 < 0.7 then 0.85 * wyb1 else 0)
	local ki = (kcf.Position - IMP).Unit
	Q[4]:dysk(IMP + ki * 1.6, prawo, 2.0 + 3.4 * wyb2, if d2 > -0.05 and d2 < 1 then 0.75 * wyb2 else 0)
	Q[5]:dysk(IMP + ki * 1.9, prawo, 0.9 + 1.8 * wyb2, if d2 > -0.05 and d2 < 1 then 0.95 * wyb2 else 0)
	self.lampy[1].a.CFrame, self.lampy[1].l.Brightness = L.W(CF(p + V3(0, 0.3, 1.8))), 0.55 * tuszP
	self.lampy[2].a.CFrame, self.lampy[2].l.Brightness = L.W(CF(IMP + BRAMA.ZVector * 3)), if d2 > -0.05 and d2 < 1.2 then 1.4 * wyb2 else 0
end

function M:sila(t) -- 0–1: jak mocno świeci ta chwila
	local function blysk(d, szybko) return if d < -0.05 then 0 elseif d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
	local leci = if t > U1 and t < TE + 0.5 then 1 - gladko(TE, TE + 0.5, t) else 0
	return max(blysk(t - U1, 10), 0.35 * leci, blysk(t - TE, 7), blysk(t - KON, 6))
end
return M
