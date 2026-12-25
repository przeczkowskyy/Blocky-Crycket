--!native
--!optimize 2
-- BRAMKARZ BEZ SKILLA: broni samymi rękawicami (Bramkarz.luau). Tu jest tylko kurz spod nóg, błysk na rękawicach i odpowiedzi dla strzału:
--   pilka(t, bramkarz) od SM do WRACA (obrona), lapy(t), nadgarstki(t), tulow(t), BRYLA — wszystko liczone z tej samej pozy, którą widać.
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local gladko, udzial, wyjscie, los = L.gladko, L.udzial, L.wyjscie, L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi = math.sin, math.cos, math.max, math.min, math.exp, math.pi
local TAU, Y = 2 * pi, Vector3.yAxis
local M = {}
M.__index = M

local GOL, SZYBKO = Czas.GOL, Czas.SZYBKO
local KL, KON, WRACA = Czas.KL, Czas.KON, Czas.WRACA
local PCHA = if GOL then Czas.KR else Czas.SM
local BRAMA, PK = U.BRAMA, U.PK
local KREM, BIEL, BLEKIT = RGB(255, 238, 208), RGB(255, 252, 244), RGB(150, 216, 255)
local PAD = if SZYBKO then (if GOL then 2.76 else 2.72) else (if GOL then 11.48 else 12.10) -- bramkarz uderza o murawę
local kot -- bramkarz tej pary; strzał pyta o jego łapy przez funkcje modułu

---------------------------------------------------------------- odpowiedzi dla strzału
local function dlon(R, n) return R[n .. "Hand"] * V3(0, -0.24 * kot.k, 0) end
function M.lapy(t) -- prawa i lewa rękawica: +Y ku palcom, +Z ku piłce
	local R = kot:_poza(t)
	local w = {}
	local srodek = (dlon(R, "Right") + dlon(R, "Left")) / 2
	local ku = if t <= PCHA then PK - srodek else BRAMA.ZVector
	for i, n in { "Right", "Left" } do
		local p, y = dlon(R, n), -R[n .. "Hand"].YVector
		local z = ku - y * ku:Dot(y)
		z = if z.Magnitude > 0.05 then z.Unit else R[n .. "Hand"].ZVector
		w[i] = CFrame.fromMatrix(p, y:Cross(z), y, z)
	end
	return w
end
function M.nadgarstki(t) -- przedramiona
	local R = kot:_poza(t)
	local w = {}
	for i, n in { "Right", "Left" } do
		local a, b = R[n .. "LowerArm"].Position, dlon(R, n)
		local y = (b - a).Unit
		local x = BRAMA.XVector - y * BRAMA.XVector:Dot(y)
		x = if x.Magnitude > 0.05 then x.Unit else R[n .. "LowerArm"].XVector
		w[i] = { cf = CFrame.fromMatrix((a + b) / 2, x, y), bok = 0.46, dl = max(1.1, (b - a).Magnitude) }
	end
	return w
end
function M.tulow(t) return kot:_poza(t).LowerTorso * CF(0, 1.35, 0) end
M.BRYLA = V3(3.9, 5.2, 2.9) -- cały kotek: tyle owija strzał, który zaciska się na obronie
M.WSTRZASY = { { PAD, 0.08 } }

---------------------------------------------------------------- piłka po obronie: cały czas w rękawicach, potem wyrzut do strzelca
local rece, rzut -- gdzie są rękawice, gdy obrona przejmuje piłkę i gdy ją wyrzuca
function M.pilka(t, bramkarz)
	kot = kot or bramkarz
	if t < Czas.RZUT then
		rece = rece or bramkarz:pilka(PCHA)
		return bramkarz:pilka(t) + (PK - rece) * (1 - gladko(PCHA, Czas.LAP, t))
	end
	rzut = rzut or bramkarz:pilka(Czas.RZUT)
	local C = V3(U.B0.X, U.RP, U.B0.Z)
	local x = udzial(Czas.RZUT, WRACA, t)
	return rzut:Lerp(C, x) + Y * (4.6 * x * (1 - x) * (1 - 0.15 * x))
end

---------------------------------------------------------------- kurz spod nóg i spod padającego kotka
local PYL = {} -- { chwila, miejsce, prędkość, wielkość, życie, barwa }
do
	local ziarno = 40
	local function pyl(ile, t0, p, v, rozrzut, w, zyje)
		for _ = 1, ile do
			ziarno += 1
			local a, b, c = los(ziarno, 1.3), los(ziarno, 2.7), los(ziarno, 4.1)
			local f = a * TAU
			table.insert(PYL, { t0 + 0.05 * b, BRAMA * (p + V3(cos(f), 0.2 * c, sin(f)) * (0.3 * w)), BRAMA:VectorToWorldSpace(v + V3(cos(f) * rozrzut, (0.3 + 0.6 * b) * rozrzut, sin(f) * rozrzut)), w * (0.65 + 0.6 * c), zyje * (0.75 + 0.5 * b), if c > 0.5 then KREM else BIEL })
		end
	end
	if SZYBKO then
		pyl(7, 1.98, V3(1.2, 0.15, 1.5), V3(2.5, 0, 0), 2.4, 0.66, 0.55) -- wybicie
		pyl(10, PAD, V3(if GOL then -2.6 else -2.2, 0.15, 2.0), V3(-2.2, 0, 1), 3.4, 0.80, 0.62) -- upadek
	else
		pyl(5, 4.70, V3(2.4, 0.12, 3.3), V3(0.8, 0, -1.6), 1.6, 0.50, 0.50)
		pyl(6, KON + 0.02, V3(2.5, 0.12, 3.3), V3(1.4, 0, -2.2), 2.0, 0.60, 0.55) -- piłka wpycha go w murawę
		if GOL then
			pyl(10, PAD, V3(4.7, 0.15, 3.0), V3(1.8, 0, -0.5), 3.2, 0.80, 0.62)
		else
			pyl(7, 11.34, V3(2.0, 0.15, 3.4), V3(2.4, 0, 0), 2.4, 0.66, 0.55)
			pyl(10, PAD, V3(-2.0, 0.15, 2.7), V3(-2.4, 0, 0.6), 3.4, 0.80, 0.62)
		end
	end
