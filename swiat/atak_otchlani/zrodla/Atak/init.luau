--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Abyssal Reaper” według arkusza Pawła z 24.12.2026 (sześć kadrów), bez tła.
-- Pieczęć → portal → kosa wychodzi z otchłani → obrotowe cięcie → rozdarcie rzeczywistości → blizna i spokój.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Postac = require(script.Postac)
local Ksztalty = require(script.Ksztalty)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga, Siec, zygzak = L.Wstega, L.Smuga, L.Siec, L.zygzak

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 10
Atak.NAZWA, Atak.KOLEJNOSC = "Abyssal Reaper", 4 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(0, 5.6, 26), Vector3.new(0, 7.1, 0), 45 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local DYM = "rbxasset://textures/particles/smoke_main.dds"
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	fiolet = RGB(132, 46, 255), jasny = RGB(190, 110, 255), magenta = RGB(255, 46, 205), karmazyn = RGB(255, 26, 74), roz = RGB(255, 150, 232), biel = RGB(255, 234, 255), czern = RGB(16, 8, 30),
}
local U = 5.13 -- rozdarcie pęka
local BOH = V3(0, 0, 3.4)
local PORTAL = V3(0, 9.0, -7)
local ROZD = CF(0, 8.5, -6) * CFrame.Angles(0, 0, rad(7))
local RAMA = CF(BOH + V3(0, 3.1, 0)) * CFrame.Angles(rad(9), 0, rad(6)) -- płaszczyzna cięcia
local SK = 0.80 -- wielkość kosy w dłoniach

---------------------------------------------------------------- kosa: kąt cięcia i położenie
local KAT = { { 4.00, -90 }, { 4.52, -136 }, { 4.70, -143 }, { 4.83, -70 }, { 4.95, 70 }, { 5.08, 214 }, { 5.22, 266 }, { 5.60, 281 }, { 6.70, 270 } }
local function kat(t) return rad(klucze(KAT, t, 2)) end
-- przy zamachu i po cięciu ostrze odchyla się płazem do kamery, w cięciu leży w jego płaszczyźnie
local PRZECHYL = { { 4.0, 62 }, { 4.66, 74 }, { 4.84, 0 }, { 5.2, 0 }, { 5.7, 34 }, { 7, 40 } }
local function wDloniach(f, t)
	local u, st = V3(sin(f), 0, cos(f)), V3(cos(f), 0, -sin(f))
	return RAMA * CFrame.fromMatrix(u * (2.0 + 1.3 * SK) + st * 1.05, st, u) * CFrame.Angles(0, rad(klucze(PRZECHYL, t, 2)), 0)
end
local STOI = CFrame.fromMatrix(BOH + V3(-2.25, 6.4 * SK, 0.75), V3(-1, 0, 0), V3(0, 1, 0))
local function kosa(t)
	local wyl = gladko(2.05, 3.15, t)
	local obr = gladko(2.30, 3.35, t)
	local rece = gladko(3.45, 4.08, t)
	local stan = gladko(6.35, 7.25, t)
	-- z otchłani wychodzi ostrzem do przodu, a potem staje bokiem za postacią
	local p = PORTAL + V3(-1.7, -0.7, -5):Lerp(V3(-1.9, 0.5 + 0.18 * sin(t * 3), 4.4), wyl)
	local r = (CFrame.Angles(rad(52), 0, 0) * CFrame.Angles(0, rad(-24), rad(35))):Lerp(CFrame.Angles(0, 0, rad(-40 + 2.5 * sin(t * 2.2))), obr)
	local cf, sk = CF(p) * r, mix(0.75, 1.42, wyl)
	if rece > 0 then
		local luk = V3(0, 1.6, 1.5) * sin(pi * rece)
		local h = wDloniach(kat(t), t)
		cf = CF(cf.Position:Lerp(h.Position, rece) + luk) * cf.Rotation:Lerp(h.Rotation, rece) * CFrame.Angles(0, 0, -TAU * rece)
		sk = mix(sk, SK, rece)
	end
	if stan > 0 then cf = cf:Lerp(STOI, stan) + V3(0, 0.5, 0.9) * sin(pi * stan) end
	return cf, sk, gladko(2.05, 2.30, t) * (1 - gladko(9.0, 9.65, t))
end

