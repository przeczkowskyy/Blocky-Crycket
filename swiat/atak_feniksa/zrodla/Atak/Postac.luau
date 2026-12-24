--!native
-- Bohater szkicu: klockowy lodowy książę z arkusza (białe włosy, korona z lodu, płaszcz z futrem). Pozy liczone z czasu.
local L = require(script.Parent.Klocki)
local gladko, klucze, los = L.gladko, L.klucze, L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, exp, rad, pi = math.sin, math.cos, math.exp, math.rad, math.pi
local P = {}
P.__index = P

function P.nowy(dom, wzory)
	local s = setmetatable({ cz = {} }, P)
	local function czesc(k, rozm, kolor, cf, mat, ksz)
		local p = Instance.new("Part")
		p.Name, p.Size, p.Color, p.Material = "Postac", rozm, kolor, mat or Enum.Material.SmoothPlastic
		if ksz then p.Shape = ksz end
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		table.insert(s.cz, { m = p, k = k, cf = cf })
		return p
	end
	local function klin(k, w, rozm, kolor, cf, mat)
		local m = wzory[w]:Clone()
		m.Name, m.Size, m.Color, m.Material, m.Parent = "Postac", rozm, kolor, mat or Enum.Material.SmoothPlastic, dom
		table.insert(s.cz, { m = m, k = k, cf = cf })
	end
	local BIEL, BLEK, GRAN, SKORA = RGB(226, 232, 252), RGB(108, 158, 236), RGB(46, 52, 112), RGB(255, 218, 196)
	-- tułów: płaszcz, ciemny środek, pas, futro
	czesc("t", V3(2.06, 2.04, 1.06), BIEL, CF())
	czesc("t", V3(0.78, 1.9, 0.1), GRAN, CF(0, -0.05, -0.53))
	for _, x in { -0.46, 0.46 } do czesc("t", V3(0.12, 1.95, 0.12), BLEK, CF(x, -0.04, -0.54)) end
	czesc("t", V3(2.12, 0.26, 1.16), GRAN, CF(0, -0.86, 0))
	czesc("t", V3(0.36, 0.32, 0.12), RGB(150, 226, 255), CF(0, -0.86, -0.60), Enum.Material.Neon)
	for i = 0, 10 do
		local f = i / 10 * pi * 1.36 - pi * 0.18 -- przerwa z przodu
		czesc("t", V3(1, 1, 1) * (0.60 + 0.12 * los(i, 2)), RGB(240, 246, 255), CF(cos(f) * 0.94, 1.0, sin(f) * 0.56), nil, Enum.PartType.Ball)
	end
	-- głowa, oczy, włosy, korona
	czesc("g", V3(1.22, 1.18, 1.18), SKORA, CF())
	for _, x in { -0.29, 0.29 } do
		czesc("g", V3(0.24, 0.38, 0.05), RGB(40, 60, 140), CF(x, -0.02, -0.60))
		czesc("g", V3(0.13, 0.15, 0.05), RGB(150, 230, 255), CF(x + 0.03, 0.06, -0.62), Enum.Material.Neon)
		czesc("g", V3(0.30, 0.06, 0.05), RGB(150, 160, 210), CF(x, 0.24, -0.61) * CFrame.Angles(0, 0, if x > 0 then -0.16 else 0.16))
	end
	czesc("g", V3(0.20, 0.05, 0.04), RGB(196, 120, 124), CF(0, -0.34, -0.60))
	czesc("g", V3(1.36, 0.62, 1.30), RGB(214, 224, 250), CF(0, 0.52, 0.06))
	czesc("g", V3(1.34, 1.0, 0.5), RGB(200, 212, 246), CF(0, 0.1, 0.46))
	for i = 1, 19 do
		local a, b = los(i, 11), los(i, 12)
		local f = i / 19 * 2 * pi
		local przod = cos(f)
		local w = CF(sin(f) * 0.58, 0.52 + 0.1 * a, -cos(f) * 0.56) * CFrame.Angles(0, -f, 0)
		local dl = if przod > 0.4 then 0.52 else 1.15 + 0.45 * b -- grzywka krótka
		klin("g", 7, V3(0.66, dl, 0.42), Color3.new(1, 1, 1):Lerp(RGB(214, 222, 255), b), w * CFrame.Angles(rad(if przod > 0.4 then -160 else -98 + 46 * a), 0, rad(16 * (b - 0.5))) * CF(0, dl / 2 - 0.16, 0), Enum.Material.Neon)
	end
	for i = 1, 6 do
		local f = i / 6 * 2 * pi
		klin("g", 7, V3(0.56, 1.05, 0.4), Color3.new(1, 1, 1), CF(sin(f) * 0.28, 0.80, cos(f) * 0.28) * CFrame.Angles(0, f, 0) * CFrame.Angles(rad(38), 0, 0) * CF(0, 0.30, 0), Enum.Material.Neon)
	end
	for i = -2, 2 do klin("g", 4 + (i + 2) % 2, V3(0.24, 0.92 - 0.18 * math.abs(i), 0.24), Color3.new(1, 1, 1), CF(i * 0.25, 1.24 - 0.07 * math.abs(i), -0.36) * CFrame.Angles(rad(-8), 0, rad(-9 * i)), Enum.Material.Neon) end
	-- ręce i nogi
	for _, k in { "pr", "lr" } do
		czesc(k, V3(0.98, 1.36, 0.98), BIEL, CF(0, 0.30, 0))
		czesc(k, V3(1.08, 0.26, 1.08), BLEK, CF(0, -0.42, 0))
		czesc(k, V3(1.02, 0.22, 1.02), RGB(240, 246, 255), CF(0, 0.92, 0))
		czesc(k, V3(0.86, 0.46, 0.86), SKORA, CF(0, -0.76, 0))
	end
	for _, k in { "pn", "ln" } do
		czesc(k, V3(0.94, 1.3, 0.94), GRAN, CF(0, 0.33, 0))
		czesc(k, V3(1.0, 0.68, 1.04), BLEK, CF(0, -0.64, -0.02))
		czesc(k, V3(1.06, 0.14, 1.10), RGB(230, 242, 255), CF(0, -0.34, -0.02))
	end
	-- poły płaszcza: każda ma własny zawias
	for i = 1, 6 do
		local x = ({ -0.98, -0.66, -0.3, 0.3, 0.66, 0.98 })[i]
		czesc("p" .. i, V3(0.66, 1.9, 0.12), if i % 2 == 0 then BIEL else RGB(206, 218, 250), CF(0, -0.95, 0))
		czesc("p" .. i, V3(0.68, 0.18, 0.16), BLEK, CF(0, -1.84, 0))
		s["poly" .. i] = { x = x, tyl = i >= 2 and i <= 5 }
	end
	return s
