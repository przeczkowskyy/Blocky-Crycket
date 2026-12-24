--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Lodowy Feniks” według arkusza Pawła z 24.12.2026 (sześć kadrów).
-- Przebudzenie → feniks składa się z wiru → wznosi się → nurkuje → uderzenie → lodowe królestwo.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera. Kamerę w Play prowadzi `kamera(t)`.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local Siatki = require(script.Siatki)
local Feniks = require(script.Feniks)
local Postac = require(script.Postac)
local Sceneria = require(script.Sceneria)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 12.5
Atak.NAZWA, Atak.KOLEJNOSC = "Lodowy Feniks", 3
Atak.KAMERA = { Vector3.new(0, 5.2, 24), Vector3.new(0, 4.8, 0), 50 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local DYM = "rbxasset://textures/particles/smoke_main.dds"
local U, TRAF = Feniks.U, Feniks.TRAF
local BOH = V3(0, 0, 4.5)
local K = { cyjan = RGB(70, 205, 255), lod = RGB(205, 246, 255), biel = RGB(244, 252, 255), blekit = RGB(70, 140, 255), wrzos = RGB(176, 150, 255), roz = RGB(232, 170, 250) }
local KONIEC = 11.35 -- od tej chwili lód ustępuje i pętla wraca do początku

---------------------------------------------------------------- kamera
local KAM = {
	{ 0.0, 0, 5.2, 24, 0, 4.8, 0 }, { 1.5, 0, 5.2, 25, 0, 5.6, -1 }, { 2.9, 0, 4.9, 33, 0, 10.2, -5 }, { 3.7, 0, 4.8, 34, 0, 10.6, -5 },
	{ 5.2, 1.6, 4.4, 36.5, 1.6, 15.6, -8 }, { 6.45, -2.4, 4.6, 36.5, -4.2, 15.4, -8 }, { 6.75, -2.1, 4.7, 36, -3.4, 15.0, -8 }, { 7.15, -0.8, 5.1, 33.5, -0.8, 9.8, -8 }, { 7.7, 0, 5.4, 33, 0, 9.0, -7 },
	{ 10.2, 0, 5.6, 30, 0, 7.4, -4 }, { 12.5, 0, 5.2, 24, 0, 4.8, 0 },
}
function Atak.kamera(t)
	local m = V3(klucze(KAM, t, 2), klucze(KAM, t, 3), klucze(KAM, t, 4))
	local c = V3(klucze(KAM, t, 5), klucze(KAM, t, 6), klucze(KAM, t, 7))
	local d = t - U
	if d > 0 and d < 1.4 then -- jedno drgnięcie po uderzeniu
		local a = 0.42 * exp(-4.2 * d) * min(1, d * 25)
		m += V3(sin(d * 58) * a, cos(d * 47) * a, 0)
		c += V3(sin(d * 51 + 1) * a * 0.5, sin(d * 63) * a * 0.6, 0)
	end
	return CFrame.lookAt(m, c), m, c
end

---------------------------------------------------------------- budowa
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicLodowyFeniks"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local wz = {}
	for i = 1, 3 do wz[i], wz[i + 3] = Siatki.pioro(i), Siatki.krysztal(i) end
	wz[7] = Siatki.pioro(4) -- włosy bohatera
	local function sztuka(w, nazwa, kolor)
		local m = wz[w]:Clone()
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		if kolor then m.Color = kolor end
		return { m = m, x = -1 }
	end
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	s.postac = Postac.nowy(dom, wz)
	s.feniks = Feniks.nowy(dom, wz, o)

	-- 1. znak, kryształy, orbity
	s.znak = { siatka(Siatki.znakZewn(), "ZnakZewn"), siatka(Siatki.znakWewn(), "ZnakWewn") }
	s.orb, s.sople, s.wstOrb = {}, {}, {}
	for i = 1, 26 do s.orb[i] = sztuka((i % 3) + 4, "Orbita" .. i) end
	for i = 1, 22 do s.sople[i] = sztuka((i % 3) + 4, "Sopel" .. i) end
	for i = 1, 6 do
		s.wstOrb[i] = Wstega.nowa(o, 14, { { w = 3.2, k0 = if i % 3 == 0 then K.wrzos else K.cyjan, a = 0.34, z = 0 }, { w = 0.8, k0 = K.biel, k1 = K.cyjan, a = 0.95, z = 0.2, j = 1.3 } })
	end
	s.sniezki = {}
	do
		local w = Siatki.sniezka()
		for i = 1, 18 do s.sniezki[i] = siatka(w:Clone(), "Sniezka" .. i) end
	end

	-- 2. wir drobin
	s.wir = {}
	for w = 1, 3 do
		s.wir[w] = siatka(Siatki.chmura(800, 13, function(i, a, b, c, d)
			local x = a ^ 0.8
			local f = (i % 4) / 4 * TAU + x * 5.5 + (b - 0.5) * 1.5 + w
			local r = mix(2.2, 9.5, x ^ 1.3) * (0.80 + 0.4 * c)
			return V3(cos(f) * r, -7 + 15 * x + 2 * (d - 0.5), sin(f) * r), 0.035 + 0.075 * d * d
		end), "WirDrobin" .. w)
	end

	-- 3. spirala lotu i smugi
	s.spir = {}
	for i = 1, 3 do
		s.spir[i] = Wstega.nowa(o, 18, { { w = 3, k0 = K.blekit, k1 = K.wrzos, a = 0.40, z = -1 }, { w = 0.9, k0 = K.biel, k1 = K.cyjan, a = 0.85, z = -0.8, j = 1.2 } })
	end
	s.czubki = {}
	for i = 1, 2 do s.czubki[i] = Wstega.nowa(o, 10, { { w = 2.6, k0 = K.cyjan, k1 = K.wrzos, a = 0.42 }, { w = 0.7, k0 = K.biel, k1 = K.lod, a = 0.9, z = 0.2 } }) end
	s.nurt = {}
	for i = 1, 9 do s.nurt[i] = Wstega.nowa(o, 6, { { w = 1, k0 = if i == 1 then K.cyjan elseif i % 3 == 0 then K.wrzos else K.lod, k1 = if i == 1 then K.blekit else K.cyjan, a = if i == 1 then 0.55 else 0.9 } }) end
	s.gub = {}
	for i = 1, 34 do s.gub[i] = sztuka(i % 3 + 1, "Zgubione" .. i) end

	-- 4. uderzenie
	s.fale = {
		siatka(Siatki.krag(0.74, RGB(60, 110, 200), RGB(120, 160, 190), 0.80), "Fala1"), siatka(Siatki.krag(0.80, RGB(70, 90, 200), RGB(110, 130, 190), 0.7), "Fala2"),
		siatka(Siatki.krag(0.84, RGB(110, 90, 200), RGB(130, 130, 190), 0.7), "Fala3"), siatka(Siatki.krag(0.10, RGB(50, 80, 190), RGB(80, 130, 200), 0.9), "Fala4"),
	}
	s.kurtyny = { siatka(Siatki.kurtyna(), "Kurtyna1") }
	s.kurtyny[2] = siatka(s.kurtyny[1].m:Clone(), "Kurtyna2")
	s.tafla, s.rysy = siatka(Siatki.tafla(), "Szron"), siatka(Siatki.rysy(), "Rysy")
	s.slup = { Smuga.nowa(o, K.blekit, K.wrzos, -1.5, false, 1), Smuga.nowa(o, K.cyjan, K.cyjan, -1, false, 1.2), Smuga.nowa(o, K.biel, K.lod, -0.5, false, 1.6) }
	s.prom = {}
	for i = 1, 18 do s.prom[i] = Smuga.nowa(o, K.lod, if i % 3 == 0 then K.wrzos else K.cyjan, 0, false, 1.1) end
	s.wybuch = {}
	for w = 1, 3 do
		s.wybuch[w] = siatka(Siatki.chmura(900, 1.05, function(i, a, b, c, d)
			local f, h = a * TAU, b ^ 0.8 * 1.45
			local r = 0.35 + 0.65 * c ^ 0.6
			local z = sin(f) * cos(h) * r
			return V3(cos(f) * cos(h) * r, sin(h) * r * 0.9, if z > 0.5 then -z else z), 0.0025 + 0.006 * d * d -- nic nie leci w sam obiektyw
		end), "Wybuch" .. w)
	end
	s.odl = {}
	for i = 1, 44 do s.odl[i] = sztuka(i % 3 + 4, "Odlamek" .. i) end
	s.iskry = {}
	for i = 1, 70 do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.lod, K.wrzos })[i % 3 + 1], 0.1, false, 1.5) end
	s.mgla = {}
	for i = 1, 26 do
		local c = if i % 3 == 0 then RGB(150, 130, 230) else RGB(120, 170, 240)
		s.mgla[i] = Smuga.nowa(o, c, c, 0, true, 1, DYM)
		s.mgla[i].b.LightEmission = 0.45
	end

	-- 5. lodowe królestwo: skupiska kryształów rosną od środka na zewnątrz
	s.las = {}
	local function krysztal(p, os, w, h, nr)
		local k = sztuka(nr % 3 + 4, "Krysztal" .. #s.las, Color3.new(1, 1, 1):Lerp(RGB(196, 214, 255), los(nr, 201) * 0.8))
		local r = (p - TRAF).Magnitude
		k.p, k.os, k.w, k.h = p, os.Unit, w, h
		k.t0 = U + 0.03 + 0.021 * r + 0.10 * los(nr, 202)
		k.t1 = KONIEC + 0.25 * los(nr, 203) + 0.012 * (30 - min(r, 30))
		k.sk = CFrame.Angles(0, los(nr, 204) * TAU, 0)
		table.insert(s.las, k)
	end
	local nr = 0
	local function skupisko(x, z, h, pochyl)
		nr += 1
		local p = V3(x, 0, z)
		local od = p - TRAF
		od = if od.Magnitude > 0.5 then od.Unit else V3(0, 0, -1)
		local bok = V3(-od.Z, 0, od.X)
		krysztal(p, Vector3.yAxis + od * pochyl + bok * (0.3 * (los(nr, 210) - 0.5)), h * (0.25 + 0.06 * los(nr, 211)), h, nr * 5)
		for q = 1, 3 do
			local a, b = los(nr, 212 + q), los(nr, 222 + q)
			local kier = od * cos(q * 2.1 + a) + bok * sin(q * 2.1 + a)
			krysztal(p + kier * (h * 0.17), Vector3.yAxis + od * pochyl * 0.7 + kier * (0.45 + 0.4 * b), h * (0.12 + 0.05 * a), h * (0.38 + 0.26 * b), nr * 5 + q)
		end
	end
	for i = 0, 12 do -- korona wokół trafienia, niższa od strony kamery
		local f = (i + 0.3 * los(i, 230)) / 13 * TAU
		local tyl = 0.5 - 0.5 * sin(f)
		if sin(f) < 0.55 then skupisko(TRAF.X + cos(f) * 5.6, TRAF.Z + sin(f) * 4.6, mix(3.4, 9.5, tyl) * (0.85 + 0.3 * los(i, 231)), 0.62) end
	end
	for _, d in {
		{ -11, -14, 9 }, { 12, -13, 10 }, { -16.5, -8, 8 }, { 17, -9, 7.4 }, { -20, -17, 13 }, { 21, -18, 12.5 }, { -9, -22, 11 }, { 8, -23, 12 }, { 0, -25, 9 }, { -28, -11, 9.5 }, { 29, -12, 10.5 },
		{ -13, -1, 3.8 }, { 13.5, -1.5, 4.2 }, { -20, -1, 5.6 }, { 21, -2, 5 }, { -29, -24, 15 }, { 31, -26, 15 }, { -15.5, 6, 2.6 }, { 15, 5.5, 2.8 }, { -11, 10.5, 1.8 }, { 11.5, 11, 1.7 }, { -24, 5, 4 }, { 25, 4, 4.2 }, { -9, 4.5, 1.5 }, { 9.2, 3.5, 1.6 },
	} do skupisko(d[1], d[2], d[3], 0.30) end

	-- śnieg, galaktyka drobin, promienie z nieba, wodospady, płatki kwiatów
	local sn = Siatki.chmura(620, 34, function(_, a, b, c, d) return V3((a - 0.5) * 66, (b - 0.5) * 34, (c - 0.5) * 46), 0.035 + 0.05 * d end)
	s.snieg = { siatka(sn, "Snieg1"), siatka(sn:Clone(), "Snieg2") }
	s.gal = {}
	for w = 1, 2 do
		s.gal[w] = siatka(Siatki.chmura(1000, 17, function(i, a, b, c, d)
			local x = a ^ 0.7
			local f = (i % 3) / 3 * TAU + x * 4.6 + (b - 0.5) * (1.1 - 0.5 * x)
			local r = 1 + 15.5 * x
			return V3(cos(f) * r, (c - 0.5) * 2.4 * (1.2 - x), sin(f) * r), 0.045 + 0.10 * d * d
		end), "Galaktyka" .. w)
	end
	s.ramG = {}
	for i = 1, 3 do
		s.ramG[i] = Wstega.nowa(o, 14, { { w = 5, k0 = K.blekit, k1 = K.wrzos, a = 0.30, z = -1 }, { w = 1, k0 = K.biel, k1 = K.cyjan, a = 0.55, z = -0.8 } })
	end
	s.nieba = {}
	for i = 1, 6 do s.nieba[i] = Smuga.nowa(o, RGB(150, 190, 255), RGB(120, 140, 255), -2, false, 1) end
	s.woda = {}
	for i, w in Sceneria.WODOSPADY do
		local a = Smuga.nowa(o, RGB(150, 200, 255), RGB(120, 160, 250), 0, false, 1)
		a.b.LightEmission, a.b.Brightness = 0.8, 1.5
		local st = {}
		for j = 1, 9 do st[j] = Smuga.nowa(o, K.biel, K.lod, 0.3, false, 1) end
		s.woda[i] = { tlo = a, st = st, piana = Smuga.nowa(o, K.lod, K.lod, 0.4, true, 1, DYM) }
	end
	s.platki = {}
	for i = 1, 26 do
		local p = Instance.new("Part")
		p.Name, p.Size, p.Color, p.Material = "Platek" .. i, V3(0.34, 0.05, 0.24), RGB(240, 160, 224), Enum.Material.SmoothPlastic
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Parent = true, false, false, false, false, dom
		s.platki[i] = p
	end

	-- poświaty, światła, bloom
	s.blask = {}
	for i, c in { K.biel, K.cyjan, K.blekit, K.cyjan, K.cyjan, K.cyjan, K.blekit, K.wrzos } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.swiatla = {}
	for i, c in { K.lod, RGB(120, 190, 255), K.cyjan, RGB(150, 200, 255) } do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, false, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting

	-- najdrobniejszy pył
	s.pyl = {}
	local function emiter(nazwa, wl)
		local a = L.zaczep(o)
		local e = Instance.new("ParticleEmitter")
		e.Name, e.Enabled, e.Rate, e.Texture = nazwa, false, 0, "rbxasset://textures/particles/explosion01_implosion_main.dds"
		e.LightEmission, e.LightInfluence = 1, 0
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, 0.1), NumberSequenceKeypoint.new(0.6, 0.35), NumberSequenceKeypoint.new(1, 1) })
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.42), NumberSequenceKeypoint.new(1, 0) })
		for x, y in wl do (e :: any)[x] = y end
		e.Parent = a
		s.pyl[nazwa] = { a = a, e = e, reszta = 0 }
	end
	emiter("Slad", { Lifetime = NumberRange.new(0.6, 1.5), Speed = NumberRange.new(1, 7), SpreadAngle = Vector2.new(180, 180), Drag = 1.5, Acceleration = V3(0, -3, 0), Color = ColorSequence.new(K.lod, K.blekit) })
	emiter("Wybuch", { Lifetime = NumberRange.new(0.8, 2.2), Speed = NumberRange.new(12, 48), SpreadAngle = Vector2.new(80, 80), Drag = 2.6, Acceleration = V3(0, -5, 0), Color = ColorSequence.new(K.biel, K.cyjan) })
	for _, w in wz do w:Destroy() end
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- jedna chwila
local function stan(x, wid) -- przezroczystość siatki: 1 = niewidoczna
	x.m.Transparency = if wid < 0.01 then 1 else 1 - 0.98 * min(1, wid)
	return wid >= 0.01
