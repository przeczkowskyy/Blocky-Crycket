--!native
--!optimize 2
-- Siatki obrony „Cardboard Titan”: pudła, arkusze tektury, dłoń, uszy, taśma, wstążki, skrawki, włóczka, pudło na głowę.
-- Światło jest narysowane w wierzchołkach (jasna góra, ciemny spód, jasny rant, cień przy krawędzi), materiał zostaje matowy.
-- Każda siatka powstaje raz; w Obrona.luau stawia się jej kopie. Przód każdej bryły patrzy w +Z.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local U = require(script.Parent.Uklad)
local gladko, mix = L.gladko, L.mix
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, pi, min, max, rad, floor = math.sin, math.cos, math.abs, math.pi, math.min, math.max, math.rad, math.floor
local TAU = 2 * pi
local X, Y, Z = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis
local K = U.KARTON
local S = {}

---------------------------------------------------------------- budowniczy
local SW = V3(-0.30, 0.78, 0.55).Unit -- skąd pada narysowane światło
local CIEN = RGB(112, 72, 40)
local ROZJ = RGB(236, 190, 134)
local function karton(n) -- barwa ściany według jej zwrotu
	local s = n:Dot(SW)
	if s < 0 then return K.ciemny:Lerp(CIEN, min(1, -s * 1.3)) end
	return K.ciemny:Lerp(K.sredni, gladko(0, 0.35, s)):Lerp(K.jasny, gladko(0.25, 0.80, s))
end
local function ton(c, x) return Color3.new(math.clamp(c.R * x, 0, 1), math.clamp(c.G * x, 0, 1), math.clamp(c.B * x, 0, 1)) end
local B = {}
B.__index = B
local function nowa() return setmetatable({ em = AssetService:CreateEditableMesh(), r = 0.01 }, B) end
function B:w(p) self.r = max(self.r, abs(p.X), abs(p.Y), abs(p.Z)) return self.em:AddVertex(p) end
function B:k(c) return self.em:AddColor(c, 1) end
function B:troj(ku, a, b, c, ka, kb, kc) -- trójkąt zwrócony ku `ku`
	if (b - a):Cross(c - a):Dot(ku) < 0 then b, c, kb, kc = c, b, kc, kb end
	self.em:SetFaceColors(self.em:AddTriangle(self:w(a), self:w(b), self:w(c)), { self:k(ka), self:k(kb), self:k(kc) })
end
function B:czworo(ku, a, b, c, d, ka, kb, kc, kd)
	kb, kc, kd = kb or ka, kc or ka, kd or ka
	self:troj(ku, a, b, c, ka, kb, kc)
	self:troj(ku, a, c, d, ka, kc, kd)
end
function B:gotowa(dwie)
	L.naroza(self.em, self.r + 0.01)
	local m = L.czesc(self.em, Enum.Material.SmoothPlastic, 0)
	m.Name, m.DoubleSided = "Karton", dwie == true
	return m
end
-- prostokąt w płaszczyźnie XY układu `cf`, przodem ku +Z: siatka punktów z jasnym rantem i cieniem przy krawędzi
local function podzial(d)
	local w = { 0, min(0.05, d * 0.1), min(0.16, d * 0.22), min(0.5, d * 0.38) }
	local n = max(1, floor((d - 2 * w[4]) / 1.4 + 0.5))
	for i = 1, n - 1 do table.insert(w, mix(w[4], d - w[4], i / n)) end
	for i = 4, 1, -1 do table.insert(w, d - w[i]) end
	return w
end
function B:sciana(cf, sz, wy, barwa, z)
	z = z or 0
	local px, py = podzial(sz), podzial(wy)
	local c0 = barwa or karton(cf.ZVector)
	local wierz, kol = {}, {}
	for j, y in py do
		wierz[j], kol[j] = {}, {}
		for i, x in px do
			local e = min(x, sz - x, y, wy - y)
			local f = if e < 0.03 then 1.10 else 1 - 0.20 * math.exp(-max(0, e - 0.05) / 0.22)
			f *= mix(0.90, 1.06, y / wy) * (1 + 0.035 * sin(x * 2.3 + y * 0.6 + z) * sin(y * 1.7 - x * 0.4 + 2 * z))
			wierz[j][i], kol[j][i] = self:w(cf * V3(x - sz / 2, y - wy / 2, 0)), self:k(ton(c0, f))
		end
	end
	for j = 1, #py - 1 do
		for i = 1, #px - 1 do
			local a, b, c, d = wierz[j][i], wierz[j][i + 1], wierz[j + 1][i + 1], wierz[j + 1][i]
			local ka, kb, kc, kd = kol[j][i], kol[j][i + 1], kol[j + 1][i + 1], kol[j + 1][i]
			self.em:SetFaceColors(self.em:AddTriangle(a, b, c), { ka, kb, kc })
			self.em:SetFaceColors(self.em:AddTriangle(a, c, d), { ka, kc, kd })
		end
	end
