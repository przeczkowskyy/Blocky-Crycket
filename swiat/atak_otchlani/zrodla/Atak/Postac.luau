--!native
-- Wykonawca efektu: klockowa postać w czerni (włosy, płaszcz z karmazynową podszewką, postrzępiona peleryna).
-- Ręce sięgają do podanych punktów, więc dłonie zawsze trzymają drzewce.
local L = require(script.Parent.Klocki)
local gladko, los = L.gladko, L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, rad, pi, min, max = math.sin, math.cos, math.rad, math.pi, math.min, math.max
local P = {}
P.__index = P
P.POLY = 7

function P.nowy(dom, kolec)
	local s = setmetatable({ cz = {} }, P)
	local GLADKI, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon
	local function czesc(k, rozm, kolor, cf, mat, klasa)
		local p = Instance.new(klasa or "Part")
		p.Name, p.Size, p.Color, p.Material = "Postac", rozm, kolor, mat or GLADKI
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		table.insert(s.cz, { m = p, k = k, cf = cf })
	end
	local function wlos(k, rozm, kolor, cf)
		local m = kolec:Clone()
		m.Name, m.Size, m.Color, m.Material, m.Parent = "Postac", rozm, kolor, GLADKI, dom
		table.insert(s.cz, { m = m, k = k, cf = cf })
	end
	local CZ, GR, KR, SK = RGB(60, 46, 90), RGB(92, 68, 136), RGB(186, 26, 74), RGB(248, 212, 204)
	local SREBRO, WLOSY = RGB(206, 190, 244), RGB(62, 44, 94)
	-- tułów: płaszcz, klapy, pas, łańcuszek, klamra
	czesc("t", V3(2.04, 2.02, 1.04), CZ, CF())
	czesc("t", V3(0.70, 1.7, 0.1), RGB(34, 25, 54), CF(0, 0.1, -0.52))
	for _, x in { -0.44, 0.44 } do
		czesc("t", V3(0.20, 1.9, 0.12), GR, CF(x, 0, -0.53) * CFrame.Angles(0, 0, x * 0.18))
		czesc("t", V3(0.06, 1.9, 0.14), KR, CF(x * 0.74, 0, -0.54) * CFrame.Angles(0, 0, x * 0.18))
	end
	for i = 0, 6 do
		local x = i / 6 * 2 - 1
		czesc("t", V3(0.13, 0.08, 0.08), SREBRO, CF(x * 0.52, 0.10 + 0.32 * x * x, -0.62) * CFrame.Angles(0, 0, x * 0.9))
	end
	czesc("t", V3(2.10, 0.24, 1.12), RGB(26, 18, 40), CF(0, -0.82, 0))
	czesc("t", V3(0.30, 0.28, 0.12), RGB(150, 40, 220), CF(0, -0.82, -0.58), NEON)
	for _, x in { -1, 1 } do -- postawiony kołnierz i naramienniki
		czesc("t", V3(0.5, 0.62, 0.9), GR, CF(0.78 * x, 1.18, 0.12) * CFrame.Angles(0, 0, -0.42 * x))
		wlos("t", V3(0.62, 1.0, 0.7), RGB(98, 72, 144), CF(1.22 * x, 1.12, 0.05) * CFrame.Angles(0, 0, -1.05 * x))
	end
	-- głowa
	czesc("g", V3(1.20, 1.16, 1.16), SK, CF())
	for _, x in { -0.28, 0.28 } do
		czesc("g", V3(0.24, 0.30, 0.05), RGB(40, 10, 40), CF(x, -0.04, -0.59))
		czesc("g", V3(0.15, 0.16, 0.05), RGB(200, 30, 150), CF(x, -0.02, -0.61), NEON)
		czesc("g", V3(0.32, 0.07, 0.05), WLOSY, CF(x, 0.17, -0.60) * CFrame.Angles(0, 0, if x > 0 then 0.28 else -0.28))
	end
	czesc("g", V3(0.18, 0.05, 0.04), RGB(150, 84, 96), CF(0, -0.36, -0.59))
	czesc("g", V3(1.32, 0.56, 1.28), WLOSY, CF(0, 0.50, 0.05))
	czesc("g", V3(1.30, 0.95, 0.46), WLOSY, CF(0, 0.1, 0.46))
	for i = 1, 24 do
		local a, b = los(i, 11), los(i, 12)
		local f = i / 24 * 2 * pi
		local przod = cos(f)
		local dl = if przod > 0.45 then 0.62 else 0.95 + 0.4 * b
		local kol = if i % 5 == 0 then RGB(138, 58, 196) else WLOSY:Lerp(RGB(100, 68, 150), b)
		wlos("g", V3(0.50, dl, 0.40), kol, CF(sin(f) * 0.56, 0.50 + 0.12 * a, -cos(f) * 0.55) * CFrame.Angles(0, -f, 0)
			* CFrame.Angles(rad(if przod > 0.45 then -152 else -92 + 52 * a), 0, rad(26 * (b - 0.5))) * CF(0, dl / 2 - 0.14, 0))
	end
	for i = 1, 8 do
		local f = i / 8 * 2 * pi
		wlos("g", V3(0.50, 0.95, 0.42), WLOSY:Lerp(RGB(108, 74, 160), los(i, 13)), CF(sin(f) * 0.30, 0.78, cos(f) * 0.30) * CFrame.Angles(0, f, 0) * CFrame.Angles(rad(34 + 14 * los(i, 14)), 0, 0) * CF(0, 0.30, 0))
	end
	-- ręce i nogi
	for _, k in { "pr", "lr" } do
		czesc(k, V3(0.96, 1.30, 0.96), CZ, CF(0, 0.32, 0))
		czesc(k, V3(1.06, 0.30, 1.06), GR, CF(0, -0.36, 0))
		czesc(k, V3(1.08, 0.07, 1.08), KR, CF(0, -0.53, 0))
		czesc(k, V3(0.82, 0.44, 0.82), SK, CF(0, -0.77, 0))
	end
	for _, k in { "pn", "ln" } do
		czesc(k, V3(0.92, 1.3, 0.92), RGB(46, 35, 68), CF(0, 0.33, 0))
		czesc(k, V3(1.0, 0.68, 1.06), GR, CF(0, -0.64, -0.03))
		czesc(k, V3(1.04, 0.10, 1.08), SREBRO, CF(0, -0.36, -0.02))
	end
	-- peleryna: siedem pasów na dwóch zawiasach, każdy kończy się postrzępionym czubkiem
	for i = 1, P.POLY do
		local c = if i % 2 == 0 then RGB(70, 52, 104) else RGB(54, 40, 80)
		local dl = 0.9 + 0.4 * los(i, 31)
		czesc("a" .. i, V3(0.62, 1.5, 0.10), c, CF(0, -0.75, 0))
		czesc("a" .. i, V3(0.58, 1.46, 0.06), KR, CF(0, -0.75, -0.07))
		czesc("b" .. i, V3(0.60, 0.9, 0.10), c, CF(0, -0.42, 0))
		czesc("b" .. i, V3(0.56, 0.9, 0.06), KR, CF(0, -0.42, -0.07))
		czesc("b" .. i, V3(0.10, dl, 0.60), c, CF(0, -0.86 - dl / 2, 0) * CFrame.Angles(pi, if i % 2 == 0 then pi / 2 else -pi / 2, 0), nil, "WedgePart")
	end
	return s
