--!native
--!optimize 2
-- WSTAWKA z nazwą ataku (prośba Pawła z 24.12.2026): leci równolegle z zamachem i nie wydłuża animacji.
-- Skośna plansza wsuwa się z prawej (po lewej dalej widać zawodnika i pryzmat): zbliżenie na twarz, oczy się otwierają,
-- wbijają się cztery znaki, czytanie i nazwa, a w chwili kopnięcia plansza pęka i odsłania bramkę.
-- Wszystko stoi w układzie kamery: x i y w połowach wysokości kadru, d = odległość od kamery. Kamera się nie rusza.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local Postac = require(script.Parent.Postac)
local Napisy = require(script.Parent.Napisy)
local gladko, udzial, wyjscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.mix, L.los, L.klucze
local Smuga, E = L.Smuga, S.E
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, exp, pi, rad, max, min = math.sin, math.cos, math.exp, math.pi, math.rad, math.max, math.min
local TAU = 2 * pi
local W = {}
W.__index = W
W.PEKA = 2.25 -- plansza pęka; atak ustawia tę chwilę na kopnięcie
local PEKA = W.PEKA
-- lewy brzeg planszy: punkt na wysokości środka kadru i kierunek w górę; całość leży na prawo od niego
local BRZEG, WZDLUZ = -0.10, V3(0.265, 0.964, 0).Unit
local KAT = math.atan2(WZDLUZ.Y, WZDLUZ.X)
local SZER = 2.9
local DN = 1.3 -- odległość napisów
local BIEL, LOD, CYJAN, BLEKIT, LAW, FIOLET, GRANAT = RGB(250, 253, 255), RGB(206, 244, 255), RGB(84, 214, 255), RGB(52, 118, 255), RGB(192, 178, 255), RGB(134, 92, 250), RGB(8, 14, 44)
local NAZWA_H = 0.150

-- barwa zasłony: jasna przy piłce (przy brzegu planszy), dalej w błękit; ta sama dla zasłony i jej kawałków
local function barwa(q) return if q < 0.5 then LOD:Lerp(RGB(168, 234, 255), q / 0.5) elseif q < 1.3 then RGB(168, 234, 255):Lerp(CYJAN, (q - 0.5) / 0.8) else CYJAN:Lerp(RGB(96, 130, 255), min(1, (q - 1.3) / 1.2)) end

local function siatka(r, f)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	f(em)
	local m = L.czesc(em, Enum.Material.Neon, 0.02)
	m.DoubleSided = true
	return m
end
local function troj(em, a, b, c, ka, kb, kc)
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc })
end
local function czworo(em, a, b, c, d, ka, kb, kc, kd)
	troj(em, a, b, c, ka, kb, kc)
	troj(em, a, c, d, ka, kc, kd)
end

-- Układ planszy: x biegnie wzdłuż brzegu (w górę), −y to odległość od brzegu w głąb. Linie pędu lecą wzdłuż brzegu, więc nigdy go nie przecinają.
local function plansza()
	return siatka(3.2, function(em)
		local pasy = { { 0, RGB(84, 170, 255) }, { 0.10, RGB(30, 70, 190) }, { 0.55, RGB(12, 24, 84) }, { 1.3, RGB(9, 16, 58) }, { 2.0, RGB(20, 34, 116) }, { SZER, RGB(84, 90, 230) } }
		for i = 1, #pasy - 1 do
			local a, b = pasy[i], pasy[i + 1]
			local ka, kb = em:AddColor(E(a[2]), 1), em:AddColor(E(b[2]), 1)
			czworo(em, V3(-2, -a[1], 0), V3(2, -a[1], 0), V3(2, -b[1], 0), V3(-2, -b[1], 0), ka, ka, kb, kb)
		end
	end)
end
local OKRES = 4
local function pedy(n, ziarno, grub, krycie) -- linie pędu; wzór powtarza się co OKRES, więc przesuwa się bez końca
	return siatka(6.6, function(em)
		for i = 1, n do
			local a, b, c, d = los(i, ziarno), los(i, ziarno + 1), los(i, ziarno + 2), los(i, ziarno + 3)
			local h, dl = grub * (0.35 + c * c), 0.7 + 1.6 * d
			local y = -(0.06 + b * (SZER - 0.2))
			local kr = krycie * (0.4 + 0.6 * a)
			local kol = ({ CYJAN, LOD, BLEKIT, LAW })[i % 4 + 1]
			local z, k = em:AddColor(E(kol), 0), em:AddColor(E(kol), kr)
			for p = -1, 1 do
				local x = (a + p - 0.5) * OKRES
				local gl, og = V3(x + dl * 0.3, y, 0), V3(x - dl, y, 0)
				troj(em, gl, V3(x, y - h, 0), V3(x, y + h, 0), z, k, k)
				troj(em, V3(x, y - h, 0), og, V3(x, y + h, 0), k, z, k)
			end
		end
	end)
