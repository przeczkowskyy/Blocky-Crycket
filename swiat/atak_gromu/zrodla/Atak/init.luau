--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Gniew Boga Gromu” według arkusza Pawła z 24.12.2026 (sześć kadrów).
-- Burza się zbiera → z wiru wysuwa się włócznia → spada → uderzenie → kręgi błyskawic → dogasanie.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera.

local AssetService = game:GetService("AssetService")
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga, Siec, zygzak = L.Wstega, L.Smuga, L.Siec, L.zygzak

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 3.8
Atak.NAZWA, Atak.KOLEJNOSC = "Gniew Boga Gromu", 2 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(0, 10, 32), Vector3.new(0, 7.9, 0), 42 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU = 2 * pi
local DYM = "rbxasset://textures/particles/smoke_main.dds"

local K = {
	cyjan = RGB(70, 205, 255), lod = RGB(205, 246, 255), biel = RGB(244, 252, 255),
	fiolet = RGB(150, 78, 255), wrzos = RGB(222, 128, 255),
	zloto = RGB(255, 200, 84), bursztyn = RGB(255, 138, 48), krem = RGB(255, 240, 196),
}
local U = 1.50 -- chwila uderzenia
local WIR = V3(0, 15.4, -4)
local BOHATER = V3(11, 0, 1)

---------------------------------------------------------------- siatki
local naroza = L.naroza

-- Warstwa wiru: krąg ze spiralnymi pasmami, kolory zapisane w wierzchołkach; w ruchu tylko obrót i skala.
local function siatkaWiru(o)
	local em = AssetService:CreateEditableMesh()
	naroza(em, 15)
	local R, A = 22, 104
	local v, k = {}, {}
	for i = 0, R do
		v[i], k[i] = {}, {}
		local x = i / R
		local r = mix(o.r0, o.r1, x ^ 1.25)
		for j = 0, A - 1 do
			local f = j / A * TAU
			local skret = f * o.ramiona + o.skret * math.log(r)
			local fala = 0.5 + 0.5 * sin(skret + 0.7 * sin(2 * f + r * 0.6) + 0.35 * sin(5 * f - r))
			local drobne = 0.5 + 0.5 * sin(skret * 3 + 1.3 * sin(3 * f + r))
			local pas = fala ^ o.ostrosc * (0.72 + 0.28 * drobne)
			local a = min(1, pas * o.krycie) * gladko(0, 0.10, x) * (1 - gladko(0.62, 1, x))
			local kol = o.k0:Lerp(o.k1, gladko(0.0, 0.75, x)):Lerp(o.jasny, pas ^ 3 * (1 - x) * 0.8)
			v[i][j] = em:AddVertex(V3(cos(f) * r, o.lej * (1 - x) ^ 2 + 0.35 * sin(3 * f + r) * x, sin(f) * r))
			k[i][j] = em:AddColor(kol, a)
		end
	end
	for i = 0, R - 1 do
		for j = 0, A - 1 do
			local q = (j + 1) % A
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][q]), { k[i][j], k[i + 1][j], k[i][q] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i + 1][q], v[i][q]), { k[i + 1][j], k[i + 1][q], k[i][q] })
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
	return L.czesc(em, Enum.Material.Neon, 0.02)
end

