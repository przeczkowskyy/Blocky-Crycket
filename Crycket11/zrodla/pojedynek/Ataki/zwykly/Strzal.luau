--!native
--!optimize 2
-- ZWYKŁY STRZAŁ (gracz bez skilla): kurz spod łap, miękka smuga za piłką i białe kreski pędu. Bez mocy, ma być po prostu przyjemny.
-- Pasuje do każdej obrony: pod piłką w siłowaniu sypie się pył, a po golu piłka wpada do siatki i wraca do kotka.
-- Przeciw zwykłemu bramkarzowi (Czas.SZYBKO) nie ma siłowania, a po golu piłka zostaje przed bramką.
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local gladko, udzial, wyjscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.mix, L.los, L.klucze
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt
local TAU, Y = 2 * pi, Vector3.yAxis
local M = {}
M.__index = M

local GOL, D, SZYBKO = Czas.GOL, Czas.D, Czas.SZYBKO
local U1, KON, WRACA = Czas.U1, Czas.KON, Czas.WRACA
local PCHA = if GOL then Czas.KR else Czas.SM -- koniec siłowania
local TE = if GOL then Czas.U2 else 99 -- piłka w siatce
local NIES = 13.85 -- po golu piłka odbija się z bramki do kotka
local RP, B0, T, F, R, PK, BRAMA, HIT = U.RP, U.B0, U.T, U.F, U.R, U.PK, U.BRAMA, U.HIT
local KREM, BIEL, KORAL = RGB(255, 238, 208), RGB(255, 252, 244), RGB(255, 142, 112)

---------------------------------------------------------------- tor piłki: 0–1 do obrony, 1–2 do siatki
local DL = ((PK - B0) * V3(1, 0, 1)).Magnitude
local C1, C2 = B0 + F * (0.30 * DL) + V3(0, 2.6, 0) + R * 1.5, PK - F * (0.32 * DL) + V3(0, 1.5, 0) + R * 1.1
local C3 = PK + (PK - C2).Unit * (0.45 * (T - PK).Magnitude)
local KRES = if GOL then 2 else 1
local function tor(u)
	if u <= 1 then
		local q = 1 - u
		return B0 * (q * q * q) + C1 * (3 * q * q * u) + C2 * (3 * q * u * u) + PK * (u * u * u)
	end
	u -= 1
	return PK * ((1 - u) * (1 - u)) + C3 * (2 * u * (1 - u)) + T * (u * u)
end
local function kierunek(u) return (tor(min(KRES, u + 0.01)) - tor(max(0, u - 0.01))).Unit end
local LOT = if SZYBKO
	then { { U1 - 0.3, -0.36 }, { U1, 0 }, { 1.30, 0.33 }, { 1.70, 0.62 }, { 2.05, 0.82 }, { KON, 1 }, { KON + 0.2, 1.12 } }
	else { { U1 - 0.35, -0.40 }, { U1, 0 }, { 3.45, 0.34 }, { 3.90, 0.60 }, { 4.35, 0.78 }, { 4.72, 0.90 }, { KON, 1 }, { KON + 0.2, 1.08 } }
local function gdzie(t)
	if t <= KON then return math.clamp(klucze(LOT, t, 2), 0, 1) end
	return if GOL then 1 + udzial(PCHA, TE, t) ^ (if SZYBKO then 1 else 1.4) else 1
end
local N = kierunek(1) -- w tę stronę piłka napiera
local NB = N:Cross(Y).Unit
local NG = NB:Cross(N)
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od murawy
	for _ = 1, 5 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz)
end
local UGI = { { TE, 0 }, { TE + 0.10, 1.0 }, { TE + 0.24, 1.30 }, { TE + 0.54, -0.05 }, { TE + 0.82, 0.14 }, { TE + 1.16, 0 } } -- ugięcie siatki
local ZWALNIA = if SZYBKO then 1.6 else 1
local function wSiatce(t) -- siatka łapie piłkę, potem opad i niskie odbicia; w krótkim pojedynku piłka wytacza się przed bramkę
	local q = t - TE
	local z = HIT.Z + RP - klucze(UGI, min(t, TE + 0.24), 2)
	local do_ = if SZYBKO then 2.6 - (HIT.Z + RP - 1.30) else 1.6
	z += do_ * wyjscie(udzial(0.24, 1.5 * ZWALNIA ^ 0.3, q), 2)
	return BRAMA * V3(HIT.X + (if SZYBKO then 0.3 else 0.7) * wyjscie(udzial(0.28, 1.7, q), 2), skoki(HIT.Y, 0, if SZYBKO then 24 else 17, RP, max(0, q - 0.22), 0.42), z)
