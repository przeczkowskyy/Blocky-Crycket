--!native
-- Bramkarz: ten sam rudy kot w turkusie, z pianą na barkach i goglami na czole (DaneBramkarza.luau). Kości, ręce, nogi i portret bierze z Kot.luau, ma własne pozy.
-- Układ: `ox` w prawo na ekranie wzdłuż bramki, `oz` z bramki ku strzelcowi. Prawa łapa kota jest po lewej stronie ekranu.
local L = require(script.Parent.Klocki)
local Kot = require(script.Parent.Kot)
local Dane = require(script.Parent.DaneBramkarza)
local Czas = require(script.Parent.Czas)
local Fala = require(script.Parent.CzasFali)
local gladko, klucze, mix, udzial = L.gladko, L.klucze, L.mix, L.udzial
local V3, CF = Vector3.new, CFrame.new
local sin, cos, rad, max, min = math.sin, math.cos, math.rad, math.max, math.min
local P = setmetatable({}, { __index = Kot })
P.__index = P

-- czas, w bok, w przód, wysokość bioder, obrót, pochylenie, przechył w bok, skręt barków, prawa ręka (przód, bok, łokieć), lewa ręka, głowa: obrót, pochylenie; uszy
local CIALO = {
	{ 0.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
	{ 0.50, 2.28, 1.30, 0.92, 2, 14, 5, 2, 30, 52, 28, 18, 44, 40, 3, 4, 0 },
	{ 1.00, 1.72, 1.30, 0.97, -2, 12, -5, -2, 18, 44, 40, 30, 52, 28, -3, 4, 0 },
	{ 1.50, 2.25, 1.30, 0.91, 2, 14, 4, 2, 30, 54, 26, 20, 46, 38, 3, 4, 0 },
	{ 1.95, 2.00, 1.30, 0.97, 0, 10, 0, 0, 30, 62, 16, 30, 62, 16, 0, 4, 0 },
	{ 2.22, 2.00, 1.30, 1.07, 0, 0, 0, 0, 50, 86, 6, 50, 86, 6, 0, 8, -4 }, -- rozkłada rękawice
	{ 2.45, 2.00, 1.30, 0.98, 0, 10, 0, 0, 88, -30, 14, 88, -30, 14, 0, 0, -12 }, -- klaśnięcie
	{ 2.62, 2.00, 1.30, 0.90, 0, 13, 0, 0, 98, -18, 34, 98, -18, 34, 0, -4, -10 },
	{ 2.96, 2.00, 1.30, 1.16, 0, -10, 0, 0, 174, 14, 6, 174, 14, 6, 0, 18, -2 }, -- rękawice do księżyca
	{ 3.32, 2.00, 1.30, 1.11, 1, -7, 2, 2, 166, 22, 12, 170, 18, 8, 2, 16, 0 },
	{ 3.70, 2.00, 1.30, 1.17, -1, -11, -2, -2, 176, 12, 4, 172, 16, 6, -2, 19, 0 },
	{ 4.08, 2.00, 1.30, 1.12, 0, -9, 1, 0, 170, 18, 10, 170, 18, 10, 0, 16, 0 },
	{ 4.44, 2.00, 1.10, 1.18, 0, -19, 0, 0, 200, 14, 18, 200, 14, 18, 0, 14, -8 }, -- zamach
	{ 4.86, 2.00, 1.80, 0.86, 0, 26, 0, 0, 82, 10, 2, 82, 10, 2, 0, -8, -16 }, -- obie rękawice w dół
	{ 5.00, 2.00, 1.90, 0.90, 0, 20, 0, 0, 78, 12, 6, 78, 12, 6, 0, -4, -12 },
	{ 5.12, 2.00, 1.55, 0.85, 0, 6, 0, 0, 84, 12, 24, 84, 12, 24, 0, 0, -20 },
	{ 5.55, 2.00, 1.62, 0.88, 0, 14, 0, 0, 90, 8, 12, 90, 8, 12, 0, 0, -16 },
	{ 10.30, 2.00, 1.62, 0.88, 0, 14, 0, 0, 90, 8, 12, 90, 8, 12, 0, 0, -16 },
}
-- czas, w bok, wysokość kostki, w przód, obrót stopy, wolna (idzie za miednicą) 0–1, siad 0–1
local STOPY = { -- prawa, lewa
	{ { 0, 1.22, 0.29, 1.55, -22, 0, 0 }, { 10.3, 1.22, 0.29, 1.55, -22, 0, 0 } },
	{ { 0, 2.78, 0.29, 1.45, 22, 0, 0 }, { 10.3, 2.78, 0.29, 1.45, 22, 0, 0 } },
}
local SKOKI
local WYD = { { 0, 0 }, { 1, 0 } } -- o ile wyciągają się ręce
local function dodaj(tab, nowe) for _, w in nowe do table.insert(tab, w) end end
if Czas.GOL then
	dodaj(CIALO, {
		{ 10.60, 2.00, 1.50, 0.88, 0, 10, 0, 0, 90, 10, 16, 90, 10, 16, 0, 0, -20 },
		{ 10.86, 2.04, 1.32, 0.84, 0, 4, 0, 0, 84, 14, 28, 84, 14, 28, 0, 4, -24 },
		{ 10.98, 2.20, 1.00, 1.10, 4, -14, 0, 0, 108, 44, 10, 108, 44, 10, 0, 6, -28 }, -- odrzut
		{ 11.22, 2.85, -0.35, 2.05, 8, -56, 4, 0, 126, 54, 0, 126, 54, 0, 0, -6, -26 },
		{ 11.50, 3.25, -1.40, 0.74, 10, -28, 0, 0, 66, 58, 10, 66, 58, 10, 0, -4, -20 },
		{ 11.66, 3.30, -1.50, 0.62, 10, -18, 0, 0, 36, 50, 16, 36, 50, 16, 0, -8, -20 },
		{ 12.10, 3.30, -1.50, 0.62, 10, -4, 0, 0, -30, 30, 8, -30, 30, 8, 0, -16, -28 }, -- siedzi
		{ 12.36, 3.30, -1.50, 0.62, 10, -2, 0, 0, -30, 30, 8, -30, 30, 8, 14, -14, -28 },
		{ 12.66, 3.30, -1.50, 0.62, 10, -6, 0, 0, -32, 32, 8, -32, 32, 8, 0, 20, -12 }, -- patrzy w górę
		{ 12.90, 3.30, -1.50, 0.57, 10, 14, 0, 0, -8, 44, 20, -8, 44, 20, 0, -20, -36 }, -- wiadro wody na głowę
		{ 13.12, 3.30, -1.50, 0.62, 10, 4, 0, 0, -20, 40, 14, -20, 40, 14, 4, -14, -36 },
		{ 13.46, 3.30, -1.50, 0.62, 10, 2, 3, 0, -26, 32, 10, -26, 32, 10, -6, -10, -34 },
		{ 13.74, 3.30, -1.50, 0.64, 10, 16, 0, 0, 24, 26, 50, 24, 26, 50, 0, -16, -34 }, -- zbiera się
		{ 14.00, 3.30, -1.45, 0.66, 10, 18, 0, 0, 20, 34, 40, 20, 34, 40, 0, -10, -30 },
		{ 14.30, 3.20, -1.00, 0.82, 6, 26, 0, 0, 30, 28, 30, 30, 28, 30, 0, -10, -16 },
		{ 14.70, 2.90, -0.20, 1.06, 2, 8, 0, 0, 10, 22, 24, 10, 22, 24, 0, 0, -8 },
		{ 15.25, 2.35, 0.85, 1.05, 0, 8, 3, 0, 16, 34, 30, 20, 30, 34, 0, 2, -2 },
		{ 16.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
	})
	dodaj(STOPY[1], { { 10.86, 1.22, 0.29, 1.55, -22, 0, 0 }, { 11.04, 1.6, 0.8, 0.9, -10, 1, 0 }, { 11.46, 2.5, 0.29, 0.1, 0, 1, 1 }, { 13.86, 2.5, 0.29, 0.1, 0, 1, 1 }, { 14.22, 2.55, 0.29, -0.55, 0, 0, 0 },
		{ 14.50, 2.55, 0.29, -0.55, 0, 0, 0 }, { 14.72, 2.1, 0.60, 0.25, 0, 0, 0 }, { 14.92, 1.75, 0.29, 0.95, -8, 0, 0 }, { 15.22, 1.75, 0.29, 0.95, -8, 0, 0 }, { 15.42, 1.45, 0.50, 1.3, -16, 0, 0 }, { 15.60, 1.22, 0.29, 1.55, -22, 0, 0 }, { 16, 1.22, 0.29, 1.55, -22, 0, 0 } })
	dodaj(STOPY[2], { { 10.86, 2.78, 0.29, 1.45, 22, 0, 0 }, { 11.04, 2.9, 0.8, 0.8, 10, 1, 0 }, { 11.46, 3.8, 0.29, 0.1, 0, 1, 1 }, { 13.86, 3.8, 0.29, 0.1, 0, 1, 1 }, { 14.22, 3.75, 0.29, -0.65, 10, 0, 0 },
		{ 14.80, 3.75, 0.29, -0.65, 10, 0, 0 }, { 15.02, 3.35, 0.60, 0.4, 14, 0, 0 }, { 15.24, 2.95, 0.29, 1.2, 18, 0, 0 }, { 15.62, 2.95, 0.29, 1.2, 18, 0, 0 }, { 15.80, 2.86, 0.42, 1.35, 20, 0, 0 }, { 15.95, 2.78, 0.29, 1.45, 22, 0, 0 }, { 16, 2.78, 0.29, 1.45, 22, 0, 0 } })
	SKOKI = {}
else
	dodaj(CIALO, {
		{ 10.62, 2.00, 1.78, 0.90, 0, 18, 0, 0, 94, 6, 4, 94, 6, 4, 0, -2, -14 },
		{ 11.00, 2.00, 1.95, 0.94, 0, 18, 0, 0, 92, -22, 8, 92, -22, 8, 0, 0, -14 }, -- zamyka rękawice, łapa zamyka się na komecie
		{ 11.20, 2.00, 1.95, 0.76, -14, 14, -4, 0, 40, 34, 40, 40, 34, 40, -8, 8, -6 },
		{ 11.44, 1.45, 2.15, 1.72, -30, 2, -10, 0, 74, 56, 16, 74, 56, 16, 16, 8, -14 }, -- wskakuje bokiem na falę
		{ 11.70, 0.30, 2.30, 2.06, -38, 12, -14, 0, 94, -4, 8, 94, -4, 8, 20, 2, -18 }, -- wyjmuje piłkę z wody
		{ 11.98, -0.85, 2.30, 1.72, -38, 8, -10, 0, 74, -4, 12, 74, -4, 12, 24, 4, -14 },
		{ 12.30, -1.80, 2.20, 1.10, -34, 6, 12, 0, 72, -4, 12, 72, -4, 12, 22, 2, -8 }, -- hamuje
		{ 12.62, -2.15, 1.95, 0.82, -18, 15, 5, 0, 66, -4, 10, 66, -4, 10, 12, 0, -2 },
		{ 12.94, -2.10, 1.75, 0.82, 0, 14, 0, 0, 60, -4, 10, 60, -4, 10, 0, 0, 0 },
		{ 13.20, -2.10, 1.75, 1.14, 0, -8, 0, 0, 176, 0, 0, 176, 0, 0, 0, 14, 6 }, -- skok z piłką nad głową
		{ 13.52, -2.10, 1.75, 0.92, 0, 2, 0, 0, 172, 0, 8, 172, 0, 8, 0, 8, 2 },
		{ 13.80, -2.10, 1.75, 1.12, 0, -6, 0, 0, 176, 0, 2, 176, 0, 2, 0, 12, 4 },
		{ 14.14, -2.05, 1.65, 1.02, 0, -16, 0, 0, 204, -4, 30, 204, -4, 30, 0, 8, 0 },
		{ 14.35, -2.00, 2.00, 1.04, 0, 14, 0, 0, 132, -4, 4, 132, -4, 4, 0, 2, -8 }, -- wyrzut
		{ 14.56, -1.95, 2.05, 0.98, 0, 20, 0, 0, 66, 6, 10, 66, 6, 10, 0, 4, -2 },
		{ 14.86, -1.60, 1.80, 1.06, 0, 8, 4, 0, 26, 30, 26, 26, 30, 26, 0, 4, 0 },
		{ 15.20, -0.20, 1.50, 0.99, 6, 10, 7, 0, 24, 44, 30, 20, 40, 36, -4, 4, 0 },
		{ 15.60, 1.45, 1.35, 1.01, 5, 10, 5, 0, 24, 46, 32, 22, 44, 34, -3, 4, 0 },
		{ 16.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
	})
	dodaj(STOPY[1], { { 11.22, 1.22, 0.29, 1.55, -22, 0, 0 }, { 11.42, 0.72, 1.32, 2.15, -60, 0, 0 }, { 11.70, -0.42, 1.36, 2.30, -78, 0, 0 }, { 11.98, -1.56, 1.02, 2.30, -78, 0, 0 }, { 12.30, -2.50, 0.42, 2.15, -70, 0, 0 }, { 12.50, -2.84, 0.29, 1.95, -44, 0, 0 }, { 12.76, -2.80, 0.29, 1.85, -18, 0, 0 },
		{ 14.80, -2.80, 0.29, 1.85, -18, 0, 0 }, { 15.00, -1.9, 0.55, 1.7, -12, 0, 0 }, { 15.18, -0.95, 0.29, 1.6, -14, 0, 0 }, { 15.40, -0.95, 0.29, 1.6, -14, 0, 0 }, { 15.58, 0.3, 0.55, 1.58, -14, 0, 0 }, { 15.76, 1.22, 0.29, 1.55, -22, 0, 0 }, { 16, 1.22, 0.29, 1.55, -22, 0, 0 } })
	dodaj(STOPY[2], { { 11.26, 2.78, 0.29, 1.45, 22, 0, 0 }, { 11.48, 2.02, 1.32, 1.95, -30, 0, 0 }, { 11.70, 0.98, 1.34, 2.20, -62, 0, 0 }, { 11.98, -0.14, 0.98, 2.20, -62, 0, 0 }, { 12.30, -1.10, 0.40, 2.05, -50, 0, 0 }, { 12.52, -1.44, 0.29, 1.80, -14, 0, 0 }, { 12.78, -1.42, 0.29, 1.65, 18, 0, 0 },
		{ 14.62, -1.42, 0.29, 1.65, 18, 0, 0 }, { 14.82, -0.5, 0.55, 1.6, 14, 0, 0 }, { 15.00, 0.75, 0.29, 1.5, 16, 0, 0 }, { 15.22, 0.75, 0.29, 1.5, 16, 0, 0 }, { 15.40, 1.9, 0.55, 1.47, 18, 0, 0 }, { 15.58, 2.78, 0.29, 1.45, 22, 0, 0 }, { 16, 2.78, 0.29, 1.45, 22, 0, 0 } })
	SKOKI = { { 13.02, 13.46, 1.05 } }
	WYD = { { 11.16, 0 }, { 11.45, 0.30 }, { 11.70, 0.60 }, { 11.98, 0.24 }, { 12.94, 0.18 }, { 13.18, 0.85 }, { 14.05, 0.85 }, { 14.35, 0.40 }, { 14.60, 0 } }
end

function P.nowy(dom, skala, wzor)
	local s = setmetatable(Kot.nowy(dom, skala, wzor, Dane), P)
	s.rekawy = {}
	for i = 1, if wzor then 0 else 2 do -- rękaw widoczny tylko przy wyciągniętych rękach
		local p = Instance.new("Part")
		p.Name, p.Material, p.Color, p.Transparency = "Rekaw", Enum.Material.SmoothPlastic, Color3.fromRGB(23, 163, 166), 1
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Parent = dom
		s.rekawy[i] = p
	end
	return s
end
-- otrzepuje się jak kot: szybki skręt barków, głowa goni z opóźnieniem; −1…1 i siła 0–1
local OT = Czas.OTRZ or 1e3
function P.trzes(t)
	local e = gladko(OT, OT + 0.14, t) * (1 - gladko(OT + 0.66, OT + 0.95, t))
	if e <= 0 then return 0, 0, 0 end
	local w = 2 * math.pi * 5.4 * (t - OT)
	return e * sin(w), e * sin(w - 0.9), e
end
function P:ustaw_miejsce(cf) self.baza = cf end -- X: w prawo na ekranie, Z: ku strzelcowi

-- cała poza w chwili t (bez ruszania części)
function P:_poza(t)
	t %= Czas.D
	local k = {}
	for i = 2, 17 do k[i] = klucze(CIALO, t, i) end
	local tr, tg = P.trzes(t)
	k[8] += 26 * tr
	k[15] += 21 * tr + 27 * tg
	k[7] += 5 * tg
	local K, ox, oz, O = self.k, self.baza.XVector, self.baza.ZVector, self.baza.Position
	local sk = 0
	for _, s in SKOKI do
		local x = udzial(s[1], s[2], t)
		sk += s[3] * 4 * x * (1 - x)
	end
	local W = 2 * math.pi / Czas.D
	local od = sin(t * W * 9) * 0.02
	local alfa = rad(k[5])
	local przod = oz * cos(alfa) + ox * sin(alfa)
	local R = {}
	R.LowerTorso = CFrame.lookAlong(O + ox * k[2] + oz * k[3] + V3(0, k[4] + sk + od, 0), przod) * CFrame.Angles(0, 0, rad(k[7])) * CFrame.Angles(rad(-k[6] * 0.35), 0, 0)
	R.UpperTorso = R.LowerTorso * self:_od("LowerTorso", "UpperTorso") * CFrame.Angles(rad(-k[6] * 0.75), rad(k[8]), 0)
	R.Head = R.UpperTorso * self:_od("UpperTorso", "Head") * CFrame.Angles(0, rad(-k[8] * 0.8 + k[15]), 0) * CFrame.Angles(rad(k[6] * 0.85 + k[16]), 0, 0)
	local wyd = klucze(WYD, t, 2)
	self:_reka(R, "Right", k[9], k[10], k[11], wyd)
	self:_reka(R, "Left", k[12], k[13], k[14], wyd)
	return R, k, przod, sk, wyd
end
-- piłka między rękawicami w chwili t
function P:pilka(t)
	local R = self:_poza(t)
	local K = self.k
	local a, b = R.RightHand, R.LeftHand
	return (a.Position + b.Position) / 2 - (a.YVector + b.YVector) * (0.24 * K)
end

function P:ustaw(t)
	t %= Czas.D
	local K = self.k
	local R, k, przod, sk, wyd = self:_poza(t)
	for i, n in { "Right", "Left" } do
		local a, b, p = R[n .. "UpperArm"].Position, R[n .. "Hand"].Position, self.rekawy[i]
		p.Transparency = if wyd < 0.05 then 1 else 0
		if wyd >= 0.05 then
			p.Size = V3(0.34 * K, (b - a).Magnitude, 0.34 * K)
			local y = (a - b).Unit
			p.CFrame = CFrame.fromMatrix((a + b) / 2, y:Cross(R.UpperTorso.LookVector).Unit, y)
		end
	end
	self.glowaCF = R.Head
	do -- gogle: po wiadrze wody przekrzywione, otrzepanie odrzuca je na miejsce
		local kr = Czas.GOL and gladko(Fala.WIADRO, Fala.WIADRO + 0.10, t) * (1 - gladko(OT + 0.55, OT + 0.90, t)) or 0
		local sr = V3(0, 1.36 * K, 0)
		R.Gogle = R.Head * CF(sr + V3(0.05, -0.10, -0.02) * (K * kr)) * CFrame.Angles(rad(-5 * kr), 0, rad(17 * kr)) * CF(-sr)
	end
	self:_dodatki(R, t * 2 * Kot.DLUGOSC / Czas.D, k[17] + 16 * (P.trzes(t)), 0) -- dwa pełne przebiegi na pętlę, żeby ogon i uszy nie skoczyły na szwie
	do -- oczy: radość po obronie; po wiadrze wody zaciśnięte na krzyż, potem obrażone
		local mokro = if Czas.GOL then gladko(Fala.WIADRO - 0.02, Fala.WIADRO + 0.03, t) * (1 - gladko(13.40, 13.50, t)) + gladko(OT - 0.05, OT + 0.05, t) * (1 - gladko(14.55, 14.70, t)) else 0
		local z = if Czas.GOL then max(mokro, 0.42 * gladko(13.36, 13.50, t) * (1 - gladko(14.75, 15.0, t))) else gladko(12.86, 13.0, t) * (1 - gladko(14.0, 14.12, t))
		z = max(z, if math.abs(t - 0.78) < 0.07 or math.abs(t - 15.3) < 0.07 then 0.5 else 0)
		for _, o in self.oczy do
			local h = 0.52 * z
			for _, p in { o.lid, o.a, o.b } do p.Transparency = if z < 0.03 then 1 else 0 end
			o.lid.Size = V3(0.42, max(0.02, h), 0.05) * K
			o.lid.CFrame = R.Head * CF(V3(o.x, 1.13 - h / 2, -0.825) * K)
			local st = if o.x > 0 then 1 else -1
			for q, p in { o.a, o.b } do
				local zn = if q == 1 then -1 else 1
				if mokro > 0.5 then -- „> <”: dwie kreski schodzą się przy nosie
					p.CFrame = R.Head * CF(V3(o.x + 0.02 * st, 0.90 + zn * 0.062, -0.852) * K) * CFrame.Angles(0, 0, rad(st * zn * 27))
				else
					p.CFrame = R.Head * CF(V3(o.x + zn * 0.095, 1.13 - h * 0.56 - 0.01, -0.852) * K) * CFrame.Angles(0, 0, rad(-zn * 32 * gladko(0.75, 1, z)))
				end
			end
		end
	end
	local ox, oz, O = self.baza.XVector, self.baza.ZVector, self.baza.Position
	local mied = R.LowerTorso
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local tor = STOPY[i]
		local wol, siad = klucze(tor, t, 6), klucze(tor, t, 7)
		local plan = O + ox * klucze(tor, t, 2) + oz * klucze(tor, t, 4) + V3(0, klucze(tor, t, 3) + sk * 0.95, 0)
		local wisi = mied * (V3(0.33 * z, -0.47 - 0.05 * z, 0.10 + 0.12 * z) * K):Lerp(V3(0.40 * z, -0.06, -0.52) * K, siad)
		local st, kol = self:_noga(R, n, plan:Lerp(wisi, wol))
		local as = rad(klucze(tor, t, 5))
		local A = CFrame.lookAlong(st, oz * cos(as) + ox * sin(as)) * CFrame.Angles(rad(-26 * min(1, sk * 1.4 + 1.6 * max(0, klucze(tor, t, 3) - 0.29) * (1 - wol))), 0, 0)
		local y = (kol - st).Unit
		local look = mied.LookVector:Lerp(mied.UpVector, siad)
		local x = look:Cross(y)
		local B = if x.Magnitude > 0.05 then CFrame.fromMatrix(st, x.Unit, y) else A
		R[n .. "Foot"] = A:Lerp(B, wol)
	end
	self:_poloz(R)
end
return P
