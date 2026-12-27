--!nonstrict
-- Kocia armia: dekoracje sceny otwierania. Każde kolejne pudło ma bogatszą scenę: magazyn, morze, pokój zabawek, skarbiec, łazienka, kosmos, kuchnia nocą, ogródek w południe, noc przed gabinetem.
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local Zas = require(script.Parent.Zasoby) :: any
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, rnd = math.sin, math.cos, math.pi, math.random
local hex = Color3.fromHex
local Sc = {}
local gotowe: { [string]: any } = {}

local function czesc(f, rozmiar: Vector3, kolor: Color3, cf: CFrame, o)
	o = o or {}
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, o.cien == true
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Material = o.material or Enum.Material.SmoothPlastic
	if o.ksztalt then p.Shape = o.ksztalt end
	p.Size, p.Color, p.CFrame = rozmiar, kolor, cf
	p.Reflectance, p.Transparency = o.odbicie or 0, o.przezr or 0
	if o.kula then
		local m = Instance.new("SpecialMesh")
		m.MeshType, m.Parent = Enum.MeshType.Sphere, p
	end
	p.Parent = f
	return p
end
local WALEC, KULA = Enum.PartType.Cylinder, Enum.PartType.Ball
local STOJ = ANG(0, 0, pi / 2) -- walec na stojąco
-- rzecz z modeli gry postawiona na scenie
local function rzecz(f, id: string, cf: CFrame, s: number)
	local w = M.rzecz(id, s, f)
	M.ustaw(w, cf)
	return w
end

local BUDUJ = {}
-- 1. magazyn: sterty kartonów, włóczka i kurzowe króliki
BUDUJ.karton = function(f, S)
	for _, q in { { -14.5, 0, -9, 0.5, 1.7 }, { -13.6, 7.8, -9.4, 0.1, 1.15 }, { -21.5, 0, -13, 0.9, 1.3 }, { 14.5, 0, -9.5, -0.55, 1.5 }, { 21, 0, -12, -0.1, 1.9 }, { 20.6, 8.7, -12, -0.7, 1.2 } } do
		rzecz(f, "karton", CF(S + V3(q[1], q[2] - (if q[1] * q[1] + q[3] * q[3] < 400 then 1.25 else 2.6), q[3])) * ANG(0, q[4] + pi, 0), q[5])
	end
	rzecz(f, "klebek", CF(S + V3(12.6, -0.4, -3)) * ANG(0, 0.8, 0), 0.52)
	rzecz(f, "klebek2", CF(S + V3(-12, -0.4, -2)) * ANG(0, 2.4, 0), 0.5)
	local kr = { rzecz(f, "kurz", CF(S), 1), rzecz(f, "kurz", CF(S), 0.8) }
	return function(_, t)
		for i, k in kr do
			local a = t * 1.1 + i * 2.6
			local x = if i == 1 then -9.5 + sin(a * 0.5) * 2.4 else 10 + sin(a * 0.45) * 2.4
			M.ustaw(k, CF(S + V3(x, -2.4 + math.abs(sin(a * 4)) * 1.6, -5 + i)) * ANG(0, pi + sin(a) * 0.8, 0))
		end
	end
