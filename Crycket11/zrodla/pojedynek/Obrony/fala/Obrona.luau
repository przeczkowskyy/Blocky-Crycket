--!native
--!optimize 2
-- OBRONA „TIDAL CLAW”: bramkarz wyciąga rękawice do księżyca, zza bramki wyrasta fala, a jej grzywa jest kocią łapą, która łapie piłkę.
-- Po obronie łapa zamyka się na piłce, opada i niesie bramkarza jak deskę; po golu pęka, a bramkarz dostaje wiadrem wody.
-- Umowa jest w Crycket11/KONTRAKT.md. Obrona nie wie, co leci: bierze tylko położenie piłki (r.p).
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local Czas = require(script.Parent.Czas)
local Fala = require(script.Parent.CzasFali)
local U = require(script.Parent.Uklad)
local Kot = require(script.Parent.Kot)
local Sceneria = require(script.Parent.Sceneria)
local Woda = require(script.Parent.Woda)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local X, Y, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zero
local TAU = 2 * pi
local M = {}
M.__index = M
M.WODA = true -- znacznik dla strzału: ogień moknie i dymi parą, a piłkę po golu odnosi mała fala
local GOL, KL, KON, PEK, WRACA = Czas.GOL, Czas.KL, Czas.KON, Czas.PEK, Czas.WRACA
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili łapa siłuje się z piłką
local NIGDY = 1e3
local LAP, RZUT, WIADRO, OTRZ = Czas.LAP or NIGDY, Czas.RZUT or NIGDY, Fala.WIADRO, Czas.OTRZ or NIGDY
local LS = 4.4 -- wielkość łapy z wody
local RP, B0, BRAMA, STOI, PK = U.RP, U.B0, U.BRAMA, U.STOI, U.PK
local GDZIE = STOI * V3(2.0, 0, 1.3) -- tu stoi bramkarz
local LAPA0 = V3(-1.2, 0.15, 4.4) -- nadgarstek łapy po uderzeniu, w układzie bramki (StylObrony.PK leży w jej poduszce)
local NIES0, NIES1 = 13.85, WRACA -- (gol) mała fala niesie piłkę z bramki pod nogi strzelca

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