end
-- pas na ścianie, lekko nad nią: płaski prostokąt o dwóch barwach (dół, góra)
function B:pas(cf, sz, wy, k0, k1)
	local a, b = sz / 2, wy / 2
	self:czworo(cf.ZVector, cf * V3(-a, -b, 0), cf * V3(a, -b, 0), cf * V3(a, b, 0), cf * V3(-a, b, 0), k0, k0, k1 or k0, k1 or k0)
end
-- rant tektury: ciemny pasek, dwie jasne okleiny i fala między nimi (wzdłuż X układu)
function B:fala(cf, dl, g)
	self:pas(cf, dl, g, K.rant)
	local jas, sr = K.jasny:Lerp(ROZJ, 0.4), K.sredni
	self:pas(cf * CF(0, g * 0.42, 0.004), dl, g * 0.16, jas)
	self:pas(cf * CF(0, -g * 0.42, 0.004), dl, g * 0.16, sr)
	local n = max(3, floor(dl / (g * 1.25) + 0.5))
	local h, gr, ku = g * 0.34, g * 0.12, cf.ZVector
	for i = 0, n - 1 do
		local x0, x1, x2 = -dl / 2 + dl * i / n, -dl / 2 + dl * (i + 0.5) / n, -dl / 2 + dl * (i + 1) / n
		self:czworo(ku, cf * V3(x0, -h - gr, 0.006), cf * V3(x0, -h + gr, 0.006), cf * V3(x1, h + gr, 0.006), cf * V3(x1, h - gr, 0.006), jas)
		self:czworo(ku, cf * V3(x1, h - gr, 0.006), cf * V3(x1, h + gr, 0.006), cf * V3(x2, -h + gr, 0.006), cf * V3(x2, -h - gr, 0.006), sr)
	end
end
-- kremowa taśma wzdłuż Y układu, oba końce urwane w ząbki
function B:tasma(cf, sz, dl, gora, dol)
	local ku, a, b = cf.ZVector, sz / 2, dl / 2
	local swiatlo = mix(0.80, 1.02, math.clamp(ku:Dot(SW) * 0.8 + 0.45, 0, 1))
	local k0, k1, kb = ton(K.tasma, swiatlo * 0.93), ton(K.tasma, swiatlo), ton(K.tasma, swiatlo * 0.80)
	self:czworo(ku, cf * V3(-a * 0.86, -b, 0), cf * V3(a * 0.86, -b, 0), cf * V3(a * 0.86, b, 0), cf * V3(-a * 0.86, b, 0), k0, k0, k1, k1)
	for _, z in { -1, 1 } do
		self:czworo(ku, cf * V3(a * 0.86 * z, -b, 0), cf * V3(a * z, -b, 0), cf * V3(a * z, b, 0), cf * V3(a * 0.86 * z, b, 0), k0, kb, kb, k1)
	end
	local n = max(3, floor(sz / 0.16))
	for _, z in { -1, 1 } do
		if (z > 0 and gora ~= false) or (z < 0 and dol ~= false) then
			for i = 0, n - 1 do
				local x0, x1 = -a + sz * i / n, -a + sz * (i + 1) / n
				self:troj(ku, cf * V3(x0, b * z, 0), cf * V3(x1, b * z, 0), cf * V3((x0 + x1) / 2, (b + 0.09) * z, 0), k1, k1, kb)
			end
		end
	end
end
function B:strzalka(cf, s) -- strzałka „tą stroną do góry” namalowana markerem
	local ku, m = cf.ZVector, K.marker
	self:troj(ku, cf * V3(-0.5 * s, 0.1 * s, 0), cf * V3(0.5 * s, 0.1 * s, 0), cf * V3(0, 0.75 * s, 0), m, m, m)
	self:pas(cf * CF(0, -0.28 * s, 0), 0.34 * s, 0.80 * s, m)
	self:pas(cf * CF(0, -0.88 * s, 0), 1.05 * s, 0.13 * s, m)
