--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Sonic Fracture” według arkusza Pawła z 24.12.2026 (sześć kadrów), kopie rudy kotek gracza.
-- Zamach (obok plansza z nazwą) → kopnięcie rozbija powietrze → fale dźwięku → lot z odłamkami → gol i kopuła → wyciszenie.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera. Nie ma emiterów.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Kot = require(script.Kot)
local Bramka = require(script.Bramka)
local Wstawka = require(script.Wstawka)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 8.4
Atak.NAZWA, Atak.KOLEJNOSC = "Sonic Fracture", 6 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 4.3, 24.5), Vector3.new(1.4, 4.9, 0), 43 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt
local TAU, D = 2 * pi, Atak.DLUGOSC
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	cyjan = RGB(60, 200, 255), blekit = RGB(70, 110, 255), lod = RGB(200, 240, 255), biel = RGB(250, 246, 255), roz = RGB(255, 84, 206), law = RGB(170, 110, 255), jroz = RGB(255, 196, 240),
}
local U1, U2 = 3.0, 4.15 -- kopnięcie i gol
local RP = 0.90 -- promień piłki
local B0 = V3(-5.2, RP + 0.12, 3.2)
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis)
local HIT = V3(0.3, 4.2, Bramka.tyl(4.2))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local O = V3(B0.X, 0, B0.Z) - R * (0.3 * Kot.SKALA) -- prawa łapa trafia w środek piłki
local PEK = B0 + F * 0.9 + V3(0, 0.9, 0) -- środek pęknięcia powietrza
local IMP = BRAMA * V3(HIT.X, HIT.Y, HIT.Z + 2.4)
local KOP = BRAMA * V3(HIT.X - 1.6, 0, 1.6) -- środek kopuły na posadzce

---------------------------------------------------------------- tor piłki
local C1, C2 = B0 + F * 6 + V3(0, 3.8, 0) + R * 2.4, T - F * 6 + V3(0, 2.6, 0) + R * 1.6
local function tor(x)
	local q = 1 - x
	return B0 * (q * q * q) + C1 * (3 * q * q * x) + C2 * (3 * q * x * x) + T * (x * x * x)
end
local function kierunek(x) return (tor(min(1, x + 0.01)) - tor(max(0, x - 0.01))).Unit end
local function lot(t)
	local x = udzial(U1, U2, t)
	return mix(x, 0.5 + 0.5 * (2 * x - 1) ^ 3, 0.22)
end
local UGI = { { U2, 0 }, { U2 + 0.10, 1.25 }, { U2 + 0.24, 1.55 }, { U2 + 0.52, -0.10 }, { U2 + 0.80, 0.14 }, { U2 + 1.10, 0 } }
local function pilka(t)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.2, 2.4, t)), B0.Z)
	elseif t <= U2 then
		return tor(lot(t))
	elseif t < 7.35 then -- siatka łapie piłkę, potem opad i dwa niskie odbicia
		local q = t - U2
		local w = klucze(UGI, min(t, U2 + 0.24), 2)
		local z = HIT.Z + RP - w + 1.5 * wyjscie(udzial(0.24, 1.5, q), 2)
		local y, vy, g, cz = HIT.Y, 0, 17, max(0, q - 0.22)
		for _ = 1, 4 do
			local l = (vy + sqrt(vy * vy + 2 * g * (y - RP))) / g
			if cz <= l then break end
			cz -= l
			vy, y = (g * l - vy) * 0.42, RP
			if vy < 0.7 then vy, cz = 0, 0 end
		end
		return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), max(RP, y + vy * cz - g / 2 * cz * cz), z)
	end
	return V3(B0.X, RP, B0.Z)
end
local OBR = { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.7 }, { U1, 0.9 }, { U1 + 0.25, 6 }, { U2, 21 }, { U2 + 0.25, 23 }, { U2 + 1.4, 20 }, { U2 + 2.4, 6 * pi }, { D, 6 * pi } }
local function rozmiar(t) return (1 - gladko(6.85, 7.25, t)) + sprezyscie(udzial(7.45, 7.95, t)) end