---------------------------------------------------------------- fala: klucze w układzie bramki. Łapa: nadgarstek x, y, z, pochył, przechył, zgięcie palców, wielkość
local LAPA_K = {
	{ 2.90, 2.2, 0.5, -6.4, -10, 0, 86, 0.02 },
	{ 3.30, 1.9, 4.6, -6.4, -16, 6, 84, 0.10 },
	{ 3.62, 1.1, 7.7, -4.8, -10, 12, 66, 0.62 },
	{ 3.98, 0.1, 8.9, -2.8, -2, 16, 14, 1.06 }, -- piana otwiera się w łapę
	{ Fala.PELNA, -0.1, 9.0, -2.4, 2, 15, 8, 1.00 },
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
	{ Fala.PELNA, 4.8, 4.4, -9.4, 4.4, 8.5, -8.2, 2.2, 9.9, -5.4 },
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

---------------------------------------------------------------- co widzi strzał: jedna wielka łapa, kolumna wody za nią i wysoki garb fali
function M.lapy(t) -- fala ma jedną łapę, więc oba układy są te same: środek poduszek, +Y ku palcom, +Z ku piłce
	local cf, _, sk = lapaCF(t)
	local d = cf * CF(0, 0.80 * sk, 0.58 * sk)
	return { d, d }
end
-- Walce do owijania: szyja fali tuż za nadgarstkiem i wyżej, na garbie.
local SZYJA = { { 0.90, 0.80, 1.75, 3.0 }, { 0.80, 0.68, 2.0, 3.2 } } -- od u do u, pół grubości, długość
function M.nadgarstki(t)
	local P, w = falaPunkty(t), {}
	local mal = klucze(LAPA_K, t, 8)
	for i, d in SZYJA do
		local a, b = falaTor(P, d[1]), falaTor(P, d[2])
		local y = (b - a).Unit
		local x = (BRAMA.XVector - y * BRAMA.XVector:Dot(y)).Unit
		w[i] = { cf = CFrame.fromMatrix((a + b) / 2, x, y), bok = d[3] * mal, dl = d[4] * mal }
	end
	return w
end
M.BRYLA = V3(8.6, 6.0, 4.6) -- garb fali za bramką: tyle owija strzał, który zaciska się na obronie
function M.tulow(t)
	local P = falaPunkty(t)
	local a, b = falaTor(P, 0.12), falaTor(P, 0.50)
	local y = (b - a).Unit
	local x = (BRAMA.XVector - y * BRAMA.XVector:Dot(y)).Unit
	return CFrame.fromMatrix((a + b) / 2, x, y)
end

---------------------------------------------------------------- piłka po obronie: wyskakuje z wody w rękawice, potem wyrzut do strzelca
local rece -- gdzie bramkarz trzyma piłkę: chwyt i wyrzut
local function chwyty(bramkarz)
	rece = rece or { bramkarz:pilka(LAP), bramkarz:pilka(RZUT) }
	return rece
end
function M.pilka(t, bramkarz)
	local rk = chwyty(bramkarz)
	if t < LAP then
		local x = udzial(PCHA, LAP, t)
		return PK:Lerp(rk[1], x) + Y * (4 * 1.5 * x * (1 - x))
	elseif t <= RZUT then
		return bramkarz:pilka(t)
	end
	local x = udzial(RZUT, WRACA, t)
	return rk[2]:Lerp(V3(B0.X, RP, B0.Z), x) + Y * (4 * 2.6 * x * (1 - x))
end
M.WSTRZASY = if GOL then { { PCHA, 0.36 }, { WIADRO, 0.12 } } else { { PCHA, 0.34 }, { LAP, 0.12 } }

---------------------------------------------------------------- krople: numer i chwila → położenie, wielkość
local GR = 17
local GLOWA = STOI * V3(3.3, 3.0, -1.5) -- głowa siedzącego bramkarza (dokładniej liczona przy budowie)
local SURF = { { 11.12, 3.1, 0 }, { 11.36, 2.0, 1.00 }, { 11.62, 0.7, 1.42 }, { 11.98, -0.75, 1.02 }, { 12.30, -1.75, 0.40 }, { 12.62, -2.6, 0 } } -- czas, x, wysokość fali pod bramkarzem
local FPK = nil -- fala w chwili pęknięcia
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
		local d = t - Fala.MOON - 0.10 - 1.25 * a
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
	for i = 1, 11 do -- piłka znika w łapie albo fala pęka
		local a, b, c = los(i, 141), los(i, 142), los(i, 143)
		if GOL then
			p(PCHA - 0.22 + 0.12 * a, naFali(0.08 + 0.88 * (i - 0.5) / 11), V3(16 * (a - 0.5), 0.5 + 7.5 * b, 5 * (c - 0.3)), 1.9 + 1.4 * c, 1.05 + 0.75 * b)
		else
			p(PCHA + 0.02 + 0.03 * i * b, PK + V3(2.4 * (a - 0.75), 2 * (b - 0.4), 0.3), V3(-9.0 + 7 * a, 2.0 + 5.0 * b, 0.6 * c), 0.85 + 0.80 * c, 0.75 + 0.55 * b)
		end
	end
	if GOL then
		for i = 1, 4 do local a = los(i, 151) p(PEK - 0.12 + 0.12 * i, PK + V3(3 * (a - 0.5), 2.5 * los(i, 152), 0.2), V3(-1 + 3 * a, 3.5, 0.5), 0.75 + 0.4 * a, 0.8) end
	end
end

---------------------------------------------------------------- budowa
local NKEP, NJ = 24, 13
function M.nowy(dom, sc)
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
	if GOL then
		local ps = sc.bramkarz:_poza(WIADRO)
		GLOWA = ps.Head * V3(0, 1.45 * Kot.SKALA, 0)
	else
		chwyty(sc.bramkarz)
	end
	-- KSIĘŻYC: turkusowa tarcza tuż przed tarczą ze scenerii, z własnym odbiciem. Świat z innym księżycem podaje swój w Sceneria.KSIEZYC = { cf, promień }, a świat bez księżyca: false.
	if Sceneria.KSIEZYC ~= false then
		local ks = Sceneria.KSIEZYC or { CFrame.lookAt(V3(17, 42, -172), V3(1, 5, 24)) * CFrame.Angles(0, pi, 0), 17.3 }
		local cf = ks[1] * CF(0, 0, 1.5)
		s.ksiezyc = kopie(S.ksiezyc(RGB(206, 255, 244), RGB(120, 214, 212), RGB(70, 230, 226), "KsiezycWody"), "KsiezycWody", 2)
		for q, x in s.ksiezyc do x.m.Size, x.m.CFrame = x.b * ks[2], if q == 1 then cf else Sceneria.odbij(cf) end
	end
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
	s.plamaW = siatka(S.plamaWody(), "PlamaWody")
	s.blask = {}
	for i, c in { RGB(70, 226, 230), RGB(70, 226, 230), RGB(226, 255, 252) } do s.blask[i] = L.Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.lampaZ = L.zaczep(o)
	local l = Instance.new("PointLight")
	l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(110, 236, 236), false, 0, 14, s.lampaZ
	s.lampa = l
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
function M:_lapaWody(jest, cf, sk, zg, rozst)
	pelny(self.wDlon, jest, sk, cf)
	for i, k in self.wPalce do
		local p = Woda.PALCE[i]
		pelny(k, jest, sk * p[4], if jest then cf * CF(p[1] * sk * rozst, p[2] * sk, 0.02 * sk) * CFrame.Angles(0, 0, rad(p[3] * rozst)) * CFrame.Angles(rad(zg), 0, 0) else cf)
	end
end
-- Plansza bramkarza: łapa z wody napiera na krawędź.
function M:plansza(t, uk, kcf)
	local cf, sk, jest = U.lapaNaPlanszy(1, t, uk, kcf, Czas)
	sk *= 1.043
	self:_lapaWody(jest, cf * CF(0, -0.92 * sk, 0), sk, 16 + 14 * uk.zryw + 4 * sin(t * 6), 1.0)
end

---------------------------------------------------------------- jedna chwila
local POD_PLANSZA = { "krople", "bryly", "para", "kepki", "lzy", "blask" }
function M:schowaj()
	for _, n in POD_PLANSZA do
		for _, k in self[n] do
			if k.m then k.m.Transparency = 1 else k:schowaj() end
		end
	end
	self.lampa.Brightness = 0
	self.fala:schowaj()
end
local function blysk(d, szybko) return if d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
function M:ustaw(t, r)
	local kcf, prawo, p, przod = r.kcf, r.prawo, r.p, r.przod
	local dk, dp = t - KON, t - PCHA
	local wcf, wzg, wsk = lapaCF(t)
	local jestFala = t > Fala.FALA and t < KONIEC_FALI
	local ros = gladko(Fala.FALA, 3.85, t) * (if GOL then 1 else 1 - gladko(PCHA + 0.12, KONIEC_FALI, t))
	do
		local przyplyw = gladko(Fala.MOON, Fala.MOON + 0.70, t) * (1 - gladko(14.20, 15.20, t))
		if self.ksiezyc then
			self.ksiezyc[1].m.Transparency = if przyplyw < 0.01 then 1 else 1 - 0.98 * przyplyw
			self.ksiezyc[2].m.Transparency = 1 - 0.28 * przyplyw
		end
	end

	-- 1. FALA: gruby strumień zza bramki, na końcu łapa z piany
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

	-- 2. WODA NA DACHU: tafla, kręgi, wielkie krople, mała fala, wiadro
	do
		local r = 13.5 * wyjscie(udzial(Fala.MOON, 4.4, t), 2.4) * (1 - gladko(14.20, 15.45, t) ^ 1.3)
		if widac(self.tafla, if r < 0.1 then 0 else 0.62) then
			self.tafla.m.Size, self.tafla.m.CFrame = self.tafla.b * r * V3(1.15, 1, 0.80), CF((BRAMA * V3(-1.5, 0, 2.5)) * V3(1, 0, 1) + V3(0, 0.035, 0)) * CFrame.Angles(0, 0.10 * sin(t * 1.3), 0)
		end
		local kr2 = if GOL then { WIADRO, WIADRO + 0.14, GLOWA, 5.5 } else { 11.40, 12.34, STOI * V3(-1.7, 0, 2), 5.0 }
		for i, d in {
			{ KL, GDZIE, 6.5, 1.1 }, { KL + 0.16, GDZIE, 9.0, 1.3 }, { Fala.MOON + 0.35, GDZIE, 11.0, 1.6 }, { Fala.MOON + 0.80, GDZIE, 12.0, 1.7 }, { KON, PK, 9.0, 1.1 }, { KON + 0.12, PK, 6.0, 1.0 },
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
	do -- mała fala: niesie bramkarza po obronie albo piłkę po golu (tę prowadzi strzał, od NIES0 do NIES1)
		local k = self.grzbiet
		if GOL then
			local y = udzial(NIES0 - 0.15, NIES1 + 0.35, t)
			local h = sin(pi * y) ^ 0.6 * (if y > 0 and y < 1 then 1 else 0)
			pelny(k, h > 0.03, 1, CF())
			if h > 0.03 then
				local st = (V3(B0.X, 0, B0.Z) - (BRAMA * V3(-0.6, 0, -1)) * V3(1, 0, 1)).Unit
				k.m.Size = V3(k.b.X * 2.6, k.b.Y * 1.35 * h, k.b.Z * 1.8)
				k.m.CFrame = L.W(CFrame.lookAlong(V3(p.X, 0.02, p.Z) - st * 0.55, -st))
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
			self.czapka.m.CFrame = self.sc.bramkarz.glowaCF * CF(0, 1.56 * sk, 0.06 * sk)
		end
	end
	do
		local r = if GOL then 2.6 * wyjscie(udzial(WIADRO, WIADRO + 0.5, t), 3) * (1 - gladko(14.35, 15.1, t)) else 0
		if widac(self.kaluza, if r < 0.05 then 0 else 0.95) then self.kaluza.m.Size, self.kaluza.m.CFrame = self.kaluza.b * r * V3(1.1, 1, 0.82), CF(GLOWA.X - 0.2, 0.10, GLOWA.Z + 0.6) end
	end

	-- 3. UDERZENIA: strugi wody i para
	do
		-- korona rozbryzgu: grube łzy wody wylatują promieniście i opadają łukiem
		local wC, wD, wS, wZ -- środek, czas, wielkość, życie
		if GOL and t > WIADRO - 0.2 then
			wC, wD, wS, wZ = GLOWA + Y * 0.2, t - WIADRO, 1.25, 0.62
		elseif t > PCHA - 1 then
			wC, wD, wS, wZ = BRAMA * V3(0.2, 5.6, 3.0), if GOL then dp + 0.03 else -1, 3.4, 1.05
		else
			wC, wD, wS, wZ = PK - BRAMA.ZVector * 0.2, dk, 2.0, 0.80
		end
		local praw = t < PCHA - 1 -- przy pierwszym uderzeniu woda leci w prawo, strzał w lewo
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

	-- 4. KROPLE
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


	-- 5. PLAMA WODY, POŚWIATY, ŚWIATŁO
	if widac(self.plamaW, 0.85 * ros * (if jestFala then 1 else 0)) then self.plamaW.m.Size, self.plamaW.m.CFrame = self.plamaW.b * 13 * V3(1.1, 1, 0.8), CF(V3(wcf.X, 0.050, wcf.Z):Lerp((BRAMA * V3(2, 0.050, -4)), 0.4)) end
	local Q = self.blask
	local wybP, klasn, wybL = blysk(dp, 7), blysk(t - KL, 7), blysk(t - LAP, 6)
	przod(Q[1], GDZIE + V3(0, 3.1, 0) + BRAMA.ZVector * 1.2, 1.2 + 2.4 * klasn, if t > KL - 0.05 and t < KL + 1 then 0.95 * klasn else 0, 0.6)
	przod(Q[2], if GOL then BRAMA * V3(-0.6, 5.0, 4.0) else PK, 2.4 + 5.0 * wybP, if dp > -0.05 and dp < 1 then 0.85 * wybP else 0, 1.6)
	przod(Q[3], if rece then rece[1] else PK, 1.0 + 2.8 * wybL, if not GOL and t > LAP - 0.05 and t < LAP + 1 then 0.95 * wybL else 0, 1.3)
	self.lampaZ.CFrame = CF(GDZIE + V3(0, 3.4, 0) + BRAMA.ZVector * 3)
	self.lampa.Brightness = 0.7 * ros * (if jestFala then 1 else 0) + (if t > KL - 0.05 then 0.9 * klasn else 0) + (if not GOL and t > LAP - 0.05 then wybL else 0)
end

function M:sila(t)
	return max(if t > KL - 0.05 then 0.5 * blysk(t - KL, 7) else 0, if t > PCHA - 0.05 then 0.8 * blysk(t - PCHA, 7) else 0)
end
return M