end

-- o: baza (stopy, przód = −Z), pochylenie, rozkrok, cele dłoni, wiatr (0–1), odchylenie w bok od obrotu, oddech
function P:ustaw(t, o)
	local tul = o.baza * CF(0, 2 - 0.10 * o.rozkrok, 0) * CFrame.Angles(rad(-o.pochyl), 0, 0) * CF(0, 1 + 0.03 * o.oddech, 0)
	local R = { t = tul }
	R.g = tul * CF(0, 1.57 + 0.02 * o.oddech, 0) * CFrame.Angles(rad(o.pochyl * 0.7 + o.glowa), 0, 0)
	for i, k in { "pr", "lr" } do
		local z = if i == 1 then 1 else -1
		local bark = tul * V3(1.18 * z, 0.62, 0)
		local kier = (o.dlonie[i] - bark).Unit
		-- najkrótszy obrót z „ręka w dół”: ciągły, więc rękaw nigdy nie przeskakuje o 180°
		R[k] = CF(bark + kier * 0.72) * CFrame.fromRotationBetweenVectors(-tul.UpVector, kier) * tul.Rotation
	end
	local bio = o.baza * CF(0, 2 - 0.10 * o.rozkrok, 0)
	R.pn = bio * CF(0.5, 0, 0) * CFrame.Angles(rad(9 * o.rozkrok), 0, rad(3 + 11 * o.rozkrok)) * CF(0, -0.98, 0)
	R.ln = bio * CF(-0.5, 0, 0) * CFrame.Angles(rad(-9 * o.rozkrok), 0, rad(-3 - 11 * o.rozkrok)) * CF(0, -0.98, 0)
	for i = 1, P.POLY do
		local x = (i - 4) / 3
		local f = o.fala + i * 0.8
		local od = 0.14 + o.wiatr * (0.62 + 0.14 * sin(t * 6.5 + i * 1.7)) + 0.05 * sin(f)
		local bok = x * (0.10 + 0.30 * o.wiatr) + o.skret * (0.55 + 0.08 * i)
		local a = tul * CF(x * 0.92, 0.80, 0.60 - 0.10 * x * x) * CFrame.Angles(-od, 0, 0) * CFrame.Angles(0, 0, bok)
		R["a" .. i] = a
		R["b" .. i] = a * CF(0, -1.48, 0) * CFrame.Angles(-0.10 - o.wiatr * (0.32 + 0.24 * sin(t * 7.5 + i * 2.3)) - 0.07 * sin(f - 0.9), 0, 0.5 * o.skret)
	end
	for _, c in self.cz do c.m.CFrame = R[c.k] * c.cf end
	return tul
end
return P