end
-- sześć ścian: układ każdej to (środek, +Z na zewnątrz, +Y w górę ściany), szerokość, wysokość
local function scianki(r)
	local a, b, c = r.X / 2, r.Y / 2, r.Z / 2
	return {
		przod = { CF(0, 0, c), r.X, r.Y }, tyl = { CF(0, 0, -c) * CFrame.Angles(0, pi, 0), r.X, r.Y },
		prawo = { CF(a, 0, 0) * CFrame.Angles(0, pi / 2, 0), r.Z, r.Y }, lewo = { CF(-a, 0, 0) * CFrame.Angles(0, -pi / 2, 0), r.Z, r.Y },
		gora = { CF(0, b, 0) * CFrame.Angles(-pi / 2, 0, 0), r.X, r.Z }, dol = { CF(0, -b, 0) * CFrame.Angles(pi / 2, 0, 0), r.X, r.Z },
	}
end
function B:pudlo(r, bez, ziarno)
	local w = scianki(r)
	for n, s in w do
		if not (bez and bez[n]) then self:sciana(s[1], s[2], s[3], nil, (ziarno or 0) + s[2]) end
	end
	return w
end
-- rant z falą na górze albo dole ściany (gdzie: 1 góra, −1 dół)
function B:rant(s, gdzie, g) self:fala(s[1] * CF(0, gdzie * (s[3] / 2 - g / 2 - 0.02), 0.012), s[2] - 0.04, g) end
function B:klocek(cf, r, f, przygas) -- klocek ze ściętymi krawędziami: dłoń i palce
	przygas = przygas or 1
	for _, q in scianki(r) do
		local c = cf * q[1]
		self:sciana(c, q[2] - 2 * f, q[3] - 2 * f, ton(karton(c.ZVector), przygas), q[2])
	end
	local h = r / 2
	for _, x in { -1, 1 } do
		for _, y in { -1, 1 } do
			for _, z in { -1, 1 } do
				local a = V3(x * h.X, y * (h.Y - f), z * (h.Z - f))
				local d = V3(x * (h.X - f), y * h.Y, z * (h.Z - f))
				local e = V3(x * (h.X - f), y * (h.Y - f), z * h.Z)
				local n = cf:VectorToWorldSpace(V3(x, y, z).Unit)
				local kk = ton(karton(n), 1.06 * przygas)
				self:troj(n, cf * a, cf * d, cf * e, kk, kk, kk)
				local function krawedz(kier, p, q)
					local n2 = cf:VectorToWorldSpace(kier.Unit)
					local m = V3(1, 1, 1) - V3(abs(kier.X) < 0.5 and 2 or 0, abs(kier.Y) < 0.5 and 2 or 0, abs(kier.Z) < 0.5 and 2 or 0)
					self:czworo(n2, cf * p, cf * (p * m), cf * (q * m), cf * q, ton(karton(n2), 1.10 * przygas))
				end
				if x > 0 then krawedz(V3(0, y, z), d, e) end
				if y > 0 then krawedz(V3(x, 0, z), a, e) end
				if z > 0 then krawedz(V3(x, y, 0), a, d) end
			end
		end
	end
end

---------------------------------------------------------------- tytan
function S.tulow() -- 8.2 × 6.4 × 4.6
	local b, r = nowa(), U.TYTAN.tulow
	local s = b:pudlo(r, nil, 1)
	b:rant(s.przod, 1, 0.26)
	b:rant(s.przod, -1, 0.26)
	b:rant(s.prawo, 1, 0.26)
	b:rant(s.lewo, 1, 0.26)
	local p = s.przod[1]
	b:pas(p * CF(0, 0, 0.012), 0.07, r.Y - 0.6, ton(K.rant, 0.9)) -- styk dwóch klap
	b:strzalka(p * CF(2.9, -1.7, 0.02), 0.62)
	b:strzalka(p * CF(2.0, -1.7, 0.02), 0.62)
	b:tasma(p * CF(-2.7, 1.3, 0.03) * CFrame.Angles(0, 0, rad(24)), 0.62, 1.7)
	b:tasma(p * CF(-2.2, -2.1, 0.03) * CFrame.Angles(0, 0, rad(-68)), 0.56, 1.5)
	for _, q in { s.prawo[1], s.lewo[1] } do b:tasma(q * CF(0.2, 0.3, 0.03) * CFrame.Angles(0, 0, pi / 2 + 0.05), 0.7, 3.2) end
	return b:gotowa()