end
local function bryla(k, cf, rozm, wid) -- bryła pełna: rośnie i maleje, nigdy nie blednie
	if not wid then
		if k.x ~= -1 then k.x = -1 k.m.Transparency = 1 end
		return
	end
	if k.x == -1 then k.x = 0 k.m.Transparency = 0 end
	k.m.Size, k.m.CFrame = rozm, cf
end
local function obieg(t) return 0.75 * t + 2.0 * max(0, t - 0.9) ^ 1.9 end -- kąt orbit: coraz szybciej

function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or Atak.kamera(t)
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local kr = t / D * TAU -- pełny obrót na pętlę
	local piers, dlonP, dlonL = self.postac:ustaw(t, BOH, D)
	self.feniks:ustaw(t, kcf)
	local fp, ff = Feniks.rama(t)
	local d = t - U
	local function przod(b, p, r, k, bliz)
		local ku = kcf.Position - p
		local dd = ku.Magnitude
		b:dysk(p + ku * (bliz / dd), prawo, r * (dd - bliz) / dd, k)
	end

	-- 1. PRZEBUDZENIE
	local zn = gladko(0.15, 1.1, t) * (1 - gladko(9.6, 11.6, t))
	local pulsZ = 0.72 + 0.12 * sin(t * 2.6) + 0.25 * gladko(2.4, 3.2, t) * (1 - gladko(3.6, 5, t)) + 0.3 * gladko(U, U + 0.1, t) * (1 - gladko(U + 0.4, U + 1.6, t))
	for i, z in self.znak do
		if stan(z, zn * pulsZ) then
			z.m.Size = z.b * (6.4 * (0.25 + 0.75 * wyjscie(udzial(0.15, 1.3 + 0.2 * i, t), 3)))
			z.m.CFrame = CF(BOH + V3(0, 0.07 + 0.03 * i, 0)) * CFrame.Angles(0, (if i == 1 then 1 else -1.5) * (0.35 * t + 0.10 * obieg(min(t, 3.2))), 0)
		end
	end
	local ob = obieg(min(t, 3.4))
	for i, k in self.orb do -- wychodzą z ziemi, krążą, a potem lecą w tułów feniksa
		local a, b, c, e = los(i, 1), los(i, 2), los(i, 3), los(i, 4)
		local we = gladko(0.25 + 0.75 * a, 1.15 + 0.75 * a, t)
		local lec = gladko(1.55 + 0.55 * b, 2.35 + 0.55 * b, t)
		if we <= 0.001 or lec >= 0.999 then
			bryla(k)
		else
			local f = i / 26 * TAU + ob * (0.8 + 0.35 * c) + 2.6 * lec * lec
			local r = (3.3 + 2.9 * e) * (0.5 + 0.5 * we)
			local pp = BOH + V3(cos(f) * r, mix(-0.9, 1.1 + 5.2 * b + 0.35 * sin(t * 1.8 + a * 9), we), sin(f) * r * 0.85)
			local r2 = 5.5 * (1 - lec) + 0.6
			local cel = V3(cos(f) * r2, 11.4 + 2.4 * (c - 0.5) - 2.5 * (1 - lec), -7 + sin(f) * r2)
			pp = pp:Lerp(cel, lec)
			local h = (0.95 + 1.35 * e) * we * (1 - gladko(0.75, 1, lec))
			bryla(k, CF(pp) * CFrame.Angles(0.35 * sin(t * 1.3 + a * 7) + 1.2 * lec, t * (0.8 + b), 0.35 * cos(t * 1.1 + c * 7)), V3(0.42 * h, h, 0.42 * h), h > 0.02)
		end
	end
	for i, k in self.sople do
		local a, b = los(i, 11), los(i, 12)
		local x = sprezyscie(udzial(0.55 + 0.6 * a, 1.1 + 0.6 * a, t)) * (1 - gladko(3.4 + 0.8 * b, 4.4 + 0.8 * b, t))
		if x < 0.02 then
			bryla(k)
		else
			local f = (i + 0.6 * a) / 22 * TAU
			local h = (0.7 + 1.1 * b) * x
			bryla(k, CF(BOH + V3(cos(f) * 5.7, 0, sin(f) * 5.7)) * CFrame.Angles(0, -f, 0) * CFrame.Angles(0, 0, -0.25 - 0.3 * a) * CF(0, h * 0.42, 0), V3(0.34, 1, 0.34) * h, true)
		end
	end
	for i, w in self.wstOrb do
		local a, b = los(i, 21), los(i, 22)
		local moc = gladko(0.45 + 0.13 * i, 1.3 + 0.13 * i, t) * (1 - gladko(2.75 + 0.1 * i, 3.6 + 0.1 * i, t))
		if moc < 0.01 then
			w:schowaj()
		else
			local dl = 1.5 + 1.3 * gladko(1, 2.4, t)
			w:pokaz(function(q)
				local tt = t - q * 0.16
				local lec = gladko(1.5, 3.1, tt + 0.1 * i)
				local f = i / 6 * TAU + obieg(min(3.4, max(0, tt))) * (0.95 + 0.12 * (i % 3)) - q * dl + 1.4 * max(0, tt - 3.4)
				local r = mix(3.4 + 0.75 * (i % 3) + 0.5 * a, 6.8 + 1.4 * b, lec)
				local y = mix(1.0 + 0.85 * i, 7.0 + 1.7 * i, lec) + 0.55 * sin(f * 1.0 + i) - q * 2.4 * lec
				return V3(cos(f) * r, y, mix(BOH.Z, -6, lec) + sin(f) * r * 0.85)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.26 * (1 - 0.8 * q) + 0.03, moc * gladko(0, 0.06, q) * (1 - q) ^ 0.8
			end)
		end
	end
	for i, k in self.sniezki do
		local a, b, c, e = los(i, 31), los(i, 32), los(i, 33), los(i, 34)
		local cyk = 2 -- opadnięcia na pętlę
		local x = (t / D * cyk + a) % 1
		local jest = sin(pi * x) ^ 0.6 * (0.55 + 0.45 * max(1 - gladko(2.6, 3.6, t), gladko(8, 9, t)))
		stan(k, jest)
		local r = 0.38 + 0.55 * e
		k.m.Size = k.b * r
		k.m.CFrame = CF((b - 0.5) * 34 + 1.2 * sin(kr * 3 + a * 9), 15 - 13.5 * x, -11 + 21 * c) * CFrame.Angles(pi / 2 + 0.45 * sin(kr * 4 + b * 9), 0, 0.4 * sin(kr * 3 + c * 9)) * CFrame.Angles(0, kr * (if i % 2 == 0 then 3 else -4), 0)
	end

	-- 2. WIR: trzy warstwy drobin ściągają się w ptaka
	local wm = gladko(1.45, 2.3, t) * (1 - gladko(3.1, 4.1, t))
	local rozp = gladko(U + 0.95, U + 1.5, t) * (1 - gladko(U + 2.0, U + 3.3, t)) -- te same drobiny wracają przy rozpadzie
	for i, w in self.wir do
		if rozp > 0.01 then
			stan(w, rozp)
			local q = t - U - 0.95
			local sc = 0.75 + 0.55 * wyjscie(min(1, q / 2.4), 2) + 0.08 * i
			w.m.Size = w.b * V3(sc, 0.7 + 0.2 * q, sc)
			w.m.CFrame = CF(0.6 * q, 8.5 + 1.9 * q, -10 - 1.2 * q) * CFrame.Angles(0, -(0.9 + 0.3 * i) * q - i, 0)
			continue
		end
		if stan(w, wm * (1 - 0.15 * i)) then
			local sc = mix(1.35, 0.72, gladko(1.5, 3.2, t)) * (0.9 + 0.12 * i) + 0.6 * gladko(3.1, 4.1, t)
			w.m.Size = w.b * V3(sc, mix(0.55, 1, gladko(1.4, 2.7, t)), sc)
			w.m.CFrame = CF(0, mix(5.0, 9.6, gladko(1.4, 3.0, t)), -5.5) * CFrame.Angles(0, -(1.1 + 0.4 * i) * (t - 1.4) - (0.75 + 0.2 * i) * max(0, t - 1.6) ^ 1.8, 0)
		end
	end

	-- 3. LOT: spirala za feniksem, smugi z czubków skrzydeł, zgubione pióra
	local lot = gladko(3.7, 4.3, t) * (1 - gladko(6.2, 6.9, t))
	for i, w in self.spir do
		if lot < 0.01 then
			w:schowaj()
		else
			local pk = {}
			for j = 0, 12 do
				local q = j / 12
				local tt = max(3.3, t - 1.55 * q)
				local p, f, u, b = Feniks.rama(tt)
				local fz = i / 3 * TAU + tt * 5.2
				local r = 1.4 + 3.4 * q ^ 0.8
				pk[j] = p - f * 2 + u * (cos(fz) * r) + b * (sin(fz) * r) - V3(0, 1.6 * q * q, 0)
			end
			w:pokaz(L.przez(pk, 12), function(q)
				q = math.clamp(q, 0, 1)
				return 0.50 * (1 - 0.6 * q), lot * gladko(0, 0.12, q) * (1 - q) ^ 0.9
			end)
		end
	end
	local cz = gladko(3.9, 4.5, t) * (1 - gladko(U, U + 0.22, t))
	for i, w in self.czubki do
		if cz < 0.01 then
			w:schowaj()
		else
			local pk = {}
			for j = 0, 10 do pk[j] = Feniks.czubek(min(t, U) - 0.034 * j, if i == 1 then 1 else -1) end
			w:pokaz(L.przez(pk, 10), function(q)
				q = math.clamp(q, 0, 1)
				return 0.34 * (1 - 0.8 * q), cz * (1 - q) ^ 1.1
			end)
		end
	end
	local nr = gladko(Feniks.TD + 0.10, Feniks.TD + 0.32, t) * (1 - gladko(U + 0.02, U + 0.42, t))
	for i, w in self.nurt do
		if nr < 0.01 then
			w:schowaj()
		else
			local a, b = los(i, 41), los(i, 42)
			local pk = {}
			local tg = min(t, U)
			local dl = if i == 1 then 0.34 else 0.22 + 0.24 * a
			for j = 0, 6 do
				local p = Feniks.poz(tg - (0.01 + dl * j / 6))
				local r = if i == 1 then 0 else 1.6 + 3.8 * b
				local fz = i / 8 * TAU -- stałe przesunięcie: smugi biegną równolegle do toru
				pk[j] = p + V3(cos(fz) * r, sin(fz) * r * 0.5, sin(fz) * r * 0.85)
			end
			w:pokaz(L.przez(pk, 6), function(q)
				q = math.clamp(q, 0, 1)
				return (if i == 1 then 8.5 else 0.55) * (1 - 0.75 * q), nr * gladko(-0.1, 0.12, q) * (1 - q)
			end)
		end
	end
	for i, k in self.gub do
		local a, b, c, e = los(i, 51), los(i, 52), los(i, 53), los(i, 54)
		local t0 = 3.7 + 2.9 * (i - 1) / 34 + 0.05 * a
		local zy = 1.7 + 0.9 * b
		local q = t - t0
		if q <= 0 or q >= zy then
			bryla(k)
		else
			local p0, f, _, bk = Feniks.rama(t0)
			local v = (Feniks.poz(t0 + 0.05) - Feniks.poz(t0 - 0.05)) / 0.1
			local h = 1 - exp(-2 * q)
			local p = p0 + bk * ((c - 0.5) * 17) - f * (2 + 4 * e) + v * (0.22 * h) + V3(0.9 * sin(q * 3.2 + a * 9), -1.1 * q - 0.75 * q * q, 0.7 * cos(q * 2.6 + b * 9))
			local x = gladko(0, 0.22, q) * (1 - gladko(zy * 0.55, zy, q))
			local l = (1.5 + 1.3 * e) * x
			bryla(k, CF(p) * CFrame.Angles(1.1 * sin(q * 2.4 + a * 7), q * 2 + b * 7, 1.2 + 0.9 * cos(q * 2.1 + c * 7)), V3(0.36 * l, l, 0.2 * x), l > 0.02)
		end
	end

	-- 4. UDERZENIE
	for i, w in self.fale do
		local st = U + ({ 0, 0.09, 0.24, 0.02 })[i]
		local zy = ({ 2.3, 1.9, 2.1, 0.9 })[i]
		local x = udzial(st, st + zy, t)
		if stan(w, if x <= 0 then 0 else min(1, x * 22) * (1 - gladko(0.30, 1, x)) * ({ 1, 0.85, 0.7, 0.8 })[i]) then
			local r = 1.5 + ({ 46, 33, 24, 16 })[i] * wyjscie(x, 3.4)
			w.m.Size = w.b * r
			w.m.CFrame = CF(TRAF + V3(0, 0.16 + 0.02 * i, 0)) * CFrame.Angles(0, 0.4 * i + 0.3 * x, 0)
		end
	end
	for i, w in self.kurtyny do
		local st = U + 0.13 * (i - 1)
		local x = udzial(st, st + 1.35, t)
		if stan(w, if x <= 0 then 0 else min(1, x * 20) * (1 - gladko(0.22, 0.95, x)) * (1.1 - 0.3 * i)) then
			local r = 1.2 + (if i == 1 then 34 else 23) * wyjscie(x, 3.2)
			w.m.Size = w.b * V3(r, (11 + 4 * i) * sprezyscie(udzial(0, 0.22, x)) * (1 - 0.72 * gladko(0.2, 1, x)), r)
			w.m.CFrame = CF(TRAF + V3(0, 0.05, 0)) * CFrame.Angles(0, i + 0.25 * x, 0)
		end
	end
	local ks = gladko(U - 0.03, U + 0.05, t) * (1 - gladko(U + 0.15, U + 1.1, t))
	local gora = TRAF + V3(0, 60, -5) -- za ptakiem, żeby nie przecinał głowy
	local dol = TRAF + V3(0, -0.4, -5)
	self.slup[1]:pokaz(dol, gora, 26 * (0.4 + 0.6 * ks), 20, 0.55 * ks, 0.10 * ks)
	self.slup[2]:pokaz(dol, gora, 15 * (0.3 + 0.7 * ks), 11, 0.55 * ks, 0.12 * ks)
	self.slup[3]:pokaz(dol, gora, 7 * (0.3 + 0.7 * ks), 4, 0.55 * ks * ks, 0.05 * ks)
	local kp = gladko(U, U + 0.10, t) * (1 - gladko(U + 0.35, U + 1.5, t))
	for i, w in self.prom do
		local a, b = los(i, 61), los(i, 62)
		local f = pi * (i - 0.5) / 18 + 0.10 * sin(t * 0.8 + i) + 0.05 * d
		local r = (13 + 13 * a) * (0.35 + 0.65 * wyjscie(udzial(0, 0.5, d), 3))
		local c = TRAF + V3(0, 1.0, 0)
		w:pokaz(c + V3(cos(f), sin(f), 0) * 1.5, c + V3(cos(f) * r, sin(f) * r, -2 + 6 * (b - 0.5)), 0.7, 3.2 + 2.6 * b, 0.75 * kp * (0.6 + 0.4 * sin(t * 3 + i * 2)), 0)
	end
	for i, w in self.wybuch do
		local x = udzial(U + 0.015 * i, U + 2.2 + 0.5 * i, t)
		if stan(w, if x <= 0 then 0 else min(1, x * 18) * (1 - gladko(0.35, 1, x))) then
			local r = 2 + ({ 34, 24, 15 })[i] * wyjscie(x, 3.6)
			w.m.Size = w.b * V3(r, r * (1 - 0.25 * x), r)
			w.m.CFrame = CF(TRAF + V3(0, 0.6 - 3.2 * x * x, 0)) * CFrame.Angles(0, i + (0.5 + 0.2 * i) * wyjscie(x, 2), 0)
		end
	end
	for i, k in self.odl do
		local a, b, c, e = los(i, 71), los(i, 72), los(i, 73), los(i, 74)
		local q = d - 0.02
		local sk = if q <= 0 then 0 else min(1, q * 14) * (1 - gladko(1.7 + 0.7 * a, 2.6 + 0.9 * a, q))
		if sk < 0.02 then
			bryla(k)
		else
			local f = i / 44 * TAU + a
			local vy, g, y, czas = 12 + 17 * b, 26, 0.5, q
			for _ = 1, 3 do -- odbicia po paraboli
				local l = (vy + sqrt(vy * vy + 2 * g * (y - 0.25))) / g
				if czas <= l then break end
				czas -= l
				vy, y = (g * l - vy) * 0.34, 0.25
			end
			local dal = 1.5 + (6 + 15 * c) * (1 - exp(-1.9 * q))
			local h = (0.5 + 1.5 * e * e) * sk
			local ro = 1 - exp(-1.5 * q)
			bryla(k, CF(TRAF + V3(cos(f) * dal, y + vy * czas - g / 2 * czas * czas, sin(f) * dal * 0.9)) * CFrame.Angles(a * 6 + 10 * ro, b * 6 + 5 * ro, c * 6 + 4 * ro), V3(0.42, 1, 0.42) * h, true)
		end
	end
	local function iskra(i, tt)
		local a, b, c, e = los(i, 81), los(i, 82), los(i, 83), los(i, 84)
		if i <= 24 then -- skupienie przed nurkowaniem: lecą do ptaka
			local x = (tt - 6.05 - 0.35 * a) / (0.30 + 0.12 * b)
			if x <= 0 or x >= 1 then return nil end
			local f, r = c * TAU + 2.2 * x, (6 + 6 * e) * (1 - x ^ 1.6)
			return Feniks.poz(tt) + V3(cos(f) * r, sin(f) * r, (b - 0.5) * r), sin(pi * x), 0.24
		end
		local zy = 0.7 + 0.9 * b
		local x = (tt - U - 0.05 * a) / zy
		if x <= 0 or x >= 1 then return nil end
		local f, h = c * TAU, 0.12 + 1.3 * e
		local v = (16 + 20 * los(i, 85)) * (1 - exp(-3.6 * x))
		return TRAF + V3(cos(f) * cos(h) * v, max(0.1, 0.6 + sin(h) * v - 6 * x * x * zy), sin(f) * cos(h) * v * 0.85), (1 - x) ^ 1.2 * min(1, x * 14), 0.32
	end
	for i, w in self.iskry do
		local p, k, sz = iskra(i, t)
		local q = if p then iskra(i, t - 0.035) else nil
		if p and q then w:pokaz(p, q, sz * (0.7 + 0.8 * los(i, 86)), 0.03, k, 0) else w:schowaj() end
	end

	-- 5. LODOWE KRÓLESTWO
	local topn = 1 - gladko(KONIEC, D - 0.15, t)
	local zas = wyjscie(udzial(U + 0.02, U + 1.7, t), 2.8)
	if stan(self.tafla, if d < 0 then 0 else topn * min(1, d * 6)) then
		self.tafla.m.Size, self.tafla.m.CFrame = self.tafla.b * (2 + 44 * zas), CF(TRAF + V3(0, 0.045, 0))
	end
	if stan(self.rysy, if d < 0 then 0 else topn * min(1, d * 10) * (0.45 + 0.5 * exp(-1.1 * d) + 0.07 * sin(t * 2))) then
		self.rysy.m.Size, self.rysy.m.CFrame = self.rysy.b * (2 + 30 * wyjscie(udzial(U, U + 0.8, t), 3)), CF(TRAF + V3(0, 0.075, 0))
	end
	for _, k in self.las do
		local x = if t < k.t0 then 0 elseif t < k.t0 + 0.55 then sprezyscie((t - k.t0) / 0.55) else 1
		if t > k.t1 then x = 1 - gladko(k.t1, k.t1 + 0.75, t) end
		if x < 0.015 then
			bryla(k)
		elseif k.x ~= x then
			local h = k.h * x
			local sz = k.w * min(1, 0.35 + 0.65 * x)
			local y = k.os
			local bx = y:Cross(Vector3.zAxis).Unit
			bryla(k, CFrame.fromMatrix(k.p + y * (h * 0.44), bx, y) * k.sk, V3(sz, h, sz), true)
			k.x = x
		end
	end
	for i, w in self.gal do -- drobiny feniksa zbierają się w wolno krążącą galaktykę
		local m = gladko(U + 1.1 + 0.2 * i, U + 2.6 + 0.2 * i, t) * (1 - gladko(10.6, 12.2, t))
		if stan(w, m * (0.95 - 0.2 * i)) then
			w.m.Size = w.b * (mix(0.45, 1.05, wyjscie(udzial(U + 1, D, t), 2)) * (0.85 + 0.15 * i))
			w.m.CFrame = CF(3, 14.8 + 0.3 * i, -15) * CFrame.Angles(rad(28), 0, rad(-14)) * CFrame.Angles(0, -(0.55 + 0.15 * i) * d, 0)
		end
	end
	local gm = gladko(U + 1.4, U + 2.8, t) * (1 - gladko(10.4, 11.9, t))
	local gcf = CF(3, 15, -15) * CFrame.Angles(rad(28), 0, rad(-14)) * CFrame.Angles(0, -0.7 * d, 0)
	for i, w in self.ramG do -- świetliste ramiona galaktyki
		if gm < 0.01 then
			w:schowaj()
		else
			w:pokaz(function(q)
				local f = i / 3 * TAU + q * 4.4
				local r = 1.2 + 14 * q
				return gcf * V3(cos(f) * r, 0.5 * sin(q * 7 + i + t), sin(f) * r)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.9 - 0.55 * q, gm * gladko(0, 0.12, q) * (1 - q)
			end)
		end
	end
	for i, w in self.snieg do -- jedna warstwa wchodzi, gdy druga schodzi: przewinięcie bez skoku
		local x = (t / D * 3 + (i - 1) / 2) % 1
		stan(w, (0.45 + 0.45 * gladko(U + 0.8, U + 2, t) * topn) * min(1, 3.2 * sin(pi * x)))
		w.m.CFrame = CF(1.2 * sin(kr * 2 + i), 30 - 26 * x, -6)
	end
	for i, w in self.nieba do
		local a, b = los(i, 91), los(i, 92)
		local x0 = (i - 3.5) * 11
		local k = (0.07 + 0.035 * sin(kr * (1 + i % 3) + a * 9)) * (1 + 1.0 * gladko(U + 0.8, U + 2, t) * topn)
		w:pokaz(V3(x0 - 16 + 1.2 * sin(kr + i), 44, -30 - 8 * b), V3(x0 + 5 + 1.6 * sin(kr * 2 + i), 0, -24 - 8 * b), 6 + 4 * a, 15 + 6 * b, k, 0)
	end
	for i, w in self.woda do
		local g = Sceneria.WODOSPADY[i]
		local dl = g[1].Y - g[2]
		local dolW = V3(g[1].X, g[2], g[1].Z)
		w.tlo:pokaz(g[1], dolW, g[3] * 2.2, g[3] * 2.5, 1, 0.8)
		for j, x in w.st do
			local a, b = los(j, i + 95), los(j, i + 105)
			local q = (t / D * (8 + j % 4) + a) % 1
			local e = q ^ 1.35
			local px = (b - 0.5) * g[3] * 0.85
			x:pokaz(g[1] + V3(px, -dl * e, 0.4), g[1] + V3(px, -dl * max(0, e - 0.22), 0.4), 1.3, 0.6, 0.9 * sin(pi * q), 0)
		end
		w.piana:dysk(dolW + V3(0, 1, 1), prawo, g[3] * (0.75 + 0.05 * sin(kr * 5 + i)), 0.45)
	end
	for i, p in self.platki do
		local a, b, c = los(i, 121), los(i, 122), los(i, 123)
		local x = (t / D * (1 + i % 2) + a) % 1
		local wi = 6 * gladko(U, U + 0.5, t) * (1 - gladko(U + 1, D, t))
		local bok = if i % 2 == 0 then 1 else -1
		p.Transparency = 1 - gladko(0, 0.08, x) * (1 - gladko(0.92, 1, x))
		p.CFrame = CF(bok * (13 + 20 * b) - bok * 5 * x + sin(kr * 3 + a * 9) + bok * wi, 8.5 * (1 - x) + 0.1, -20 + 22 * c) * CFrame.Angles(kr * 5 + a * 9, kr * 3, kr * 4 + b * 9)
	end
	for i, w in self.mgla do -- mróz przy ziemi: rozpychany falą, potem osiada
		local a, b, c = los(i, 131), los(i, 132), los(i, 133)
		local pcha = wyjscie(udzial(U, U + 1.1, t), 3) * (1 - gladko(9, D, t))
		local f = i / 26 * TAU + 0.3 * sin(kr + a * 6)
		local r = 9 + 6 * b + 9 * pcha
		local gest = gladko(U, U + 0.15, t) * (1 - gladko(U + 0.5, U + 2.6, t))
		w:dysk(V3(cos(f) * r * 1.2, 0.8 + 0.6 * c + 1.4 * gest, -6 + sin(f) * r * 0.75), prawo, 3.4 + 2 * c + 2.6 * pcha, 0.10 + 0.05 * sin(kr * 2 + c * 6) + 0.12 * pcha + 0.25 * gest)
	end

	-- 6. POŚWIATY, ŚWIATŁO I BLOOM
	local B = self.blask
	local wyb = if d < 0 then gladko(U - 0.05, U, t) else 1 - gladko(0.05, 0.62, d)
	local wol = if d < 0 then gladko(U - 0.09, U, t) else exp(-d * 1.5) * (1 - gladko(2.4, 4, d))
	przod(B[1], TRAF + V3(0, 3.2, 0), 7 + 19 * wyb, wyb, 9)
	przod(B[2], TRAF + V3(0, 3.0, 0), 12 + 18 * wyjscie(udzial(0, 0.9, d), 3), 0.62 * wol, 10)
	przod(B[3], TRAF + V3(0, 4, 0), 17 + 12 * udzial(0, 1.5, d), 0.30 * wol, 11)
	local lad = gladko(0.4, 1.5, t) * (1 - gladko(3.0, 4.2, t)) + 0.8 * gladko(6.0, 6.5, t) * (1 - gladko(7.1, 7.8, t))
	B[4]:dysk(dlonP + V3(0, 0.1, 0.3), prawo, 0.7 + 0.35 * lad + 0.06 * sin(t * 7), 0.75 * lad)
	B[5]:dysk(dlonL + V3(0, 0.1, 0.3), prawo, 0.7 + 0.35 * lad + 0.06 * sin(t * 6 + 1), 0.75 * lad)
	przod(B[6], BOH + V3(0, 1.4, -1), 5.5 + 0.4 * sin(t * 2), 0.26 * zn * pulsZ, 0.1)
	local pt = gladko(1.7, 3.0, t) * (1 - gladko(U + 1, U + 2.1, t))
	B[7]:dysk(fp + V3(0, 0.5, -2.5), prawo, 9 + 0.8 * sin(t * 2.4), 0.42 * pt)
	local zar = gladko(1.5, 2.1, t) * (1 - gladko(2.5, 3.2, t)) + gladko(6.15, 6.55, t) * (1 - gladko(6.65, 6.95, t))
	B[8]:dysk(fp + V3(0, 0, 1.5), prawo, 3.4 + 1.6 * zar, 0.6 * zar)
	local S = self.swiatla
	S[1].a.CFrame, S[1].l.Range, S[1].l.Brightness = CF(TRAF + V3(0, 7, 6)), 60, 3.2 * wol
	S[2].a.CFrame, S[2].l.Range, S[2].l.Brightness = CF(fp + V3(0, -2, 3)), 40, 1.1 * pt
	S[3].a.CFrame, S[3].l.Range, S[3].l.Brightness = CF(BOH + V3(0, 1.2, 1.5)), 15, 0.8 * zn * pulsZ
	S[4].a.CFrame, S[4].l.Range, S[4].l.Brightness = CF(0, 12, -4), 60, 0.55 * gladko(U + 0.4, U + 1.6, t) * topn
	local en = max(0.4 * pt, 0.35 * lad, wol)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.20 + 0.34 * en, 24 + 14 * en, 1.5
end

---------------------------------------------------------------- tylko w Play: kamera i najdrobniejszy pył
function Atak:pylDo(t0, t1, tempo)
	workspace.CurrentCamera.CFrame = Atak.kamera(t1)
	for _, x in self.pyl do x.e.TimeScale = tempo end
	if t1 < t0 then t1 += D end
	local function leci(nazwa, od, do_, naSek)
		local dt = min(t1, do_) - max(t0, od)
		if dt <= 0 or dt > 0.5 then return end
		local x = self.pyl[nazwa]
		x.reszta += dt * naSek
		local n = math.floor(x.reszta)
		if n > 0 then x.reszta -= n x.e:Emit(n) end
	end
	self.pyl.Slad.a.CFrame = CF(Feniks.poz(min(t1, U)))
	self.pyl.Wybuch.a.CFrame = CF(TRAF + V3(0, 1, 0))
	leci("Slad", 2.2, 6.5, 55)
	leci("Slad", 6.5, U, 220)
	leci("Wybuch", U, U + 0.08, 4000)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