end

-- czas, pochylenie, ręce w bok, ręce w przód, unoszenie
local POZA = {
	{ 0.00, 0, 6, 0, 0 }, { 0.25, 3, 10, 6, -0.05 }, { 1.35, -5, 82, 14, 0.04 }, { 2.4, -8, 104, 22, 0.05 }, { 3.35, -10, 142, 18, 0.05 }, { 5.2, -9, 134, 20, 0.05 },
	{ 6.55, -13, 160, 4, 0.05 }, { 6.95, 6, 64, 70, -0.05 }, { 7.25, 12, 52, 52, -0.12 }, { 8.6, 5, 40, 26, -0.04 }, { 10.6, 0, 16, 6, 0 }, { 12.5, 0, 6, 0, 0 },
}
function P:ustaw(t, miejsce, D)
	local W = 2 * pi / D -- całkowite liczby cykli na pętlę, żeby szew był gładki
	local od = sin(t * W * 4)
	local lean, bok, przod, h = klucze(POZA, t, 2), klucze(POZA, t, 3), klucze(POZA, t, 4), klucze(POZA, t, 5)
	local wiatr = 0.25 * gladko(0.8, 2.2, t) * (1 - gladko(9.5, 11.5, t)) + 1.1 * gladko(7.15, 7.25, t) * exp(-math.max(0, t - 7.25) * 1.6)
	local baza = CF(miejsce + V3(0, 1.98 + math.min(0, h), 0)) * CFrame.Angles(0, pi, 0)
	local tul = baza * CFrame.Angles(rad(-lean), 0, 0) * CF(0, 1 + 0.025 * od, 0)
	local R = { t = tul }
	local spoj = gladko(1.6, 2.6, t) * (1 - gladko(7.0, 7.6, t)) -- spogląda za feniksem
	R.g = tul * CF(0, 1.58 + 0.02 * od, 0) * CFrame.Angles(rad(14 * spoj - 7 * gladko(7.1, 7.3, t) * (1 - gladko(8.2, 9.4, t))), rad(3 * sin(t * W * 2)), 0)
	for i, k in { "pr", "lr" } do
		local z = if i == 1 then 1 else -1
		local dr = 1.6 * sin(t * W * 4 + i)
		R[k] = tul * CF(1.02 * z, 0.74, 0) * CFrame.Angles(rad(przod), 0, 0) * CFrame.Angles(0, 0, rad(z * (bok + dr))) * CF(0.46 * z * (1 - math.min(1, bok / 90)), -0.74, 0)
	end
	R.pn = baza * CFrame.Angles(0, 0, rad(3)) * CF(0.5, -1, 0)
	R.ln = baza * CFrame.Angles(0, 0, rad(-3)) * CF(-0.5, -1, 0)
	for i = 1, 6 do
		local d = self["poly" .. i]
		local f = 0.09 * sin(t * W * 5 + i * 0.9) + wiatr * (0.42 + 0.10 * sin(t * 7 + i * 1.7))
		R["p" .. i] = tul * CF(d.x, -0.96, if d.tyl then 0.52 else 0.1) * CFrame.Angles(-(if d.tyl then 0.12 + f else 0.4 * f), 0, d.x * (0.16 + 0.25 * f))
	end
	for _, c in self.cz do c.m.CFrame = R[c.k] * c.cf end
	return tul.Position, (R.pr * CF(0, -1.1, 0)).Position, (R.lr * CF(0, -1.1, 0)).Position
end
return P