end
local ILE_NOG = if SZYBKO then 0 else 6 -- w siłowaniu kurz sypie się spod stóp
local function pylek(i, t)
	if i <= #PYL then
		local x = PYL[i]
		local d = t - x[1]
		if d <= 0 or d >= x[5] then return nil end
		local s = d / x[5]
		return x[2] + x[3] * ((1 - exp(-5 * d)) / 5) + Y * (0.35 * d), x[4] * gladko(-0.05, 0.22, s) * (1 - gladko(0.35, 1, s)), x[6]
	end
	i -= #PYL
	local okres = 0.70 + 0.16 * los(i, 6.1)
	local fz = (t - KON - 0.2) / okres + i / ILE_NOG
	local obieg, s = math.floor(fz), fz % 1
	local pocz = t - s * okres
	if pocz < KON + 0.15 or pocz > PCHA - 0.1 then return nil end
	local a, b = los(i, obieg + 0.5), los(i, obieg + 2.5)
	local p = if i % 2 == 0 then V3(1.75, 0.10, 3.1) else V3(3.2, 0.10, 3.5)
	local d = s * okres
	return BRAMA * (p + V3(0.8 + 1.8 * a, 0.5 + 0.8 * b, -1.8 - 1.4 * b) * ((1 - exp(-3 * d)) / 3)), 0.40 * gladko(0, 0.2, s) * (1 - gladko(0.35, 1, s)), if i % 3 == 0 then BIEL else KREM
end

function M.nowy(dom, sc)
	kot = sc.bramkarz
	local s = setmetatable({ sc = sc, kulki = {}, obr = {} }, M)
	for i = 1, #PYL + ILE_NOG do
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Size, p.Color, p.Material, p.Transparency = "KurzBramkarza" .. i, Enum.PartType.Ball, V3(0.5, 0.5, 0.5), if i <= #PYL then PYL[i][6] else KREM, Enum.Material.SmoothPlastic, 1
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Parent = true, false, false, false, false, dom
		s.kulki[i] = p
	end
	local m = S.krag({ { 0.72, BLEKIT, 0 }, { 0.87, BLEKIT, 0.30 }, { 0.95, BIEL, 0.70 }, { 1, BLEKIT, 0 } }, 48)
	m.Name, m.Transparency, m.Parent = "KragKlasniecia", 1, dom
	s.obr[1] = { m = m, b = m.Size }
	s.blask = L.Smuga.nowa(sc.kotwica, BIEL, BLEKIT, 0.3, true, 0.7)
	return s
end
function M:schowaj()
	for _, k in self.kulki do k.Transparency = 1 end
	for _, k in self.obr do k.m.Transparency = 1 end
	self.blask:schowaj()
end
function M:plansza() end
function M:ustaw(t, r)
	for i, k in self.kulki do
		local p, w, barwa = pylek(i, t)
		if not p or w < 0.02 then
			k.Transparency = 1
		else
			k.Transparency, k.Size, k.Color = 0, V3(w, w, w), barwa
			k.CFrame = CF(p.X, max(p.Y, 0.3 * w), p.Z)
		end
	end
	-- klaśnięcie rękawic: mały krąg i błysk
	local d = t - KL
	local x = d / 0.42
	local k = self.obr[1]
	if x <= 0 or x >= 1 then
		k.m.Transparency = 1
	else
		local w = 0.5 + 2.0 * wyjscie(x, 3)
		k.m.Transparency = max(0.02, gladko(0.25, 1, x))
		k.m.Size = V3(k.b.X * w, k.b.Y, k.b.Z * w)
		k.m.CFrame = BRAMA * CF(2.0, 2.4, 3.0) * CFrame.Angles(pi / 2, 0, 0)
	end
	local b = if d < -0.04 then 0 elseif d < 0 then gladko(-0.04, 0, d) else exp(-d * 9)
	self.blask:dysk(BRAMA * V3(2.0, 2.4, 2.9), r.prawo, 1.0 + 1.3 * b, if d < 0.6 then 0.55 * b else 0)
end
function M:sila(t)
	local d = t - KL
	return if d < 0 then 0 else 0.2 * exp(-d * 7)
end
return M