---------------------------------------------------------------- budowa
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicSonicFracture"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(O, F, R)
	s.bramka = Bramka.nowa(dom, BRAMA)
	s.pilka, s.pgw = siatka(S.pilka(), "Pilka"), siatka(S.dwanascieGwiazd(), "PilkaGwiazdy")
	s.pgw.m.Color = RGB(215, 210, 215)

	local wz = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	local function krysztaly(nazwa, n)
		local t = {}
		for i = 1, n do t[i] = siatka(wz[i % 3 + 1]:Clone(), nazwa .. i) end
		return t
	end
	s.odl, s.slad = krysztaly("Odlamek", 34), krysztaly("Slad", 34)
	for _, w in wz do w:Destroy() end
	s.chm = { siatka(S.chmura(200, 1), "Chmura1"), siatka(S.chmura(200, 2), "Chmura2") }

	-- pęknięte powietrze: trzy pierścienie po 11 tafli o wspólnych, poszarpanych brzegach
	s.kom = {}
	local PR, N = { 0.35, 2.0, 4.6, 8.2 }, 11
	local function wezel(r, i)
		i %= N
		local f = (i + 0.62 * (los(i + 3, r + 60) - 0.5) + r * 0.32) / N * TAU
		local q = PR[r] * (1 + 0.34 * (los(i, r + 50) - 0.5))
		return V3(cos(f) * q, sin(f) * q, 0)
	end
	for r = 1, 3 do
		for i = 0, N - 1 do
			local p = { wezel(r, i), wezel(r, i + 1), wezel(r + 1, i + 1), wezel(r + 1, i) }
			local sr = (p[1] + p[2] + p[3] + p[4]) / 4
			for j = 1, 4 do p[j] -= sr end
			local nr = #s.kom + 1
			s.kom[nr] = { x = siatka(S.komorka(p, nr), "Pekniecie" .. nr), sr = sr }
		end
	end

	-- fale dźwięku
	local fw, cw = S.falaDzwieku(), { S.cienka(RGB(120, 226, 255)), S.cienka(RGB(255, 150, 230)) }
	local function fale(nazwa, n) local t = {} for i = 1, n do t[i] = siatka(fw:Clone(), nazwa .. i) end return t end
	s.fale, s.mach, s.plask, s.rama = fale("Fala", 7), fale("Mach", 6), fale("Plask", 7), fale("Rama", 1)
	s.harm = {}
	for i = 1, 7 do s.harm[i] = siatka(cw[i % 2 + 1]:Clone(), "Harmoniczna" .. i) end
	s.obr = {}
	for i = 1, 4 do s.obr[i] = siatka(cw[i % 2 + 1]:Clone(), "Obrecz" .. i) end
	fw:Destroy()
	for _, c in cw do c:Destroy() end
	s.kopula = siatka(S.kopula(), "Kopula")

	-- gwiazdki
	local gw = { S.gwiazda(1), S.gwiazda(2), S.gwiazda(3) }
	s.gwi, s.tlo = {}, {}
	for i = 1, 48 do s.gwi[i] = siatka(gw[i % 3 + 1]:Clone(), "Gwiazdka" .. i) end
	for i = 1, 16 do s.tlo[i] = siatka(gw[i % 3 + 1]:Clone(), "GwiazdkaTla" .. i) end
	for _, g in gw do g:Destroy() end

	-- wstęgi
	s.wir = {}
	for i = 1, 4 do
		local c = if i % 2 == 0 then K.roz else K.cyjan
		s.wir[i] = Wstega.nowa(o, 14, { { w = 3, k0 = c, a = 0.35 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.9, z = 0.2, j = 1.2 } })
	end
	s.noga = Wstega.nowa(o, 12, { { w = 3.4, k0 = K.roz, k1 = K.law, a = 0.5 }, { w = 1, k0 = K.biel, k1 = K.jroz, a = 1, z = 0.2, j = 1.3 } })
	s.ogon = Wstega.nowa(o, 14, { { w = 3.8, k0 = K.roz, k1 = K.law, a = 0.42, z = -0.4 }, { w = 1.8, k0 = K.jroz, k1 = K.roz, a = 0.65, z = -0.2 }, { w = 0.6, k0 = K.biel, k1 = K.jroz, a = 1, j = 1.4 } })
	s.wst = {}
	for i = 1, 7 do
		local c = ({ K.roz, K.cyjan, K.law })[i % 3 + 1]
		s.wst[i] = Wstega.nowa(o, 14, { { w = 3, k0 = c, k1 = K.law, a = 0.40 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.95, z = 0.2, j = 1.2 } })
	end
	s.har = {}
	for i = 1, 5 do
		local c = ({ K.cyjan, K.roz, K.law })[i % 3 + 1]
		s.har[i] = Wstega.nowa(o, 16, { { w = 3, k0 = c, a = 0.35 }, { w = 0.7, k0 = K.biel, k1 = c, a = 0.9, z = 0.2, j = 1.2 } })
	end
	s.promK = {}
	for i = 1, 26 do s.promK[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.law, K.roz })[i % 3 + 1], 0, false, 1.2) end
	s.blask = {}
	for i, c in { K.biel, K.roz, K.law, K.biel, K.roz, K.cyjan, K.roz } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.iskry = {}
	for i = 1, 90 do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.jroz, K.law, K.roz })[i % 4 + 1], 0.1, false, 1.4) end
	s.swiatla = {}
	for i, c in { RGB(255, 170, 236), RGB(200, 200, 255) } do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, false, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	s.wstawka = Wstawka.nowa(dom, s.kot)
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(math.rad(Atak.KAMERA[3] / 2))
local function wKadrze(cf) -- odłamek lecący ku widzowi nie wypada za dolny brzeg: od 60% wysokości miękko zwalnia
	local q = KAM:PointToObjectSpace(cf.Position)
	local g = -q.Z * TG
	if q.Y > -0.6 * g then return cf end
	return CFrame.new(KAM:PointToWorldSpace(V3(q.X, -g * (0.6 + 0.16 * (1 - exp(-(-q.Y / g - 0.6) / 0.16))), q.Z))) * cf.Rotation