end

function W.nowa(dom)
	local s = setmetatable({}, W)
	local g = Instance.new("Folder")
	g.Name = "Wstawka"
	s.g, s.dom = g, dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "KotwicaWstawki", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, g
	local function daj(m, nazwa)
		m.Name, m.Parent = nazwa, g
		return { m = m, b = m.Size }
	end
	s.plansza = daj(plansza(), "Plansza")
	s.ped = { daj(pedy(80, 11, 0.012, 0.50), "Ped1"), daj(pedy(34, 23, 0.028, 0.55), "Ped2") }
	s.kreg = { daj(S.wzor(), "WzorGlowy"), daj(S.pierscien(3), "KregGlowy"), daj(S.pierscien(2), "KregGlowy2") }
	local kolec = S.kolec()
	s.postac = Postac.nowy(g, kolec, Vector3.zero, Vector3.xAxis, Vector3.zAxis, true)
	kolec:Destroy()

	-- napisy: lico, jasna obwódka, ciemna obwódka
	local function napis(id)
		local d = Napisy[id]
		local w = { szer = d.szer, cz = {} }
		for i, war in d.warstwy do
			local m = siatka(d.szer / 2 + 0.3, function(em)
				local v, k = {}, {}
				for j = 1, #war[1], 2 do
					local x, y = war[1][j] / 1000, war[1][j + 1] / 1000
					local q = (j + 1) / 2
					v[q] = em:AddVertex(V3(x, y, 0))
					local c = if i == 1 then BIEL:Lerp(RGB(176, 232, 255), gladko(0.15, -0.45, y)) elseif i == 2 then CYJAN:Lerp(FIOLET, gladko(0.35, -0.45, y)) else GRANAT
					k[q] = em:AddColor(E(c), 1)
				end
				for j = 1, #war[2], 3 do
					local a, b, c = war[2][j], war[2][j + 1], war[2][j + 2]
					em:SetFaceColors(em:AddTriangle(v[a], v[b], v[c]), { k[a], k[b], k[c] })
				end
			end)
			if i == 1 then m.Color = RGB(196, 204, 214) elseif i == 2 then m.Color = RGB(206, 206, 214) end -- w Play bloom rozmywa czystą biel i zjada obwódkę
			w.cz[i] = daj(m, id .. "_" .. i)
		end
		return w
	end
	s.znaki = { napis("K1"), napis("K2"), napis("K3"), napis("K4") }
	s.kana, s.n1, s.n2 = napis("KANA"), napis("NAZWA1"), napis("NAZWA2")

	local wz = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	s.odpr, s.plyna = {}, {}
	for i = 1, 40 do s.odpr[i] = daj(wz[i % 3 + 1]:Clone(), "Odprysk" .. i) end
	for i = 1, 16 do s.plyna[i] = daj(wz[i % 3 + 1]:Clone(), "Plynacy" .. i) end
	for _, w in wz do w:Destroy() end

	s.ciecie = { Smuga.nowa(o, CYJAN, BLEKIT, 0, false, 1.4), Smuga.nowa(o, BIEL, LOD, 0.1, false, 1.6) }
	s.brzeg = { Smuga.nowa(o, CYJAN, LAW, 0, false, 1.4), Smuga.nowa(o, LAW, CYJAN, 0, false, 1.4) }
	s.blysk = {}
	for i = 1, 4 do s.blysk[i] = Smuga.nowa(o, CYJAN, CYJAN, 0, true, 1.2) end
	s.oczy = { Smuga.nowa(o, CYJAN, CYJAN, 0.1, true, 1.2), Smuga.nowa(o, CYJAN, CYJAN, 0.1, true, 1.2), Smuga.nowa(o, CYJAN, CYJAN, 0.1, false, 1.4), Smuga.nowa(o, CYJAN, CYJAN, 0.1, false, 1.4), Smuga.nowa(o, BIEL, LOD, 0.12, false, 1.5), Smuga.nowa(o, BIEL, LOD, 0.12, false, 1.5) }
	s.podkr = { Smuga.nowa(o, CYJAN, FIOLET, 0, false, 1.3), Smuga.nowa(o, BIEL, CYJAN, 0.05, false, 1.5) }
	s.lsni = Smuga.nowa(o, LOD, LOD, 0.1, false, 1)
	s.lampa = L.zaczep(o)
	s.sw = Instance.new("PointLight")
	s.sw.Color, s.sw.Shadows, s.sw.Range, s.sw.Brightness, s.sw.Parent = RGB(120, 200, 255), false, 7, 0, s.lampa

	-- zasłona: światło zalewa planszę od strony piłki, a potem te same barwy pękają w 50 kawałkach
	local z = Instance.new("Folder")
	z.Name = "Zaslona"
	s.z = z
	local function dajZ(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 0, z
		return { m = m, b = m.Size }
	end
	s.zasl = dajZ(siatka(3.2, function(em)
		local Q = { 0, 0.5, 1.3, 2.1, SZER }
		for q = 1, 4 do
			local a, b = em:AddColor(E(barwa(Q[q])), 1), em:AddColor(E(barwa(Q[q + 1])), 1)
			czworo(em, V3(-2, -Q[q], 0), V3(2, -Q[q], 0), V3(2, -Q[q + 1], 0), V3(-2, -Q[q + 1], 0), a, a, b, b)
		end
	end), "Zaslona")
	s.kaw = {}
	local NX, NY = 5, 5
	local function wezel(i, j) -- i wzdłuż brzegu, j w głąb
		local x, y = (i / NX - 0.5) * 3.2, -j / NY * SZER
		if i > 0 and i < NX then x += (los(i * 9 + j, 201) - 0.5) * 0.4 end
		if j > 0 and j < NY then y += (los(i * 9 + j, 202) - 0.5) * 0.34 end
		return V3(x, y, 0)
	end
	for i = 0, NX - 1 do
		for j = 0, NY - 1 do
			local a, b, c, d = wezel(i, j), wezel(i + 1, j), wezel(i + 1, j + 1), wezel(i, j + 1)
			for _, t in if (i + j) % 2 == 0 then { { a, b, c }, { a, c, d } } else { { a, b, d }, { b, c, d } } do
				local sr = (t[1] + t[2] + t[3]) / 3
				local nr = #s.kaw + 1
				local ton = 0.88 + 0.12 * los(nr, 203)
				local m = siatka(1, function(em)
					local bi = em:AddColor(E(BIEL), 1)
					local w, k = {}, {}
					for q = 1, 3 do
						w[q] = (t[q] - sr) * 0.93
						local kol = barwa(-t[q].Y)
						k[q] = em:AddColor(E(Color3.new(kol.R * ton, kol.G * ton, kol.B)), 1)
					end
					troj(em, w[1], w[2], w[3], k[1], k[2], k[3])
					for q = 1, 3 do
						local q2 = q % 3 + 1
						czworo(em, t[q] - sr, t[q2] - sr, w[q2], w[q], bi, bi, bi, bi)
					end
				end)
				s.kaw[nr] = { x = dajZ(m, "Kawalek" .. nr), sr = sr }
			end
		end
	end
	return s
end

-- klucze: czas, x głowy, y głowy, odległość, obrót twarzy, pochylenie głowy, przechył
local GLOWA = {
	{ 0.08, 2.9, 0.33, 4.4, -36, -16, 6 }, { 0.40, 0.10, 0.34, 3.85, -26, -15, 4 }, { 0.62, 0.03, 0.35, 3.60, -22, -13, 3 }, { 0.78, 0, 0.37, 3.50, -19, 0, 2 },
	{ 1.95, -0.02, 0.38, 3.34, -15, 1, -1 }, { 2.25, -0.03, 0.38, 3.22, -14, 1, -2 },
}

function W:ustaw(w, C, tg)
	local plansza = w > 0.0 and w < PEKA
	self.g.Parent = if plansza then self.dom else nil
	local zasl = w > PEKA - 0.18 and w < PEKA + 0.75
	self.z.Parent = if zasl then self.dom else nil
	if zasl then self:zaslona(w, C, tg) end
	if not plansza then return end

	-- układ dopasowuje się do proporcji ekranu: na szerokim napisy są większe i siedzą bliżej prawego brzegu
	local ekran = workspace.CurrentCamera.ViewportSize
	local asp = math.clamp(ekran.X / max(1, ekran.Y), 1.5, 2.3)
	local srodek = (BRZEG + asp) / 2 -- środek planszy
	local kn = (asp - BRZEG - 0.12) / 1.90 -- napisy na całą jej szerokość

	-- drżenie od uderzeń znaków
	local dx, dy = 0, 0
	for i = 1, 4 do
		local e = w - self.uderz(i)
		if e > 0 then
			dx += 0.020 * exp(-13 * e) * sin(47 * e + i)
			dy -= 0.034 * exp(-13 * e) * sin(52 * e)
		end
	end
	local function P(x, y, d) return V3((x + dx) * tg * d, (y + dy) * tg * d, -d) end
	local function M(x, y, d) return C * P(x, y, d) end
	local prawo = C.RightVector

	-- 1. PLANSZA wsuwa się z prawej, jej brzeg to smuga światła
	local otw = wyjscie(udzial(0.0, 0.30, w), 4)
	local zj = (1 - otw) * (asp + 0.7 - BRZEG)
	local function PL(d) return C * CF(P(BRZEG + zj, 0, d)) * CFrame.Angles(0, 0, KAT) end -- układ planszy na głębokości d
	local D0 = 9
	self.plansza.m.Size = V3(self.plansza.b.X * tg * D0, self.plansza.b.Y * tg * D0, 0.01)
	self.plansza.m.Transparency = 0
	self.plansza.m.CFrame = PL(D0)
	for i, b in self.ciecie do
		local cf, e = PL(8.2), tg * 8.2
		local sz = (if i == 1 then 0.16 + 0.30 * (1 - otw) else 0.035 + 0.05 * (1 - otw)) * e
		b:pokaz((cf * CF(-1.8 * e, 0, 0)).Position, (cf * CF(1.8 * e, 0, 0)).Position, sz, sz, if i == 1 then 0.75 else 1, if i == 1 then 0.75 else 1)
	end
	for i, b in self.brzeg do -- dwie cieńsze linie za brzegiem
		local cf, e = PL(8.3), tg * 8.3
		b:pokaz((cf * CF(-1.8 * e, -(0.03 + 0.045 * i) * e, 0)).Position, (cf * CF(1.8 * e, -(0.03 + 0.045 * i) * e, 0)).Position, 0.03 * e, 0.03 * e, 0.6, 0.6)
	end
	local peln = gladko(0.12, 0.34, w)
	for i, l in self.ped do
		local d = 8.8 - 0.3 * i
		l.m.Transparency = 1 - 0.98 * peln
		l.m.Size = V3(l.b.X * tg * d, l.b.Y * tg * d, 0.01)
		l.m.CFrame = PL(d) * CF((((w * (if i == 1 then 9 else 15)) % OKRES) - OKRES / 2) * tg * d, 0, 0)
	end

	-- 2. TWARZ
	local g = {}
	for i = 2, 7 do g[i] = klucze(GLOWA, w, i) end
	g[2] += srodek + 0.15
	local otwarte = gladko(0.62, 0.73, w)
	local gl = C * CF(P(g[2], g[3], g[4])) * CFrame.Angles(0, pi + rad(g[5]), 0) * CFrame.Angles(rad(g[6]), 0, rad(g[7] + 0.8 * sin(w * 2.2)))
	self.postac:portret(gl, w, otwarte)
	for i, k in self.kreg do
		local d = 8 - 0.1 * i
		local m = wyjscie(udzial(0.20 + 0.06 * i, 0.70 + 0.06 * i, w), 3)
		k.m.Transparency = 1 - 0.98 * m * ({ 0.34, 0.75, 0.5 })[i]
		k.m.Size = k.b * (({ 0.92, 0.76, 1.04 })[i] * mix(0.55, 1, m) * tg * d)
		k.m.CFrame = C * CF(P(g[2] + 0.04, g[3] + 0.06, d)) * CFrame.Angles(pi / 2, 0, 0) * CFrame.Angles(0, ({ 0.35, -0.6, 0.45 })[i] * w + i, 0)
	end
	local eb = w - 0.66 -- błysk otwartych oczu
	local kb = if eb < 0 then gladko(-0.05, 0, eb) else 0.25 * (1 - gladko(1.3, 1.5, eb)) + 0.75 * exp(-5 * eb)
	for i, x in { -0.27, 0.27 } do
		local q = gl * V3(x, -0.03, -0.74)
		self.oczy[i]:dysk(q, prawo, 0.20 + 0.26 * kb, 0.55 * kb)
	end
	do
		local q = gl * V3(0, -0.03, -0.80)
		local dl = 1.25 * wyjscie(udzial(-0.03, 0.22, eb), 3)
		local k = if eb < -0.03 then 0 else (1 - gladko(0.12, 0.5, eb))
		for i = 3, 6 do -- pozioma smuga przez oczy: od środka w obie strony, ku końcom gaśnie
			local sz = (if i <= 4 then 0.32 else 0.08) * k
			self.oczy[i]:pokaz(q, q + prawo * (if i % 2 == 0 then dl else -dl), sz, sz * 0.15, k, 0)
		end
	end
	self.lampa.CFrame = CF(M(srodek - 0.8, 0.5, 1.6))
	self.sw.Brightness = 0.35 * peln + 0.9 * kb

	-- 3. NAPISY
	local u = tg * DN * kn
	local oddech = 1 + 0.02 * gladko(1.3, 2.25, w)
	local rzad = C * CF(P(asp - 0.07 - 0.93 * kn, -0.49, DN)) * CFrame.Angles(0, 0, rad(3.5))
	local function poloz(n, cf, sx, sy, kr)
		for i, c in n.cz do
			c.m.Transparency = if kr < 0.01 then 1 else 1 - kr
			c.m.Size = V3(c.b.X * sx, c.b.Y * sy, 0.001)
			c.m.CFrame = cf * CF(0, 0, -0.006 * (i - 1))
		end
	end
	for i, n in self.znaki do
		local tu = self.uderz(i)
		local x = udzial(tu - 0.13, tu, w)
		local e = max(0, w - tu)
		local sk = (1 + 2.4 * (1 - x) ^ 1.6) * (1 + 0.16 * exp(-13 * e) * sin(40 * e)) * oddech * 0.445 * u
		local mx, my = (-0.63 + 0.42 * (i - 1)) * oddech, 0.10 + (if i % 2 == 0 then -0.022 else 0.022)
		local cf = rzad * CF(mx * u, my * u, 0.10 * (1 - x)) * CFrame.Angles(0, 0, rad((if i % 2 == 0 then -3 else 3) - 26 * (1 - x)))
		poloz(n, cf, sk, sk, if w < tu - 0.13 then 0 else min(1, x * 1.6))
		self.blysk[i]:dysk((rzad * CF(mx * u, my * u, -0.06)).Position, prawo, (0.34 + 0.5 * wyjscie(udzial(0, 0.3, e), 3)) * u, if w < tu then 0 else exp(-7 * e) * 0.8 + 0.06)
		for j = 1, 10 do -- odpryski kryształu
			local k = self.odpr[(i - 1) * 10 + j]
			local a, b, c = los(j, i + 140), los(j, i + 150), los(j, i + 160)
			local y = (w - tu) / (0.45 + 0.35 * b)
			if y <= 0 or y >= 1 then
				k.m.Transparency = 1
			else
				local f = (j + a) / 10 * TAU
				local h = 1 - exp(-3.4 * y)
				local r = (0.20 + (0.22 + 0.34 * c) * h) * u
				local dl = (0.05 + 0.08 * b) * min(1, y * 14) * (1 - gladko(0.4, 1, y)) * u
				k.m.Transparency = 0.02
				k.m.Size = V3(k.b.X * dl * 0.4, k.b.Y * dl, k.b.Z * dl * 0.4)
				k.m.CFrame = rzad * CF(mx * u + cos(f) * r, my * u + sin(f) * r - 0.10 * y * y * u, 0.03) * CFrame.Angles(0, 0, f - pi / 2) * CFrame.Angles(0, 5 * y + a * 6, 0)
			end
		end
	end
	do -- czytanie nad znakami: rozwija się od lewej
		local x = wyjscie(udzial(1.24, 1.44, w), 4)
		local h, sz = 0.128 * u * oddech, self.kana.szer * 0.128 * u * oddech
		poloz(self.kana, rzad * CF(-0.82 * u * oddech + sz / 2 * x, 0.44 * u, 0), h * max(0.01, x), h, if w < 1.24 then 0 else 1)
	end
	local lewy = -0.86
	for i, n in { self.n1, self.n2 } do -- nazwa wjeżdża z prawej
		local x = udzial(1.30 + 0.07 * (i - 1), 1.58 + 0.07 * (i - 1), w)
		local od = 2.6 * (1 - wyjscie(x, 4)) - 0.035 * sin(pi * gladko(0.35, 1, x))
		local h = NAZWA_H * u * oddech
		poloz(n, rzad * CF((lewy + n.szer * NAZWA_H / 2 + od) * u * oddech, -0.285 * u, 0.004), h, h, if x <= 0 then 0 else 1)
		lewy += (n.szer + 0.42) * NAZWA_H
	end
	local pk = wyjscie(udzial(1.48, 1.72, w), 3)
	for i, b in self.podkr do
		local a, c = (rzad * CF(-0.90 * u, -0.415 * u, -0.004)).Position, (rzad * CF(mix(-0.90, 0.92, pk) * u, -0.415 * u, -0.004)).Position
		b:pokaz(a, c, (if i == 1 then 0.09 else 0.022) * u, (if i == 1 then 0.05 else 0.012) * u, 0.95 * min(1, pk * 4), 0.8 * min(1, pk * 4))
	end
	do -- blask przesuwa się po literach
		local x = udzial(1.70, 2.02, w)
		local sr = mix(-1.0, 1.05, x)
		local k = 0.55 * sin(pi * x)
		self.lsni:pokaz((rzad * CF((sr - 0.10) * u, -0.42 * u, 0.02)).Position, (rzad * CF((sr + 0.10) * u, 0.52 * u, 0.02)).Position, 0.30 * u, 0.30 * u, 0.7 * k, 0.7 * k)
	end

	-- 4. PŁYNĄCE KRYSZTAŁKI: lecą z liniami pędu, wzdłuż brzegu
	for i, k in self.plyna do
		local a, b, c = los(i, 171), los(i, 172), los(i, 173)
		local d = 5.5 + 2 * c
		local e = tg * d
		local x = ((a + w * (0.45 + 0.5 * b)) % 1) * 3.2 - 1.6
		local dl = (0.06 + 0.10 * c) * e * peln
		k.m.Transparency = if dl < 0.004 then 1 else 0.02
		k.m.Size = V3(k.b.X * dl * 0.42, k.b.Y * dl, k.b.Z * dl * 0.42)
		k.m.CFrame = PL(d) * CF(x * e, -(0.16 + (SZER - 0.8) * los(i, 174)) * e, 0) * CFrame.Angles(0, 0, -pi / 2 + 0.4 * sin(w * 2 + a * 9)) * CFrame.Angles(0, w * 3 + a * 6, 0)
	end
end
function W.uderz(i) return 0.86 + 0.11 * (i - 1) end

-- Światło zalewa planszę od strony piłki, a w chwili kopnięcia rozpada się na kawałki lecące od piłki.
function W:zaslona(w, C, tg)
	local d0 = 1.05
	local e0 = tg * d0
	local uk = C * CF(BRZEG * e0, 0, -d0) * CFrame.Angles(0, 0, KAT)
	local r = gladko(PEKA - 0.17, PEKA - 0.02, w)
	local caly = w < PEKA
	self.zasl.m.Transparency = if caly and r > 0.002 then 0 else 1
	if caly then
		self.zasl.m.Size = V3(self.zasl.b.X * e0, self.zasl.b.Y * e0 * max(0.002, r), 0.004)
		self.zasl.m.CFrame = uk
	end
	for i, k in self.kaw do
		local a, b, c = los(i, 211), los(i, 212), los(i, 213)
		local q = -k.sr.Y -- odległość od brzegu, czyli od piłki
		local e = max(0, w - PEKA - 0.035 * q)
		local zn = 1 - gladko(0.08 + 0.12 * a, 0.28 + 0.22 * b, e)
		if caly or zn < 0.01 then
			k.x.m.Transparency = 1
		else
			local h = 1 - exp(-4 * e)
			local d = d0 + (0.5 + 1.8 * c) * h
			local f = tg * d
			k.x.m.Transparency = 0
			k.x.m.Size = V3(k.x.b.X, k.x.b.Y, 0.004) * (tg * mix(d0, d, 0.5) * zn)
			k.x.m.CFrame = C * CF(BRZEG * f, 0, -d) * CFrame.Angles(0, 0, KAT) * CF((k.sr.X * (1 + 0.7 * h) + (a - 0.5) * 0.5 * h) * f, (k.sr.Y - (0.5 + 1.1 * b) * h) * f, 0)
				* CFrame.Angles((a - 0.5) * 9 * h, (b - 0.5) * 9 * h, (c - 0.5) * 5 * h)
		end
	end
end
return W
