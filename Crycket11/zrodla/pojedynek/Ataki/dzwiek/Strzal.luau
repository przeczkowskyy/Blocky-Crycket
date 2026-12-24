--!native
--!optimize 2
-- SONIC FRACTURE: strzał, który rozbija powietrze dźwiękiem. Kręgi i wstęgi zbierają się przy piłce, kopnięcie pęka jak szkło,
-- piłka leci w stożku fal, siłuje się z obroną, a po golu wokół bramki rośnie kopuła ciśnienia. Każda chwila liczona od zera.
--   Strzal.pilka(t) → środek piłki; Strzal.obrot(t) → obrót piłki; Strzal.WSTRZASY = {{chwila, siła}} → drgania kamery
-- Wszystko jest w układzie sceny; na boisko przekładają to L.W (bryły) oraz Wstega i Smuga (same).
local L = require(script.Parent.Klocki)
local S = require(script.Parent.SiatkiDzwieku)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local Kot = require(script.Parent.Kot)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt, abs = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt, math.abs
local TAU, Y = 2 * pi, Vector3.yAxis
local M = {}
M.__index = M

local GOL, D = Czas.GOL, Czas.D
local U1, KON, WRACA = Czas.U1, Czas.KON, Czas.WRACA
local PCHA = if GOL then Czas.KR else Czas.SM -- koniec siłowania
local TE = if GOL then Czas.U2 else 99 -- piłka w siatce
local RYSY = { KON + 0.03, 6.60, 8.50 } -- kiedy pękają kolejne kręgi powietrza wokół piłki
local NIES = 13.85 -- po golu dźwięk unosi piłkę z bramki i niesie ją do nóg strzelca
local RP, B0, T, F, R, PK, BRAMA, HIT = U.RP, U.B0, U.T, U.F, U.R, U.PK, U.BRAMA, U.HIT
local IMP = BRAMA * V3(HIT.X, HIT.Y + 0.3, HIT.Z + 2.4)
local KOP = BRAMA * V3(HIT.X - 1.0, 0, 1.6) -- środek kopuły na murawie
local ZIEMIA = V3(1, 0, 1)
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	cyjan = RGB(60, 200, 255), biel = RGB(250, 246, 255), roz = RGB(255, 84, 206), law = RGB(170, 110, 255), jroz = RGB(255, 196, 240),
}

---------------------------------------------------------------- tor piłki: 0–1 do obrony, 1–2 do siatki
local DL = ((PK - B0) * ZIEMIA).Magnitude
local C1, C2 = B0 + F * (0.28 * DL) + V3(0, 3.2, 0) + R * 2.0, PK - F * (0.30 * DL) + V3(0, 1.8, 0) + R * 1.2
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
local LOT = { { U1 - 0.35, -0.42 }, { U1, 0 }, { 3.45, 0.37 }, { 3.90, 0.65 }, { 4.35, 0.81 }, { 4.72, 0.91 }, { KON, 1 }, { KON + 0.2, 1.08 } } -- wystrzał, potem równo z kamerą
local function gdzie(t)
	if t <= KON then return math.clamp(klucze(LOT, t, 2), 0, 1) end
	return if GOL then 1 + udzial(PCHA, TE, t) ^ 1.5 else 1
end
local N = kierunek(1) -- w tę stronę piłka napiera
local NB = N:Cross(Y).Unit
local NG = NB:Cross(N)
local function walka(t) return gladko(KON, KON + 0.40, t) * (1 - gladko(PCHA, PCHA + 0.30, t)) end
local function napor(t) return udzial(KON, PCHA, t) ^ 1.4 end
local function puls(t) -- który impuls dźwięku bije w obronę: coraz szybciej
	local e = math.clamp(t, KON, PCHA + 0.5) - KON
	return 1.8 * e + 0.13 * e * e
end
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od murawy
	for _ = 1, 4 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz)
end
local UGI = { { TE, 0 }, { TE + 0.10, 1.35 }, { TE + 0.26, 1.75 }, { TE + 0.58, -0.05 }, { TE + 0.86, 0.18 }, { TE + 1.20, 0 } } -- ugięcie siatki
function M.pilka(t)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.25, 2.5, t)), B0.Z)
	elseif t <= KON then
		return tor(gdzie(t))
	elseif t <= PCHA then
		local k = gladko(KON, KON + 0.25, t) * (1 - gladko(PCHA - 0.12, PCHA, t))
		local d = (0.035 + 0.045 * napor(t)) * k
		return PK + NB * (d * sin(t * 47)) + NG * (d * sin(t * 61 + 1)) + N * (0.13 * k * sin(TAU * puls(t)))
	elseif not GOL then -- do WRACA prowadzi ją obrona, potem podskakuje u nóg strzelca
		return V3(B0.X, skoki(RP, 4.2, 26, RP, max(0, t - WRACA), 0.40), B0.Z)
	elseif t <= TE then
		return tor(gdzie(t))
	end
	local C = V3(B0.X, RP, B0.Z)
	local function wSiatce(tt) -- siatka łapie piłkę, potem opad i niskie odbicia
		local q = tt - TE
		local z = HIT.Z + RP - klucze(UGI, min(tt, TE + 0.26), 2) + 1.6 * wyjscie(udzial(0.26, 1.5, q), 2)
		return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), skoki(HIT.Y, 0, 17, RP, max(0, q - 0.24), 0.42), z)
	end
	if t < NIES then return wSiatce(t) end
	if t < WRACA then
		local x = udzial(NIES, WRACA, t)
		return wSiatce(NIES):Lerp(C, x * x * (3 - 2 * x)) + Y * (1.7 * sin(pi * x))
	end
	return C + Y * (skoki(RP, 2.4, 26, RP, t - WRACA, 0.40) - RP)
end
local OBR = { { 0, 0 }, { 1.0, 0 }, { 2.7, 0.7 }, { U1, 0.9 }, { U1 + 0.25, 6 }, { KON, 28 }, { PCHA, 72 } }
for _, w in if GOL
	then { { TE, 78 }, { TE + 0.25, 80 }, { TE + 1.4, 77 }, { NIES, 24 * pi }, { WRACA + 0.1, 18 * pi }, { D, 18 * pi } }
	else { { Czas.LAP, 24 * pi }, { Czas.RZUT, 24 * pi }, { WRACA, 28 * pi }, { D, 28 * pi } }