end
function M.pilka(t)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(U1 - 0.5, U1 - 0.1, t)), B0.Z)
	elseif t <= KON then
		return tor(gdzie(t))
	elseif t <= PCHA then -- siłowanie: piłka drży na obronie i co chwilę mocniej na nią napiera
		local k = gladko(KON, KON + 0.25, t) * (1 - gladko(PCHA - 0.12, PCHA, t))
		local d = (0.03 + 0.04 * udzial(KON, PCHA, t)) * k
		return PK + NB * (d * sin(t * 43)) + NG * (d * sin(t * 57 + 1)) + N * (0.10 * k * sin(t * 11))
	elseif not GOL then -- do WRACA prowadzi ją obrona, potem podskakuje u nóg strzelca
		return V3(B0.X, skoki(RP, 4.2, 26, RP, max(0, t - WRACA), 0.40), B0.Z)
	elseif t <= TE then
		return tor(gdzie(t))
	end
	if t < NIES or SZYBKO then return wSiatce(t) end
	local C = V3(B0.X, RP, B0.Z)
	if t < WRACA then
		local x = udzial(NIES, WRACA, t)
		return wSiatce(NIES):Lerp(C, mix(x, x * x * (3 - 2 * x), 0.5)) + Y * (3.2 * sin(pi * x))
	end
	return C + Y * (skoki(RP, 3.4, 26, RP, t - WRACA, 0.40) - RP)
end
local OBR = { { 0, 0 }, { U1 - 0.1, 0 }, { U1, 0.2 }, { U1 + 0.25, 4 }, { KON, 19 } }
for _, w in if SZYBKO
	then (if GOL then { { TE, 22 }, { TE + 0.25, 23 }, { TE + 1.9, 29 } } else { { Czas.LAP + 0.1, 19.6 }, { Czas.RZUT, 6 * pi + 1.2 }, { WRACA, 10 * pi } })
	else { { PCHA, 62 } }
do table.insert(OBR, w) end
if not SZYBKO then
	for _, w in if GOL then { { TE, 66 }, { TE + 0.25, 67 }, { TE + 1.4, 64 }, { NIES, 20 * pi }, { WRACA + 0.1, 14 * pi }, { D, 14 * pi } } else { { Czas.LAP, 20 * pi }, { Czas.RZUT, 20 * pi }, { WRACA, 24 * pi }, { D, 24 * pi } } do table.insert(OBR, w) end
end
function M.obrot(t) return CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2) end
M.WSTRZASY = { { U1, 0.12 }, { KON, if SZYBKO then 0.10 else 0.18 } }
if GOL then table.insert(M.WSTRZASY, { TE, 0.20 }) end

---------------------------------------------------------------- kurz: kremowe kulki, które rosną, zwalniają i kurczą się do zera
local PYL = {} -- { chwila, miejsce, prędkość, wielkość, życie, barwa, opór }
do
	local ziarno = 0
	local function pyl(ile, t0, p, kier, rozrzut, w, zyje, barwa)
		for _ = 1, ile do
			ziarno += 1
			local a, b, c = los(ziarno, 1.3), los(ziarno, 2.7), los(ziarno, 4.1)
			local f = a * TAU
			table.insert(PYL, { t0 + 0.05 * b, p + V3(cos(f), 0.2 * c, sin(f)) * (0.25 * w), kier + V3(cos(f) * rozrzut, (0.35 + 0.65 * b) * rozrzut, sin(f) * rozrzut), w * (0.65 + 0.6 * c), zyje * (0.75 + 0.5 * b), if barwa then barwa elseif c > 0.5 then KREM else BIEL })
		end
	end
	local K = require(script.Parent.Kot).SKALA
	local wsp = if SZYBKO then 0.967 else 1
	local function krok(klucz, x, z) pyl(3, U1 - (3.0 - klucz) * wsp, U.O + F * x + R * (0.3 * K * z) + V3(0, 0.12, 0), F * -1.8, 1.3, 0.50, 0.50) end
	krok(2.42, if SZYBKO then -3.05 else -3.62, 1)
	krok(2.74, -2.5, -1)
	pyl(11, U1, V3(B0.X, 0.18, B0.Z), F * -2.6, 3.4, 0.86, 0.62) -- kopnięcie: obłok zostaje tam, gdzie leżała piłka
	pyl(3, U1 + 0.02, V3(B0.X, 0.4, B0.Z) + F * 0.6, F * 7, 1.6, 0.52, 0.50)
	pyl(if SZYBKO then 5 else 7, KON, PK - N * 0.6, N * -3, 4.2, 0.46, 0.50)
	if GOL then pyl(6, TE + (if SZYBKO then 0.72 else 0.86), BRAMA * V3(HIT.X + 0.8, 0.15, -0.2), Vector3.zero, 2.2, 0.55, 0.55) end -- piłka uderza o murawę w bramce