end
function S.glowa() -- 7.2 × 4.8 × 4.6, twarz dokładana osobno
	local b, r = nowa(), U.TYTAN.glowa
	local s = b:pudlo(r, nil, 5)
	for _, n in { "przod", "prawo", "lewo" } do b:rant(s[n], -1, 0.24) end
	b:strzalka(s.przod[1] * CF(3.1, -1.72, 0.02), 0.26)
	b:strzalka(s.przod[1] * CF(2.68, -1.72, 0.02), 0.26)
	b:tasma(s.prawo[1] * CF(-0.3, 0.9, 0.03) * CFrame.Angles(0, 0, 0.12), 0.7, 1.9)
	b:tasma(s.lewo[1] * CF(0.4, 0.7, 0.03) * CFrame.Angles(0, 0, -0.1), 0.7, 1.9)
	return b:gotowa()
end
-- zwykłe pudło 2 × 2 × 2 w trzech odmianach (barki, ręce, rozpad): 1 strzałka i taśma, 2 taśma na krzyż, 3 strzałka z boku
function S.male(odm)
	local b = nowa()
	local s = b:pudlo(V3(2, 2, 2), nil, 7 * odm)
	b:rant(s.przod, 1, 0.17)
	b:rant(s.tyl, 1, 0.17)
	if odm ~= 2 then
		b:rant(s.prawo, -1, 0.17)
		b:rant(s.lewo, -1, 0.17)
	end
	b:tasma(s.gora[1] * CF(0, 0, 0.02), 0.42, 1.96, false, false)
	b:tasma(s.przod[1] * CF(0, 0.66, 0.025), 0.42, 0.66, false)
	b:tasma(s.tyl[1] * CF(0, 0.62, 0.025), 0.42, 0.74, false)
	if odm == 1 then
		b:strzalka(s.przod[1] * CF(0.62, -0.42, 0.02), 0.26)
		b:tasma(s.prawo[1] * CF(0.1, 0.1, 0.02) * CFrame.Angles(0, 0, pi / 2), 0.40, 1.3)
	elseif odm == 2 then
		b:tasma(s.przod[1] * CF(0, -0.30, 0.02) * CFrame.Angles(0, 0, pi / 2 + 0.06), 0.40, 1.9, false, false)
		b:tasma(s.lewo[1] * CF(0, 0, 0.02), 0.40, 1.9, false, false)
	else
		b:strzalka(s.lewo[1] * CF(-0.4, -0.3, 0.02), 0.28)
		b:tasma(s.dol[1] * CF(0, 0, 0.02), 0.42, 1.96, false, false)
	end
	return b:gotowa()
end
-- dłoń: śródręcze 2 (wzdłuż X) × 1.5 × 0.9, mankiet przy nadgarstku; wnętrze ku +Z, palce ku +Y
function S.dlon()
	local b = nowa()
	b:klocek(CF(), V3(2.0, 1.5, 0.9), 0.07)
	local tyl = CFrame.Angles(0, pi, 0)
	b:fala(CF(0, -0.64, 0.462), 1.7, 0.13)
	b:fala(CF(0, -0.64, -0.462) * tyl, 1.7, 0.13)
	b:tasma(CF(0.05, 0.02, -0.47) * tyl * CFrame.Angles(0, 0, pi / 2 + 0.05), 0.34, 1.7)
	b:tasma(CF(-0.45, 0.05, -0.48) * tyl * CFrame.Angles(0, 0, 0.05), 0.30, 1.1)
	b:tasma(CF(1.012, -0.05, 0) * CFrame.Angles(0, pi / 2, 0) * CFrame.Angles(0, 0, 0.1), 0.30, 0.9)
	b:tasma(CF(-1.012, 0.05, 0) * CFrame.Angles(0, -pi / 2, 0) * CFrame.Angles(0, 0, -0.1), 0.30, 0.9)
	b:klocek(CF(0, -0.92, 0), V3(1.55, 0.42, 1.14), 0.05, 0.86)
	return b:gotowa()
end
-- człon palca: zaczep na dole (y = 0), długość 0.78; na czole widać falę tektury
function S.palec()
	local b = nowa()
	b:klocek(CF(0, 0.39, 0), V3(0.465, 0.80, 0.56), 0.055)
	b:fala(CF(0, 0.67, -0.288) * CFrame.Angles(0, pi, 0), 0.34, 0.11)
	b:fala(CF(0, 0.67, 0.288), 0.34, 0.11)
	b:fala(CF(0, 0.797, 0.08) * CFrame.Angles(-pi / 2, 0, 0), 0.34, 0.12)
	return b:gotowa()