do table.insert(OBR, w) end
function M.obrot(t) return CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2) end
M.WSTRZASY = if GOL then { { U1, 0.20 }, { KON, 0.32 }, { RYSY[2], 0.12 }, { RYSY[3], 0.14 }, { PCHA, 0.24 }, { TE, 0.34 } } else { { U1, 0.20 }, { KON, 0.32 }, { RYSY[2], 0.12 }, { RYSY[3], 0.14 }, { PCHA, 0.12 } }

---------------------------------------------------------------- budowa
local LK, LG = 34, 48 -- kryształów w serii, gwiazdek
local Obr -- Obrona.luau, wczytana dopiero w `nowy`
function M.nowy(dom, sc)
	Obr = Obr or require(script.Parent.Obrona)
	local s = setmetatable({ sc = sc }, M)
	local o = sc.kotwica
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local function serie(wz, ile, nazwa)
		local t = {}
		for i = 1, ile do t[i] = siatka(wz[i % #wz + 1]:Clone(), nazwa .. i) end
		return t
	end
	do -- cukierkowa piłka zamiast zwykłej: rusza nią dalej init.luau
		local m = S.pilka()
		m.Name, m.Transparency, m.Parent = "Pilka", 1, sc.pilka.m.Parent or dom
		sc.pilka.m:Destroy()
		sc.pilka.m, sc.pilka.b = m, m.Size
		s.gwP = siatka(S.dwanascieGwiazd(), "PilkaGwiazdy")
		s.gwP.m.Color = RGB(215, 210, 215)
	end
	local wz = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	s.odl, s.slad = serie(wz, LK, "Odlamek"), serie(wz, LK, "Slad")
	for _, w in wz do w:Destroy() end
	s.chm = { siatka(S.chmura(200, 1), "Chmura1"), siatka(S.chmura(200, 2), "Chmura2") }

	-- pęknięte powietrze: trzy pierścienie po 11 tafli o wspólnych, poszarpanych brzegach
	s.kom = {}
	local PR, ILE = { 0.35, 2.0, 4.6, 8.2 }, 11
	local function wezel(r, i)
		i %= ILE
		local f = (i + 0.62 * (los(i + 3, r + 60) - 0.5) + r * 0.32) / ILE * TAU
		local q = PR[r] * (1 + 0.34 * (los(i, r + 50) - 0.5))
		return V3(cos(f) * q, sin(f) * q, 0)
	end
	for r = 1, 3 do
		for i = 0, ILE - 1 do
			local p = { wezel(r, i), wezel(r, i + 1), wezel(r + 1, i + 1), wezel(r + 1, i) }
			local sr = (p[1] + p[2] + p[3] + p[4]) / 4
			for j = 1, 4 do p[j] -= sr end
			local nr = #s.kom + 1
			s.kom[nr] = { x = siatka(S.komorka(p, nr), "Pekniecie" .. nr), sr = sr, r = r }
		end
	end

	-- fale dźwięku i cienkie kręgi
	local fw, cw = { S.falaDzwieku() }, { S.cienka(RGB(120, 226, 255)), S.cienka(RGB(255, 150, 230)) }
	s.fale, s.echo, s.mach, s.plask, s.rama = serie(fw, 8, "Fala"), serie(fw, 5, "Echo"), serie(fw, 6, "Mach"), serie(fw, 7, "Plask"), serie(fw, 1, "Rama")
	s.harm, s.obr = serie(cw, 7, "Harmoniczna"), serie(cw, 4, "Obrecz")
	fw[1]:Destroy()
	for _, c in cw do c:Destroy() end
	s.kopula = siatka(S.kopula(), "Kopula")
	local gw = { S.gwiazda(1), S.gwiazda(2), S.gwiazda(3) }
	s.gwi = serie(gw, LG, "Gwiazdka")
	for _, g in gw do g:Destroy() end

	-- wstęgi i smugi
	s.wir, s.wst, s.har = {}, {}, {}
	for i = 1, 4 do
		local c = if i % 2 == 0 then K.roz else K.cyjan
		s.wir[i] = Wstega.nowa(o, 14, { { w = 3, k0 = c, a = 0.35 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.9, z = 0.2, j = 1.2 } })
	end
	s.noga = Wstega.nowa(o, 12, { { w = 3.4, k0 = K.roz, k1 = K.law, a = 0.5 }, { w = 1, k0 = K.biel, k1 = K.jroz, a = 1, z = 0.2, j = 1.3 } })
	s.ogon = Wstega.nowa(o, 14, { { w = 3.8, k0 = K.roz, k1 = K.law, a = 0.42, z = -0.4 }, { w = 1.8, k0 = K.jroz, k1 = K.roz, a = 0.65, z = -0.2 }, { w = 0.6, k0 = K.biel, k1 = K.jroz, a = 1, j = 1.4 } })
	for i = 1, 7 do
		local c = ({ K.roz, K.cyjan, K.law })[i % 3 + 1]
		s.wst[i] = Wstega.nowa(o, 14, { { w = 3, k0 = c, k1 = K.law, a = 0.40 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.95, z = 0.2, j = 1.2 } })
	end
	for i = 1, 5 do
		local c = ({ K.cyjan, K.roz, K.law })[i % 3 + 1]
		s.har[i] = Wstega.nowa(o, 16, { { w = 3, k0 = c, a = 0.35 }, { w = 0.7, k0 = K.biel, k1 = c, a = 0.9, z = 0.2, j = 1.2 } })
	end
	s.promK, s.blask, s.iskry, s.swiatla = {}, {}, {}, {}
	for i = 1, 26 do s.promK[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.law, K.roz })[i % 3 + 1], 0, false, 1.2) end
	for i, c in { K.biel, K.roz, K.law, K.biel, K.roz, K.cyjan, K.roz } do s.blask[i] = Smuga.nowa(o, c, c, if i <= 3 or i == 7 then -0.3 * i else 0.5, true, 1.1) end -- 1–3 i 7: za piłką
	for i = 1, 90 do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.jroz, K.law, K.roz })[i % 4 + 1], 0.1, false, 1.4) end
	for i, c in { RGB(255, 170, 236), RGB(200, 200, 255) } do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, false, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function naZiemi(p, y) return if p.Y < y then V3(p.X, y, p.Z) else p end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