end
local ILE_SIL = if SZYBKO then 0 else 9 -- pył w siłowaniu: każda kulka wraca w kółko
local function pylek(i, t) -- → miejsce, wielkość, barwa
	if i <= #PYL then
		local x = PYL[i]
		local d = t - x[1]
		if d <= 0 or d >= x[5] then return nil end
		local s = d / x[5]
		local h = (1 - exp(-5 * d)) / 5 -- szybko wyhamowuje
		return x[2] + x[3] * h + Y * (0.35 * d), x[4] * gladko(-0.05, 0.22, s) * (1 - gladko(0.35, 1, s)), x[6]
	end
	i -= #PYL
	local okres = 0.62 + 0.14 * los(i, 6.1)
	local fz = (t - KON - 0.15) / okres + i / ILE_SIL
	local obieg, s = math.floor(fz), fz % 1
	local pocz = t - s * okres
	if pocz < KON + 0.1 or pocz > PCHA - 0.1 then return nil end
	local f = (los(i, obieg + 0.5) + i / ILE_SIL) * TAU
	local v = (NB * cos(f) + NG * sin(f)) * (2.6 + 1.6 * los(i, obieg + 2.5)) - N * 2.4
	local d = s * okres
	return PK + (NB * cos(f) + NG * sin(f)) * 0.75 + v * ((1 - exp(-3 * d)) / 3) + Y * (0.5 * d), 0.34 * gladko(0, 0.2, s) * (1 - gladko(0.35, 1, s)), if i % 3 == 0 then KORAL elseif i % 3 == 1 then KREM else BIEL
end

---------------------------------------------------------------- budowa
function M.nowy(dom, sc)
	local s = setmetatable({ sc = sc }, M)
	local o = sc.kotwica
	do -- cukierkowa piłka z łatami, ta sama co na boisku
		s.kulki = {}
		for i = 1, #PYL + ILE_SIL do
			local p = Instance.new("Part")
			p.Name, p.Shape, p.Size, p.Color, p.Material, p.Transparency = "Kurz" .. i, Enum.PartType.Ball, V3(0.5, 0.5, 0.5), if i <= #PYL then PYL[i][6] else KREM, Enum.Material.SmoothPlastic, 1
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Parent = true, false, false, false, false, dom
			s.kulki[i] = p
		end
	end
	s.obr = {}
	for i = 1, 3 do
		local m = S.krag({ { 0.70, KREM, 0 }, { 0.86, KREM, 0.34 }, { 0.945, BIEL, 0.80 }, { 1, KREM, 0 } }, 48)
		m.Name, m.Transparency, m.Parent = "Krag" .. i, 1, dom
		s.obr[i] = { m = m, b = m.Size }
	end
	s.smuga = L.Wstega.nowa(o, 12, { { w = 1.9, k0 = KORAL, k1 = RGB(255, 190, 160), a = 0.30, z = -0.3 }, { w = 0.9, k0 = BIEL, k1 = KREM, a = 0.55 } })
	s.kreski = {}
	for i = 1, 4 do s.kreski[i] = L.Wstega.nowa(o, 5, { { w = 1, k0 = BIEL, k1 = KREM, a = 0.7 } }) end
	s.blask = { L.Smuga.nowa(o, BIEL, KREM, 0.3, true, 0.8), L.Smuga.nowa(o, BIEL, KORAL, 0.3, true, 0.7) }
	return s
end
function M:schowaj()
	for _, k in self.kulki do k.Transparency = 1 end
	for _, k in self.obr do k.m.Transparency = 1 end
	self.smuga:schowaj()
	for _, w in self.kreski do w:schowaj() end
	for _, b in self.blask do b:schowaj() end
end
function M:plansza() end