end
-- ucho: trójkątny graniastosłup, wysokość 2.2, podstawa 2.3, wnętrze różowobrązowe z rantem
function S.ucho()
	local b = nowa()
	local h, a, g = 2.2, 1.15, 0.55
	local function obrys(z, m, dy) return V3(-a * m, dy, z), V3(a * m, dy, z), V3(a * m * 0.10, dy + h * m, z), V3(-a * m * 0.10, dy + h * m, z) end
	local p1, p2, p3, p4 = obrys(g, 1, 0)
	local q1, q2, q3, q4 = obrys(-g, 1, 0)
	local kp, kt = karton(Z), karton(-Z)
	b:czworo(Z, p1, p2, p3, p4, ton(kp, 0.84), ton(kp, 0.84), ton(kp, 1.08), ton(kp, 1.08))
	b:czworo(-Z, q1, q2, q3, q4, ton(kt, 0.9), ton(kt, 0.9), ton(kt, 1.15), ton(kt, 1.15))
	for _, w in { { p2, q2, q3, p3 }, { p1, q1, q4, p4 }, { p3, q3, q4, p4 } } do
		local n = (w[2] - w[1]):Cross(w[4] - w[1]).Unit
		if n:Dot((w[1] + w[3]) / 2 - V3(0, h * 0.4, 0)) < 0 then n = -n end
		local kk = karton(n)
		b:czworo(n, w[1], w[2], w[3], w[4], ton(kk, 0.9), ton(kk, 0.9), ton(kk, 1.08), ton(kk, 1.08))
	end
	local r1, r2, r3, r4 = obrys(g + 0.012, 0.76, 0.16)
	b:czworo(Z, r1, r2, r3, r4, K.rant)
	r1, r2, r3, r4 = obrys(g + 0.024, 0.66, 0.24)
	b:czworo(Z, r1, r2, r3, r4, RGB(196, 118, 104), RGB(196, 118, 104), RGB(150, 82, 74), RGB(150, 82, 74))
	b:tasma(CF(0, 0.10, g + 0.036) * CFrame.Angles(0, 0, pi / 2), 0.24, 1.7)
	return b:gotowa()
end
-- luźny arkusz 4 × 4 × 0.12: ściany w chwili składania, klapy, odlatujące płachty
function S.arkusz()
	local b = nowa()
	local s = scianki(V3(4, 4, 0.12))
	b:sciana(s.przod[1], 4, 4, K.sredni:Lerp(K.jasny, 0.55), 3)
	b:sciana(s.tyl[1], 4, 4, K.sredni:Lerp(K.jasny, 0.25), 9)
	for _, n in { "prawo", "lewo" } do b:fala(s[n][1] * CFrame.Angles(0, 0, pi / 2), 4, 0.12) end
	for _, n in { "gora", "dol" } do b:fala(s[n][1], 4, 0.12) end
	for _, q in { s.przod, s.tyl } do
		b:rant(q, 1, 0.15)
		b:rant(q, -1, 0.15)
	end
	return b:gotowa()
end

---------------------------------------------------------------- twarz
function S.oko() -- świecący krążek o promieniu 1 w XY, z jaśniejszym środkiem i niską kopułką
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, 1.02)
	local n = 28
	local pr, wy = { 0, 0.55, 0.86, 1 }, { 0.10, 0.09, 0.05, 0 }
	local k = { em:AddColor(RGB(190, 226, 212), 1), em:AddColor(RGB(150, 222, 196), 1), em:AddColor(RGB(70, 200, 156), 1), em:AddColor(RGB(34, 160, 122), 1) }
	local w = {}
	for j = 1, 4 do
		w[j] = {}
		for i = 0, n - 1 do w[j][i] = em:AddVertex(V3(cos(i / n * TAU) * pr[j], sin(i / n * TAU) * pr[j], wy[j])) end
	end
	for j = 1, 3 do
		for i = 0, n - 1 do
			local q = (i + 1) % n
			em:SetFaceColors(em:AddTriangle(w[j][i], w[j + 1][i], w[j + 1][q]), { k[j], k[j + 1], k[j + 1] })
			if j > 1 then em:SetFaceColors(em:AddTriangle(w[j][i], w[j + 1][q], w[j][q]), { k[j], k[j + 1], k[j] }) end
		end
	end
	local m = L.czesc(em, Enum.Material.Neon, 0)
	m.Name = "Oko"
	return m