local function odKamery(p) return (L.P(p) - L.gdzieKamera()).Magnitude end -- naprawdę, już na boisku
local function krysztal(x, p, kier, obr, dl, gr) -- rośnie i maleje, nigdy nie blednie; tuż przed kamerą drobnieje, żeby nie zasłonić gry
	if dl >= 0.02 then
		local bl = gladko(2.5, 9, odKamery(p))
		dl, gr = dl * bl, gr * bl
	end
	if dl < 0.02 then
		x.m.Transparency = 1
		return
	end
	x.m.Transparency = 0.02
	x.m.Size, x.m.CFrame = V3(x.b.X * gr, x.b.Y * dl, x.b.Z * gr), L.W(wzdluz(naZiemi(p, 0.15 + 0.3 * dl), kier) * obr)
end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function ostatnie(t, lista) -- numer ostatniej chwili, która już była, i ile od niej minęło
	local nr, e = 0, 0
	for i, x in lista do if t >= x then nr, e = i, t - x end end
	return nr, e
end
local function kula(a, c, dol) -- kierunek z dwóch losów; dol: jak głęboko w dół może lecieć
	local z, f = c * 1.5 - (dol or 0.4), a * TAU
	local q = sqrt(max(0, 1 - z * z))
	return V3(cos(f) * q, z, sin(f) * q)
end
-- błyski uderzeń: { chwila, miejsce, siła, jak szybko gaśnie }
local BLYSKI = { { U1, B0 + F * 0.4, 1, 9 }, { KON, PK, 0.68, 9 }, { RYSY[2], PK, 0.42, 9 }, { RYSY[3], PK, 0.48, 9 }, { PCHA, PK, if GOL then 0.9 else 0.5, 8 }, { TE, IMP, 1, 6 } }
local function blysk(t)
	local w, gdzieB = 0, B0
	for _, b in BLYSKI do
		local d = t - b[1]
		local x = b[3] * (if d < 0 then gladko(-0.05, 0, d) else exp(-b[4] * d))
		if x > w then w, gdzieB = x, b[2] end
	end
	return w, gdzieB
end
local function poGolu(t)
	local d = t - TE
	return if d < 0 then 0 else min(1, d * 20) * exp(-1.15 * d) * (1 - gladko(1.6, 2.6, d))
end