-- Włócznia: grot w zerze, drzewce w górę. Fasetowane płytki z grzbietem pośrodku.
local function siatkaWloczni(swiecaca)
	local em = AssetService:CreateEditableMesh()
	naroza(em, 14)
	local function plytka(pkt, gr, kSrodek, kBrzeg, lustro)
		for _, zn in (if lustro then { 1, -1 } else { 1 }) do
			local sr = Vector3.zero
			for _, p in pkt do sr += V3(p[1] * zn, p[2], 0) end
			sr /= #pkt
			local ks, kb = em:AddColor(kSrodek, 1), em:AddColor(kBrzeg, 1)
			for i, p in pkt do
				local q = pkt[i % #pkt + 1]
				local a, b = V3(p[1] * zn, p[2], 0), V3(q[1] * zn, q[2], 0)
				for _, z in { gr, -gr } do
					local s = sr + V3(0, 0, z)
					if (a - s):Cross(b - s).Z * z > 0 then
						em:SetFaceColors(em:AddTriangle(em:AddVertex(s), em:AddVertex(a), em:AddVertex(b)), { ks, kb, kb })
					else
						em:SetFaceColors(em:AddTriangle(em:AddVertex(s), em:AddVertex(b), em:AddVertex(a)), { ks, kb, kb })
					end
				end
			end
		end
	end
	local function walec(y0, y1, r0, r1, kol)
		local c = em:AddColor(kol, 1)
		local d, g = {}, {}
		for j = 0, 9 do
			local f = j / 10 * TAU
			d[j], g[j] = em:AddVertex(V3(cos(f) * r0, y0, sin(f) * r0)), em:AddVertex(V3(cos(f) * r1, y1, sin(f) * r1))
		end
		for j = 0, 9 do
			local q = (j + 1) % 10
			em:SetFaceColors(em:AddTriangle(d[j], g[j], d[q]), { c, c, c })
			em:SetFaceColors(em:AddTriangle(d[q], g[j], g[q]), { c, c, c })
		end
	end
	if swiecaca then
		plytka({ { 0, 0 }, { 0.44, 1.5 }, { 0.36, 3.2 }, { 0, 4.7 }, { -0.36, 3.2 }, { -0.44, 1.5 } }, 0.40, K.biel, K.cyjan)
		plytka({ { 0, 4.95 }, { 0.30, 5.6 }, { 0, 6.25 }, { -0.30, 5.6 } }, 0.42, K.biel, K.cyjan)
		plytka({ { 0, 8.1 }, { 0.22, 8.6 }, { 0, 9.1 }, { -0.22, 8.6 } }, 0.40, K.biel, K.cyjan)
		walec(6.2, 13.4, 0.07, 0.05, K.lod)
	else
		local jasny, cien, zl, zc = RGB(232, 224, 246), RGB(112, 126, 206), RGB(246, 190, 92), RGB(186, 104, 34)
		plytka({ { 0.10, 0.25 }, { 0.70, 1.35 }, { 0.92, 2.55 }, { 0.70, 3.7 }, { 0.42, 4.6 }, { 0.30, 3.2 }, { 0.34, 1.6 } }, 0.24, jasny, cien, true)
		plytka({ { 0.72, 2.1 }, { 1.28, 1.35 }, { 1.98, 0.75 }, { 1.72, 1.9 }, { 1.60, 2.9 }, { 1.95, 4.1 }, { 1.15, 3.55 }, { 0.75, 3.3 } }, 0.20, jasny, cien, true)
		plytka({ { 0.50, 4.2 }, { 1.05, 4.75 }, { 1.50, 5.7 }, { 0.85, 5.55 }, { 0.42, 5.2 } }, 0.18, zl, zc, true)
		plytka({ { 0, 4.55 }, { 0.62, 5.6 }, { 0, 6.65 }, { -0.62, 5.6 } }, 0.30, zl, zc)
		plytka({ { 0, 7.8 }, { 0.42, 8.6 }, { 0, 9.4 }, { -0.42, 8.6 } }, 0.28, zl, zc)
		walec(6.3, 13.2, 0.17, 0.13, jasny)
		for _, y in { 6.75, 7.6, 9.6, 11.2, 12.8 } do walec(y, y + 0.22, 0.27, 0.27, zl) end
	end
	return L.czesc(em, Enum.Material.Neon, 0.02)
end

-- Korona energii wokół trafienia: wygięte na zewnątrz ostrza.
local function siatkaKorony()
	local em = AssetService:CreateEditableMesh()
	naroza(em, 8)
	local N = 30
	for i = 1, N do
		local a, b = los(i, 1), los(i, 2)
		local f = (i + (a - 0.5) * 0.5) / N * TAU
		local na, bok = V3(cos(f), 0, sin(f)), V3(-sin(f), 0, cos(f))
		local wys = (if i % 2 == 0 then 1.9 else 3.0) * (0.75 + 0.5 * b)
		local kol = if i % 3 == 0 then K.fiolet else K.cyjan
		local popL, popP, kPop
		for j = 0, 5 do
			local x = j / 5
			local p = na * (3.0 + 2.3 * x ^ 1.5) + V3(0, wys * x, 0) + bok * (0.45 * x * x * (a - 0.5) * 2)
			local w = 0.52 * (1 - x) ^ 0.8
			local l, r = em:AddVertex(p - bok * w), em:AddVertex(p + bok * w)
			local k = em:AddColor(K.biel:Lerp(kol, gladko(0, 0.55, x)), 0.9 * (1 - x ^ 2.2) * gladko(-0.1, 0.15, x))
			if popL then
				for _, tr in { { popL, popP, l, kPop, kPop, k }, { popP, r, l, kPop, k, k }, { popL, l, popP, kPop, k, kPop }, { popP, l, r, kPop, k, k } } do
					em:SetFaceColors(em:AddTriangle(tr[1], tr[2], tr[3]), { tr[4], tr[5], tr[6] })
				end
			end
			popL, popP, kPop = l, r, k
		end
	end
	return L.czesc(em, Enum.Material.Neon, 0.02)
end

---------------------------------------------------------------- budowa
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicGniewGromu"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function blok(nazwa, rozm, kolor, klasa, mat)
		local p = Instance.new(klasa or "Part")
		p.Name, p.Size, p.Color, p.Material = nazwa, rozm, kolor, mat or Enum.Material.SmoothPlastic
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		return p
	end

	-- manekin: skala i źródło mocy
	local lil = RGB(196, 186, 240)
	s.cialo = {
		tulow = blok("Tulow", V3(1.96, 2, 1), lil), glowa = blok("Glowa", V3(1.15, 1.25, 1.25), lil),
		pr = blok("RekaP", V3(0.96, 1.96, 0.96), lil), lr = blok("RekaL", V3(0.96, 1.96, 0.96), lil),
		pn = blok("NogaP", V3(0.96, 1.96, 0.96), lil), ln = blok("NogaL", V3(0.96, 1.96, 0.96), lil),
	}
	s.cialo.glowa.Shape = Enum.PartType.Cylinder

	-- wir burzy: trzy warstwy o różnym tempie i kłęby chmur
	s.wir = {}
	for i, d in {
		{ r0 = 1.4, r1 = 14.5, ramiona = 3, skret = 3.4, ostrosc = 1.1, krycie = 0.85, lej = 0.7, k0 = RGB(88, 92, 210), k1 = RGB(62, 36, 118), jasny = RGB(120, 150, 255), wys = 0.5, tempo = 0.55 },
		{ r0 = 0.9, r1 = 11.0, ramiona = 4, skret = 4.4, ostrosc = 1.8, krycie = 0.95, lej = 1.0, k0 = RGB(70, 170, 245), k1 = RGB(112, 58, 200), jasny = K.lod, wys = 0, tempo = 0.95 },
		{ r0 = 0.3, r1 = 6.4, ramiona = 3, skret = 4.0, ostrosc = 2.2, krycie = 1, lej = 1.2, k0 = K.lod, k1 = RGB(48, 170, 240), jasny = K.biel, wys = -0.4, tempo = 1.6 },
	} do
		local m = siatkaWiru(d)
		m.Name, m.Parent = "Wir" .. i, dom
		s.wir[i] = { m = m, baza = m.Size, d = d }
	end
	s.klebyWiru = {}
	for i = 1, 30 do
		local c = ({ RGB(96, 58, 176), RGB(64, 48, 138), RGB(70, 112, 214) })[i % 3 + 1]
		local w = Smuga.nowa(o, c, c, -1, true, 1, DYM)
		w.b.LightEmission = 0.35
		s.klebyWiru[i] = w
	end
	s.okoWiru = Smuga.nowa(o, K.cyjan, K.cyjan, 0.2, true, 1.2)

	-- pioruny
	local siec = Siec.nowa(32)
	local function seria(n, pkt, p1, p2, ziemia)
		local t = {}
		for i = 1, n do
			local f = if p2 and i % 3 == 0 then p2 else p1
			t[i] = siec:piorun(pkt, f, K.biel, ziemia)
		end
		return t
	end
	s.pChmur = seria(8, 16, K.fiolet, K.cyjan)
	s.pChmurG = seria(8, 8, K.fiolet, K.cyjan)
	s.pNieba = seria(6, 24, K.cyjan, K.fiolet)
	s.pNiebaG = seria(12, 9, K.cyjan, K.fiolet)
	s.pTraf = seria(6, 26, K.cyjan, K.wrzos)
	s.pTrafG = seria(10, 11, K.cyjan, K.wrzos)
	s.pKregi = {}
	for i = 1, 4 do s.pKregi[i] = siec:piorun(64, if i % 2 == 0 then K.fiolet else K.cyjan, K.biel) s.pKregi[i].pelny = true end
	s.pZiemi = seria(9, 16, K.cyjan, K.fiolet)
	s.pResztki = seria(26, 10, K.cyjan, K.wrzos)
	s.pAury = seria(6, 9, K.cyjan, K.fiolet)
	s.pWloczni = seria(4, 10, K.zloto, K.cyjan)
	s.siec = siec
	siec:gotowe("Pioruny", dom)

	-- pęknięcia: ciemna szczelina i złoty żar
	local zar = Siec.nowa(32)
	s.pekC, s.pekZ, s.pekPkt = {}, {}, {}
	-- najpierw wszystkie szczeliny, potem żar: kolejność w siatce decyduje, co jest na wierzchu
	for i = 1, 26 do s.pekC[i] = zar:piorun(if i <= 11 then 11 else 6, RGB(12, 6, 22), RGB(12, 6, 22), true) end
	for i = 1, 26 do s.pekZ[i] = zar:piorun(if i <= 11 then 11 else 6, RGB(255, 150, 40), RGB(255, 236, 170), true) end
	for i = 1, 26 do
		local glowne = i <= 11
		local n = if glowne then 11 else 6
		local A, B
		if glowne then
			local f = (i + 0.35 * (los(i, 3) - 0.5)) / 11 * TAU
			local d = 6.5 + 4.2 * los(i, 4)
			A, B = V3(cos(f) * 0.3, 0, sin(f) * 0.3), V3(cos(f) * d, 0, sin(f) * d)
		else
			local m = s.pekPkt[(i - 12) % 11 + 1]
			A = m[4 + i % 4]
			local f = math.atan2(A.Z, A.X) + (if i % 2 == 0 then 0.75 else -0.75)
			local d = 1.8 + 2.4 * los(i, 5)
			B = A + V3(cos(f) * d, 0, sin(f) * d)
		end
		local kier = (B - A).Unit
		local bok = V3(-kier.Z, 0, kier.X)
		local p = {}
		for j = 0, n do
			local x = j / n
			local e = if j == 0 or j == n then 0 else 1
			p[j] = A + (B - A) * x + bok * ((los(j, i + 0.2) - 0.5) * 1.15 * e)
		end
		s.pekPkt[i] = p
	end
	zar:gotowe("Pekniecia", dom)
	s.pekLuna = {}
	for i = 1, 11 do s.pekLuna[i] = Smuga.nowa(o, RGB(255, 170, 70), RGB(255, 110, 30), 0.1, false, 1.2) end

	-- włócznia, jej poświata, złota spirala i kręgi
	s.wl, s.wlS = siatkaWloczni(false), siatkaWloczni(true)
	s.wl.Name, s.wlS.Name, s.wl.Parent, s.wlS.Parent = "Wlocznia", "WloczniaSwiatlo", dom, dom
	s.wlBaza = s.wl.Size
	s.wlLuna = Wstega.nowa(o, 8, { { w = 1, k0 = K.cyjan, k1 = K.fiolet, a = 0.5, z = -0.8 }, { w = 0.45, k0 = K.lod, k1 = K.cyjan, a = 0.7, z = -0.6 } })
	s.wlOgon = { Smuga.nowa(o, K.lod, K.cyjan, -0.8, false, 1.2), Smuga.nowa(o, K.cyjan, K.fiolet, -0.9, false, 1) }
	s.spirala = {}
	for i = 1, 3 do
		s.spirala[i] = Wstega.nowa(o, 14, { { w = 2.8, k0 = K.bursztyn, a = 0.6, z = 1.2 }, { w = 0.9, k0 = K.zloto, k1 = K.krem, a = 1, z = 1.4, j = 2 } })
	end
	s.obrecze = {}
	for i = 1, 4 do
		s.obrecze[i] = Wstega.nowa(o, 12, { { w = 2.8, k0 = K.cyjan, a = 0.5, z = 0.1 }, { w = 0.8, k0 = K.lod, a = 1, z = 0.2, j = 1.4 } })
	end

	-- słup światła, korona, kręgi na ziemi
	s.slup = { Smuga.nowa(o, K.fiolet, K.cyjan, -1, false, 1), Smuga.nowa(o, K.cyjan, K.cyjan, -0.5, false, 1.2), Smuga.nowa(o, K.biel, K.lod, 0, false, 1.6) }
	s.korona = siatkaKorony()
	s.korona.Name, s.korona.Parent = "Korona", dom
	s.koronaBaza = s.korona.Size
	s.kregi = {}
	for i = 1, 5 do
		s.kregi[i] = Wstega.nowa(o, 14, { { w = 1, k0 = if i % 2 == 0 then K.fiolet else K.cyjan, a = 0.55 } }, true)
	end
	s.warkocz = {}
	for i = 1, 4 do
		local c = if i % 2 == 0 then K.cyjan else K.zloto
		s.warkocz[i] = Wstega.nowa(o, 14, { { w = 2.8, k0 = c, a = 0.45 }, { w = 0.8, k0 = K.krem, k1 = c, a = 0.95, z = 0.2, j = 1.3 } })
	end

	-- światełka, iskry, żar, mgła
	s.blaski = {}
	for i, c in { K.biel, K.cyjan, K.fiolet, K.cyjan, K.lod } do s.blaski[i] = Smuga.nowa(o, c, c, 0.5, true, 1.2) end
	s.stuki = {}
	for i = 1, 6 do s.stuki[i] = Smuga.nowa(o, K.cyjan, K.cyjan, 0.3, true, 1.3) end
	s.iskry = {}
	for i = 1, 90 do
		local c = ({ K.cyjan, K.lod, K.fiolet, K.zloto })[i % 4 + 1]
		s.iskry[i] = Smuga.nowa(o, K.biel, c, 0.1, false, 1.5)
	end
	s.zarzyce = {}
	for i = 1, 30 do
		local c = if i % 3 == 0 then K.cyjan else K.zloto
		s.zarzyce[i] = Smuga.nowa(o, c, c, 0.2, true, 1.5)
	end
	s.mgla = {}
	for i = 1, 22 do
		local c = if i % 3 == 0 then RGB(84, 112, 206) else RGB(104, 74, 172)
		local w = Smuga.nowa(o, c, c, 0, true, 1, DYM)
		w.b.LightEmission = 0.3
		s.mgla[i] = w
	end

	-- skały: lecące odłamki i wypiętrzone płyty
	s.skaly, s.plyty = {}, {}
	for i = 1, 26 do
		local g = RGB(86, 66, 120):Lerp(RGB(134, 104, 150), los(i, 6))
		s.skaly[i] = blok("Skala" .. i, V3(1, 1, 1), g, if i % 2 == 0 then "WedgePart" else "CornerWedgePart")
	end
	for i = 1, 11 do s.plyty[i] = blok("Plyta" .. i, V3(1, 1, 1), RGB(74, 58, 108):Lerp(RGB(112, 88, 138), los(i, 7)), "WedgePart") end

	-- światła i bloom
	s.swiatla = {}
	for i, c in { K.lod, RGB(140, 170, 255), K.cyjan } do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, false, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting

	-- drobny pył (ParticleEmitter)
	s.pyl = {}
	local function emiter(nazwa, wl)
		local a = L.zaczep(o)
		local e = Instance.new("ParticleEmitter")
		e.Name, e.Enabled, e.Rate, e.Texture = nazwa, false, 0, "rbxasset://textures/particles/explosion01_implosion_main.dds"
		e.LightEmission, e.LightInfluence = 1, 0
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.1), NumberSequenceKeypoint.new(0.6, 0.35), NumberSequenceKeypoint.new(1, 1) })
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.45), NumberSequenceKeypoint.new(1, 0) })
		for x, y in wl do (e :: any)[x] = y end
		e.Parent = a
		s.pyl[nazwa] = { a = a, e = e, reszta = 0 }
	end
	emiter("Wybuch", { Lifetime = NumberRange.new(0.5, 1.2), Speed = NumberRange.new(8, 34), SpreadAngle = Vector2.new(85, 85), Drag = 4, Acceleration = V3(0, -4, 0), Color = ColorSequence.new(K.biel, K.cyjan) })
	emiter("Slad", { Lifetime = NumberRange.new(0.3, 0.7), Speed = NumberRange.new(0.5, 5), SpreadAngle = Vector2.new(180, 180), Drag = 2, Color = ColorSequence.new(K.lod, K.fiolet) })
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- manekin
-- czas, wysokość, pochylenie, prawa ręka, lewa ręka, prawa noga, lewa noga, x
local POZA = {
	{ 0.00, 0, 0, 0, 0, 0, 0, 0 }, { 0.12, -0.12, 10, -18, -18, 10, -8, 0 }, { 0.55, 2.5, -10, 150, 128, -24, 16, 0 },
	{ 1.05, 3.0, -14, 172, 150, -30, 22, 0.2 }, { 1.30, 3.2, -20, 190, 160, -36, 26, 0.3 }, { 1.50, 2.3, 26, 42, 24, 24, -32, -0.6 },
	{ 1.72, 0, 30, 28, -26, 44, -46, -0.9 }, { 2.05, 0, 24, 20, -20, 36, -38, -0.8 }, { 2.75, 0, 0, 0, 0, 0, 0, 0 }, { 3.80, 0, 0, 0, 0, 0, 0, 0 },
}
function Atak:_poza(t)
	local od = sin(t / Atak.DLUGOSC * TAU * 3)
	local h, lean = klucze(POZA, t, 2), klucze(POZA, t, 3)
	local pr, lr, pn, ln, dx = klucze(POZA, t, 4), klucze(POZA, t, 5), klucze(POZA, t, 6), klucze(POZA, t, 7), klucze(POZA, t, 8)
	local biodro = 2 * max(cos(rad(pn)), cos(rad(ln))) - 0.02 + h + 0.12 * sin(t * 5) * min(1, max(0, h) / 2)
	local baza = CF(BOHATER + V3(dx, biodro, 0)) * CFrame.Angles(0, pi / 2 + rad(34), 0)
	local tul = baza * CFrame.Angles(rad(-lean), 0, 0) * CF(0, 1 + 0.03 * od, 0)
	local c = self.cialo
	c.tulow.CFrame = tul
	c.glowa.CFrame = tul * CF(0, 1.6 + 0.02 * od, 0) * CFrame.Angles(0, 0, pi / 2)
	local function konczyna(p, skad, x, y, kat, bok)
		p.CFrame = skad * CF(x, y, 0) * CFrame.Angles(rad(kat), 0, rad(bok)) * CF(0, -0.98, 0)
	end
	konczyna(c.pr, tul, 1.48, 0.95, pr, 3 + od)
	konczyna(c.lr, tul, -1.48, 0.95, lr, -3 - od)
	konczyna(c.pn, baza, 0.5, 0, pn, 0)
	konczyna(c.ln, baza, -0.5, 0, ln, 0)
	return tul.Position, (c.pr.CFrame * CF(0, -1.1, 0)).Position