end
function S.otwor() -- wycięty otwór na oko: ciemne koło z rantem tektury, promień 1 = krawędź oka
	local b = nowa()
	local n = 28
	for i = 0, n - 1 do
		local a, c = i / n * TAU, (i + 1) / n * TAU
		local p, q = V3(cos(a), sin(a), 0), V3(cos(c), sin(c), 0)
		local cien = mix(0.6, 1.3, (sin(a) + 1) / 2)
		b:czworo(Z, p * 1.03, p * 1.17, q * 1.17, q * 1.03, ton(K.rant, 0.7 * cien), ton(K.ciemny, 0.9), ton(K.ciemny, 0.9), ton(K.rant, 0.7 * cien))
		b:troj(Z, Vector3.zero, p * 1.04, q * 1.04, RGB(24, 34, 30), RGB(20, 24, 24), RGB(20, 24, 24))
	end
	return b:gotowa()
end

---------------------------------------------------------------- pudło po obronie: 8.6 × 5.4 × 5.2, w przedniej ścianie otwór na oczy
S.OTWOR = { y = 1.15, sz = 4.3, wy = 1.35 } -- środek i wymiary otworu
function S.wielkie()
	local b, r = nowa(), U.PUDLO.bryla
	local s = b:pudlo(r, { przod = true, gora = true }, 3)
	local o = S.OTWOR
	local p = s.przod[1]
	local gy, dy = r.Y / 2 - (o.y + o.wy / 2), (o.y - o.wy / 2) + r.Y / 2
	local bok = (r.X - o.sz) / 2
	b:sciana(p * CF(0, r.Y / 2 - gy / 2, 0), r.X, gy, nil, 1)
	b:sciana(p * CF(0, -r.Y / 2 + dy / 2, 0), r.X, dy, nil, 2)
	for _, z in { -1, 1 } do b:sciana(p * CF(z * (o.sz + bok) / 2, o.y, 0), bok, o.wy, nil, 3) end
	-- wnęka otworu: ciemne ścianki i dno
	local g = 0.9
	local CZ, CZ2 = RGB(34, 22, 20), RGB(74, 46, 28)
	b:pas(p * CF(0, o.y, -g), o.sz, o.wy, CZ)
	local a, h = o.sz / 2, o.wy / 2
	b:czworo(Y, p * V3(-a, o.y - h, 0), p * V3(a, o.y - h, 0), p * V3(a, o.y - h, -g), p * V3(-a, o.y - h, -g), CZ2, CZ2, CZ, CZ)
	b:czworo(-Y, p * V3(-a, o.y + h, 0), p * V3(a, o.y + h, 0), p * V3(a, o.y + h, -g), p * V3(-a, o.y + h, -g), CZ)
	b:czworo(X, p * V3(-a, o.y - h, 0), p * V3(-a, o.y + h, 0), p * V3(-a, o.y + h, -g), p * V3(-a, o.y - h, -g), CZ2, CZ2, CZ, CZ)
	b:czworo(-X, p * V3(a, o.y - h, 0), p * V3(a, o.y + h, 0), p * V3(a, o.y + h, -g), p * V3(a, o.y - h, -g), CZ2, CZ2, CZ, CZ)
	b:fala(p * CF(0, o.y - h - 0.07, 0.012), o.sz + 0.1, 0.13)
	-- wnętrze pod wiekiem, widać je tylko przy otwartych klapach
	b:pas(CF(0, r.Y / 2 - 0.5, 0) * CFrame.Angles(-pi / 2, 0, 0), r.X, r.Z, CZ)
	-- rogi, taśmy, strzałki
	for _, x in { -1, 1 } do b:fala(p * CF(x * (r.X / 2 - 0.13), -0.75, 0.012) * CFrame.Angles(0, 0, pi / 2), r.Y - 1.6, 0.22) end
	b:rant(s.przod, -1, 0.24)
	b:rant(s.prawo, -1, 0.24)
	b:tasma(p * CF(-2.9, -1.5, 0.03) * CFrame.Angles(0, 0, rad(-7)), 0.62, 1.9)
	b:tasma(p * CF(3.2, -0.25, 0.03) * CFrame.Angles(0, 0, rad(86)), 0.60, 1.5)
	b:strzalka(p * CF(-3.4, 0.2, 0.02), 0.34)
	b:strzalka(s.prawo[1] * CF(1.5, -1.5, 0.02), 0.5)
	b:tasma(s.prawo[1] * CF(-0.4, 0.9, 0.03) * CFrame.Angles(0, 0, 0.1), 0.65, 2.4)
	return b:gotowa()