end
-- 2. morze: woda dookoła, kaczki, puszki i skaczące rybki
BUDUJ.puszka = function(f, S)
	local wo = M.krag(260, 1, hex("#2FA4E8"), f)
	wo.CFrame, wo.Reflectance = CF(S + V3(0, -3.6, -30)), 0.12
	local piana = {}
	for i = 1, 9 do piana[i] = M.krag(6, 0.4, hex("#BDEBFF"), f); piana[i].Transparency = 0.35 end
	for _, q in { { -15, -3, -8, 0.4, 1.5 }, { -14.4, 3, -8.4, -0.2, 1.3 }, { 15.5, -3, -8, -0.4, 1.7 } } do rzecz(f, "puszka", CF(S + V3(q[1], q[2], q[3])) * ANG(0, q[4], 0), q[5]) end
	local ka = { rzecz(f, "duck", CF(S), 1.25), rzecz(f, "duck", CF(S), 0.8), rzecz(f, "duck", CF(S), 0.8) }
	local ry = {}
	for i = 1, 5 do ry[i] = { w = rzecz(f, "ryba", CF(S), 2 + (i % 3) * 0.4), x = -24 + i * 8, f = i * 0.37 } end
	return function(_, t)
		for i, p in piana do
			local a = i / 9 * pi * 2 + t * 0.05
			local r = 20 + (i % 3) * 5
			local m = 3 + sin(t * 1.4 + i) * 1.6
			p.Size = V3(m * 2, 0.4, m * 2)
			p.CFrame = CF(S + V3(cos(a) * r, -3.18, sin(a) * r - 6))
		end
		for i, k in ka do
			local q = ({ { 20, -5, -0.9 }, { -21.5, -4, 0.7 }, { -25, -8, 1.2 } })[i]
			M.ustaw(k, CF(S + V3(q[1] + sin(t * 0.7 + i) * 0.8, -2.9 + sin(t * 2 + i) * 0.35, q[2])) * ANG(sin(t * 1.7 + i) * 0.08, pi + q[3] + sin(t * 0.8 + i) * 0.3, sin(t * 2.1 + i) * 0.1))
		end
		for _, r in ry do
			local u = (t * 0.55 + r.f) % 1
			local v = math.min(1, u / 0.62)
			local y = sin(v * pi) * 12 - 4.5
			M.ustaw(r.w, CF(S + V3(r.x + v * 6 - 3, if u < 0.62 then y else -30, -15)) * ANG(0, pi, 0) * ANG(0, 0, cos(v * pi) * 1.1))
		end
	end