---------------------------------------------------------------- budowa
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicAbyssalReaper"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local kolec = S.kolec()
	s.postac = Postac.nowy(dom, kolec)
	kolec:Destroy()
	s.kosa = siatka(S.kosa(), "Kosa")

	-- pieczęć i portal
	s.piecz = { siatka(S.pieczecZewn(), "PieczecZewn"), siatka(S.pieczecWewn(), "PieczecWewn") }
	s.otchlan = siatka(S.otchlan(), "Otchlan")
	local F, M, R, C = RGB(110, 40, 220), RGB(240, 50, 190), RGB(255, 170, 240), RGB(220, 24, 70)
	s.wiry = {
		siatka(S.wir({ r0 = 0.60, ramiona = 3, skret = 9, ostrosc = 1.0, krycie = 0.80, we = 0.35, wy = 0.45, k0 = RGB(84, 30, 190), k1 = RGB(46, 20, 110), jasny = F }), "Wir1"),
		siatka(S.wir({ r0 = 0.66, ramiona = 5, skret = 11, ostrosc = 1.7, krycie = 1, we = 0.25, wy = 0.40, k0 = M, k1 = F, jasny = R }), "Wir2"),
		siatka(S.wir({ r0 = 0.70, ramiona = 4, skret = -8, ostrosc = 2.4, krycie = 1, we = 0.25, wy = 0.45, k0 = C, k1 = RGB(130, 16, 90), jasny = R }), "Wir3"),
		siatka(S.wir({ r0 = 0.12, ramiona = 3, skret = 5, ostrosc = 2.0, krycie = 0.55, we = 0.30, wy = 0.55, k0 = RGB(40, 16, 96), k1 = F, jasny = RGB(150, 70, 250) }), "WirGlebi"),
	}
	s.runy = { siatka(S.runy(1), "Runy1"), siatka(S.runy(2), "Runy2") }
	s.tunel = {}
	local tu = S.tunel()
	for i = 1, 8 do s.tunel[i] = siatka(tu:Clone(), "Tunel" .. i) end
	tu:Destroy()
	s.promP = {}
	for i = 1, 12 do s.promP[i] = Smuga.nowa(o, if i % 3 == 0 then K.magenta else K.fiolet, K.fiolet, -1.5, false, 1) end

	-- żywe kształty i języki energii
	s.slad = Ksztalty.slad(dom)
	s.rozd = Ksztalty.rozdarcie(dom)
	local function jezyki(nazwa, n, pkt, profil, barwy)
		local siec, t = Siec.nowa(28), {}
		for i = 1, n do
			local b = barwy[i % #barwy + 1]
			t[i] = siec:piorun(pkt, S.E(b[1]), S.E(b[2]), false, profil)
			t[i].pelny = true
		end
		siec:gotowe(nazwa, dom)
		return t
	end
	local OGIEN = { bok = { -1, -0.52, 0, 0.52, 1 }, kr = { 0, 0.62, 0.95, 0.62, 0 }, mieszaj = 0.30 }
	local MROK = { bok = { -1, -0.66, 0, 0.66, 1 }, kr = { 0, 0.96, 1, 0.96, 0 }, mieszaj = 0.90 }
	s.mrok = jezyki("Mrok", 18, 16, MROK, { { RGB(150, 60, 240), RGB(10, 5, 22) }, { RGB(190, 30, 110), RGB(12, 4, 20) } })
	s.ogien = jezyki("Ogien", 72, 9, OGIEN, { { RGB(120, 40, 230), RGB(255, 130, 235) }, { RGB(214, 18, 66), RGB(255, 120, 170) }, { RGB(150, 40, 230), RGB(235, 90, 240) } })
	local siec = Siec.nowa(28)
	local fi, ka, ma, bi = S.E(RGB(150, 60, 255)), S.E(RGB(235, 20, 66)), S.E(RGB(250, 60, 210)), S.E(RGB(255, 226, 250))
	s.pior, s.piorG, s.szcz, s.ziem = {}, {}, {}, {}
	for i = 1, 14 do
		local b = if i % 3 == 0 then fi elseif i % 3 == 1 then ka else ma
		s.pior[i], s.piorG[i] = siec:piorun(18, b, bi), siec:piorun(8, b, bi)
	end
	for i = 1, 18 do s.szcz[i] = siec:piorun(9, if i % 2 == 0 then ma else fi, bi) end
	for i = 1, 12 do s.ziem[i] = siec:piorun(11, if i % 3 == 0 then ka else fi, ma, true) end
	siec:gotowe("Pioruny", dom)

	-- wstęgi: wokół postaci, włókna cięcia, krawędź kosy
	s.wst = {}
	for i = 1, 6 do
		local c = if i % 2 == 0 then K.karmazyn else K.fiolet
		s.wst[i] = Wstega.nowa(o, 14, { { w = 3.2, k0 = c, a = 0.40, z = 0 }, { w = 0.8, k0 = K.roz, k1 = c, a = 0.95, z = 0.2, j = 1.3 } })
	end
	s.wlok = {}
	for i = 1, 8 do
		local c = ({ K.magenta, K.karmazyn, K.fiolet, K.jasny })[i % 4 + 1]
		s.wlok[i] = Wstega.nowa(o, 14, { { w = 3, k0 = c, a = 0.40 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.95, z = 0.2, j = 1.3 } })
	end
	s.kraw = Wstega.nowa(o, 9, { { w = 1, k0 = K.magenta, k1 = K.karmazyn, a = 0.55, z = 0.6 }, { w = 0.34, k0 = K.roz, k1 = K.biel, a = 0.75, z = 0.9, j = 1.2 } })

	-- rozdarcie: promienie, fale, gwiazdy w środku
	s.promR = {}
	for i = 1, 20 do s.promR[i] = Smuga.nowa(o, if i % 4 == 0 then K.karmazyn else K.roz, if i % 2 == 0 then K.magenta else K.fiolet, 0, false, 1.1) end
	s.fale = {
		siatka(S.fala(RGB(110, 36, 220), RGB(240, 80, 220)), "Fala1"), siatka(S.fala(RGB(170, 16, 70), RGB(230, 40, 110)), "Fala2"),
		siatka(S.fala(RGB(90, 30, 200), RGB(150, 70, 250)), "Fala3"), siatka(S.fala(RGB(110, 30, 200), RGB(235, 90, 230)), "FalaPion"),
	}
	s.gwiazdy = {}
	for i = 1, 26 do s.gwiazdy[i] = Smuga.nowa(o, ({ K.jasny, K.roz, K.magenta })[i % 3 + 1], K.jasny, 1.2, true, 1.4) end
	-- odłamki: skały i tafle rozbitej przestrzeni
	s.skaly, s.tafle = {}, {}
	for i = 1, 26 do
		local p = Instance.new(if i % 3 == 0 then "WedgePart" else "Part")
		p.Name, p.Color, p.Material = "Skala" .. i, RGB(44, 30, 72):Lerp(RGB(78, 52, 118), los(i, 6)), Enum.Material.Slate
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency, p.Parent = true, false, false, false, false, 1, dom
		s.skaly[i] = p
	end
	for v = 1, 3 do
		local w = S.odlamek(v)
		for i = v, 27, 3 do s.tafle[i] = siatka(w:Clone(), "Tafla" .. i) end
		w:Destroy()
	end

	-- poświaty, iskry, żar, dym
	s.blask = {}
	for i, c in { K.biel, K.magenta, K.fiolet, K.fiolet, K.magenta, K.karmazyn } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.iskry = {}
	for i = 1, 90 do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.magenta, K.karmazyn, K.fiolet, K.roz })[i % 4 + 1], 0.1, false, 1.5) end
	s.zar = {}
	for i = 1, 44 do
		local c = ({ K.magenta, K.karmazyn, K.fiolet })[i % 3 + 1]
		s.zar[i] = Smuga.nowa(o, c, c, 0.2, true, 1.6)
	end
	s.popiol = {}
	for i = 1, 30 do
		local c = if i % 3 == 0 then K.karmazyn else K.jasny
		s.popiol[i] = Smuga.nowa(o, c, c, 0.6, true, 1.6)
	end
	s.dym, s.mgla = {}, {}
	for i = 1, 22 do
		s.dym[i] = Smuga.nowa(o, K.czern, K.czern, 0, true, 1, DYM)
		s.dym[i].b.LightEmission = 0
	end
	for i = 1, 16 do
		local c = if i % 3 == 0 then RGB(120, 30, 96) else RGB(84, 46, 160)
		s.mgla[i] = Smuga.nowa(o, c, c, 0, true, 1, DYM)
		s.mgla[i].b.LightEmission = 0.35
	end

	s.swiatla = {}
	for i, c in { RGB(230, 130, 255), RGB(150, 80, 255), RGB(255, 70, 170) } do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, false, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting

	s.pyl = {}
	local function emiter(nazwa, wl)
		local a = L.zaczep(o)
		local e = Instance.new("ParticleEmitter")
		e.Name, e.Enabled, e.Rate, e.Texture = nazwa, false, 0, "rbxasset://textures/particles/explosion01_implosion_main.dds"
		e.LightEmission, e.LightInfluence = 1, 0
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.1), NumberSequenceKeypoint.new(0.6, 0.35), NumberSequenceKeypoint.new(1, 1) })
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.40), NumberSequenceKeypoint.new(1, 0) })
		for x, y in wl do (e :: any)[x] = y end
		e.Parent = a
		s.pyl[nazwa] = { a = a, e = e, reszta = 0 }
	end
	emiter("Ostrze", { Lifetime = NumberRange.new(0.4, 1.0), Speed = NumberRange.new(0.5, 5), SpreadAngle = Vector2.new(180, 180), Drag = 2, Color = ColorSequence.new(K.roz, K.karmazyn) })
	emiter("Wybuch", { Lifetime = NumberRange.new(0.7, 1.8), Speed = NumberRange.new(8, 40), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = V3(0, -3, 0), Color = ColorSequence.new(K.roz, K.fiolet) })
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w) -- przezroczystość siatki; zwraca, czy jest co liczyć
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function rosnie(glowa) return function(s) return 1 - gladko(glowa - 0.10, glowa + 0.02, s) end end
-- Płomień: język z falą biegnącą ku czubkowi; dwie fale w różnym tempie, więc nic się nie powtarza.
local function plomien(p, B, kier, dl, szer, id, t, moc, ped)
	if moc < 0.02 or dl < 0.05 then return p:schowaj() end
	local a, b = los(id, 1), los(id, 2)
	local bok = kier:Cross(Vector3.zAxis)
	bok = if bok.Magnitude > 0.05 then bok.Unit else Vector3.xAxis
	local l = dl * (0.80 + 0.16 * sin(t * (5 + 2 * a) + b * TAU) + 0.10 * sin(t * (9 + 3 * b) + a * TAU))
	local pkt = {}
	for j = 0, p.n do
		local s = j / p.n
		local w = s ^ 1.25 * l
		pkt[j] = B + kier * (l * s) + bok * (w * (0.26 * sin(t * (7 + 2 * b) - s * 4.6 + a * TAU) + 0.12 * sin(t * 12.3 - s * 9 + b * TAU)))
			+ V3(0, 0, 0.12 * w * sin(t * 5.2 - s * 3 + b * 9)) + (if ped then ped * (s * s) else Vector3.zero)
	end
	p:pokaz(pkt, szer, function(s)
		return moc * (1 - s ^ 2.4) * gladko(-0.06, 0.16, s), (0.34 + 0.66 * sin(pi * min(1, 0.16 + 1.25 * s))) * (1 - s) ^ 0.75 + 0.02
	end)