---------------------------------------------------------------- jedna chwila
function M:ustaw(t, r)
	for i, k in self.kulki do
		local p, w, barwa = pylek(i, t)
		if not p or w < 0.02 then
			k.Transparency = 1
		else
			k.Transparency, k.Size, k.Color = 0, V3(w, w, w), barwa
			k.CFrame = L.W(CF(p.X, max(p.Y, 0.3 * w), p.Z))
		end
	end
	-- smuga: ciągnie się za piłką, przy obronie wsiąka w piłkę
	local lot = gladko(U1 + 0.02, U1 + 0.16, t) * (1 - gladko(KON - 0.02, KON + 0.22, t))
	local lot2 = if GOL then gladko(PCHA, PCHA + 0.08, t) * (1 - gladko(TE + 0.02, TE + 0.26, t)) else 0
	local kr = if SZYBKO and GOL then gladko(U1 + 0.02, U1 + 0.16, t) * (1 - gladko(TE + 0.02, TE + 0.26, t)) else max(lot, lot2)
	if kr > 0.01 then
		local od = if lot2 > lot and not SZYBKO then PCHA else U1
		local dl = if SZYBKO then 0.34 else 0.40
		self.smuga:pokaz(function(x)
			local q = t - dl * x
			return tor(math.clamp(gdzie(min(max(q, od), TE)), 0, KRES))
		end, function(x) return RP * (1.15 - 0.95 * x), kr * (1 - x) ^ 1.2 * 0.95 end)
		for i, w in self.kreski do -- kreski pędu dookoła toru
			local f = i / 4 * TAU + 0.5
			local op = 0.10 + 0.16 * los(i, 3.3) + 0.03 * sin(t * 9 + i)
			w:pokaz(function(x)
				local q = max(od, t - op - 0.17 * x)
				local u = math.clamp(gdzie(min(q, TE)), 0, KRES)
				local n = kierunek(u)
				local b = n:Cross(Y).Unit
				return tor(u) + (b * cos(f) + b:Cross(n) * sin(f)) * (RP * (1.25 + 0.2 * los(i, 8.8)))
			end, function(x) return 0.10, kr * (if t - op < od then 0 else gladko(0, 0.3, x) * (1 - gladko(0.6, 1, x))) * 0.8 end)
		end
	else
		self.smuga:schowaj()
		for _, w in self.kreski do w:schowaj() end
	end
	-- kręgi: kopnięcie, uderzenie w obronę, siatka
	local KR = { { U1, B0 + F * 0.4, kierunek(0.02), 2.6, 0.42 }, { KON, PK - N * 0.7, N, 2.4, 0.42 }, { TE, T, BRAMA.ZVector, 2.4, 0.45 } }
	for i, k in self.obr do
		local a = KR[i]
		local x = (t - a[1]) / a[5]
		if x <= 0 or x >= 1 or (i == 3 and not GOL) then
			k.m.Transparency = 1
		else
			local w = 0.6 + a[4] * wyjscie(x, 3)
			local n = a[3]
			local b = n:Cross(Y).Unit
			k.m.Transparency = max(0.02, gladko(0.25, 1, x))
			k.m.Size = V3(k.b.X * w, k.b.Y, k.b.Z * w)
			k.m.CFrame = L.W(CFrame.fromMatrix(a[2] + n * (0.8 * x), b, n))
		end
	end
	local function blysk(d) return if d < -0.04 then 0 elseif d < 0 then gladko(-0.04, 0, d) else exp(-d * 9) end
	r.przod(self.blask[1], B0, 1.6 + 1.2 * blysk(t - U1), if t < U1 + 0.6 then 0.55 * blysk(t - U1) else 0, 1.0)
	local wal = if SZYBKO then 0 else gladko(KON, KON + 0.2, t) * (1 - gladko(PCHA, PCHA + 0.15, t))
	r.przod(self.blask[2], PK, 1.5 + 1.1 * blysk(t - KON) + 0.12 * sin(t * 11), max(if t < KON + 0.8 then 0.55 * blysk(t - KON) else 0, 0.30 * wal), 1.1)
	do -- siatka
		local ug, fala, faza = 0, 0, 0
		if t > TE then ug, fala, faza = klucze(UGI, t, 2), 0.16 * gladko(TE, TE + 0.1, t) * exp(-3 * (t - TE)), 14 * (t - TE) end
		self.sc.bramka:ustaw(HIT, ug, fala, faza)
		self.sc.bramka:swiec(0, KREM)
	end
end
function M:sila(t)
	local function blysk(d) return if d < 0 then 0 else exp(-d * 7) end
	return max(0.25 * blysk(t - U1), 0.25 * blysk(t - KON), 0.35 * blysk(t - TE))
end
return M