end
-- 3. pokój zabawek: klocki z literami, balony i odkurzacz z kaczką na dachu
BUDUJ.zabawki = function(f, S)
	local function klocek(lit: string, kolor: string, cf: CFrame, r: number)
		local p = czesc(f, V3(r, r, r), hex(kolor), cf, { cien = true })
		local g = Instance.new("SurfaceGui")
		g.Face, g.SizingMode, g.CanvasSize, g.LightInfluence = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(100, 100), 0.2
		local ra = Instance.new("Frame")
		ra.Size, ra.Position, ra.BackgroundColor3, ra.BorderSizePixel = UDim2.fromScale(0.8, 0.8), UDim2.fromScale(0.1, 0.1), hex("#FFF3DC"), 0
		local u = Instance.new("UICorner")
		u.CornerRadius, u.Parent = UDim.new(0.16, 0), ra
		ra.Parent = g
		local t = Instance.new("TextLabel")
		t.Size, t.Position, t.BackgroundTransparency, t.TextScaled, t.FontFace, t.TextColor3, t.Text = UDim2.fromScale(0.8, 0.9), UDim2.fromScale(0.1, 0.09), 1, true, Zas.czcionka, hex(kolor), lit
		t.Parent = g
		g.Parent = p
	end
	S += V3(0, 1.1, 0)
	klocek("C", "#FF5A5A", CF(S + V3(-17.5, 0.3, -9)) * ANG(0, 0.35, 0), 5.6)
	klocek("A", "#3FA9FF", CF(S + V3(-11.8, -0.2, -11)) * ANG(0, 0.05, 0), 4.8)
	klocek("T", "#5FCB57", CF(S + V3(-15.2, 5.8, -9.8)) * ANG(0, 0.2, 0.06), 5)
	klocek("M", "#FFB52E", CF(S + V3(14.5, 0, -9.5)) * ANG(0, -0.3, 0), 5.4)
	klocek("E", "#C77BFF", CF(S + V3(20.3, -0.2, -10.5)) * ANG(0, -0.45, 0), 5)
	klocek("O", "#FF5A5A", CF(S + V3(17, 5.2, -10)) * ANG(0, -0.2, -0.05), 4.8)
	klocek("W", "#3FA9FF", CF(S + V3(17.6, 10, -10.4)) * ANG(0, -0.5, 0.04), 4.6)
	S -= V3(0, 1.1, 0)
	local ba = {}
	for i, k in { "#FF5F8F", "#FFC83D", "#46B7FF", "#62DB5E", "#C77BFF", "#FF9A2E" } do
		local b = czesc(f, V3(4.2, 5.1, 4.2), hex(k), CF(S), { kula = true, odbicie = 0.08 })
		local n = czesc(f, V3(10, 0.1, 0.1), hex("#FFF3DC"), CF(S), {})
		ba[i] = { b = b, n = n, x = (if i % 2 == 0 then 1 else -1) * (21 + (i // 2) * 5), y = 14 + (i * 7) % 9, z = -16 - i * 2 }
	end
	local ro, ka = rzecz(f, "robot", CF(S), 1.1), rzecz(f, "duck", CF(S), 0.75)
	return function(_, t)
		for i, q in ba do
			local p = S + V3(q.x + sin(t * 0.6 + i) * 1.4, q.y + sin(t * 1.1 + i * 2) * 1.3, q.z)
			local w = CF(p) * ANG(0, 0, sin(t * 0.9 + i) * 0.12)
			q.b.CFrame = w
			q.n.CFrame = w * CF(0, -7.4, 0) * STOJ
		end
		local a = t * 0.7
		local x = sin(a) * 25
		local cf = CF(S + V3(x, -2.7, -19)) * ANG(0, if cos(a) > 0 then -pi / 2 else pi / 2, 0)
		M.ustaw(ro, cf)
		M.ustaw(ka, cf * CF(0, 3.5, 0) * ANG(sin(t * 9) * 0.06, 0, sin(t * 7) * 0.08))
	end
end
-- 4. skarbiec: kurtyny, złote kolumny, góry rybek i reflektory
BUDUJ.sejf = function(f, S)
	for i = 0, 7 do
		for _, st in { -1, 1 } do
			czesc(f, V3(46, 5.4, 5.4), hex(if i % 2 == 0 then "#B3202F" else "#8E1524"), CF(S + V3(st * (15 + i * 4.3), 18, -27 + (i % 2) * 1.2)) * STOJ, { ksztalt = WALEC })
		end
	end
	for _, q in { { -11.8, -11 }, { 11.8, -11 }, { -19, -5 }, { 19, -5 } } do
		local p = S + V3(q[1], -1.2, q[2])
		czesc(f, V3(1.4, 4.6, 4.6), hex("#E8A21F"), CF(p + V3(0, 0.7, 0)) * STOJ, { ksztalt = WALEC, odbicie = 0.12 })
		czesc(f, V3(13, 2.6, 2.6), hex("#FFD257"), CF(p + V3(0, 7.5, 0)) * STOJ, { ksztalt = WALEC, odbicie = 0.18, cien = true })
		czesc(f, V3(1.2, 4.2, 4.2), hex("#E8A21F"), CF(p + V3(0, 14.4, 0)) * STOJ, { ksztalt = WALEC, odbicie = 0.12 })
		czesc(f, V3(3.8, 3.8, 3.8), hex("#D9962B"), CF(p + V3(0, 16.8, 0)), { ksztalt = KULA, material = Enum.Material.Neon })
	end
	for i = 1, 22 do
		local st = if i % 2 == 0 then 1 else -1
		local w = (i // 2) % 4
		rzecz(f, "ryba", CF(S + V3(st * (13.2 + rnd() * 5 - w * 0.2), -0.8 + w * 1.05, -8 + rnd() * 4)) * ANG(rnd() * 6, rnd() * 6, rnd() * 6), 1.7)
	end
	rzecz(f, "korona", CF(S + V3(-15.4, 3.4, -6.4)) * ANG(0.1, 0.4, 0.2), 1.7)
	-- reflektory: szerokie smugi z góry
	local sm = {}
	for i = 1, 4 do
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = E.baza, E.baza
		local x = ({ -26, -13, 13, 26 })[i]
		a.WorldPosition = S + V3(x, 34, -16)
		local w = Instance.new("Beam")
		w.Attachment0, w.Attachment1, w.Width0, w.Width1, w.FaceCamera, w.LightEmission, w.LightInfluence, w.Segments = a, b, 1.4, 11, true, 1, 0, 1
		w.Color = ColorSequence.new(hex("#FFF0B8"), hex("#FFD257"))
		w.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
		w.Parent = f
		sm[i] = { b = b, x = x }
	end
	return function(_, t)
		for i, q in sm do q.b.WorldPosition = S + V3(q.x * 0.25 + sin(t * 1.1 + i * 1.7) * 13, -3, -4 + cos(t * 0.8 + i) * 6) end
	end
end
-- 5. łazienka: kafelki, wieże z kosmetyków, wielka kaczka i bańki unoszące się w górę
BUDUJ.bomba = function(f, S)
	-- ściana z kafelków w dwóch odcieniach, za nią promienie tła
	for i = 0, 15 do
		for j = 0, 3 do
			if (i + j) % 2 == 0 then czesc(f, V3(6.6, 6.6, 0.8), hex(if j == 3 then "#FF9AC4" else "#C9F5F2"), CF(S + V3((i - 7.5) * 7, 0.4 + j * 7, -30)), {}) else czesc(f, V3(6.6, 6.6, 0.8), hex(if j == 3 then "#FFFFFF" else "#8FE0DD"), CF(S + V3((i - 7.5) * 7, 0.4 + j * 7, -30)), {}) end
		end
	end
	for _, q in { { "szampon", -15.5, -9, 0.3, 0.92 }, { "zel", -22, -12, 0.6, 1 }, { "reczniki", -19.5, -4.5, 0.7, 0.62 }, { "perfumy", 15.8, -9, -0.35, 0.9 }, { "krem", 21.5, -7, -0.7, 0.75 }, { "rolka_papieru", 23, -14, -0.2, 1 } } do
		rzecz(f, q[1], CF(S + V3(q[2], -2.6, q[3])) * ANG(0, pi + q[4], 0), q[5])
	end
	local ka = rzecz(f, "kaczka_l", CF(S), 1.1)
	local ml = { rzecz(f, "kaczuszka", CF(S), 1), rzecz(f, "kaczuszka", CF(S), 0.8) }
	local ba = {}
	for i = 1, 14 do
		local r = 0.9 + (i * 5 % 7) * 0.32
		local p = czesc(f, V3(r, r, r) * 2, hex(({ "#BFF1FF", "#FFD3EA", "#E3D5FF" })[i % 3 + 1]), CF(S), { ksztalt = KULA, przezr = 0.45, odbicie = 0.15 })
		ba[i] = { p = p, x = (if i % 2 == 0 then 1 else -1) * (9 + (i * 11 % 17)), z = -8 - (i * 7 % 13), f = i * 0.61, v = 0.08 + (i % 4) * 0.02 }
	end
	return function(_, t)
		M.ustaw(ka, CF(S + V3(33, -2.4 + sin(t * 1.4) * 0.4, -20)) * ANG(0, pi - 0.55 + sin(t * 0.6) * 0.15, sin(t * 1.7) * 0.05))
		for i, k in ml do
			local a = t * 1.3 + i * 2.2
			M.ustaw(k, CF(S + V3((if i == 1 then -9.6 else 10.4) + sin(a * 0.5) * 1.6, -2.4 + math.abs(sin(a * 3)) * 0.9, -4 - i)) * ANG(0, pi + sin(a) * 0.7, sin(a * 3) * 0.18))
		end
		for _, q in ba do
			local u = (t * q.v + q.f) % 1
			q.p.CFrame = CF(S + V3(q.x + sin(t * 1.2 + q.f * 9) * 1.3, -4 + u * 34, q.z))
		end
	end
end
-- 6. kosmos: gwiazdy, planety na orbitach i świecący brzeg sceny
BUDUJ.kosmos = function(f, S)
	local ls = Random.new(9)
	for _ = 1, 54 do
		local r = ls:NextNumber(0.25, 0.8)
		czesc(f, V3(r, r, r), hex(({ "#FFFFFF", "#CFE6FF", "#FFE46B", "#FFB3E2" })[ls:NextInteger(1, 4)]), CF(S + V3(ls:NextNumber(-85, 85), ls:NextNumber(-12, 62), ls:NextNumber(-98, -44))), { ksztalt = KULA, material = Enum.Material.Neon })
	end
	local pl = {}
	for i, q in { { "#FF9A4D", 9, 34, 0.22, 6 }, { "#4DE0D2", 5.5, 25, -0.34, 12 }, { "#FF7FC1", 7, 44, 0.16, 20 }, { "#8FA8FF", 3.4, 19, 0.5, 4 } } do
		local p = czesc(f, V3(q[2], q[2], q[2]), hex(q[1]), CF(S), { ksztalt = KULA })
		local o = if i % 2 == 1 then czesc(f, V3(0.25, q[2] * 1.9, q[2] * 1.9), hex("#FFE9B8"), CF(S), { ksztalt = WALEC, przezr = 0.25 }) else nil
		pl[i] = { p = p, o = o, r = q[3], v = q[4], y = q[5], f = i * 1.9 }
	end
	local br = {}
	for i = 1, 30 do
		local a = i / 30 * pi * 2
		br[i] = czesc(f, V3(1.9, 0.5, 0.5), hex("#B58CFF"), CF(S + V3(cos(a) * 15.6, -0.35, sin(a) * 15.6)) * ANG(0, -a + pi / 2, 0), { material = Enum.Material.Neon })
	end
	return function(_, t)
		for _, q in pl do
			local a = t * q.v + q.f
			-- planety krążą za sceną, nigdy między kotem a kamerą
			local p = S + V3(sin(a) * q.r, q.y + sin(t * 0.7 + q.f) * 1.6, -24 - math.abs(cos(a)) * 14)
			q.p.CFrame = CF(p) * ANG(0, t * 0.5, 0)
			if q.o then q.o.CFrame = CF(p) * ANG(0.35, 0, 0.25) * STOJ end
		end
		for i, p in br do p.Color = Color3.fromHSV((0.62 + 0.22 * sin(t * 1.6 + i * 0.42)) % 1, 0.6, 1) end
	end
end

-- 7. kuchnia nocą: okno z księżycem, śpiące sprzęty i przekąski latające we śnie lodówki
BUDUJ.lodowka = function(f, S)
	local ls = Random.new(4)
	-- okno: ciemne niebo w ramie, księżyc i gwiazdy
	local O = S + V3(-24, 19, -34)
	czesc(f, V3(27, 24, 0.6), hex("#1B2C66"), CF(O), {})
	for _, q in { { 0, 12.6, 29, 1.6 }, { 0, -12.6, 31, 2 }, { 0, 0, 27, 0.9 } } do czesc(f, V3(q[3], q[4], 1.6), hex("#C9A98C"), CF(O + V3(q[1], q[2], 0.4)), {}) end
	for _, x in { -14, 0, 14 } do czesc(f, V3(if x == 0 then 0.9 else 1.6, 26, 1.6), hex("#C9A98C"), CF(O + V3(x, 0, 0.4)), {}) end
	czesc(f, V3(7, 7, 1), hex("#FFF3C4"), CF(O + V3(6, 5, 0.2)), { kula = true, material = Enum.Material.Neon })
	for _ = 1, 12 do local r = ls:NextNumber(0.25, 0.5); czesc(f, V3(r, r, r), hex("#FFFFFF"), CF(O + V3(ls:NextNumber(-12, 12), ls:NextNumber(-10, 10), 0.4)), { ksztalt = KULA, material = Enum.Material.Neon }) end
	-- blat i drzemiące rzeczy
	for _, q in { { "mleko", -15.5, -9, 0.25, 0.9 }, { "platki", -21.5, -11, 0.5, 1 }, { "kubek", 14.6, -8, -0.4, 0.8 }, { "ciastka", 21, -10, -0.5, 0.95 }, { "jablko", -12, -4, 0, 0.42 } } do
		rzecz(f, q[1], CF(S + V3(q[2], -2.6, q[3])) * ANG(0, pi + q[4], if q[1] == "mleko" then 0.1 else 0), q[5])
	end
	-- sen lodówki: przekąski płyną w powietrzu
	local sny = {}
	for i, id in { "ryba", "ser", "ryba", "ciastka", "ryba", "jablko", "osc" } do
		sny[i] = { w = rzecz(f, id, CF(S), if id == "ryba" then 2.4 else 0.42), f = i * 0.9, r = 17 + (i % 3) * 5, y = 13 + (i * 5 % 9) }
	end
	-- świetliki magnesów na brzegu podestu
	local br = {}
	for i = 1, 30 do
		local a = i / 30 * pi * 2
		br[i] = czesc(f, V3(1.9, 0.5, 0.5), hex("#8FD8FF"), CF(S + V3(cos(a) * 15.6, -0.35, sin(a) * 15.6)) * ANG(0, -a + pi / 2, 0), { material = Enum.Material.Neon })
	end
	return function(_, t)
		for i, q in sny do
			local a = t * 0.22 + q.f
			M.ustaw(q.w, CF(S + V3(sin(a) * q.r, q.y + sin(t * 0.9 + q.f * 3) * 1.6, -14 - math.abs(cos(a)) * 9)) * ANG(sin(t * 0.5 + i) * 0.5, t * 0.5 + i, 0.3))
		end
		for i, p in br do p.Color = Color3.fromHSV(0.56, 0.25 + 0.3 * (0.5 + 0.5 * sin(t * 2 + i * 0.42)), 1) end
	end
end

-- 8. ogródek w południe: słońce, pagórki, chmury, słoneczniki kiwają się w takt, a po brzegu spaceruje biedronka
BUDUJ.donica = function(f, S)
	local ls = Random.new(6)
	for _, q in { { -46, -26, -78, 92, 58, "#6CC653" }, { 40, -30, -84, 110, 62, "#7FD460" }, { 4, -34, -66, 90, 50, "#93E070" } } do czesc(f, V3(q[4], q[5], 40), hex(q[6]), CF(S + V3(q[1], q[2], q[3])), { kula = true }) end
	local slonce = czesc(f, V3(15, 15, 15), hex("#E8B52E"), CF(S + V3(29, 27, -80)), { ksztalt = KULA, material = Enum.Material.Neon })
	local ch = {}
	for i = 1, 4 do
		local l = {}
		for j = 1, 4 do l[j] = { p = czesc(f, V3(9 - math.abs(j - 2.5) * 2.2, 5.4 - math.abs(j - 2.5) * 1.3, 4), hex("#A7B7C4"), CF(S), { kula = true, material = Enum.Material.Neon }), x = (j - 2.5) * 4.2, y = ls:NextNumber(-0.6, 0.6) } end
		ch[i] = { l = l, x = -60 + i * 28, y = 22 + (i * 7 % 11), z = -74 + i * 2, v = 1.2 + i * 0.35 }
	end
	-- płotek z tyłu
	for i = -9, 9 do
		local x = i * 3.6
		czesc(f, V3(2.3, 9 + (i % 2) * 0.5, 0.8), hex("#A59B88"), CF(S + V3(x, 1, -19 - math.abs(i) * 0.16)), { material = Enum.Material.Neon })
		czesc(f, V3(1.63, 1.63, 0.8), hex("#A59B88"), CF(S + V3(x, 5.5 + (i % 2) * 0.25, -19 - math.abs(i) * 0.16)) * ANG(0, 0, pi / 4), { material = Enum.Material.Neon })
	end
	for _, y in { -0.6, 3 } do czesc(f, V3(70, 1.1, 0.6), hex("#8D8470"), CF(S + V3(0, y, -20.2)), { material = Enum.Material.Neon }) end
	-- kwiaty i graty dookoła podestu
	local kw = {}
	for i, q in { { -14.6, -8.5, 0.62, 0.35 }, { -20.5, -11.5, 0.78, 0.2 }, { 15.4, -8.8, 0.6, -0.35 }, { 21.4, -12, 0.8, -0.15 } } do kw[i] = { w = rzecz(f, "slonecznik_o", CF(S), q[3]), x = q[1], z = q[2], r = q[4], f = i * 1.3 } end
	rzecz(f, "krasnal_o", CF(S + V3(-11.2, -1.4, -4)) * ANG(0, pi + 0.5, 0), 0.34)
	rzecz(f, "muchomor_o", CF(S + V3(11.6, -2.4, -4.2)) * ANG(0, pi - 0.3, 0), 0.36)
	local bi = rzecz(f, "biedronka_o", CF(S), 0.2)
	return function(_, t)
		for i, q in kw do M.ustaw(q.w, CF(S + V3(q.x, -2.6, q.z)) * ANG(0, pi + q.r, sin(t * 1.7 + q.f) * 0.09)) end
		for _, c in ch do
			local x = (c.x + t * c.v + 75) % 150 - 75
			for _, q in c.l do q.p.CFrame = CF(S + V3(x + q.x, c.y + q.y, c.z)) end
		end
		slonce.Size = V3(15, 15, 15) * (1 + sin(t * 2) * 0.03)
		-- biedronka chodzi po rancie podestu, przodem do kierunku marszu
		local a = t * 0.24
		M.ustaw(bi, CF(S + V3(sin(a) * 14.4, 0 + math.abs(sin(t * 9)) * 0.12, cos(a) * 14.4)) * ANG(0, a - pi / 2, 0))
	end
end
-- 9. noc przed gabinetem: księżyc, zielona mgła i pary oczu, które mrugają z ciemności
BUDUJ.transporterek = function(f, S)
	local ls = Random.new(12)
	czesc(f, V3(17, 17, 17), hex("#FFF1C0"), CF(S + V3(-30, 26, -86)), { ksztalt = KULA, material = Enum.Material.Neon })
	for _ = 1, 26 do local r = ls:NextNumber(0.25, 0.6); czesc(f, V3(r, r, r), hex("#E9D8FF"), CF(S + V3(ls:NextNumber(-80, 80), ls:NextNumber(4, 56), ls:NextNumber(-98, -80))), { ksztalt = KULA, material = Enum.Material.Neon }) end
	-- czarne wzgórza i krzywe drzewa
	for _, q in { { -44, -30, -74, 96, 56 }, { 44, -32, -78, 104, 62 }, { 0, -36, -64, 84, 50 } } do czesc(f, V3(q[4], q[5], 34), hex("#1E1238"), CF(S + V3(q[1], q[2], q[3])), { kula = true }) end
	-- oczy w ciemności
	local ocz = {}
	for i, q in { { -30, 17, -30, 1.2, "#FFE46B" }, { 31, 19, -32, 1.3, "#9CFF6B" }, { -17, 15, -34, 0.9, "#9CFF6B" }, { 15, 14, -36, 0.85, "#FF9AD0" }, { -37, 7, -38, 1.2, "#FF9A3D" }, { 38, 8, -34, 1, "#FFE46B" }, { 6, 21, -40, 0.7, "#8CE8FF" } } do
		local p = {}
		for j = 1, 2 do
			p[j] = czesc(f, V3(2, 2.3, 0.8) * q[4], hex(q[5]), CF(S), { kula = true, material = Enum.Material.Neon })
			p[j + 2] = czesc(f, V3(0.55, 1.7, 0.7) * q[4], hex("#120A1E"), CF(S), { kula = true })
		end
		ocz[i] = { p = p, x = q[1], y = q[2], z = q[3], s = q[4], f = i * 1.37, m = 1 }
	end
	-- gabinet nocą: słój, bandaż i klepsydra przy podeście
	rzecz(f, "sloik_w", CF(S + V3(-14.4, -2.6, -8.5)) * ANG(0, pi + 0.35, 0), 0.62)
	rzecz(f, "klepsydra_w", CF(S + V3(14.8, -2.6, -8.6)) * ANG(0, pi - 0.3, 0), 0.6)
	rzecz(f, "kosc_w", CF(S + V3(-11.4, -2.5, -3.4)) * ANG(0, pi + 0.7, 0), 0.24)
	rzecz(f, "rolka_w", CF(S + V3(11.6, -2.5, -3.8)) * ANG(0, pi - 0.5, 0), 0.38)
	-- mgła przy ziemi i świecący brzeg
	local mg = {}
	for i = 1, 8 do mg[i] = { p = M.krag(ls:NextNumber(18, 30), 0.5, hex("#7BE07A"), f), x = ls:NextNumber(-34, 34), z = ls:NextNumber(-26, -10), f = i * 0.8 }; mg[i].p.Transparency = 0.8 end
	local br = {}
	for i = 1, 30 do
		local a = i / 30 * pi * 2
		br[i] = czesc(f, V3(1.9, 0.5, 0.5), hex("#9CFF6B"), CF(S + V3(cos(a) * 15.6, -0.35, sin(a) * 15.6)) * ANG(0, -a + pi / 2, 0), { material = Enum.Material.Neon })
	end
	return function(_, t)
		for i, q in ocz do
			local v = (t * 0.9 + q.f * 2.3) % 3.4
			local m = if v < 0.13 or (v > 0.3 and v < 0.42 and i % 2 == 0) then 0.06 else 1
			local px, py = sin(t * 0.7 + q.f) * 0.34, cos(t * 0.5 + q.f) * 0.18
			for j = 1, 2 do
				local x = q.x + (j - 1.5) * 2.5 * q.s
				local y = q.y + sin(t * 0.8 + q.f) * 0.5
				q.p[j].Size = V3(2, 2.3 * m, 0.8) * q.s
				q.p[j + 2].Size = V3(0.55, 1.7 * m, 0.7) * q.s
				q.p[j].CFrame = CF(S + V3(x, y, q.z))
				q.p[j + 2].CFrame = CF(S + V3(x + px * q.s, y + py * q.s * m, q.z + 0.35 * q.s))
			end
		end
		for _, q in mg do q.p.CFrame = CF(S + V3(q.x + sin(t * 0.35 + q.f) * 5, -2.1 + sin(t * 0.6 + q.f) * 0.5, q.z)) end
		for i, p in br do p.Color = Color3.fromHSV(0.27, 0.35 + 0.35 * (0.5 + 0.5 * sin(t * 2.4 + i * 0.42)), 1) end
	end
end

-- pokazuje dekoracje pudła o danym id (resztę chowa)
-- półka z kubkami: deska na linach, dookoła kuchenne graty (kubki i kota stawia samo przedstawienie)
BUDUJ.polka = function(f, S)
	local drewno, jasne, lina = hex("#C07C3F"), hex("#E3A661"), hex("#FFE9C4")
	czesc(f, V3(32, 0.9, 6.2), drewno, CF(S + V3(0, 6.65, -0.7)), { cien = true })
	czesc(f, V3(32, 0.98, 0.98), jasne, CF(S + V3(0, 6.65, 2.4)), { ksztalt = WALEC, cien = true })
	czesc(f, V3(32, 0.98, 0.98), jasne, CF(S + V3(0, 6.65, -3.8)), { ksztalt = WALEC })
	for _, x in { -12.6, 12.6 } do
		for _, z in { 2, -3.4 } do czesc(f, V3(40, 0.34, 0.34), lina, CF(S + V3(x, 27, z)) * STOJ, { ksztalt = WALEC }) end
		czesc(f, V3(0.9, 0.34, 7.2), lina, CF(S + V3(x, 6.05, -0.7)), {})
	end
	for _, q in { { "mleko", -15.8, -9, 0.25, 0.9 }, { "platki", -22, -12, 0.5, 1 }, { "miska", 14.8, -7, -0.4, 0.5 }, { "ciastka", 21.5, -11, -0.5, 0.95 } } do
		rzecz(f, q[1], CF(S + V3(q[2], -2.6, q[3])) * ANG(0, q[4], 0), q[5])
	end
	local ze = rzecz(f, "zegar", CF(S), 0.24)
	return function(_, t)
		M.ustaw(ze, CF(S + V3(-20.5, 13.5 + sin(t * 1.3) * 0.4, -14)) * ANG(0, pi, sin(t * 2.2) * 0.09))
	end
end
function Sc.pokaz(nr: string, S: Vector3, rodzic: Instance)
	for i, q in gotowe do q.f.Parent = if i == nr then rodzic else nil end
	if not gotowe[nr] then
		local f = Instance.new("Folder")
		f.Name = "dekoracje" .. nr
		local ok, k = pcall(BUDUJ[nr], f, S)
		if not ok then warn("[scena]", k); k = nil end
		f.Parent = rodzic
		gotowe[nr] = { f = f, krok = k }
	end
	Sc.teraz = gotowe[nr]
end
function Sc.byla(nr: string): boolean return gotowe[nr] ~= nil end
function Sc.krok(dt: number, t: number) if Sc.teraz and Sc.teraz.krok then Sc.teraz.krok(dt, t) end end
return Sc