end

---------------------------------------------------------------- drobiazgi w locie
function S.tasma() -- luźny pasek taśmy 1 × 3, przyklejany w biegu na szwach
	local b = nowa()
	b:tasma(CF(), 1, 3)
	return b:gotowa(true)
end
function S.wstazka(odm) -- kremowa wstążka zwinięta w falę, długość ok. 3, widoczna z obu stron
	local b = nowa()
	local n = 16
	local pkt = {}
	for i = 0, n do
		local s = i / n
		local f = if odm == 1 then s * 1.5 * pi else s * 2.3 * pi
		pkt[i] = V3((s - 0.5) * 2.6, mix(0.55, 0.28, s) * sin(f) + 0.10 * sin(i * 0.5 + odm), 0.35 * cos(f * 0.8 + odm) * s)
	end
	local cie, jas = ton(K.tasma, 0.66), ton(K.tasma, 1.05)
	for i = 0, n - 1 do
		local p, q = pkt[i], pkt[i + 1]
		local st = (q - p).Unit
		local no = V3(-st.Y, st.X, 0)
		local sz = 0.27 * (if i == 0 or i == n - 1 then 0.85 else 1)
		local k0 = cie:Lerp(jas, abs(no.Y))
		b:czworo(no, p - Z * sz, p + Z * sz, q + Z * sz, q - Z * sz, ton(k0, 0.95), k0, ton(k0, 1.05), k0)
	end
	return b:gotowa(true)
end
function S.skrawek(odm) -- oddarty kawałek tektury ok. 1 × 0.7
	local b = nowa()
	local w = if odm == 1 then { V3(-0.52, -0.30, 0), V3(0.40, -0.36, 0), V3(0.54, 0.08, 0), V3(0.36, 0.34, 0), V3(-0.44, 0.30, 0) }
		else { V3(-0.40, -0.42, 0), V3(0.44, -0.24, 0), V3(0.34, 0.40, 0), V3(-0.10, 0.30, 0), V3(-0.48, 0.18, 0) }
	local g = V3(0, 0, 0.045)
	for i = 2, 4 do
		b:troj(Z, w[1] + g, w[i] + g, w[i + 1] + g, ton(K.jasny, 0.96), ton(K.jasny, 1.06), ton(K.jasny, 1.0))
		b:troj(-Z, w[1] - g, w[i] - g, w[i + 1] - g, K.sredni, ton(K.sredni, 1.1), K.sredni)
	end
	for i = 1, 5 do
		local p, q = w[i], w[i % 5 + 1]
		b:czworo((p + q).Unit, p - g, q - g, q + g, p + g, K.rant)
	end
	b:tasma(CF(-0.1, 0, 0.05) * CFrame.Angles(0, 0, 0.5 * odm), 0.2, 0.5)
	return b:gotowa()
end