end

-- czas, x, y, z dłoni względem stóp (prawa; lewa w lustrze)
local DLON = { { 0, 1.42, 1.95, -0.10 }, { 0.25, 1.40, 1.92, -0.12 }, { 1.05, 2.35, 2.55, -0.60 }, { 1.95, 2.72, 3.55, -0.35 }, { 3.0, 2.62, 4.15, -0.25 }, { 3.7, 2.2, 3.4, -0.9 }, { 7.3, 1.42, 1.95, -0.10 }, { 10, 1.42, 1.95, -0.10 } }
local POCHYL = { { 0, 0 }, { 0.9, -4 }, { 1.9, -7 }, { 3.2, -9 }, { 4.1, 2 }, { 4.6, 10 }, { 5.0, 15 }, { 5.35, 17 }, { 6.2, 11 }, { 7.2, 0 }, { 10, 0 } }
local ROZKROK = { { 0, 0 }, { 0.9, 0.35 }, { 3.4, 0.45 }, { 4.5, 1.25 }, { 5.2, 1.5 }, { 6.2, 1.2 }, { 7.3, 0.25 }, { 9.0, 0.2 }, { 10, 0 } }

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local kr = t / D * TAU -- pełny obrót na pętlę, dla rzeczy, które żyją cały czas
	local d = t - U
	local f = kat(t)
	local kcfK, sk, jest = kosa(t)
	local function wKosie(p) return kcfK * (p * sk) end
	local oko = wKosie(S.KOSA_OKO)
	local function przod(b, p, r, k, bliz) -- podsunięty ku kamerze, żeby podłoga go nie ucinała
		local ku = kcf.Position - p
		local q = ku.Magnitude
		b:dysk(p + ku * (bliz / q), prawo, r * (q - bliz) / q, k)
	end
	local cieta = gladko(4.70, 4.86, t) * (1 - gladko(5.18, 5.9, t)) -- pęd cięcia

	-- 0. POSTAĆ I KOSA
	do
		local baza = CF(BOH) * CFrame.Angles(0, f - pi / 2, 0)
		local x, y, z = klucze(DLON, t, 2), klucze(DLON, t, 3), klucze(DLON, t, 4)
		local chwP, chwL = gladko(3.62, 4.02, t) * (1 - gladko(9.1, 9.75, t)), gladko(3.70, 4.08, t) * (1 - gladko(6.35, 7.0, t))
		local st = gladko(6.35, 7.25, t)
		local pr, lr = baza * V3(x, y, z), baza * V3(-x, y, z)
		self.postac:ustaw(t, {
			baza = baza, pochyl = klucze(POCHYL, t, 2), rozkrok = klucze(ROZKROK, t, 2),
			glowa = 10 * gladko(1.2, 2, t) * (1 - gladko(3.4, 4, t)) - 7 * gladko(7.2, 8, t) * (1 - gladko(9, 9.9, t)),
			dlonie = { pr:Lerp(wKosie(V3(0, mix(-1.3, -2.5, st), 0)), chwP), lr:Lerp(wKosie(V3(0, -3.3, 0)), chwL) },
			wiatr = 0.30 * gladko(0.8, 1.6, t) * (1 - gladko(8, 9.6, t)) + 0.35 * gladko(1.5, 2.2, t) * (1 - gladko(3.6, 4.4, t)) + 0.9 * cieta + 0.9 * gladko(U, U + 0.12, t) * (1 - gladko(U + 0.5, U + 2.4, t)),
			skret = -0.75 * cieta, fala = kr * 4, oddech = sin(kr * 4),
		})
	end
	self.kosa.m.Transparency = 1 - jest
	self.kosa.m.Size, self.kosa.m.CFrame = self.kosa.b * sk, kcfK
	local ladun = gladko(3.95, 4.62, t) * (1 - gladko(5.0, 5.35, t))
	self.kraw:pokaz(function(s)
		local q, p = 1 - s, S.KOSA_KRAWEDZ
		return wKosie(p[1] * (q * q * q) + p[2] * (3 * q * q * s) + p[3] * (3 * q * s * s) + p[4] * (s * s * s))
	end, function(s)
		s = math.clamp(s, 0, 1)
		return (1.15 + 0.9 * ladun + 0.12 * sin(t * 7 + s * 9)) * sk * (0.35 + 0.65 * sin(pi * min(1, s * 1.1))), jest * (0.62 + 0.38 * ladun) * gladko(0, 0.1, s) * (1 - gladko(0.86, 1, s))
	end)

	-- 1. PIECZĘĆ
	local pie = gladko(0.15, 0.9, t) * (1 - gladko(5.3, 6.6, t))
	local puls = 0.78 + 0.10 * sin(t * 2.7) + 0.22 * gladko(3.9, 4.6, t)
	for i, z in self.piecz do
		if widac(z, pie * puls) then
			local r = (if i == 1 then 6.1 else 5.9) * (0.15 + 0.85 * wyjscie(udzial(0.12, 1.15 + 0.2 * i, t), 3)) * (1 + 0.35 * gladko(5.1, 6.4, t))
			z.m.Size = z.b * r
			z.m.CFrame = CF(BOH + V3(0, 0.05 + 0.03 * i, 0)) * CFrame.Angles(0, (if i == 1 then 0.42 else -0.65) * (t + 0.55 * max(0, t - 1) ^ 1.35), 0)
		end
	end

	-- 2. PORTAL: rośnie, wiruje coraz szybciej, a po cięciu kładzie się w linię rozdarcia
	local otw = sprezyscie(udzial(0.95, 2.0, t))
	local klad = gladko(4.98, 5.36, t)
	local por = gladko(0.95, 1.35, t) * (1 - gladko(5.10, 5.42, t))
	local obr = 0.7 * max(0, t - 0.9) + 0.10 * max(0, t - 0.9) ^ 2
	local pcf = CF(PORTAL) * CFrame.Angles(rad(90 - 84 * klad), 0, 0) -- wzór leży w XZ, więc stoi po obrocie o 90°
	local ps = 1.18 * max(0.01, otw) * (1 + 0.012 * sin(t * 2.4)) * (1 + 0.55 * klad)
	local function krag(x, w, r, y, ob)
		if widac(x, w) then
			x.m.Size, x.m.CFrame = x.b * (r * ps), pcf * CF(0, y, 0) * CFrame.Angles(0, ob, 0)
		end
	end
	krag(self.otchlan, por, 5.9, 0, 0)
	krag(self.wiry[4], por, 5.3, 0.10, -obr * 1.5)
	krag(self.wiry[1], por * 0.95, 9.6, -0.20, -obr * 0.55)
	krag(self.wiry[2], por, 7.9, 0.20, -obr * 1.05)
	krag(self.wiry[3], por * 0.95, 7.5, 0.35, -obr * 1.75)
	krag(self.runy[1], por * (0.85 + 0.12 * sin(t * 3.1)), 7.2, 0.50, obr * 0.42)
	krag(self.runy[2], por * (0.80 + 0.15 * sin(t * 4.3 + 1)), 5.75, 0.60, -obr * 0.70)
	for i, x in self.tunel do -- pierścienie zapadają się w głąb, na końcu ściągają się na oko kosy
		if i <= 6 then
			local q = (max(0, t - 0.95) * 0.34 + i / 6) % 1
			krag(x, por * sin(pi * q) ^ 0.8 * 0.5, 5.2 * (1 - q) ^ 1.5 + 0.25, 0.15 + 0.02 * i, i * 1.3 - t * (0.6 + 0.1 * i))
		else
			local q = (t - 4.02 - 0.22 * (i - 7)) / 0.46
			if widac(x, if q <= 0 or q >= 1 then 0 else sin(pi * q) * 0.8) then
				x.m.Size = x.b * (0.8 + 6.2 * (1 - q) ^ 1.7)
				x.m.CFrame = CFrame.lookAt(oko, kcf.Position) * CFrame.Angles(rad(-90), 0, 0) * CFrame.Angles(0, q * 3 + i, 0)
			end
		end
	end
	for i, w in self.promP do
		local a, b = los(i, 41), los(i, 42)
		local g = i / 12 * TAU + obr * 0.16 + 0.25 * sin(t * 0.9 + a * 9)
		local r = (12 + 6 * a) * otw
		local dol = 1 - 0.7 * gladko(0.2, 0.9, -sin(g)) -- w dół krótsze, bo zjadłaby je podłoga
		w:pokaz(PORTAL + V3(cos(g), sin(g), 0) * (5.4 * ps) - V3(0, 0, 0.6), PORTAL + V3(cos(g) * r, sin(g) * r * dol, -1), 1.3, 4.5 + 3 * b, por * (1 - klad) * (0.30 + 0.14 * sin(t * (1.6 + a) + b * 9)), 0)
	end

	-- 3. MACKI I DYM
	local mac = 1 - gladko(4.62, 4.95, t)
	for i, p in self.mrok do
		local a, b, c = los(i, 51), los(i, 52), los(i, 53)
		if t < 4.96 then -- wyrastają z ziemi wokół pieczęci
			local g = sprezyscie(udzial(0.55 + 0.75 * a, 1.65 + 0.75 * a, t)) * mac
			local e = (i + 0.7 * b) / 18 * TAU
			local przedKam = sin(e) > 0.35 and math.abs(cos(e)) < 0.55 -- nie zasłaniaj postaci
			if g < 0.02 or i % 3 == 0 or przedKam then
				p:schowaj()
			else
				local ra = V3(cos(e), 0, sin(e))
				local st = V3(-ra.Z, 0, ra.X)
				local B = BOH + ra * (5.6 + 2.2 * c)
				local H = 2.6 + 2.6 * b
				local pkt = {}
				for j = 0, p.n do
					local s = j / p.n * g
					local zw = 4.6 * s * s -- czubek zwija się w ślimak
					pkt[j] = B + V3(0, H * (s - 0.10 * s * s) - 0.1 + 0.5 * s * sin(zw), 0) + ra * (s * (0.85 * sin(t * 1.5 + a * TAU - 2.4 * s)) - 1.0 * (1 - cos(zw)) * s)
						+ st * (s * 1.0 * sin(t * 1.15 + c * TAU - 3.1 * s))
				end
				p:pokaz(pkt, 0.44 + 0.18 * c, function(s) return min(1, g * 1.4) * gladko(-0.02, 0.16, s), (0.25 + 0.75 * gladko(0, 0.28, s)) * (1 - s) ^ 0.7 end)
			end
		else -- wyrywają się z rozdarcia
			local x = (d - 0.05 - 0.25 * a) / (1.25 + 0.5 * b)
			if x <= 0 or x >= 1 then
				p:schowaj()
			else
				local u = (i / 18 * 2 - 1.05) * 0.80
				local zn = if i % 2 == 0 then 1 else -1
				local A = ROZD * V3(u * 15.5, zn * 0.8, 0.4)
				local kier = V3(u * 0.9 + 0.5 * (c - 0.5), zn, 0.5 * (b - 0.2)).Unit
				local bok = kier:Cross(Vector3.zAxis).Unit
				local l = (4.2 + 4.0 * c) * wyjscie(x, 2.6)
				local pkt = {}
				for j = 0, p.n do
					local s = j / p.n
					pkt[j] = A + kier * (l * s) + bok * (s * (1.5 * sin(5.2 * s - t * 3.4 + a * TAU) + 0.5 * sin(9 * s - t * 5)))
				end
				p:pokaz(pkt, 0.62 * (1 - gladko(0.45, 1, x)) + 0.03, function(s) return min(1, x * 8) * (1 - gladko(0.6, 1, x)), (0.25 + 0.75 * sin(pi * min(1, 0.2 + s))) * (1 - s) ^ 0.6 end)
			end
		end
	end
	for i, w in self.dym do
		local a, b, c = los(i, 61), los(i, 62), los(i, 63)
		if i <= 14 then -- czarny dym pełza przy ziemi
			local g = i / 14 * TAU + 0.5 * sin(kr * 2 + a * 6) + 0.25 * t
			local r = 6.2 + 3.2 * b + 7 * wyjscie(udzial(0, 0.9, d), 3)
			w:dysk(BOH + V3(cos(g) * r * 1.25, 0.8 + 0.7 * c + 0.3 * sin(kr * 5 + b * 6), sin(g) * r * 0.6 - 2.5), prawo, 2.4 + 1.5 * c, 0.75 * gladko(0.4 + 0.6 * a, 1.6 + 0.6 * a, t) * (1 - gladko(5.4 + a, 7.2 + a, t)))
		else -- i ciągnie się za kosą
			local q = i - 14
			local x = (t * 0.9 + q / 8) % 1
			local m = gladko(2.6, 3.2, t) * (1 - gladko(4.55, 4.75, t))
			local e = wKosie(V3(mix(-2.5, 6.5, (q - 0.5) / 8), mix(4.2, 4.8, b) - 1.2 * a, 0))
			w:dysk(e + V3(0.8 * sin(t * 2 + a * 9), 1.8 * x, -0.9), prawo, (0.9 + 1.3 * x) * sk, 0.62 * sin(pi * x) * m)
		end
	end
	for i, w in self.mgla do
		local a, b, c = los(i, 71), los(i, 72), los(i, 73)
		local g = i / 16 * TAU + 0.3 * sin(kr + a * 6)
		local pch = wyjscie(udzial(0, 0.9, d), 3) * (1 - gladko(7.6, 9.8, t))
		local r = 9 + 5 * b + 6 * pch
		w:dysk(V3(cos(g) * r * 1.25, 0.8 + 0.7 * c, sin(g) * r * 0.7 - 2), prawo, 3.2 + 1.8 * c + 1.5 * pch, 0.10 + 0.05 * sin(kr * 2 + c * 6) + 0.10 * gladko(0.6, 2, t) * (1 - gladko(8, 9.8, t)) + 0.14 * pch)
	end

	-- 4. OGIEŃ: 1–30 krąg postaci, potem brzegi rozdarcia; 31–60 obręcz portalu; 61–72 kosa
	local rozW = 0.94 + 0.10 * wyjscie(udzial(0, 1.2, d), 2) - 0.42 * gladko(6.6, 7.9, t) - 0.5 * gladko(8.8, 9.6, t)
	local otwR = 4.0 * sprezyscie(udzial(U - 0.02, U + 0.46, t)) * (1 + 0.05 * sin(t * 3.3)) * (1 - gladko(6.45, 7.75, t)) + 0.10 * gladko(U, U + 0.3, t)
	local function wys(u) return max(0, otwR * (1 - 0.35 * gladko(6.2, 7.2, t + 0.5 * math.abs(u)))) end
	for i = 1, 30 do
		local p = self.ogien[i]
		local a, b, c = los(i, 81), los(i, 82), los(i, 83)
		if t < 4.98 then
			local m = gladko(0.55 + 0.7 * a, 1.25 + 0.7 * a, t) * (1 - gladko(4.70, 4.95, t))
			local e = i / 30 * TAU - 0.30 * t - 0.07 * t * t
			local ra = V3(cos(e), 0, sin(e))
			local przedN = 1 - 0.45 * gladko(0.3, 0.9, sin(e)) -- z przodu niższe
			local kier = (V3(0, 1, 0) - ra * 0.16 + V3(-ra.Z, 0, ra.X) * 0.35).Unit
			plomien(p, BOH + ra * (5.1 + 0.9 * (i % 2)) + V3(0, 0.05, 0), kier, (1.5 + 1.5 * b + 1.1 * ladun) * m * przedN, 0.30 + 0.16 * c, i, t, 0.92 * m)
		else
			local zn = if i % 2 == 0 then 1 else -1
			local u = ((i - 0.5) / 30 * 2 - 1) * 0.88
			local m = gladko(U + 0.02 + 0.12 * a, U + 0.25 + 0.12 * a, t) * (1 - gladko(6.3 + 0.7 * b, 7.1 + 0.7 * b, t))
			if m < 0.02 then
				p:schowaj()
			else
				local B = ROZD * (self.rozd.brzeg(u, zn, rozW, wys) + V3(0, 0, 0.15))
				plomien(p, B - V3(0, 0.15 * zn, 0), V3(0.7 * u + 0.35 * sin(t * 1.1 + a * 9), zn, 0.15).Unit, (1.6 + 2.6 * b + 2.4 * gladko(U, U + 0.15, t) * (1 - gladko(U + 0.3, U + 1.3, t))) * m, 0.42 + 0.26 * c, i, t, 0.9 * m)
			end
		end
	end
	for i = 31, 60 do
		local p = self.ogien[i]
		local a, b, c = los(i, 81), los(i, 82), los(i, 83)
		local m = gladko(1.15 + 0.6 * a, 1.85 + 0.6 * a, t) * (1 - gladko(4.95, 5.12, t))
		if m < 0.02 then
			p:schowaj()
		else
			local e = (i - 30) / 30 * TAU - obr * 0.62
			local ra, st = V3(cos(e), sin(e), 0), V3(sin(e), -cos(e), 0)
			local kier = (ra * (0.50 + 0.3 * b) + st).Unit
			plomien(p, PORTAL + ra * ((6.0 + 1.0 * c) * ps) + V3(0, 0, 0.6 + 0.4 * c), kier, (2.6 + 2.2 * b) * m, 0.50 + 0.28 * c, i, t, 0.9 * m, ra * (-0.9) + st * 0.2)
		end
	end
	for i = 61, 72 do
		local p = self.ogien[i]
		local q = (i - 60.5) / 12
		local a, b = los(i, 81), los(i, 82)
		local m = jest * (gladko(2.5, 3.1, t) * (1 - gladko(4.66, 4.8, t)) + 0.55 * gladko(6.9, 7.6, t) * (1 - gladko(8.4, 9.2, t)))
		if m < 0.02 then
			p:schowaj()
		else
			local x = mix(0.4, 6.8, q)
			local B = wKosie(V3(x, 5.5 + 1.5 * sin(pi * min(1, q * 1.05)) - 3.2 * q * q, 0))
			local kier = (V3(0, 1, 0.1) + kcfK:VectorToWorldSpace(V3(-0.2, 0.8, 0)) * 0.7).Unit
			plomien(p, B, kier, (1.0 + 1.2 * a + 1.2 * ladun) * m * sk, 0.32 * sk, i, t, 0.85 * m)
		end
	end

	-- 5. WSTĘGI WOKÓŁ POSTACI: spokojne przy przebudzeniu, ciasne przy ładowaniu
	for i, w in self.wst do
		local a = los(i, 91)
		local m = gladko(0.7 + 0.15 * i, 1.5 + 0.15 * i, t) * (1 - gladko(4.62, 4.86, t)) * (0.55 + 0.45 * max(ladun, 1 - gladko(1.8, 2.6, t)))
		if m < 0.01 then
			w:schowaj()
		else
			local zac = gladko(3.9, 4.65, t)
			local g0 = i / 6 * TAU + 1.5 * t + 1.1 * max(0, t - 3.6) ^ 2.1 + 0.4 * a * t
			w:pokaz(function(q)
				local g = g0 - q * (2.3 + 0.8 * a)
				local r = mix(3.2 + 0.5 * (i % 3), 1.9 + 0.35 * (i % 3), zac) + 0.25 * sin(3 * g + t)
				return BOH + V3(cos(g) * r, 0.5 + 0.85 * i - 1.6 * q + 0.35 * sin(g * 2 + i), sin(g) * r * 0.9)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.24 * (1 - 0.8 * q) + 0.03, m * gladko(0, 0.08, q) * (1 - q) ^ 0.9
			end)
		end
	end

	-- 6. CIĘCIE: wielki ślad, włókna obok niego
	local krycieC = gladko(4.70, 4.80, t) * (1 - gladko(5.32, 5.78, t))
	self.slad.pokaz(t, krycieC, 0.36 + 0.30 * gladko(4.9, 5.3, t), function(tt) return kat(tt) + 0.42 end, RAMA * CF(0, 0, 0), 1.04 + 0.16 * gladko(5.05, 5.7, t), rad(-128) + 0.42)
	for i, w in self.wlok do
		local a, b, c = los(i, 101), los(i, 102), los(i, 103)
		local op = 0.015 + 0.05 * a
		local m = gladko(4.72 + op, 4.86 + op, t) * (1 - gladko(5.22 + 0.2 * b, 5.66 + 0.25 * b, t))
		if m < 0.01 then
			w:schowaj()
		else
			local r0, h0 = 5.6 + 5.0 * b, 1.9 * (c - 0.35)
			local gl = kat(t - op) + 0.35
			local og = kat(t - op - 0.26 - 0.16 * a) + 0.35
			w:pokaz(function(q)
				local g = mix(gl, min(og, gl - 0.05), q)
				local r = r0 * (1 + 0.10 * q) + 0.18 * sin(g * 5 + i)
				return RAMA * V3(sin(g) * r, h0 + 0.8 * q * sin(g * 2 + i), cos(g) * r)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.34 * (1 - 0.8 * q) + 0.02, m * gladko(0, 0.06, q) * (1 - q) ^ 0.8
			end)
		end
	end

	-- 7. ROZDARCIE: biegnie za ostrzem z prawej w lewo, rozwiera się, zamyka w bliznę
	local czolo = mix(1.15, -1.35, gladko(4.97, 5.24, t))
	local ble = gladko(U, U + 0.06, t) * exp(-max(0, d) * 2.2)
	self.rozd.pokaz(ROZD, t, gladko(4.98, 5.03, t) * (1 - gladko(9.0, 9.7, t)), rozW, function(u) return gladko(0, 0.30, u - czolo) end, wys,
		(0.55 + 0.75 * gladko(U, U + 0.3, t) * (1 - gladko(6.6, 7.8, t)) + 0.9 * ble) * (1 + 0.07 * sin(t * 5.1)))
	local rozM = gladko(U, U + 0.25, t) * (1 - gladko(6.5, 7.6, t))
	for i, w in self.gwiazdy do
		local a, b, c = los(i, 111), los(i, 112), los(i, 113)
		local u = (i - 0.5) / 26 * 1.7 - 0.85 + 0.03 * sin(t * 0.8 + a * 9)
		local g, dn = self.rozd.brzeg(u, 1, rozW, wys), self.rozd.brzeg(u, -1, rozW, wys)
		w:dysk(ROZD * (g:Lerp(dn, 0.28 + 0.44 * b) + V3(0, 0, 0.1)), prawo, 0.12 + 0.30 * c * c, rozM * (0.45 + 0.4 * sin(t * (2 + 3 * a) + b * 9)))
	end
	for i, w in self.promR do
		local a, b = los(i, 121), los(i, 122)
		local m = gladko(U, U + 0.10, t) * (1 - gladko(U + 0.35 + 0.5 * a, U + 1.5 + 0.7 * a, t))
		local zn = if i % 2 == 0 then 1 else -1
		local u = ((i - 0.5) / 20 * 2 - 1) * 0.82
		local A = ROZD * (self.rozd.brzeg(u, zn, rozW, wys) * 0.9 - V3(0, 0, 0.2))
		local kier = V3(u * 1.5 + 0.10 * sin(t + i), zn, 0).Unit
		local l = (7 + 9 * b) * (0.25 + 0.75 * wyjscie(udzial(0, 0.55, d), 3)) * (if zn < 0 then 0.7 else 1)
		w:pokaz(A, A + kier * l, 0.9, 2.6 + 2.6 * a, 0.62 * m * (0.7 + 0.3 * sin(t * 4 + i * 2)), 0)
	end
	for i, w in self.fale do
		local st = U + ({ 0.02, 0.14, 0.30, 0 })[i]
		local x = udzial(st, st + ({ 1.35, 1.25, 1.4, 0.95 })[i], t)
		if widac(w, if x <= 0 then 0 else min(1, x * 20) * (1 - gladko(0.28, 1, x)) * ({ 1, 0.85, 0.7, 0.42 })[i]) then
			w.m.Size = w.b * (1 + ({ 32, 25, 18, 21 })[i] * wyjscie(x, 3.4))
			w.m.CFrame = if i == 4 then ROZD * CF(0, 0, -0.8) * CFrame.Angles(rad(72), 0, 0) else CF(BOH + V3(0, 0.10 + 0.04 * i, -2)) * CFrame.Angles(0, i + 0.3 * x, 0)
		end
	end

	-- 8. SZCZELINY w przestrzeni i na ziemi
	for i, p in self.szcz do
		local a, b = los(i, 131), los(i, 132)
		local zas = 1.2 * wyjscie(udzial(U + 0.02 + 0.10 * a, U + 0.42 + 0.10 * a, t), 3) * (1 - gladko(6.5 + 0.5 * b, 7.5 + 0.5 * b, t))
		if zas < 0.03 then
			p:schowaj()
		else
			local zn = if i % 2 == 0 then 1 else -1
			local u = ((i - 0.5) / 18 * 2 - 1) * 0.93
			local A = ROZD * (self.rozd.brzeg(u, zn, rozW, wys) + V3(0, 0, 0.1))
			local e = zygzak(A, A + V3(u * 3.4 + 1.6 * (a - 0.5), zn * (2.4 + 3.6 * b), 0), i + 300, 0.55, 0, p.n)
			p:pokaz(e, 0.34, function(s) return rosnie(zas)(s) * (0.75 + 0.2 * sin(t * 6 + i)), 1 - 0.85 * s end)
		end
	end
	for i, p in self.ziem do
		local a, b = los(i, 141), los(i, 142)
		local zas = 1.2 * wyjscie(udzial(U, U + 0.40, t), 3)
		local m = gladko(U, U + 0.05, t) * (1 - gladko(6.8 + a, 8.2 + a, t))
		if m < 0.01 then
			p:schowaj()
		else
			local e = (i + 0.5 * a) / 12 * TAU
			local r = 7 + 6 * b
			local A, B = BOH + V3(cos(e) * 1.4, 0.10, sin(e) * 1.4), BOH + V3(cos(e) * r * 1.3, 0.10, sin(e) * r * 0.9)
			local st = V3(-sin(e), 0, cos(e))
			local pkt = {}
			for j = 0, p.n do
				local s = j / p.n
				pkt[j] = A:Lerp(B, s) + st * (if j == 0 then 0 else (los(j, i + 0.2) - 0.5) * 1.5)
			end
			p:pokaz(pkt, 0.62, function(s) return rosnie(zas)(s) * m * (0.8 + 0.2 * sin(t * 4 + s * 6 + i)), 1 - 0.8 * s end)
		end
	end

	-- 9. PIORUNY: karmazyn wokół portalu, przeskoki na ostrzu, wyładowania z rozdarcia
	for i, p in self.pior do
		local g = self.piorG[i]
		local a, b, c = los(i, 151), los(i, 152), los(i, 153)
		local A, B, x, amp, sz
		if t < 4.0 then
			local okres = 0.95 + 0.35 * a
			local n = (t - 1.35 - okres * b) / okres
			local nr = math.floor(n)
			x = (n - nr) * okres / 0.55
			if n < 0 or i > 9 then x = 2 end
			local q1, q2 = los(i + 20 * nr, 154), los(i + 20 * nr, 155)
			local e = q1 * TAU
			if sin(e) < -0.35 then e = -e end
			local e2 = e + (if q2 > 0.5 then 1 else -1) * (0.45 + 0.35 * q2)
			local r, r2 = 5.9 * ps, (8.6 + 4.2 * los(i + 20 * nr, 156)) * ps
			A, B = PORTAL + V3(cos(e) * r, sin(e) * r, 0.8), PORTAL + V3(cos(e2) * r2, sin(e2) * r2, 1.6)
			amp, sz = 0.75, 0.42
		elseif t < 4.75 then
			x = (t - 3.98 - 0.052 * i) / 0.34
			A = wKosie(V3(mix(-2, 6, a), 4.6 - 1.5 * b, 0.4))
			B = oko + V3((a - 0.5) * 7, 1.5 + 3 * c, 1.5 * (b - 0.5)) * (if i % 2 == 0 then 1 else -0.7)
			amp, sz = 0.45, 0.28
		else
			x = (d - 0.0 - 0.14 * i * a - (if i > 8 then 0.45 + 0.5 * b else 0)) / 0.55
			local zn = if i % 2 == 0 then 1 else -1
			local u = ((i - 0.5) / 14 * 2 - 1) * 0.8
			A = ROZD * (self.rozd.brzeg(u, zn, rozW, wys) + V3(0, 0, 0.3))
			B = A + V3(u * 7 + 3 * (a - 0.5), if zn > 0 then 5.5 + 3 * c else -max(2, A.Y - 0.2), 1.5 + 2.5 * b)
			amp, sz = 1.0, 0.62
		end
		if x <= 0 or x >= 1 then
			p:schowaj() g:schowaj()
		else
			local gas = 1 - gladko(0.38, 1, x)
			local pkt = zygzak(A, B, i + 7 * math.floor(t), amp, t, p.n)
			p:pokaz(pkt, sz, function(s) return rosnie(1.2 * wyjscie(min(1, x / 0.22), 2))(s) * gas, 1 - 0.55 * s end)
			local C = pkt[8]
			local od = (B - A) * 0.32
			g:pokaz(zygzak(C, C + V3(od.Y * (if b > 0.5 then 1 else -1), od.X * 0.8 + 0.4, od.Z) + od * 0.5, i + 60, amp * 0.5, t, g.n), sz * 0.6, function(s) return rosnie(1.2 * wyjscie(udzial(0.14, 0.36, x), 2))(s) * gas, 1 - 0.8 * s end)
		end
	end

	-- 10. ODŁAMKI: wyrzut, zawis z powolnym dryfem, a na końcu wciąga je zamykająca się szczelina
	local function odlot(i, k0, tt)
		local a, b, c, e = los(i, k0), los(i, k0 + 1), los(i, k0 + 2), los(i, k0 + 3)
		local q = max(0, tt - U - 0.02 - 0.08 * e)
		local g = a * TAU
		local h = 1 - exp(-3.4 * q)
		local cel = V3(cos(g) * (7 + 12 * b), sin(g) * (3.6 + 4.6 * c) + 0.6, -1.5 + 8.5 * (e - 0.35))
		if math.abs(cel.X) < 5.5 and cel.Y < 1.5 then cel += V3(if cel.X >= 0 then 6 else -6, 0, 0) end -- postać zostaje odsłonięta
		local p = ROZD.Position + V3(cel.X * 0.25, 0, 0) + cel * h + V3(0.35 * sin(tt * 1.3 + a * 9), 0.45 * sin(tt * 1.1 + b * 9) + 0.12 * q, 0)
		local wc = gladko(6.55 + 0.5 * b, 7.65 + 0.5 * b, tt) ^ 1.6
		p = p:Lerp(ROZD * V3(cel.X * 0.35, 0, 0), wc)
		return V3(p.X, max(0.5, p.Y), p.Z), q, min(1, q * 9) * (1 - gladko(0.55, 1, wc)), 4 * h + 0.35 * q + 5 * wc
	end
	for i, m in self.skaly do
		local p, _, w, ob = odlot(i, 161, t)
		if w < 0.02 then
			m.Transparency = 1
		else
			local b = los(i, 166)
			m.Transparency = 0
			m.Size = V3(0.9, 1.25, 0.8) * ((0.55 + 1.5 * b * b) * w)
			m.CFrame = CF(p) * CFrame.Angles(ob * (0.5 + b) + i, ob * 0.7 + i * 2, ob * 0.4)
		end
	end
	for i, x in self.tafle do
		local p, _, w, ob = odlot(i + 40, 171, t)
		if w < 0.02 then
			x.m.Transparency = 1
		else
			local b = los(i, 176)
			x.m.Transparency = 0
			x.m.Size = x.b * ((0.7 + 1.5 * b) * w)
			x.m.CFrame = CF(p + V3(0, 0, 0.8)) * CFrame.Angles(0.7 * sin(ob * 0.6 + i), ob * 0.8 + i, ob * 0.5 + i * 2)
		end
	end

	-- 11. ISKRY I ŻAR
	local function iskra(i, tt)
		local a, b, c, e = los(i, 181), los(i, 182), los(i, 183), los(i, 184)
		if i <= 30 then -- skupienie: spiralą do oka kosy
			local x = (tt - 3.95 - 0.42 * a) / (0.26 + 0.14 * b)
			if x <= 0 or x >= 1 then return nil end
			local g = c * TAU + 2.4 * x * x
			local r = (4 + 5 * e) * (1 - x ^ 1.6)
			return oko + V3(cos(g) * r, sin(g) * r * 0.8, (b - 0.5) * r), sin(pi * x), 0.20
		elseif i <= 54 then -- zrzucane z ostrza po stycznej
			local t0 = 4.78 + 0.40 * (i - 30) / 24
			local x = (tt - t0) / (0.5 + 0.5 * b)
			if x <= 0 or x >= 1 then return nil end
			local g = kat(t0) + 0.4
			local h = (1 - exp(-2.6 * x)) * (5 + 6 * e)
			return RAMA * V3(sin(g) * (7.6 + a) + cos(g) * h + sin(g) * h * 0.4, (c - 0.3) * 3 * x - 1.5 * x * x, cos(g) * (7.6 + a) - sin(g) * h + cos(g) * h * 0.4), (1 - x) ^ 1.2 * min(1, x * 12), 0.24
		end
		local x = (tt - U - 0.07 * a) / (0.6 + 0.9 * b)
		if x <= 0 or x >= 1 then return nil end
		local u = (c * 2 - 1) * 0.9
		local g = e * TAU
		local h = (7 + 11 * los(i, 185)) * (1 - exp(-3.4 * x))
		local p = ROZD * V3(u * 15, 0, 0) + V3(cos(g) * h + u * 5 * x, sin(g) * h * 0.8 - 2.5 * x * x, 0.55 * h * (b - 0.2))
		return V3(p.X, max(0.1, p.Y), p.Z), (1 - x) ^ 1.2 * min(1, x * 12), 0.30
	end
	for i, w in self.iskry do
		local p, k, sz = iskra(i, t)
		local q = if p then iskra(i, t - 0.032) else nil
		if p and q then w:pokaz(p, q, sz * (0.7 + 0.8 * los(i, 186)), 0.02, k, 0) else w:schowaj() end
	end
	local zyje = 0.22 + 0.78 * gladko(0.4, 1.4, t) * (1 - gladko(8.2, 9.8, t))
	for i, w in self.zar do -- całkowita liczba wzlotów na pętlę
		local a, b, c, e = los(i, 191), los(i, 192), los(i, 193), los(i, 194)
		local x = (t / D * (2 + i % 3) + a) % 1
		local g, r = b * TAU + 0.5 * sin(kr + a * 9), 2.6 + 9.5 * c
		w:dysk(V3(cos(g) * r + 0.6 * sin(kr * 3 + i), 0.2 + (5 + 6 * e) * x, BOH.Z - 3 + sin(g) * r * 0.7), prawo, 0.13 + 0.16 * a, sin(pi * x) ^ 0.8 * zyje)
	end
	for i, w in self.popiol do -- kosa rozpada się w światło
		local a, b, c = los(i, 201), los(i, 202), los(i, 203)
		local x = (t - 8.85 - 0.40 * a) / (0.55 + 0.15 * b)
		if x <= 0 or x >= 1 then
			w:schowaj()
		else
			local m = if i <= 18 then V3(7.4 * b, 5.4 + 1.2 * sin(pi * b) - 5 * b * b, 0) else V3(0, mix(-5.5, 4, b), 0)
			w:dysk(STOI * (m * SK) + V3(0.9 * sin(x * 4 + c * 9) * x, 2.6 * x * x + 0.6 * x, 0.3), prawo, 0.22 + 0.16 * c, sin(pi * x) ^ 0.8)
		end
	end

	-- 12. POŚWIATY, ŚWIATŁO, BLOOM, PRZYCIEMNIENIE
	local B = self.blask
	local wyb = if d < 0 then gladko(U - 0.05, U + 0.02, t) else exp(-max(0, d - 0.02) * 7)
	local wol = if d < 0 then gladko(U - 0.08, U, t) else exp(-d * 1.4) * (1 - gladko(2.6, 4.2, d))
	przod(B[1], ROZD.Position, 4 + 8 * wyb, 0.95 * wyb, 3)
	przod(B[2], ROZD.Position, 9 + 8 * wyjscie(udzial(0, 0.9, d), 3), 0.42 * wol, 2)
	przod(B[3], ROZD.Position, 19, 0.26 * wol + 0.10 * rozM, 1)
	B[4]:dysk(PORTAL - V3(0, 0, 1.2), prawo, 13.5 * ps, 0.42 * por * (1 - klad) * (0.9 + 0.1 * sin(t * 3)))
	przod(B[5], oko, (1.5 + 1.5 * ladun + 0.15 * sin(t * 8)) * sk, jest * (0.55 + 0.35 * ladun), 1.2)
	przod(B[6], BOH + V3(0, 2.6, 0), 5.5, 0.20 * gladko(0.5, 1.4, t) * (1 - gladko(2, 3.4, t)) + 0.32 * ladun, -1.5)
	local Q = self.swiatla
	Q[1].a.CFrame, Q[1].l.Range, Q[1].l.Brightness = CF(0, 8, 3), 46, 1.5 * wol + 0.35 * rozM
	Q[2].a.CFrame, Q[2].l.Range, Q[2].l.Brightness = CF(PORTAL + V3(0, 0, 4)), 32, 0.9 * por * (1 - klad) + 0.25 * gladko(7, 8, t) * (1 - gladko(8.8, 9.7, t))
	Q[3].a.CFrame, Q[3].l.Range, Q[3].l.Brightness = CF(oko + V3(0, 0, 2.5)), 15, jest * (0.35 + 0.5 * ladun) * (1 - gladko(8.8, 9.6, t))
	local en = max(0.40 * por, 0.6 * ladun, 0.7 * krycieC, wol)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.20 + 0.28 * en, 24 + 12 * en, 1.5
	local ciemno = gladko(0.2, 1.3, t) * (1 - gladko(6.6, 9.4, t))
	Lighting.Brightness = 1.1 - 0.35 * ciemno
	Lighting.Ambient = RGB(112, 92, 158):Lerp(RGB(84, 62, 138), ciemno)
	Lighting.OutdoorAmbient = Lighting.Ambient