end

---------------------------------------------------------------- włócznia: położenie grotu i oś
local WL = { { 0.55, 5.2, 18.5, 44 }, { 0.98, -1.6, 7.0, 38 }, { 1.16, -1.5, 7.3, 35 }, { 1.31, -0.5, 8.6, 28 } }
local function wlocznia(t)
	local x, y, kat = klucze(WL, t, 2), klucze(WL, t, 3), klucze(WL, t, 4)
	if t > 1.31 then
		local q = min(1, (t - 1.31) / (U - 1.31)) ^ 2.7 -- spada coraz szybciej i staje w ziemi
		x, y, kat = mix(-0.5, 0, q), mix(8.6, -0.75, q), mix(28, 9, q)
		if t > U then
			local d = t - U
			kat = 9 * exp(-7 * d) * cos(26 * d)
		end
	end
	local os = V3(sin(rad(kat)), cos(rad(kat)), -0.10 * sin(rad(kat)) * 2).Unit
	return V3(x, y, 0), os
end

---------------------------------------------------------------- jedna chwila
local function rosnie(glowa) -- krycie pioruna, którego czoło biegnie od A do B
	return function(s) return 1 - gladko(glowa - 0.10, glowa + 0.02, s) end
end

function Atak:ustaw(t, kamera)
	t = t % Atak.DLUGOSC
	local kcf = kamera or CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local piers, dlon = self:_poza(t)
	local grot, os = wlocznia(t)
	local wbita = t - U
	local function przod(b, p, r, k, bliz) -- podsunięty ku kamerze, żeby podłoga go nie ucinała
		local ku = kcf.Position - p
		local d = ku.Magnitude
		b:dysk(p + ku * (bliz / d), prawo, r * (d - bliz) / d, k)
	end

	-- 1. WIR: zbiera się, kręci coraz szybciej, po uderzeniu rozwiewa się na boki
	local moc = gladko(0.02, 0.60, t) * (1 - gladko(1.75, 2.75, t))
	local obr = 1.3 * t + 1.1 * t * t * 0.5
	local skala = mix(0.45, 1, wyjscie(udzial(0, 0.75, t), 2.5)) * (1 + 0.28 * gladko(1.55, 2.75, t))
	for i, w in self.wir do
		w.m.Transparency = if moc < 0.01 then 1 else 1 - 0.98 * moc
		w.m.Size = w.baza * skala
		w.m.CFrame = CF(WIR + V3(0, w.d.wys, 0)) * CFrame.Angles(rad(-19), 0, 0) * CFrame.Angles(0, -obr * w.d.tempo - i, 0)
	end
	local pochyl = CFrame.Angles(rad(-19), 0, 0)
	for i, w in self.klebyWiru do
		local a, b, c = los(i, 11), los(i, 12), los(i, 13)
		local r = (6 + 9 * a) * skala * (1.35 - 0.35 * gladko(0, 0.8, t))
		local f = b * TAU + obr * (0.75 - 0.4 * a)
		w:dysk(WIR + pochyl * V3(cos(f) * r, 0.9 + 1.2 * c, sin(f) * r), prawo, (3.2 + 2.8 * c) * (0.6 + 0.4 * moc), 0.62 * moc)
	end
	self.okoWiru:dysk(WIR + V3(0, 0.3, 1), prawo, 3.5 + 3 * moc + 0.4 * sin(t * 9), moc * (0.55 + 0.35 * gladko(0.4, 0.9, t)))

	-- 2. PIORUNY W CHMURZE: biegną po obrzeżu wiru i schodzą w dół
	for i, p in self.pChmur do
		local a, b, c = los(i, 21), los(i, 22), los(i, 23)
		local st = 0.16 + (i - 1) * 0.115 + 0.05 * a
		local x = (t - st) / 0.42
		local g = self.pChmurG[i]
		if x <= 0 or x >= 1 then
			p:schowaj() g:schowaj()
		else
			local f = (if i % 2 == 0 then 0.25 else 2.6) + (b - 0.5) * 1.5
			local A = WIR + pochyl * V3(cos(f) * 5.5, 0, sin(f) * 5.5 + 1)
			local B = A + V3((if cos(f) > 0 then 1 else -1) * (3.5 + 4 * c), -2.5 - 4.5 * a, 2)
			local gas = 1 - gladko(0.45, 1, x)
			local pkt = zygzak(A, B, i, 0.75, t, p.n)
			p:pokaz(pkt, 0.42, function(s) return rosnie(1.2 * wyjscie(min(1, x / 0.3), 2))(s) * gas, 1 - 0.65 * s end)
			local C = pkt[8]
			local pg = zygzak(C, C + V3((c - 0.5) * 5, -1.5 - 2 * b, 0.5), i + 40, 0.4, t, g.n)
			g:pokaz(pg, 0.26, function(s) return rosnie(1.2 * wyjscie(udzial(0.12, 0.42, x), 2))(s) * gas, 1 - 0.8 * s end)
		end
	end

	-- 3. PIORUNY Z NIEBA: w chwili, gdy pojawia się włócznia
	for i, p in self.pNieba do
		local a, b, c = los(i, 31), los(i, 32), los(i, 33)
		local st = 0.70 + (i - 1) * 0.085 + 0.03 * a
		local x = (t - st) / 0.55
		local g1, g2 = self.pNiebaG[i * 2 - 1], self.pNiebaG[i * 2]
		if x <= 0 or x >= 1 then
			p:schowaj() g1:schowaj() g2:schowaj() self.stuki[i]:schowaj()
		else
			local bx = ({ -9.5, 7.2, -5.4, 4.0, -12.5, 9.6 })[i]
			local B = V3(bx + (a - 0.5), 0.05, -3 + 7 * b)
			local A = WIR + V3(bx * 0.45, -0.3, 1 + 2 * c)
			local czolo = 1.2 * udzial(0, 0.20, x) ^ 1.5
			local gas = 1 - gladko(0.42, 1, x)
			local pkt = zygzak(A, B, i + 10, 0.95, t, p.n)
			p:pokaz(pkt, 0.55, function(s) return rosnie(czolo)(s) * gas, 1 - 0.4 * s end)
			for q, g in { g1, g2 } do
				local C = pkt[7 + q * 5]
				local bok = if q == 1 then 1 else -1
				local pg = zygzak(C, C + V3(bok * (1.6 + 2.2 * los(i, 34 + q)), -2.2 - 1.8 * a, 0.6), i * 2 + q + 60, 0.42, t, g.n)
				g:pokaz(pg, 0.30, function(s) return rosnie(1.2 * wyjscie(udzial(0.14, 0.34, x), 2))(s) * gas, 1 - 0.8 * s end)
			end
			przod(self.stuki[i], B + V3(0, 0.3, 0), 0.5 + 1.5 * wyjscie(udzial(0.16, 0.6, x), 3), gladko(0.15, 0.24, x) * gas, 2)
		end
	end

	-- 4. WŁÓCZNIA
	local jest = gladko(0.56, 0.84, t) * (1 - gladko(1.98, 2.42, t))
	local kopia = CFrame.fromMatrix(grot, os:Cross(Vector3.zAxis).Unit, os)
	local rw = mix(0.80, 1.28, wyjscie(udzial(0.56, 1.05, t), 3))
	self.wl.Transparency = if jest < 0.01 then 1 else 1 - 0.98 * jest ^ 1.4
	self.wlS.Transparency = if jest < 0.01 then 1 else 1 - 0.98 * jest
	-- obraca się wokół osi, wbita staje przodem do kamery
	local obrot = CFrame.Angles(0, 4.6 * (1 - gladko(0.60, 1.46, t)), 0)
	self.wl.Size, self.wlS.Size = self.wlBaza * rw, self.wlBaza * rw
	self.wl.CFrame, self.wlS.CFrame = kopia * obrot, kopia * obrot
	local czub = max(0.2, 1 - 0.25 * max(0, wbita))
	self.wlLuna:pokaz(function(q) return grot + os * (-1.2 + 17 * q) end, function(q)
		q = math.clamp(q, 0, 1)
		return (0.2 + 7.5 * sin(pi * min(1, q * 1.25 + 0.0)) ^ 0.8) * czub, jest * gladko(0, 0.16, q) * (1 - gladko(0.55, 1, q))
	end)
	-- smuga pędu za spadającą włócznią
	local ped = gladko(1.34, 1.46, t) * (1 - gladko(1.52, 1.74, t))
	local wstecz = grot + os * 9
	self.wlOgon[1]:pokaz(wstecz, wstecz + os * (3 + 9 * ped), 1.6, 0.1, ped, 0)
	self.wlOgon[2]:pokaz(grot + os * 3, wstecz + os * (4 + 8 * ped), 4.6, 0.3, 0.6 * ped, 0)
	local ux = kopia.XVector
	local uz = kopia.ZVector
	-- złota spirala przy wyłanianiu
	local spi = gladko(0.72, 0.95, t) * (1 - gladko(1.22, 1.42, t))
	for i, w in self.spirala do
		local f0 = i / 3 * TAU + t * 7
		local dlg = 5.5 + 1.5 * los(i, 41)
		local y0 = 4.5 + 1.2 * (i - 2) + 1.5 * gladko(0.7, 1.4, t)
		w:pokaz(function(s)
			local f = f0 + s * 5.2
			local r = 1.1 + 0.9 * sin(pi * math.clamp(s, 0, 1))
			return grot + os * (y0 + s * dlg) + ux * (cos(f) * r) + uz * (sin(f) * r)
		end, function(s)
			local q = sin(pi * math.clamp(s, 0, 1)) ^ 0.8
			return 0.16 + 0.50 * q, spi * q
		end)
	end
	-- błękitne obręcze: nasuwają się na włócznię i zostają z tyłu podczas spadania
	for i, w in self.obrecze do
		local a = los(i, 42)
		local we = gladko(1.02 + 0.07 * i, 1.24 + 0.07 * i, t)
		local wy = 1 - gladko(1.47 + 0.05 * i, 1.72 + 0.05 * i, t)
		local y = 3.2 + 2.0 * i + 3.2 * gladko(1.34, 1.62, t) * (0.6 + 0.2 * i)
		local r = (1.5 + 0.42 * i) * (0.35 + 0.65 * sprezyscie(we)) * (1 + 0.5 * (1 - wy))
		local p0 = grot + os * y
		local pu = (ux + os * (0.28 * sin(t * 6 + i * 2))).Unit
		local pv = (uz + os * (0.28 * cos(t * 6 + i * 2))).Unit
		w:pokaz(function(s)
			local f = s * TAU + t * 5 * (if i % 2 == 0 then 1 else -1)
			return p0 + pu * (cos(f) * r) + pv * (sin(f) * r)
		end, function(s)
			return 0.30 + 0.12 * sin(s * TAU + a * 6), we * wy
		end)
	end
	-- wyładowania na włóczni
	for i, p in self.pWloczni do
		local a, b = los(i, 45), los(i, 46)
		local x = (t - (0.82 + 0.17 * (i - 1))) / 0.42
		if x <= 0 or x >= 1 then
			p:schowaj()
		else
			local A = grot + os * (2.5 + 5 * a)
			local B = A + V3((if i % 2 == 0 then 1 else -1) * (3 + 2.5 * b), -1.2 - 2.4 * a, 1)
			p:pokaz(zygzak(A, B, i + 80, 0.5, t, p.n), 0.30, function(s) return rosnie(1.2 * wyjscie(min(1, x / 0.35), 2))(s) * (1 - gladko(0.4, 1, x)), 1 - 0.7 * s end)
		end
	end

	-- 5. UDERZENIE: słup, korona, błysk, wielkie pioruny
	local ud = udzial(U, U + 0.9, t)
	local kSl = gladko(U - 0.02, U + 0.05, t) * (1 - gladko(U + 0.16, U + 0.85, t))
	local gora = V3(0, 24, 0)
	self.slup[1]:pokaz(V3(0, -0.5, -0.6), gora, 9.5 * (0.35 + 0.65 * kSl), 5.0, 0.55 * kSl, 0.2 * kSl)
	self.slup[2]:pokaz(V3(0, -0.5, -0.4), gora, 5.2 * kSl, 3.4 * kSl, 0.8 * kSl, 0.4 * kSl)
	self.slup[3]:pokaz(V3(0, -0.5, -0.2), gora, 2.2 * kSl, 1.6 * kSl, kSl, 0.7 * kSl)
	local kx = udzial(U, U + 0.62, t)
	if kx <= 0 or kx >= 1 then
		self.korona.Transparency = 1
	else
		local r = 0.25 + 1.05 * wyjscie(kx, 4)
		self.korona.Transparency = mix(0.02, 1, gladko(0.30, 1, kx))
		self.korona.Size = self.koronaBaza * V3(r, max(0.02, (0.4 + 0.9 * sprezyscie(min(1, kx / 0.35))) * (1 - 0.55 * gladko(0.4, 1, kx))), r)
		self.korona.CFrame = CF(0, 0.02, 0) * CFrame.Angles(0, 0.35 * wyjscie(kx, 3), 0)
	end
	local B = self.blaski
	local wyb = if t < U then gladko(U - 0.05, U, t) else exp(-(t - U) * 8)
	local wol = if t < U then gladko(U - 0.08, U, t) else exp(-(t - U) * 2.6) * (1 - gladko(2.6, 3.4, t))
	przod(B[1], V3(0, 0.9, 0), 3 + 6.5 * wyb, wyb, 10)
	przod(B[2], V3(0, 1.2, 0), 6 + 9 * wyjscie(ud, 3), 0.55 * wol, 12)
	przod(B[3], V3(0, 2.5, 0), 11 + 6 * ud, 0.28 * wol, 13)
	local ladunek = gladko(0.10, 0.50, t) * (1 - gladko(1.42, 1.75, t))
	przod(B[4], piers, 3.0 + 1.4 * ladunek + 0.2 * sin(t * 13), 0.42 * ladunek, 2)
	przod(B[5], dlon, 0.5 + 1.2 * ladunek, 0.9 * ladunek, 2)
	for i, p in self.pTraf do
		local a, b = los(i, 51), los(i, 52)
		local x = (t - U - 0.018 * (i - 1)) / (0.50 + 0.16 * a)
		local gal = { self.pTrafG[i], if i <= 4 then self.pTrafG[6 + i] else nil }
		if x <= 0 or x >= 1 then
			p:schowaj()
			for _, g in gal do g:schowaj() end
		else
			local B2 = ({ V3(-25, 13, 0), V3(25, 12, -1), V3(-23, 3.0, 7), V3(23, 2.6, 8), V3(-5, 17, -3), V3(6, 17, -3) })[i]
			local gas = 1 - gladko(0.35, 1, x)
			local pkt = zygzak(V3(0, 0.6, 0), B2, i + 100, if i <= 4 then 1.5 else 1.0, t, p.n)
			p:pokaz(pkt, if i <= 4 then 0.95 else 0.55, function(s) return rosnie(1.2 * wyjscie(min(1, x / 0.16), 2))(s) * gas, 1 - 0.35 * s end)
			for q, g in gal do
				local C = pkt[6 + q * 5]
				local pg = zygzak(C, C + V3(B2.X * 0.13 * (1 + b), (if q == 1 then 3.2 else -2.6) * (0.6 + a), 0.5), i + q * 20 + 120, 0.5, t, g.n)
				g:pokaz(pg, 0.42, function(s) return rosnie(1.2 * wyjscie(udzial(0.1, 0.28, x), 2))(s) * gas, 1 - 0.8 * s end)
			end
		end
	end

	-- 6. PĘKNIĘCIA: biegną od środka, żarzą się i stygną
	local zas = 12.5 * wyjscie(udzial(U, U + 0.42, t), 3)
	local kZar = (1 - gladko(2.2, 3.35, t)) * (0.85 + 0.15 * sin(t * 7))
	local kCien = 1 - gladko(3.05, 3.75, t)
	for i, p in self.pekC do
		local z, pkt = self.pekZ[i], self.pekPkt[i]
		if t < U or t > 3.75 then
			p:schowaj() z:schowaj()
		else
			local wys1, wys2 = {}, {}
			for j = 0, p.n do wys1[j], wys2[j] = pkt[j] + V3(0, 0.05, 0), pkt[j] + V3(0, 0.10, 0) end
			local function widac(s)
				local r = pkt[math.floor(s * p.n + 0.5)].Magnitude
				return 1 - gladko(zas - 1.2, zas, r)
			end
			p:pokaz(wys1, if i <= 11 then 0.46 else 0.32, function(s) return widac(s) * kCien, 1 - 0.75 * s end)
			if kZar > 0.01 then
				z:pokaz(wys2, if i <= 11 then 1.35 else 0.95, function(s) return widac(s) * kZar * (1 - 0.35 * s), (1 - 0.75 * s) end)
			else
				z:schowaj()
			end
		end
	end

	for i, w in self.pekLuna do
		local pkt = self.pekPkt[i]
		local kon = pkt[#pkt]
		local zasieg = min(1, zas / kon.Magnitude)
		local k = if t < U then 0 else 0.5 * kZar
		w:pokaz(V3(0, 0.15, 0), kon * zasieg + V3(0, 0.15, 0), 1.5, 0.5, k, 0.15 * k)
	end

	-- 7. KRĘGI BŁYSKAWIC: cztery fale, każda szybko rusza i długo hamuje
	for i, p in self.pKregi do
		local st = U + 0.04 + 0.15 * (i - 1)
		local x = udzial(st, st + 1.05, t)
		local w = self.kregi[i]
		if x <= 0 or x >= 1 then
			p:schowaj() w:schowaj()
		else
			local r = 0.6 + (13.2 - 2.4 * (i - 1)) * wyjscie(x, 3)
			local k = min(1, x * 14) * (1 - gladko(0.42, 1, x))
			local n = p.n
			local pkt = {}
			for j = 0, n do
				local q = j % n
				local f = q / n * TAU + 0.25 * i
				local a = los(q, i + 7.3)
				local z = 1.25 * L.szumPioruna(q, i + 7, n) + 0.3 * sin(t * 8 + a * TAU)
				local rr = r + z * 0.036 * (r + 3)
				pkt[j] = V3(cos(f) * rr, 0.25 + 0.35 * a + 0.18 * sin(t * 9 + a * 20), sin(f) * rr)
			end
			p:pokaz(pkt, mix(0.62, 0.28, x), function(s) return k, 0.75 + 0.4 * sin(s * TAU * 3 + t * 6) end)
			w:pokaz(function(s)
				return V3(cos(s * TAU) * r, 0.07 + 0.01 * i, sin(s * TAU) * r)
			end, function() return 2.6 * (1 - 0.5 * x), 0.85 * k end)
		end
	end
	do -- jedna gładka fala na czele
		local x = udzial(U, U + 0.75, t)
		if x <= 0 or x >= 1 then
			self.kregi[5]:schowaj()
		else
			local r = 0.5 + 16 * wyjscie(x, 4)
			self.kregi[5]:pokaz(function(s) return V3(cos(s * TAU) * r, 0.12, sin(s * TAU) * r) end, function() return mix(1.6, 0.4, x), min(1, x * 16) * (1 - x ^ 1.6) end)
		end
	end
	for i, p in self.pZiemi do
		local a, b = los(i, 61), los(i, 62)
		local x = (t - U - 0.14 - 0.42 * a) / 0.55
		if x <= 0 or x >= 1 then
			p:schowaj()
		else
			local f = (i + 0.5 * b) / 9 * TAU
			local r0, r1 = 1.5 + 2 * x * 2, 6 + 6 * b + 2 * x
			local pkt = zygzak(V3(cos(f) * r0, 0.25, sin(f) * r0), V3(cos(f + 0.3) * r1, 0.25, sin(f + 0.3) * r1), i + 160, 0.6, t, p.n)
			for j = 0, p.n do pkt[j] = V3(pkt[j].X, max(0.12, pkt[j].Y), pkt[j].Z) end
			p:pokaz(pkt, 0.42, function(s) return rosnie(1.2 * wyjscie(min(1, x / 0.3), 2))(s) * (1 - gladko(0.4, 1, x)), 1 - 0.6 * s end)
		end
	end

	-- 8. DOGASANIE: warkocz światła w miejscu włóczni, pełzające wyładowania
	local wa = gladko(1.95, 2.35, t) * (1 - gladko(2.75, 3.55, t))
	for i, w in self.warkocz do
		local f0 = i / 4 * TAU + t * 3.4
		local wys = 12.5 - 1.6 * (i % 2) - 2.5 * gladko(2.7, 3.55, t)
		w:pokaz(function(s)
			local f = f0 + s * (3.6 + 0.5 * i)
			local r = (0.30 + 1.0 * max(0, s) ^ 0.7) * (0.8 + 0.25 * sin(t * 3 + i + s * 5))
			return V3(cos(f) * r, 0.1 + s * wys, sin(f) * r)
		end, function(s)
			local q = math.clamp(s, 0, 1)
			return 0.24 + 0.42 * (1 - q), wa * (1 - gladko(0.35, 1, q)) * gladko(-0.05, 0.08, q)
		end)
	end
	if wa > 0.01 and kSl < 0.01 then
		self.slup[1]:pokaz(V3(0, 0, -0.5), V3(0, 11, -0.5), 4.4, 2.0, 0.5 * wa, 0)
		self.slup[2]:pokaz(V3(0, 0, -0.3), V3(0, 7, -0.3), 2.2, 0.8, 0.55 * wa, 0)
	end
	for i, p in self.pResztki do
		local a, b, c, d = los(i, 71), los(i, 72), los(i, 73), los(i, 74)
		local x = (t - 1.95 - 1.25 * (i - 1) / 26 - 0.06 * a) / (0.34 + 0.16 * d)
		if x <= 0 or x >= 1 then
			p:schowaj()
		else
			local f, r = b * TAU, 2.5 + 8.5 * c
			local A = V3(cos(f) * r, 0.12, sin(f) * r * 0.75)
			local kier = f + (a - 0.5) * 2.4
			local len = 2.6 + 3.0 * d
			local pkt = zygzak(A, A + V3(cos(kier) * len, 0, sin(kier) * len), i + 200, 0.34, t, p.n)
			for j = 0, p.n do -- łuk nad ziemią, przesuwa się po niej
				local s = j / p.n
				pkt[j] = V3(pkt[j].X + cos(kier) * 0.9 * x, 0.12 + sin(pi * s) * (0.3 + 0.45 * a), pkt[j].Z + sin(kier) * 0.9 * x)
			end
			local k = sin(pi * x) ^ 0.7
			p:pokaz(pkt, 0.34, function(s) return k, sin(pi * math.clamp(s, 0.02, 0.98)) ^ 0.7 end)
		end
	end

	-- 9. AURA MANEKINA
	for i, p in self.pAury do
		local a, b, c = los(i, 81), los(i, 82), los(i, 83)
		local x = ((t - 0.18 - 0.09 * i) / 0.40)
		local nr = math.floor(x)
		local y = x - nr
		if x <= 0 or nr > 2 or t > 1.62 then
			p:schowaj()
		else
			local a2, b2 = los(i + nr * 7, 84), los(i + nr * 7, 85)
			local A = piers + V3((a2 - 0.5) * 3.0, -2.4 + 1.8 * b, 0.9)
			local B2 = piers + V3((b2 - 0.5) * 4.2, 1.0 + 2.2 * c, 0.9)
			p:pokaz(zygzak(A, B2, i + nr * 9 + 230, 0.45, t, p.n), 0.24, function(s) return sin(pi * y) ^ 0.8 * sin(pi * math.clamp(s, 0.05, 0.95)) ^ 0.4, 1 end)
		end
	end

	-- 10. SKAŁY: szybki wyrzut, opad, kilka płyt wypiętrza się i zapada
	for i, m in self.skaly do
		local a, b, c, d = los(i, 91), los(i, 92), los(i, 93), los(i, 94)
		local q = t - U - 0.01
		local sk = if q <= 0 then 0 else min(1, q * 18) * (1 - gladko(0.95 + 0.35 * a, 1.35 + 0.4 * a, q))
		if sk < 0.01 then
			m.Transparency = 1
		else
			local f = i / 26 * TAU + a
			local vy, g, y, cz = 9 + 13 * b, 24, 0.3, q
			for _ = 1, 3 do
				local lot = (vy + sqrt(vy * vy + 2 * g * (y - 0.2))) / g
				if cz <= lot then break end
				cz -= lot
				vy, y = (g * lot - vy) * 0.32, 0.2
			end
			local dal = 1.2 + (4 + 8.5 * c) * (1 - exp(-2.2 * q))
			local roz = (0.30 + 0.75 * d * d) * sk
			local ob = 1 - exp(-1.6 * q)
			m.Transparency = 0
			m.Size = V3(1, 0.8, 1.25) * roz
			m.CFrame = CF(cos(f) * dal, y + vy * cz - g / 2 * cz * cz, sin(f) * dal * 0.8) * CFrame.Angles(a * 6 + 11 * ob, b * 6 + 7 * ob, c * 6)
		end
	end
	for i, m in self.plyty do
		local a, b = los(i, 95), los(i, 96)
		local x = sprezyscie(udzial(U + 0.01 * i, U + 0.22 + 0.01 * i, t)) * (1 - gladko(2.75 + 0.3 * a, 3.35 + 0.3 * a, t))
		if x < 0.01 then
			m.Transparency = 1
		else
			local f = (i + 0.6 * (a - 0.5)) / 11 * TAU + 0.25
			local r = 2.9 + 1.3 * b
			m.Transparency = 0
			m.Size = V3(1.4 + 0.9 * a, 1.5 + 1.1 * b, 1.2 + 0.7 * a)
			m.CFrame = CF(cos(f) * r, mix(-1.4, 0.18, x), sin(f) * r) * CFrame.Angles(0, -f - pi / 2, 0) * CFrame.Angles(rad(28 + 18 * a), 0, rad(16 * (b - 0.5)))
		end
	end

	-- 11. ISKRY: smuga od miejsca teraz do miejsca przed chwilą
	local function iskra(i, tt)
		local a, b, c, d = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
		if i <= 28 then -- wsysane do wiru i włóczni
			local x = (tt - 0.35 - 0.75 * a) / (0.35 + 0.2 * b)
			if x <= 0 or x >= 1 then return nil end
			local f = c * TAU + 2.6 * x * x
			local r = (9 + 5 * d) * (1 - x ^ 1.7)
			local cel = V3(mix(4, -0.5, gladko(0.6, 1, tt)), 13, 0)
			return cel + V3(cos(f) * r, (d - 0.7) * 8 * (1 - x), sin(f) * r * 0.6), sin(pi * x), 0.15
		end
		local st = U + 0.05 * a
		local zyc = 0.5 + 0.7 * b
		local x = (tt - st) / zyc
		if x <= 0 or x >= 1 then return nil end
		local f, unies = c * TAU, 0.15 + 1.25 * d
		local v = 9 + 11 * los(i, 105)
		local e = 1 - exp(-3.8 * x)
		return V3(cos(f) * cos(unies) * v * e, max(0.1, 0.4 + sin(unies) * v * e * 0.95 - 7 * x * x * zyc), sin(f) * cos(unies) * v * e * 0.8), (1 - x) ^ 1.2 * min(1, x * 14), 0.2
	end
	for i, w in self.iskry do
		local p, k, sz = iskra(i, t)
		local q = if p then iskra(i, t - 0.032) else nil
		if p and q then w:pokaz(p, q, sz * (0.7 + 0.8 * los(i, 106)), 0.02, k, 0) else w:schowaj() end
	end
	-- żar unosi się po uderzeniu i gaśnie
	for i, w in self.zarzyce do
		local a, b, c, d = los(i, 111), los(i, 112), los(i, 113), los(i, 114)
		local x = (t - 1.75 - 1.05 * a) / (0.85 + 0.35 * b)
		if x <= 0 or x >= 1 then
			w:schowaj()
		else
			local f, r = c * TAU, 0.5 + 6.5 * d * d
			w:dysk(V3(cos(f) * r + 0.6 * sin(t * 2.6 + i), 0.2 + (4 + 4 * b) * (1 - (1 - x) ^ 1.6), sin(f) * r), prawo, 0.30 + 0.24 * a, sin(pi * x) ^ 0.8)
		end
	end
	-- mgła przy ziemi: rozpychana falą, wraca i osiada; żyje przez całą pętlę
	local pcha = wyjscie(udzial(U, U + 0.8, t), 3) * (1 - gladko(2.4, 3.7, t))
	for i, w in self.mgla do
		local a, b, c = los(i, 121), los(i, 122), los(i, 123)
		local f = i / 22 * TAU + 0.35 * sin(TAU * t / Atak.DLUGOSC + a * 6)
		local r = 9 + 5 * b + 3.5 * pcha
		w:dysk(V3(cos(f) * r * 1.25, 0.9 + 0.7 * c + 0.3 * sin(TAU * t / Atak.DLUGOSC * 2 + b * 6), sin(f) * r * 0.7 - 1), prawo,
			3.2 + 1.8 * c + 1.2 * pcha, 0.16 + 0.13 * pcha + 0.05 * sin(TAU * t / Atak.DLUGOSC + c * 6))
	end

	-- 12. ŚWIATŁO I BLOOM
	local S = self.swiatla
	S[1].a.CFrame, S[1].l.Range, S[1].l.Brightness = CF(0, 6, 7), 40, 1.5 * wol
	S[2].a.CFrame, S[2].l.Range, S[2].l.Brightness = CF(0, 12, 2), 34, 0.75 * moc
	S[3].a.CFrame, S[3].l.Range, S[3].l.Brightness = CF(piers + V3(-1.5, 1.5, 3)), 14, 0.3 * ladunek
	local en = max(0.35 * moc, 0.55 * jest * gladko(1.2, 1.5, t), wol)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.20 + 0.32 * en, 24 + 12 * en, 1.5
end

function Atak:pylDo(t0, t1, tempo)
	local D = Atak.DLUGOSC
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
	local grot, os = wlocznia(math.clamp(t1, 0.6, U))
	self.pyl.Slad.a.CFrame = CF(grot + os * 4)
	self.pyl.Wybuch.a.CFrame = CF(0, 0.6, 0)
	leci("Slad", 0.75, U, 70)
	leci("Wybuch", U, U + 0.06, 900)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