---------------------------------------------------------------- włóczka (resztki strzału): skręcona lina z rysowanym światłem
local WL = U.WLOCZKA
local function lina(b, f, n, r, zamknieta, skret, barwy, m)
	m = m or 8
	local w, k = {}, {}
	local ost = nil
	for i = 0, n do
		local s = i / n
		local p = f(s)
		local st = (f(s + 0.004) - f(s - 0.004)).Unit
		local bok = if ost then (ost - st * ost:Dot(st)).Unit else (if abs(st.Y) < 0.9 then Y:Cross(st).Unit else X:Cross(st).Unit)
		ost = bok
		local g = st:Cross(bok)
		w[i], k[i] = {}, {}
		local rr = if zamknieta then r else r * (0.35 + 0.65 * gladko(0, 0.06, s) * (1 - gladko(0.94, 1, s)))
		for j = 0, m - 1 do
			local a = j / m * TAU
			local nn = bok * cos(a) + g * sin(a)
			local splot = 0.5 + 0.5 * sin(2 * a + s * skret) -- dwa pasma skręcone ze sobą
			local sw = nn:Dot(SW)
			w[i][j] = b:w(p + nn * (rr * (0.80 + 0.26 * splot)))
			k[i][j] = b:k(ton(barwy[1]:Lerp(barwy[2], splot):Lerp(barwy[3], 0.55 * gladko(0.35, 0.95, sw)), mix(0.62, 1.08, gladko(-0.8, 0.5, sw))))
		end
	end
	for i = 0, n - 1 do
		for j = 0, m - 1 do
			local q = (j + 1) % m
			b.em:SetFaceColors(b.em:AddTriangle(w[i][j], w[i][q], w[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			b.em:SetFaceColors(b.em:AddTriangle(w[i + 1][j], w[i][q], w[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
end
local ROZE = { WL.mag, WL.roz, WL.jasny }
function S.nitka(odm) -- luźny koniec: 1 zwisa od y = 0 do −2.4 i faluje, 2 leży na posadzce wzdłuż +X
	local b = nowa()
	if odm == 1 then
		lina(b, function(s) return V3(0.34 * sin(s * 5.2) * max(0, s) ^ 0.6, -2.4 * s, 0.14 * sin(s * 7)) end, 26, 0.12, false, 34, ROZE)
	else
		lina(b, function(s) return V3(3.4 * s, 0.10 + 0.30 * (1 - gladko(0, 0.25, s)), 0.42 * sin(s * 7.5) * (0.4 + s)) end, 34, 0.11, false, 44, ROZE)
	end
	return b:gotowa()
end
local PETLE = { { WL.roz, WL.lila, WL.jasny }, { WL.fiolet, WL.blekit, RGB(170, 190, 255) }, { WL.mag, WL.roz, WL.jasny }, { WL.blekit, WL.lila, WL.jasny } }
function S.petla(odm) -- zwój sznura o promieniu 1 w płaszczyźnie XZ, lekko pofalowany; cienki i mocno skręcony jak nitki strzału
	local b = nowa()
	lina(b, function(s)
		local a = s * TAU
		return V3(cos(a), 0.10 * sin(a * 2 + odm) + 0.05 * sin(a * 3), sin(a) * 0.82)
	end, 120, 0.055, true, 20 * TAU, PETLE[odm], 6)
	return b:gotowa()
end

---------------------------------------------------------------- pudło na głowę: dnem do góry, otwarte klapy rozchylone na dole
S.CZAPKA = V3(3.5, 2.3, 3.2)
function S.czapka()
	local b, r = nowa(), S.CZAPKA
	local s = b:pudlo(r, { dol = true }, 11)
	b:tasma(s.gora[1] * CF(0, 0, 0.02), 0.6, r.Z, false, false)
	b:tasma(s.przod[1] * CF(0, 0.72, 0.025), 0.6, 0.9, false)
	b:strzalka(s.przod[1] * CF(1.05, 0.1, 0.02) * CFrame.Angles(0, 0, pi), 0.34) -- do góry nogami
	b:tasma(s.prawo[1] * CF(0.2, 0.2, 0.02) * CFrame.Angles(0, 0, 0.2), 0.5, 1.3)
	for i, n in { "przod", "tyl", "prawo", "lewo" } do
		local q = s[n]
		b:pas(q[1] * CF(0, 0, -0.06) * CFrame.Angles(0, pi, 0), q[2] - 0.1, r.Y, RGB(96, 62, 36), RGB(52, 32, 22)) -- ciemne wnętrze
		local dl = if n == "przod" then 0.55 else 0.85 -- przednia klapa krótsza, żeby było widać pyszczek
		local kl = q[1] * CF(0, -r.Y / 2, 0) * CFrame.Angles(rad(if n == "przod" then -58 else -34 - 5 * i), 0, 0) * CF(0, -dl / 2, 0)
		b:sciana(kl, q[2] - 0.1, dl, nil, i)
		b:sciana(kl * CF(0, 0, -0.07) * CFrame.Angles(0, pi, 0), q[2] - 0.1, dl, K.ciemny, i)
		b:fala(kl * CF(0, -dl / 2 + 0.07, 0.012), q[2] - 0.14, 0.13)
		b:fala(kl * CF(0, -dl / 2, -0.035) * CFrame.Angles(pi / 2, 0, 0), q[2] - 0.1, 0.09)
	end
	b:pas(s.gora[1] * CF(0, 0, -0.06) * CFrame.Angles(0, pi, 0), r.X - 0.1, r.Z - 0.1, RGB(52, 32, 22))
	return b:gotowa()
end
return S