---------------------------------------------------------------- jedna chwila
function M:_ladowanie(t, r, ladun) -- kręgi na murawie, wir przy piłce, smuga łapy
	local z = min(Kot.czas(t), 3.0) -- zegar kotka: przy kopnięciu 3,0
	local PZ = PK * ZIEMIA
	for i, k in self.plask do
		local w, p, wlk = 0, B0, 1
		if i <= 4 then
			if t < 4.2 then
				local y = (z * (0.45 + 0.02 * i) + i / 4) % 1
				w, p, wlk = sin(pi * y) * 0.95 * ladun, r.p, 1.1 + 4.4 * y
				if t > U1 then p = B0 end
			else -- pod siłującą się piłką
				local y = (puls(t) * 0.5 + i / 4) % 1
				w, p, wlk = sin(pi * y) * 0.55 * walka(t), PZ, 1.2 + 4.6 * y
			end
		else
			local nr, d = ostatnie(t, if i == 5 then { U1, PCHA } elseif i == 6 then { KON, TE } else { TE + 0.14 })
			local gol = i > 5 and t > PCHA
			local y = d / (if gol then 1.5 else 0.9)
			w = if nr == 0 or y >= 1 then 0 else zanik(y, 0.3) * 0.8
			p = if gol then KOP elseif i == 5 and nr == 1 then B0 else PZ
			wlk = 0.5 + (if gol then 13 - 2 * (i - 6) else 6.5) * wyjscie(min(1, y), 3)
		end
		if widac(k, w) then
			k.m.Size = k.b * wlk
			k.m.CFrame = L.W(CF(p.X, 0.06 + 0.01 * i, p.Z))
		end
	end
	for i, w in self.wir do
		local a, b = los(i, 11), los(i, 12)
		local m = gladko(0.5 + 0.25 * i, 1.4 + 0.25 * i, z) * (1 - gladko(U1 - 0.05, U1 + 0.12, t)) * 0.85
		if m < 0.01 then
			w:schowaj()
		else
			local zac = 1 - 0.35 * gladko(1.6, 2.9, z)
			w:pokaz(function(q)
				local f = a * TAU + t * (2.4 + b) + 0.5 * max(0, t - 1.4) ^ 2 - q * 2.9
				local ro = (1.7 + 0.40 * i + 0.6 * q) * zac
				return naZiemi(r.p + V3(cos(f) * ro, (i - 2.5) * 0.42 + 0.35 * sin(f * 1.5 + i) + 0.3, sin(f) * ro), 0.12)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.21 * (1 - 0.7 * q), m * sin(pi * min(1, q * 1.02 + 0.02)) ^ 0.7
			end)
		end
	end
	local nm = gladko(U1 - 0.20, U1 - 0.10, t) * (1 - gladko(U1 + 0.18, U1 + 0.5, t))
	if nm < 0.01 then
		self.noga:schowaj()
	else
		self.noga:pokaz(function(q) return self.sc.kot:but(max(U1 - 0.24, min(t, U1 + 0.22) - 0.18 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.62 * (1 - 0.75 * q), nm * (1 - q) ^ 0.9
		end)
	end
end

function M:_pekniecia(t, r) -- powietrze pęka przy kopnięciu; w siłowaniu rysy rosną wokół piłki i pryskają razem z obroną
	local kam = r.kcf.Position
	local function plyta(c, kier, skret)
		local odKam = ((c - kam) * V3(1, 0.4, 1)).Unit
		return CF(c) * CFrame.lookAlong(Vector3.zero, (kier * 0.65 + odKam * 0.35).Unit) * CFrame.Angles(0, skret, 0)
	end
	local kop = t < KON - 0.1
	local pcf = if kop then plyta(B0 + F * 0.9 + V3(0, 0.9, 0), F, -0.20) else plyta(PK - N * 0.2, N, 0)
	local sk = if kop then 0.85 else 0.56
	for i, k in self.kom do
		local a, b, c = los(i, 21), los(i, 22), los(i, 23)
		local d = t - (if kop then U1 else PCHA) - 0.012 * k.sr.Magnitude * sk
		local m, h, wlk = 0, 0, 1
		if kop then
			m = if d <= 0 then 0 else min(1, d * 28) * (1 - gladko(0.22 + 0.30 * a, 0.62 + 0.45 * b, d)) * gladko(5, 13, odKamery(pcf * (k.sr * sk)))
			wlk = mix(0.72, 1.02, wyjscie(udzial(0, 0.12, d), 3))
		else
			local t0 = RYSY[k.r] + 0.30 * a * (k.r - 0.6)
			m = gladko(t0, t0 + 0.16, t) * (0.62 + 0.16 * sin(TAU * puls(t) - 1.2 * k.r) + 0.10 * napor(t))
			wlk = mix(0.70, 1.0, wyjscie(udzial(t0, t0 + 0.25, t), 3))
			if GOL then
				m *= 1 - gladko(0.24 + 0.30 * a, 0.64 + 0.40 * b, d)
			else -- obrona: rysy zrastają się od brzegu do środka
				local st = PCHA + 0.14 * (3 - k.r) + 0.12 * a
				local zr = gladko(st, st + 0.40, t)
				m *= 1 - zr
				wlk *= 1 - 0.5 * zr
			end
		end
		if widac(k.x, m) then
			if d > 0 and (kop or GOL) then h = 1 - exp(-3.2 * d) else d = 0 end
			k.x.m.Size = k.x.b * (sk * wlk * (1 - 0.35 * gladko(0.4, 1.1, d)))
			k.x.m.CFrame = L.W(pcf * CF(k.sr * sk * (1 + (0.22 + 0.42 * c) * h * (if kop then 1 else 2.2)) + V3(0, -0.5 * d * d, (c - 0.35) * 3.4 * h))
				* CFrame.Angles((a - 0.5) * 1.7 * h, (b - 0.5) * 1.9 * h, (c - 0.5) * 0.7 * h))
		end
	end
	for i, k in self.chm do -- drobny pył z kryształów
		local nr, d = ostatnie(t, if i == 1 then { U1, KON, TE } else { U1 + 0.02, if GOL then PCHA else 99 })
		local y = min(1, d / (0.8 + 0.2 * i))
		if widac(k, if nr == 0 then 0 else min(1, y * 26) * (1 - gladko(0.30, 1, y))) then
			local kopn = nr == 1
			local C = if kopn then B0 elseif i == 1 and nr == 3 then IMP else PK
			local kier = if kopn then F elseif i == 2 then N elseif nr == 2 then -N else BRAMA.ZVector
			k.m.Size = k.b * ((1.0 + ({ 7.0, 5.0 })[i] * wyjscie(y, 3.4)) * (if kopn or nr == 3 then 1 else 0.72)) * V3(1, 0.70, 0.85)
			k.m.CFrame = L.W(CF(C + kier * ((if kopn then 5.0 else 1.6) * wyjscie(y, 3) * (1.3 - 0.25 * i)) + V3(0, 0.6 - 0.6 * y * y, 0)) * CFrame.Angles(0.3 * i, i + (0.5 + 0.2 * i) * wyjscie(y, 2), 0))
		end
	end
	do -- większe odłamki
		local nr, e0 = ostatnie(t, { U1, KON, PCHA })
		local C = if nr == 1 then B0 else PK
		local kier0 = if nr == 1 then F * 0.75 elseif nr == 2 then N * -0.8 elseif GOL then N * 0.9 else V3(0, 0.2, 0)
		local rozrzut, dlug, opad = 1, 1, 0.6
		if nr == 2 then
			rozrzut, dlug = 0.55, 0.75
		elseif nr == 3 and GOL then
			rozrzut = 0.85
		elseif nr == 3 then
			rozrzut, dlug, opad = 0.30, 0.6, 4.2 -- obrona: gasną i spadają
		end
		for i, k in self.odl do
			local a, b, c, e = los(i, 31 + nr), los(i, 32), los(i, 33 + nr), los(i, 34)
			local y = e0 / (0.9 + 0.85 * b)
			if nr == 0 or y >= 1 then
				krysztal(k, B0, Y, CFrame.identity, 0, 0)
			else
				local kier = (kula(a, c) + kier0).Unit
				local h = (1.6 + 5 * e + 8 * b) * rozrzut * (1 - exp(-3.6 * y))
				local dl = (0.6 + 1.7 * e * e) * dlug * min(1, y * 14) * (1 - gladko(0.45, 1, y))
				krysztal(k, C + kier * (1.2 + h) - V3(0, opad * y * y, 0), kier, CFrame.Angles(2.2 * y * a, 4 * y, 2 * y * c), dl, dl * 0.38)
			end
		end
	end
	do -- promienie z uderzenia
		local nr, d = ostatnie(t + 0.02, { U1 + 0.02, KON + 0.02, TE })
		local C, ile, sila = if nr <= 1 then B0 elseif nr == 2 then PK else IMP, if nr == 3 then 1.0 else 0.6, if nr == 2 then 0.7 else 1
		for i, w in self.promK do
			local a, b = los(i, 41), los(i, 42)
			local m = if nr == 0 then 0 else min(1, d * 30) * (1 - gladko(0.12 + 0.2 * a, ile * (0.7 + 0.5 * a), d)) * sila
			local f = (i + 0.6 * a) / 26 * TAU + 0.12 * d
			local kier = r.prawo * cos(f) + V3(0, sin(f), 0)
			if nr == 1 then kier = (kier + F * 0.45).Unit end
			local l = (3.5 + 6 * a) * sila * (0.3 + 0.7 * wyjscie(udzial(0, 0.4, d), 3))
			w:pokaz(C + kier * 0.05, C + kier * l, 0.25, 1.0 + 1.1 * b, 0.55 * m, 0)
		end
	end
end

function M:_fale(t, r) -- kręgi dźwięku: w locie rodzą się na torze, w siłowaniu wpadają od tyłu w piłkę i rozchodzą się od obrony
	local wal, ph = walka(t), puls(t)
	local TP = (KON - U1) / 1.15 -- lot jest dłuższy niż w samym strzale
	for i, k in self.fale do
		local w, p, kier, wlk = 0, PK, N, 1
		local wiek = ph - (i - 1)
		if t <= KON or wiek < 0 then
			local t0 = U1 + 0.04 + 0.085 * TP * (i - 1)
			local y = (t - t0) / ((0.95 + 0.05 * i) * 1.25)
			if y > 0 and y < 1 then
				local u0 = gdzie(t0)
				w, wlk = zanik(y, 0.28) * 0.9, 0.8 + (2.2 + 0.36 * i) * wyjscie(y, 3)
				p, kier = tor(u0) + kierunek(u0) * (1.0 * wyjscie(y, 2)), (kierunek(u0) * V3(1, 0.6, 1)).Unit
			end
		else
			wiek %= 8
			if wiek < 1 then -- pędzi do piłki i zaciska się na niej
				local x = wiek ^ 1.6
				w, p, wlk = gladko(0, 0.55, wiek) * 0.75, PK - N * mix(5.2, 0.15, x), mix(3.1, 1.15, x)
			elseif wiek < 2.7 then -- odbija się od obrony
				local x = (wiek - 1) / 1.7
				w, p, wlk = 0.75 * (1 - gladko(0.15, 1, x)), PK - N * (0.15 + 1.1 * x), 1.15 + (2.6 + 1.2 * napor(t)) * wyjscie(x, 2.2)
			end
			w *= wal
		end
		if widac(k, w) then
			k.m.Size = k.b * wlk
			k.m.CFrame = L.W(wzdluz(p, kier))
		end
	end
	for i, k in self.echo do -- gol: kręgi na drodze do siatki; obrona: dźwięk rozchodzi się i cichnie
		if GOL and t > NIES then -- niosą piłkę z powrotem
			local tp = NIES + 0.10 + 0.19 * (i - 1)
			local y = (t - tp) / 0.62
			if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.2) * 0.85) then
				k.m.Size = k.b * (1.0 + 1.9 * wyjscie(y, 2.4))
				k.m.CFrame = L.W(wzdluz(M.pilka(tp), (M.pilka(tp + 0.01) - M.pilka(tp - 0.01)).Unit))
			end
			continue
		end
		local t0 = PCHA + (if GOL then 0.03 + 0.07 * (i - 1) else 0.13 * (i - 1))
		local y = (t - t0) / (if GOL then 0.65 + 0.06 * i else 0.95 + 0.10 * i)
		if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.2) * (if GOL then 0.9 else 0.72 - 0.10 * i)) then
			local u0 = gdzie(t0)
			k.m.Size = k.b * (if GOL then 1.0 + 3.2 * wyjscie(y, 3) else 1.1 + (3.0 + 0.8 * i) * wyjscie(y, 2.4))
			k.m.CFrame = L.W(wzdluz(if GOL then tor(u0) else PK - N * 0.4, if GOL then kierunek(u0) else N))
		end
	end
	for i, k in self.mach do -- stożek za piłką
		local op = 0.045 + 0.075 * i
		local m = gladko(U1 + op, U1 + op + 0.12, t) * (0.95 - 0.10 * i)
		m *= if GOL then 1 - gladko(TE - 0.05, TE + 0.18 + 0.05 * i, t) else 1 - gladko(PCHA + 0.04 * i, PCHA + 0.35 + 0.04 * i, t)
		if widac(k, m) then
			local uu = gdzie(max(U1, t - op))
			local p = tor(uu)
			local stoi = gladko(KON, KON + 0.55, t) * (1 - gladko(PCHA, PCHA + 0.30, t)) -- w siłowaniu stożek stoi i faluje
			if stoi > 0 then p = p:Lerp(PK - N * (0.30 + 0.60 * i + 0.16 * sin(t * 11 - i * 1.3)), stoi) end
			if not GOL and t > PCHA then p -= N * (0.5 * i * gladko(PCHA, PCHA + 0.6, t)) end
			local wlk = (0.95 + 0.34 * i) * (1 + 0.08 * mix(sin(t * 40 - i * 1.6), sin(t * 17 - i * 1.6), stoi)) * (1 + 0.14 * stoi * napor(t))
			k.m.Size = k.b * wlk
			k.m.CFrame = L.W(wzdluz(p, kierunek(mix(uu, max(uu, 1), stoi))))
		end
	end