end

-- Działa tylko w odtwarzaczu (Play): drobny pył i jedno drgnięcie kamery przy pęknięciu.
function Atak:pylDo(t0, t1, tempo)
	for _, x in self.pyl do x.e.TimeScale = tempo end
	if t1 < t0 then t1 += D end
	local function leci(nazwa, od, do_, naSek)
		local dt = min(t1, do_) - max(t0, od)
		if dt <= 0 then return end
		local x = self.pyl[nazwa]
		x.reszta += dt * naSek
		local n = math.floor(x.reszta)
		if n > 0 then x.reszta -= n x.e:Emit(n) end
	end
	local cf, sk = kosa(t1 % D)
	self.pyl.Ostrze.a.CFrame = CF(cf * (V3(4.2, 5.0, 0) * sk))
	self.pyl.Wybuch.a.CFrame = ROZD
	leci("Ostrze", 2.7, 4.7, 26)
	leci("Ostrze", 4.72, 5.25, 220)
	leci("Wybuch", U, U + 0.06, 700)
	local baza = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
	local d = t1 - U
	if d > 0 and d < 0.9 then
		local a = 0.24 * exp(-5 * d) * min(1, d * 25) * (1 - gladko(0.6, 0.9, d))
		baza *= CF(sin(d * 52) * a, cos(d * 43) * a - a, 0)
	end
	workspace.CurrentCamera.CFrame = baza
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