end
local function krysztal(x, cf, dl, gr) -- rośnie i maleje, nigdy nie blednie
	if dl < 0.02 then
		x.m.Transparency = 1
		return
	end
	x.m.Transparency = 0.02
	x.m.Size, x.m.CFrame = V3(x.b.X * gr, x.b.Y * dl, x.b.Z * gr), wKadrze(cf)
end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Vector3.yAxis, kier) end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or KAM
	self.wstawka:ustaw(t - (U1 - Wstawka.PEKA), kcf, TG) -- plansza leci równolegle z zamachem i pęka w chwili kopnięcia
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local d1, d2 = t - U1, t - U2
	local p = pilka(t)
	local x = lot(t)
	local twarz = CFrame.lookAlong(Vector3.zero, (kcf.Position - V3(0, 4, 0)).Unit) -- −Z patrzy w kamerę
	local function przod(b, q, r, k, bliz)
		local ku = kcf.Position - q
		local m = ku.Magnitude
		b:dysk(q + ku * (bliz / m), prawo, r * (m - bliz) / m, k)
	end
	local ladun = gladko(0.9, 2.8, t) * (1 - gladko(U1, U1 + 0.2, t))
	local leci = gladko(U1, U1 + 0.08, t) * (1 - gladko(U2, U2 + 0.25, t))

	-- 0. KOTEK, PIŁKA, BRAMKA
	self.kot:ustaw(t, D)
	do
		local r = rozmiar(t)
		local cf = CF(p) * CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		for _, k in { self.pilka, self.pgw } do
			k.m.Transparency = if r < 0.02 then 1 else 0
			k.m.Size, k.m.CFrame = k.b * (2 * RP * max(0.02, r)), cf
		end
		self.bramka:ustaw(HIT, if d2 < 0 then 0 else klucze(UGI, t, 2), if d2 < 0 then 0 else 0.20 * min(1, d2 * 12) * exp(-2.2 * d2) * (1 - gladko(1.6, 2.4, d2)), d2 * 13)
	end

	-- 1. ZAMACH: kręgi na posadzce, wir i iskry zbierają się przy piłce
	for i, k in self.plask do
		if i <= 4 then
			local y = (t * (0.45 + 0.02 * i) + i / 4) % 1
			if widac(k, sin(pi * y) * 0.75 * ladun) then
				k.m.Size = k.b * (0.9 + 3.6 * y)
				k.m.CFrame = CF(B0.X, 0.05 + 0.01 * i, B0.Z)
			end
		else -- fale po posadzce od kopnięcia i od kopuły
			local d = if i == 5 then d1 else d2 - 0.14 * (i - 6)
			local y = d / (if i == 5 then 0.8 else 1.5)
			if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.3) * 0.8) then
				k.m.Size = k.b * (0.5 + (if i == 5 then 7 else 14 - 2 * (i - 6)) * wyjscie(y, 3))
				k.m.CFrame = CF((if i == 5 then B0 else KOP) * V3(1, 0, 1) + V3(0, 0.06 + 0.01 * i, 0))
			end
		end
	end
	for i, w in self.wir do
		local a, b = los(i, 11), los(i, 12)
		local m = gladko(0.5 + 0.25 * i, 1.4 + 0.25 * i, t) * (1 - gladko(U1 - 0.05, U1 + 0.12, t)) * 0.85
		if m < 0.01 then
			w:schowaj()
		else
			local zac = 1 - 0.35 * gladko(1.6, 2.9, t)
			w:pokaz(function(q)
				local f = a * TAU + t * (2.4 + b) + 0.5 * max(0, t - 1.4) ^ 2 - q * 2.9
				local r = (1.5 + 0.28 * i + 0.5 * q) * zac
				return p + V3(cos(f) * r, (i - 2.5) * 0.42 + 0.35 * sin(f * 1.5 + i) + 0.3, sin(f) * r)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.13 * (1 - 0.7 * q), m * sin(pi * min(1, q * 1.02 + 0.02)) ^ 0.7
			end)
		end
	end
	local nm = gladko(2.80, 2.90, t) * (1 - gladko(3.18, 3.5, t))
	if nm < 0.01 then
		self.noga:schowaj()
	else
		self.noga:pokaz(function(q) return self.kot:but(max(2.76, min(t, 3.22) - 0.18 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.62 * (1 - 0.75 * q), nm * (1 - q) ^ 0.9
		end)
	end

	-- 2. PĘKNIĘCIE POWIETRZA
	local pcf = CF(PEK) * CFrame.lookAlong(Vector3.zero, ((PEK - kcf.Position) * V3(1, 0.4, 1)).Unit) * CFrame.Angles(0, -0.38, 0)
	for i, k in self.kom do
		local a, b, c = los(i, 21), los(i, 22), los(i, 23)
		local r = k.sr.Magnitude
		local d = d1 - 0.012 * r
		local m = if d <= 0 then 0 else min(1, d * 28) * (1 - gladko(0.22 + 0.30 * a, 0.62 + 0.45 * b, d))
		if widac(k.x, m) then
			local h = 1 - exp(-3.2 * d)
			k.x.m.Size = k.x.b * mix(0.72, 1.02, wyjscie(udzial(0, 0.12, d), 3)) * (1 - 0.35 * gladko(0.4, 1.1, d))
			k.x.m.CFrame = pcf * CF(k.sr * (1 + (0.22 + 0.42 * c) * h) + V3(0, -0.5 * d * d, (c - 0.35) * 3.4 * h)) * CFrame.Angles((a - 0.5) * 1.7 * h, (b - 0.5) * 1.9 * h, (c - 0.5) * 0.7 * h)
		end
	end
	for i, k in self.chm do
		local st = U1 + 0.02 * (i - 1)
		local y = udzial(st, st + 0.8 + 0.2 * i, t)
		if widac(k, if y <= 0 then 0 else min(1, y * 26) * (1 - gladko(0.30, 1, y))) then
			k.m.Size = k.b * (1.0 + ({ 7.0, 5.0 })[i] * wyjscie(y, 3.4)) * V3(1, 0.70, 0.85)
			k.m.CFrame = CF(B0 + F * (5.0 * wyjscie(y, 3) * (1.3 - 0.25 * i)) + V3(0, 0.6 - 0.6 * y * y, 0)) * CFrame.Angles(0.3 * i, i + (0.5 + 0.2 * i) * wyjscie(y, 2), 0)
		end
	end
	for i, k in self.odl do
		local a, b, c, e = los(i, 31), los(i, 32), los(i, 33), los(i, 34)
		local y = d1 / (0.9 + 0.9 * b)
		if y <= 0 or y >= 1 then
			krysztal(k, CFrame.identity, 0, 0)
		else
			local z, f = c * 1.5 - 0.4, a * TAU
			local s = sqrt(max(0, 1 - z * z))
			local kier = (V3(cos(f) * s, z, sin(f) * s) + F * 0.75).Unit
			local h = (1.6 + 5 * e + 8 * b) * (1 - exp(-3.6 * y))
			local dl = (0.6 + 1.7 * e * e) * min(1, y * 14) * (1 - gladko(0.45, 1, y))
			krysztal(k, wzdluz(B0 + kier * (1.2 + h) - V3(0, 0.6 * y * y, 0), kier) * CFrame.Angles(2.2 * y * a, 4 * y, 2 * y * c), dl, dl * 0.38)
		end
	end
	for i, w in self.promK do
		local a, b = los(i, 41), los(i, 42)
		local drugi = t > U2 - 0.02
		local d = if drugi then d2 else d1
		local m = if d < 0 then 0 else min(1, d * 30) * (1 - gladko(0.12 + 0.2 * a, (if drugi then 1.0 else 0.6) * (0.7 + 0.5 * a), d))
		local f = (i + 0.6 * a) / 26 * TAU + 0.12 * d
		local kier = prawo * cos(f) + V3(0, sin(f), 0)
		if not drugi then kier = (kier + F * 0.45).Unit end
		local l = (3.5 + 6 * a) * (0.3 + 0.7 * wyjscie(udzial(0, 0.4, d), 3))
		local c = if drugi then IMP else B0
		w:pokaz(c + kier * 0.05, c + kier * l, 0.25, 1.0 + 1.1 * b, 0.55 * m, 0)
	end

	-- 3. FALE DŹWIĘKU: rodzą się na torze jedna po drugiej, każda większa
	for i, k in self.fale do
		local t0 = U1 + 0.04 + 0.085 * (i - 1)
		local y = (t - t0) / (0.95 + 0.05 * i)
		if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.28) * 0.9) then
			local x0 = lot(t0)
			k.m.Size = k.b * (0.8 + (2.6 + 1.05 * i) * wyjscie(y, 3))
			k.m.CFrame = wzdluz(tor(x0) + kierunek(x0) * (1.4 * wyjscie(y, 2)), (kierunek(x0) * V3(1, 0.6, 1)).Unit)
		end
	end
	-- stożek dźwięku za piłką
	for i, k in self.mach do
		local op = 0.045 + 0.075 * i
		local tt = t - op
		local m = gladko(U1 + op, U1 + op + 0.10, t) * (1 - gladko(U2 - 0.05, U2 + 0.18 + 0.05 * i, t)) * (0.95 - 0.10 * i)
		if widac(k, m) then
			local xx = lot(max(U1, tt))
			local puls = 1 + 0.08 * sin(t * 40 - i * 1.6)
			k.m.Size = k.b * ((0.95 + 0.34 * i) * puls)
			k.m.CFrame = wzdluz(tor(xx), kierunek(xx))
		end
	end

	-- 4. SMUGA, WSTĘGI I ODŁAMKI NA TORZE
	do
		local og = gladko(U1 + 0.02, U1 + 0.12, t) * (1 - gladko(U2 + 0.02, U2 + 0.50, t))
		if og < 0.01 then
			self.ogon:schowaj()
		else
			self.ogon:pokaz(function(q) return tor(lot(math.clamp(t - 0.60 * q, U1, U2))) end, function(q)
				q = math.clamp(q, 0, 1)
				return 1.1 * (1 - 0.72 * q), og * gladko(-0.05, 0.05, q) * (1 - q) ^ 0.9
			end)
		end
	end
	for i, w in self.wst do
		local a, b = los(i, 51), los(i, 52)
		local og = gladko(U1 + 0.05, U1 + 0.22, t) * (1 - gladko(U2 + 0.35 + 0.35 * a, U2 + 1.0 + 0.5 * a, t))
		if og < 0.01 then
			w:schowaj()
		else
			local dlug = 0.75 + 0.35 * b + 0.5 * gladko(U2, U2 + 0.8, t)
			w:pokaz(function(q)
				local xx = lot(math.clamp(t - 0.03 - dlug * q, U1, U2))
				local n = kierunek(xx)
				local bok = n:Cross(Vector3.yAxis).Unit
				local f = i / 7 * TAU + 5.2 * xx * (if i % 2 == 0 then 1 else -1) + 0.5 * d1
				local r = (0.55 + 1.5 * b) * (0.25 + sin(pi * min(1, xx * 0.9 + 0.05))) * (1 + 0.8 * gladko(U2, U2 + 1.2, t))
				return tor(xx) + (bok * cos(f) + bok:Cross(n) * sin(f)) * r
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.24 * (1 - 0.6 * q), og * gladko(-0.02, 0.10, q) * (1 - q) ^ 0.8
			end)
		end
	end
	for i, k in self.slad do
		local a, b, c, e = los(i, 61), los(i, 62), los(i, 63), los(i, 64)
		local t0 = U1 + 0.08 + (U2 - U1 - 0.14) * (i - 0.5) / 34
		local y = (t - t0) / (0.8 + 1.0 * b)
		if y <= 0 or y >= 1 then
			krysztal(k, CFrame.identity, 0, 0)
		else
			local x0 = lot(t0)
			local n = kierunek(x0)
			local bok = n:Cross(Vector3.yAxis).Unit
			local f = a * TAU
			local od = bok * cos(f) + bok:Cross(n) * sin(f)
			local h = 1 - exp(-2.6 * y)
			local dl = (0.6 + 1.5 * e * e) * min(1, y * 9) * (1 - gladko(0.45, 1, y))
			krysztal(k, wzdluz(tor(x0) + od * (0.6 + (1.6 + 2.8 * c) * h) + n * (2.6 * h) - V3(0, 1.1 * y * y, 0), (n + od * 0.6).Unit) * CFrame.Angles(3 * y * a, 5 * y, 3 * y * c), dl, dl * 0.42)
		end
	end

	-- 5. KOPUŁA CIŚNIENIA wokół bramki
	local rk = 9.6 * wyjscie(udzial(0, 0.75, d2), 3) + 0.55 * max(0, d2)
	local km = if d2 <= 0 then 0 else min(1, d2 * 12) * (1 - gladko(1.0, 2.0, d2))
	if widac(self.kopula, km * 0.95) then
		self.kopula.m.Size = self.kopula.b * max(0.1, rk)
		self.kopula.m.CFrame = CF(KOP) * CFrame.Angles(0, 0.28 * d2, 0)
	end
	if widac(self.rama[1], km * 0.95) then -- świecący obrys: krąg zawsze przodem do kamery
		self.rama[1].m.Size = self.rama[1].b * max(0.1, rk * 1.03)
		self.rama[1].m.CFrame = CF(KOP) * CFrame.fromRotationBetweenVectors(Vector3.yAxis, ((kcf.Position - KOP) * V3(1, 0, 1)).Unit)
	end
	for i, k in self.obr do -- kręgi energii obiegają kopułę
		if widac(k, km * gladko(0.05 * i, 0.25 + 0.05 * i, d2) * 0.8) then
			k.m.Size = k.b * max(0.1, rk * (0.99 + 0.045 * i))
			k.m.CFrame = CF(KOP) * CFrame.Angles(({ 0.18, -0.30, 0.55, 1.1 })[i], (0.8 + 0.2 * i) * d2 * (if i % 2 == 0 then 1 else -1) + i, ({ 0.35, 0.22, -0.6, 0.3 })[i])
		end
	end
	for i, k in self.gwi do -- cukrowe gwiazdki
		local a, b, c, e = los(i, 81), los(i, 82), los(i, 83), los(i, 84)
		local pierw = i <= 12
		local d = if pierw then d1 - 0.05 * a else d2 - 0.10 * a
		local y = d / (if pierw then 0.9 + 0.6 * b else 1.5 + 1.3 * b)
		local dl = if y <= 0 or y >= 1 then 0 else (0.6 + 1.0 * e) * sprezyscie(udzial(0, 0.14, y)) * (1 - gladko(0.6, 1, y))
		if widac(k, if dl > 0.02 then 1 else 0) then
			local f, h = c * TAU, 1 - exp(-3 * y)
			local q
			if pierw then
				q = B0 + F * (6 * e * h) + V3(cos(f) * 4.5 * h, (0.6 + 4.6 * a) * h - 1.2 * y * y, sin(f) * 2 * h)
			else
				q = KOP + V3(cos(f) * (3 + 8 * e) * h, 1 + (1.5 + 8.5 * a) * h - 2.6 * y * y, sin(f) * 5 * h + 1)
				q += V3(0.6 * sin(t * 1.4 + a * 9), 0, 0) * y
			end
			k.m.Size = k.b * dl
			k.m.CFrame = CF(q) * twarz * CFrame.Angles(0, 0.5 * sin(t * 2 + a * 9), 0.6 * sin(t * 1.7 + b * 9))
		end
	end
	for i, k in self.tlo do -- kilka gwiazdek zawsze płynie w powietrzu
		local a, b, c = los(i, 91), los(i, 92), los(i, 93)
		local y = (t / D + a) % 1
		local dl = (0.35 + 0.5 * c) * sin(pi * y) ^ 0.6
		if widac(k, if dl > 0.03 then 0.9 else 0) then
			k.m.Size = k.b * dl
			k.m.CFrame = CF((b - 0.5) * 38 + 2 * sin(TAU * y + a * 9), 2.5 + 12 * los(i, 94) + 2.4 * y, -10 - 14 * c) * twarz * CFrame.Angles(0, 0.6 * sin(TAU * y * 2 + i), 0.5 * sin(TAU * y + i))
		end
	end

	-- 6. WYCISZENIE: fale harmoniczne i płynące wstęgi
	for i, k in self.harm do
		local m = gladko(0.75 + 0.08 * i, 1.35 + 0.08 * i, d2) * (1 - gladko(2.0 + 0.09 * i, 2.75 + 0.05 * i, d2))
		if widac(k, m * (0.95 - 0.08 * i)) then
			k.m.Size = k.b * (0.9 * i + 0.5 * max(0, d2 - 0.8) + 0.16 * sin(d2 * 7 - i * 0.9))
			k.m.CFrame = wzdluz(IMP + V3(0, 0.4, 0), (kcf.Position - IMP).Unit) * CFrame.Angles(0.10 * sin(d2 * 2 + i), 0, 0.10 * cos(d2 * 1.7 + i))
		end
	end
	for i, w in self.har do
		local a, b = los(i, 71), los(i, 72)
		local m = gladko(0.15 + 0.1 * i, 0.65 + 0.1 * i, d2) * (1 - gladko(1.8 + 0.1 * i, 2.7, d2)) * 0.9
		if m < 0.01 then
			w:schowaj()
		else
			w:pokaz(function(q)
				local f = 0.9 * d2 + i * 1.25 - 2.6 * q
				local r = 3.0 + 1.6 * i + 4.5 * q
				return IMP + V3(cos(f) * r, 0.6 + 0.8 * i * (a - 0.3) + 1.5 * sin(f * 0.9 + b * 6) + 0.6 * q, sin(f) * r * 0.55 + 1.5)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.38 * (0.4 + 0.6 * sin(pi * q)), m * sin(pi * min(1, q * 1.02 + 0.01)) ^ 0.8
			end)
		end
	end

	-- 7. ISKRY
	local function iskra(i, tt)
		local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
		if i <= 28 then -- ładowanie: spiralą do piłki
			local y = (tt - 1.3 - 1.25 * a) / (0.38 + 0.18 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU + 2.6 * y * y
			local r = (3.6 + 2.2 * e) * (1 - y ^ 1.6) + 0.6
			return pilka(tt) + V3(cos(f) * r, 0.2 + math.abs(sin(f)) * r * 0.7, (b - 0.5) * r), sin(pi * y), 0.17
		elseif i <= 56 then -- kopnięcie: stożek do przodu
			local y = (tt - U1 - 0.04 * a) / (0.4 + 0.5 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU
			local h = (5 + 9 * e) * (1 - exp(-3.4 * y))
			return B0 + (F * (0.75 + 0.4 * a) + (R * cos(f) + V3(0, math.abs(sin(f)), 0)) * (0.25 + 0.95 * b)).Unit * h, (1 - y) ^ 1.2 * min(1, y * 14), 0.24
		end
		local y = (tt - U2 - 0.06 * a) / (0.6 + 0.8 * b)
		if y <= 0 or y >= 1 then return nil end
		local f = c * TAU
		local h = (5 + 7 * los(i, 105)) * (1 - exp(-3.2 * y))
		return IMP + V3(cos(f), (e - 0.3) * 1.2, sin(f) * 0.6 + 0.3).Unit * h - V3(0, 2.4 * y * y, 0), (1 - y) ^ 1.2 * min(1, y * 14), 0.26
	end
	for i, w in self.iskry do
		local q, k, sz = iskra(i, t)
		local q2 = if q then iskra(i, t - 0.032) else nil
		if q and q2 then w:pokaz(q, q2, sz * (0.7 + 0.8 * los(i, 106)), 0.02, k, 0) else w:schowaj() end
	end

	-- 8. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local ku = (kcf.Position - p).Unit
	local budzi = gladko(0.3, 1.3, t) * (1 - gladko(U1, U1 + 0.1, t))
	local wyb1 = if d1 < 0 then gladko(U1 - 0.05, U1, t) else exp(-d1 * 9)
	local wyb2 = if d2 < 0 then gladko(U2 - 0.05, U2, t) else exp(-d2 * 6)
	local wol2 = if d2 < 0 then 0 else min(1, d2 * 20) * exp(-1.15 * d2) * (1 - gladko(1.6, 2.6, d2))
	Q[1]:dysk(p - ku * 0.6, prawo, 1.55 + 0.12 * sin(t * 4), 0.45 * budzi + 0.5 * leci)
	Q[2]:dysk(p - ku * 0.8, prawo, 2.2 + 1.2 * ladun + 0.2 * sin(t * 3), 0.55 * budzi + 0.6 * leci)
	Q[3]:dysk(p - ku * 1.2, prawo, 3.6 + 1.6 * ladun, 0.30 * budzi + 0.35 * leci)
	przod(Q[4], if t < 3.6 then B0 + F * 0.4 else IMP, if t < 3.6 then 1.5 + 4.0 * wyb1 else 1.6 + 4.6 * wyb2, if t < 3.6 then 0.95 * wyb1 else 0.95 * wyb2, 2)
	przod(Q[5], if t < 3.6 then B0 + F * 0.4 else IMP, if t < 3.6 then 5.5 else 6.5, if t < 3.6 then 0.42 * exp(-max(0, d1) * 5) * gladko(U1 - 0.04, U1 + 0.02, t) else 0.45 * wol2, 1.5)
	przod(Q[6], IMP, 9.5, 0.20 * wol2, 1)
	local zn = gladko(6.85, 7.1, t) * (1 - gladko(7.2, 7.42, t)) + gladko(7.4, 7.65, t) * (1 - gladko(7.85, 8.2, t)) -- piłka zmienia się w światło i z niego wraca
	przod(Q[7], p, 1.8, 0.8 * zn, 1)
	local sw = self.swiatla
	sw[1].a.CFrame, sw[1].l.Range, sw[1].l.Brightness = CF(p + V3(-0.6, 0.6, 1.5)), 13, 0.40 * budzi + 0.4 * ladun + 0.5 * leci + 1.2 * (if d1 > -0.05 and d1 < 1 then wyb1 else 0)
	sw[2].a.CFrame, sw[2].l.Range, sw[2].l.Brightness = CF(IMP + BRAMA.ZVector * 2), 22, 1.2 * wol2 + 0.7 * wyb2 * (if d2 > -0.05 then 1 else 0)
	local en = max(0.4 * ladun, if d1 > -0.05 then wyb1 else 0, 0.45 * leci, if d2 > -0.05 then max(wyb2, wol2) else 0)
	local czyt = gladko(U1 - 2.15, U1 - 1.75, t) * (1 - gladko(U1 - 0.04, U1 + 0.02, t)) -- gdy na planszy są napisy, bloom słabnie
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = (0.10 + 0.20 * en) * (1 - 0.6 * czyt), (20 + 10 * en) * (1 - 0.4 * czyt), 1.75 + 0.3 * czyt
end

-- Emiterów nie ma celowo; odtwarzacz woła tę funkcję przy każdym efekcie.
function Atak:pylDo() end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