end

function M:_ogon(t) -- smuga, wstęgi i odłamki na torze; w siłowaniu płyną za piłką wzdłuż drogi, którą przyleciała
	local stoi = gladko(KON - 0.05, KON + 0.60, t) * (1 - gladko(PCHA, PCHA + 0.25, t))
	local og = gladko(U1 + 0.02, U1 + 0.12, t) * (if GOL then 1 - gladko(TE + 0.02, TE + 0.50, t) else 1 - gladko(PCHA, PCHA + 0.40, t))
	local wraca = if GOL then gladko(NIES, NIES + 0.2, t) * (1 - gladko(WRACA - 0.15, WRACA + 0.25, t)) else 0
	if wraca > 0.01 then
		self.ogon:pokaz(function(q) return M.pilka(max(NIES, t - 0.30 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.8 * (1 - 0.7 * q), 0.8 * wraca * (1 - q) ^ 0.9
		end)
	elseif og < 0.01 then
		self.ogon:schowaj()
	else
		self.ogon:pokaz(function(q)
			local u = mix(gdzie(max(U1, t - 0.60 * q)), 1 - 0.34 * q, stoi)
			local p = tor(math.clamp(u, 0, KRES))
			if stoi > 0 then p += (NB * sin(9 * q - 13 * t) + NG * cos(7 * q - 10 * t)) * (0.30 * q * stoi) end
			return p
		end, function(q)
			q = math.clamp(q, 0, 1)
			return 1.1 * (1 - 0.72 * q), og * mix(1, 0.60, stoi) * mix(gladko(-0.05, 0.05, q), gladko(0.03, 0.22, q), stoi) * (1 - q) ^ 0.9
		end)
	end
	local wiruje = 0.5 * (t - U1) + 3.4 * (max(KON, min(t, PCHA + 0.3)) - KON)
	for i, w in self.wst do
		local a, b = los(i, 51), los(i, 52)
		local g0, g1 = if GOL then TE + 0.35 + 0.35 * a else PCHA + 0.10 * a, if GOL then TE + 1.0 + 0.5 * a else PCHA + 0.55 + 0.25 * a
		local og2 = gladko(U1 + 0.05, U1 + 0.22, t) * (1 - gladko(g0, g1, t))
		if og2 < 0.01 then
			w:schowaj()
		else
			local rozejscie = if GOL then gladko(TE, TE + 1.2, t) else gladko(PCHA, PCHA + 0.7, t)
			local dlug = 0.75 + 0.35 * b + (if GOL then 0.5 * gladko(TE, TE + 0.8, t) else 0)
			w:pokaz(function(q)
				local u = math.clamp(mix(gdzie(max(U1, t - 0.03 - dlug * q)), 0.985 - (0.30 + 0.16 * b) * q, stoi), 0, KRES)
				local n = kierunek(u)
				local bok = n:Cross(Y).Unit
				local f = i / 7 * TAU + (5.2 * u + wiruje) * (if i % 2 == 0 then 1 else -1)
				local amp = if u <= 1 then 0.25 + sin(pi * min(1, u * 0.9 + 0.05)) else 0.406 + 0.5 * sin(pi * (u - 1))
				local ro = (0.55 + 1.5 * b) * (amp + 0.55 * stoi * sin(pi * math.clamp(q * 0.9, 0, 1))) * (1 + 0.9 * rozejscie)
				return naZiemi(tor(u) + (bok * cos(f) + bok:Cross(n) * sin(f)) * ro, 0.12)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.24 * (1 - 0.6 * q), og2 * mix(gladko(-0.02, 0.10, q), gladko(0.02, 0.24, q), stoi) * (1 - q) ^ 0.8
			end)
		end
	end
	local ssie = gladko(6.8, 7.5, t) * (1 - gladko(PCHA, PCHA + 0.25, t))
	for i, k in self.slad do
		local a, b, c, e = los(i, 61), los(i, 62), los(i, 63), los(i, 64)
		if t < 6.8 then -- z toru
			local t0 = U1 + 0.08 + (KON - U1 - 0.18) * (i - 0.5) / LK
			local y = (t - t0) / (0.8 + 0.95 * b)
			if y > 0 and y < 1 then
				local u0 = gdzie(t0)
				local n = kierunek(u0)
				local bok = n:Cross(Y).Unit
				local od = bok * cos(a * TAU) + bok:Cross(n) * sin(a * TAU)
				local h = 1 - exp(-2.6 * y)
				local dl = (0.6 + 1.5 * e * e) * min(1, y * 9) * (1 - gladko(0.45, 1, y))
				krysztal(k, tor(u0) + od * (0.6 + (1.6 + 2.8 * c) * h) + n * (1.6 * h) - V3(0, 1.1 * y * y, 0), (n + od * 0.6).Unit, CFrame.Angles(3 * y * a, 5 * y, 3 * y * c), dl, dl * 0.42)
				continue
			end
		elseif t < TE and ssie > 0 and i <= 24 then -- dźwięk wciąga okruchy w stronę piłki
			local y = (puls(t) * 0.26 + a) % 1
			local f, ro = c * TAU + 3.4 * y * y, 3.6 * (1 - y) ^ 1.3 + 1.15
			local dl = (0.30 + 0.65 * e) * min(1, y * 6) * (1 - gladko(0.78, 1, y)) * ssie
			local od = NB * cos(f) + NG * sin(f)
			krysztal(k, PK - N * (3.0 * (1 - y) + 0.3) + od * ro, (N - od * 0.7).Unit, CFrame.Angles(0, 6 * y, 0), dl, dl * 0.42)
			continue
		elseif t >= TE then -- z siatki ku widzowi
			local y = (t - TE) / (1.0 + 1.0 * b)
			if y < 1 then
				local kier = (kula(a, c, 0.35) + BRAMA.ZVector * 0.7).Unit
				local h = (2 + 6.5 * e) * (1 - exp(-3.2 * y))
				local dl = (0.6 + 1.5 * e * e) * min(1, y * 14) * (1 - gladko(0.45, 1, y))
				krysztal(k, T + kier * (1.0 + h) - V3(0, 2.4 * y * y, 0), kier, CFrame.Angles(2 * y * a, 4 * y, 2 * y * c), dl, dl * 0.42)
				continue
			end
		end
		krysztal(k, B0, Y, CFrame.identity, 0, 0)
	end
end

function M:_kopula(t, r) -- kopuła ciśnienia, gwiazdki i kręgi po golu; w siłowaniu cienkie kręgi biją z łap obrony
	local d2 = t - TE
	local kam = r.kcf.Position
	local rk = 8.2 * wyjscie(udzial(0, 0.75, d2), 3) + 0.45 * max(0, d2)
	local km = if d2 <= 0 then 0 else min(1, d2 * 12) * (1 - gladko(1.0, 2.0, d2))
	if widac(self.kopula, km * 0.95) then
		self.kopula.m.Size = self.kopula.b * max(0.1, rk)
		self.kopula.m.CFrame = L.W(CF(KOP) * CFrame.Angles(0, 0.28 * d2, 0))
	end
	if widac(self.rama[1], km * 0.95) then -- świecący obrys: krąg zawsze przodem do kamery
		self.rama[1].m.Size = self.rama[1].b * max(0.1, rk * 1.03)
		self.rama[1].m.CFrame = L.W(CF(KOP) * CFrame.fromRotationBetweenVectors(Y, ((kam - KOP) * ZIEMIA).Unit))
	end
	for i, k in self.obr do
		if widac(k, km * gladko(0.05 * i, 0.25 + 0.05 * i, d2) * 0.8) then
			k.m.Size = k.b * max(0.1, rk * (0.99 + 0.045 * i))
			k.m.CFrame = L.W(CF(KOP) * CFrame.Angles(({ 0.18, -0.30, 0.55, 1.1 })[i], (0.8 + 0.2 * i) * d2 * (if i % 2 == 0 then 1 else -1) + i, ({ 0.35, 0.22, -0.6, 0.3 })[i]))
		end
	end
	for i, k in self.gwi do -- cukrowe gwiazdki
		local a, b, c, e = los(i, 81), los(i, 82), los(i, 83), los(i, 84)
		local pierw = i <= 12
		local nr, d = ostatnie(t - 0.08 * a, if not pierw then { TE } elseif GOL then { U1, TE } else { U1, PCHA })
		local maly = pierw and (nr == 1 or not GOL)
		local y = d / (if maly then 0.9 + 0.6 * b else 1.5 + 1.1 * b)
		local dl = if nr == 0 or y >= 1 then 0 else (if maly then 0.55 + 0.7 * e else 0.6 + 1.0 * e) * sprezyscie(udzial(0, 0.14, y)) * (1 - gladko(0.6, 1, y))
		if widac(k, if dl > 0.02 then 1 else 0) then
			local f, h = c * TAU, 1 - exp(-3 * y)
			local q
			if maly and nr == 1 then
				q = B0 + F * (6 * e * h) + V3(cos(f) * 4.5 * h, (0.6 + 4.6 * a) * h - 1.2 * y * y, sin(f) * 2 * h)
			elseif maly then
				q = PK + (NB * cos(f) + NG * sin(f)) * ((1.2 + 2.6 * e) * h) - N * (1.5 * h) - V3(0, 2.6 * y * y, 0)
			else
				q = KOP + V3(cos(f) * (3 + 7 * e) * h + 0.6 * sin(t * 1.4 + a * 9) * y, 1 + (1.5 + 7.5 * a) * h - 2.6 * y * y, sin(f) * 5 * h + 1)
			end
			k.m.Size = k.b * dl
			k.m.CFrame = L.W(CF(naZiemi(q, 0.3)) * r.naKamere * CFrame.Angles(0, 0.5 * sin(t * 2 + a * 9), 0.6 * sin(t * 1.7 + b * 9)))
		end
	end
	local wal = walka(t)
	local lp = if wal > 0.01 then Obr.lapy(t) else nil
	for i, k in self.harm do
		if lp and i <= 6 then -- trzy kręgi na każdą łapę
			local cf = lp[(i - 1) % 2 + 1]
			local y = (puls(t) * 0.5 + (i - 1) // 2 / 3 + 0.17 * (i % 2)) % 1
			if widac(k, sin(pi * y) * 0.62 * wal) then
				local p = cf.Position:Lerp(PK, 0.35) - N * 0.7
				k.m.Size = k.b * (0.8 + 2.3 * wyjscie(y, 2))
				k.m.CFrame = L.W(wzdluz(p, (((kam - p) * ZIEMIA).Unit - N).Unit))
			end
			continue
		end
		local m = gladko(0.75 + 0.08 * i, 1.35 + 0.08 * i, d2) * (1 - gladko(1.75 + 0.06 * i, 2.35 + 0.04 * i, d2))
		if widac(k, m * (0.95 - 0.08 * i)) then
			k.m.Size = k.b * (0.85 * i + 0.5 * max(0, d2 - 0.8) + 0.16 * sin(d2 * 7 - i * 0.9))
			k.m.CFrame = L.W(wzdluz(IMP + V3(0, 0.4, 0), (kam - IMP).Unit) * CFrame.Angles(0.10 * sin(d2 * 2 + i), 0, 0.10 * cos(d2 * 1.7 + i)))
		end
	end
	for i, w in self.har do
		local a, b = los(i, 71), los(i, 72)
		local m = gladko(0.15 + 0.1 * i, 0.65 + 0.1 * i, d2) * (1 - gladko(1.5 + 0.1 * i, 2.35, d2)) * 0.9
		if m < 0.01 then
			w:schowaj()
		else
			w:pokaz(function(q)
				local f = 0.9 * d2 + i * 1.25 - 2.6 * q
				local ro = 2.6 + 1.2 * i + 3.4 * q
				return naZiemi(IMP + V3(cos(f) * ro, 0.6 + 0.8 * i * (a - 0.3) + 1.5 * sin(f * 0.9 + b * 6) + 0.6 * q, sin(f) * ro * 0.55 + 1.5), 0.15)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.38 * (0.4 + 0.6 * sin(pi * q)), m * sin(pi * min(1, q * 1.02 + 0.01)) ^ 0.8
			end)
		end
	end
end

local function iskra(i, t) -- miejsce, krycie, grubość, numer przebiegu
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	if i <= 28 and t < U1 + 0.2 then -- ładowanie: spiralą do piłki
		local y = (t - 1.4 - 1.25 * a) / (0.38 + 0.18 * b)
		if y <= 0 or y >= 1 then return nil end
		local f = c * TAU + 2.6 * y * y
		local ro = (3.6 + 2.2 * e) * (1 - y ^ 1.6) + 0.6
		return M.pilka(t) + V3(cos(f) * ro, 0.2 + abs(sin(f)) * ro * 0.7, (b - 0.5) * ro), sin(pi * y), 0.17, 0
	elseif i <= 56 and t < KON then -- kopnięcie: stożek do przodu
		local y = (t - U1 - 0.04 * a) / (0.4 + 0.5 * b)
		if i <= 28 or y <= 0 or y >= 1 then return nil end
		local f = c * TAU
		local h = (5 + 9 * e) * (1 - exp(-3.4 * y))
		return B0 + (F * (0.75 + 0.4 * a) + (R * cos(f) + V3(0, abs(sin(f)), 0)) * (0.25 + 0.95 * b)).Unit * h, (1 - y) ^ 1.2 * min(1, y * 14), 0.24, 0
	elseif i <= 56 then -- siłowanie: iskry pryskają spod łap do tyłu
		local dl = 0.42 + 0.35 * b
		local x = (t - KON) / dl - a
		local nr = x // 1
		if x < 0 or KON + (nr + a) * dl > PCHA then return nil end
		local y = x - nr
		local f = los(i, 107 + nr) * TAU
		local kier = ((NB * cos(f) + NG * sin(f)) * (0.55 + 0.6 * e) - N * (0.30 + 0.5 * c)).Unit
		return naZiemi(PK + N * 0.4 + kier * (0.9 + (2.4 + 3.4 * los(i, 108 + nr)) * (1 - exp(-2.8 * y))) - V3(0, 1.6 * y * y, 0), 0.1), (1 - y) ^ 1.2 * min(1, y * 10) * (0.6 + 0.4 * napor(t)), 0.19, nr
	end
	local y = (t - TE - 0.06 * a) / (0.6 + 0.8 * b)
	if y <= 0 or y >= 1 then return nil end
	local f = c * TAU
	local h = (5 + 7 * los(i, 105)) * (1 - exp(-3.2 * y))
	return naZiemi(IMP + V3(cos(f), (e - 0.3) * 1.2, sin(f) * 0.6 + 0.3).Unit * h - V3(0, 2.4 * y * y, 0), 0.1), (1 - y) ^ 1.2 * min(1, y * 14), 0.26, 0
end

function M:ustaw(t, r)
	local ladun = gladko(0.9, 2.8, min(Kot.czas(t), 3.0)) * (1 - gladko(U1, U1 + 0.2, t))
	local d2 = t - TE
	local gol = d2 >= 0
	do -- gwiazdki na piłce i siatka bramki
		self.gwP.m.Transparency = 0
		self.gwP.m.Size, self.gwP.m.CFrame = self.gwP.b * (2 * RP), L.W(CF(r.p) * M.obrot(t))
		local br = self.sc.bramka
		br:ustaw(HIT, if gol then klucze(UGI, t, 2) else 0, if gol then 0.22 * min(1, d2 * 12) * exp(-2.1 * d2) * (1 - gladko(1.6, 2.4, d2)) else 0, d2 * 13)
		br:swiec(if gol then 0.85 * min(1, d2 * 14) * exp(-0.9 * d2) * (1 - gladko(1.4, 2.4, d2)) else 0, RGB(214, 150, 255))
	end
	self:_ladowanie(t, r, ladun)
	self:_pekniecia(t, r)
	self:_fale(t, r)
	self:_ogon(t)
	self:_kopula(t, r)
	for i, w in self.iskry do
		local q, k, sz, nr = iskra(i, t)
		local q2, nr2
		if q then
			local _
			q2, _, _, nr2 = iskra(i, t - 0.032)
		end
		if q and q2 and nr2 == nr then w:pokaz(q, q2, sz * (0.7 + 0.8 * los(i, 106)), 0.02, k, 0) else w:schowaj() end
	end

	-- poświaty i światło
	local Q, p = self.blask, r.p
	local wal, wol2 = walka(t), poGolu(t)
	local budzi = gladko(0.3, 1.3, t) * (1 - gladko(U1, U1 + 0.1, t))
	local leci = gladko(U1, U1 + 0.08, t) * (if GOL then 1 - gladko(TE, TE + 0.25, t) else 1 - gladko(PCHA, PCHA + 0.40, t))
	local bije = wal * (0.5 + 0.5 * sin(TAU * puls(t))) -- w rytmie dźwięku
	-- poświata leży dokładnie w środku piłki: odsunięta ku kamerze rozjeżdżałaby się z nią na rozciągniętej części drogi
	local spok = 1 - 0.55 * wal -- w siłowaniu piłka ma być widoczna, nie tonąć w bieli
	Q[1]:dysk(p, r.prawo, 1.55 + 0.12 * sin(t * 4) + 0.15 * bije, 0.45 * budzi + 0.5 * leci * spok)
	Q[2]:dysk(p, r.prawo, 2.2 + 1.2 * ladun + 0.2 * sin(t * 3) + 0.5 * bije, 0.55 * budzi + 0.6 * leci * spok)
	Q[3]:dysk(p, r.prawo, 3.6 + 1.6 * ladun + 0.9 * bije, 0.30 * budzi + 0.35 * leci)
	local bl, gd = blysk(t)
	r.przod(Q[4], gd, 1.5 + 4.2 * bl, 0.95 * bl, 2)
	local nr, d = ostatnie(t, { U1, KON, PCHA, TE })
	r.przod(Q[5], if gol then IMP elseif nr <= 1 then B0 + F * 0.4 else PK, if gol then 6.5 elseif nr <= 1 then 5.5 else 4.6,
		if gol then 0.45 * wol2 elseif nr == 0 then 0 else 0.42 * exp(-5 * d) * min(1, d * 25) * (if nr == 3 and not GOL then 0.6 else 1), 1.5)
	r.przod(Q[6], IMP, 9.0, 0.20 * wol2, 1)
	Q[7]:dysk(p, r.prawo, 2.4, if GOL then 0.55 * gladko(NIES - 0.1, NIES + 0.2, t) * (1 - gladko(WRACA - 0.1, WRACA + 0.4, t)) else 0)
	local a, b = self.swiatla[1], self.swiatla[2]
	a.a.CFrame, a.l.Range, a.l.Brightness = L.W(CF(p + V3(0, 1.4, 0))), 14, 0.40 * budzi + 0.4 * ladun + 0.6 * leci + 0.25 * bije + (if gol then 0 else 1.2 * bl)
	b.a.CFrame, b.l.Range, b.l.Brightness = L.W(CF(IMP + BRAMA.ZVector * 2)), 22, 1.2 * wol2 + (if gol then 0.7 * bl else 0)
end

function M:plansza() end -- na planszę nic nie wchodzi: siłowanie widać przy piłce

function M:schowaj()
	for _, tab in { self.odl, self.slad, self.chm, self.fale, self.echo, self.mach, self.plask, self.rama, self.harm, self.obr, self.gwi, { self.kopula, self.gwP } } do
		for _, x in tab do x.m.Transparency = 1 end
	end
	for _, k in self.kom do k.x.m.Transparency = 1 end
	for _, tab in { self.wir, self.wst, self.har, self.promK, self.blask, self.iskry, { self.noga, self.ogon } } do
		for _, w in tab do w:schowaj() end
	end
	for _, l in self.swiatla do l.l.Brightness = 0 end
end

function M:sila(t)
	local ladun = gladko(0.9, 2.8, t) * (1 - gladko(U1, U1 + 0.2, t))
	local leci = gladko(U1, U1 + 0.08, t) * (1 - gladko(KON, KON + 0.3, t))
	return max(0.4 * ladun, 0.45 * leci, walka(t) * (0.34 + 0.10 * sin(TAU * puls(t)) + 0.12 * napor(t)), (blysk(t)), poGolu(t))
end
return M
