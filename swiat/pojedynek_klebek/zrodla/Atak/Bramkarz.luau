--!native
-- Bramkarz: ten sam rudy kot w zielonej bluzie i tekturowym pancerzu, z ołówkiem za uchem (DaneBramkarza.luau). Kości, ręce, nogi i portret bierze z Kot.luau, ma własne pozy.
-- Układ: `ox` w prawo na ekranie wzdłuż bramki, `oz` z bramki ku strzelcowi. Prawa łapa kota jest po lewej stronie ekranu.
local L = require(script.Parent.Klocki)
local Kot = require(script.Parent.Kot)
local Dane = require(script.Parent.DaneBramkarza)
local Czas = require(script.Parent.Czas)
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
	{ 2.60, 2.00, 1.30, 0.88, 0, 13, 0, 0, 98, -18, 34, 98, -18, 34, 0, -4, -10 },
	{ 2.90, 2.00, 1.30, 1.16, 0, -10, 0, 0, 170, 26, 6, 170, 26, 6, 0, 16, -2 }, -- rękawice w górę, dyryguje pudłami
	{ 3.10, 2.00, 1.30, 0.98, -4, -4, -4, 0, 150, 40, 40, 170, 20, 10, -6, 12, 0 },
	{ 3.34, 2.00, 1.30, 1.12, 4, -8, 4, 0, 172, 22, 6, 148, 42, 44, 6, 14, 0 },
	{ 3.60, 2.00, 1.30, 1.00, -4, -5, -4, 0, 150, 42, 42, 172, 22, 8, -6, 14, 0 },
	{ 3.86, 2.00, 1.30, 1.12, 3, -8, 3, 0, 172, 24, 6, 150, 40, 40, 5, 16, 0 },
	{ 4.08, 2.00, 1.30, 0.94, 0, 0, 0, 0, 140, 46, 50, 140, 46, 50, 0, 14, -4 }, -- głowa siada na miejscu
	{ 4.32, 2.00, 1.25, 1.18, 0, -12, 0, 0, 162, 36, 34, 162, 36, 34, 0, 12, 4 }, -- pręży się razem z tytanem
	{ 4.58, 2.00, 1.10, 1.12, 0, -16, 0, 0, 104, 92, 4, 104, 92, 4, 0, 10, -8 }, -- ten sam zamach: szeroko
	{ 4.86, 2.00, 1.70, 0.90, 0, 22, 0, 0, 90, 22, 8, 90, 22, 8, 0, -6, -16 },
	{ 5.00, 2.00, 1.85, 0.84, 0, 24, 0, 0, 86, -14, 18, 86, -14, 18, 0, -4, -18 }, -- rękawice zamykają się razem z łapami
	{ 5.13, 2.00, 1.50, 0.86, 0, 8, 0, 0, 92, -10, 34, 92, -10, 34, 0, 0, -22 },
	{ 5.55, 2.00, 1.62, 0.88, 0, 16, 0, 0, 90, -12, 22, 90, -12, 22, 0, 0, -16 },
	{ 6.12, 2.00, 1.62, 0.88, 0, 16, 0, 0, 90, -12, 22, 90, -12, 22, 0, 0, -16 },
}
-- czas, w bok, wysokość kostki, w przód, obrót stopy, wolna (idzie za miednicą) 0–1, siad 0–1
local STOPY = { -- prawa, lewa
	{ { 0, 1.22, 0.29, 1.55, -22, 0, 0 }, { 6.12, 1.22, 0.29, 1.55, -22, 0, 0 } },
	{ { 0, 2.78, 0.29, 1.45, 22, 0, 0 }, { 6.12, 2.78, 0.29, 1.45, 22, 0, 0 } },
}
local SKOKI
local WYD = { { 0, 0 }, { 1, 0 } } -- o ile wyciągają się ręce
local function dodaj(tab, nowe) for _, w in nowe do table.insert(tab, w) end end
if Czas.GOL then -- siada przed bramką w (3.0, 1.5)
	dodaj(CIALO, {
		{ 10.30, 2.00, 1.62, 0.88, 0, 16, 0, 0, 90, -12, 22, 90, -12, 22, 0, 0, -16 },
		{ 10.52, 2.00, 1.50, 0.90, 0, 12, 0, 0, 90, -8, 24, 90, -8, 24, 0, 4, -10 },
		{ 10.72, 2.04, 1.20, 1.02, 0, -8, 0, 0, 96, 34, 60, 96, 34, 60, 0, 22, 6 }, -- patrzy w górę na zdziwionego tytana
		{ 10.88, 2.04, 1.20, 0.86, 0, 2, 0, 0, 84, 24, 40, 84, 24, 40, 0, 16, -20 },
		{ 11.00, 2.20, 1.00, 1.10, 4, -14, 0, 0, 108, 44, 10, 108, 44, 10, 0, 6, -28 }, -- odrzut
		{ 11.22, 2.65, 1.10, 2.05, 8, -52, 4, 0, 126, 54, 0, 126, 54, 0, 0, -6, -26 },
		{ 11.50, 2.95, 1.50, 0.74, 10, -28, 0, 0, 66, 58, 10, 66, 58, 10, 0, -4, -20 },
		{ 11.66, 3.00, 1.50, 0.62, 10, -18, 0, 0, 30, 40, 16, 30, 40, 16, 0, -8, -20 },
		{ 12.00, 3.00, 1.50, 0.62, 12, -2, 0, 0, -12, 10, 14, -12, 10, 14, 0, -14, -28 }, -- siedzi, ręce przywiązane do boków
		{ 12.24, 3.00, 1.50, 0.62, 12, 0, 5, 0, -12, 8, 14, -12, 8, 14, 16, -8, -26 }, -- szarpie się z włóczką
		{ 12.44, 3.00, 1.50, 0.62, 12, 0, -5, 0, -12, 8, 14, -12, 8, 14, -14, -4, -24 },
		{ 12.68, 3.00, 1.50, 0.62, 12, -6, 0, 0, -14, 10, 10, -14, 10, 10, 0, 20, -8 }, -- patrzy w górę
		{ 12.90, 3.00, 1.50, 0.56, 12, 12, 0, 0, -6, 16, 20, -6, 16, 20, 0, -16, -36 }, -- pudło na głowę
		{ 13.10, 3.00, 1.50, 0.62, 12, 2, 0, 0, -12, 10, 14, -12, 10, 14, 4, -6, -36 },
		{ 13.32, 3.00, 1.50, 0.63, 12, -4, 3, 0, -12, 8, 12, -12, 8, 12, 10, 10, -30 }, -- wygląda spod pudła
		{ 13.54, 3.00, 1.50, 0.62, 12, -2, -3, 0, -12, 8, 12, -12, 8, 12, -8, 6, -30 },
		{ 13.74, 3.00, 1.50, 0.62, 12, 12, 0, 0, 14, 22, 40, 14, 22, 40, 0, -10, -34 }, -- otrząsa się
		{ 14.00, 3.00, 1.50, 0.66, 12, 10, 0, 0, 24, 52, 30, 24, 52, 30, 0, -6, -30 },
		{ 14.34, 2.95, 1.50, 0.84, 8, 22, 0, 0, 30, 28, 30, 30, 28, 30, 0, -10, -14 },
		{ 14.70, 2.80, 1.45, 1.06, 4, 6, 0, 0, 10, 22, 24, 10, 22, 24, 0, 0, -8 },
		{ 15.25, 2.35, 1.35, 1.05, 0, 8, 3, 0, 16, 34, 30, 20, 30, 34, 0, 2, -2 },
		{ 16.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
	})
	dodaj(STOPY[1], { { 10.86, 1.22, 0.29, 1.55, -22, 0, 0 }, { 11.04, 1.6, 0.8, 1.6, -10, 1, 0 }, { 11.46, 2.3, 0.29, 2.2, 0, 1, 1 }, { 13.90, 2.3, 0.29, 2.2, 0, 1, 1 }, { 14.26, 2.25, 0.29, 1.85, -10, 0, 0 },
		{ 14.80, 2.25, 0.29, 1.85, -10, 0, 0 }, { 14.98, 1.75, 0.55, 1.70, -14, 0, 0 }, { 15.16, 1.22, 0.29, 1.55, -22, 0, 0 }, { 16, 1.22, 0.29, 1.55, -22, 0, 0 } })
	dodaj(STOPY[2], { { 10.86, 2.78, 0.29, 1.45, 22, 0, 0 }, { 11.04, 2.9, 0.8, 1.5, 10, 1, 0 }, { 11.46, 3.7, 0.29, 2.1, 0, 1, 1 }, { 13.90, 3.7, 0.29, 2.1, 0, 1, 1 }, { 14.26, 3.65, 0.29, 1.75, 16, 0, 0 },
		{ 15.10, 3.65, 0.29, 1.75, 16, 0, 0 }, { 15.30, 3.2, 0.55, 1.6, 18, 0, 0 }, { 15.50, 2.78, 0.29, 1.45, 22, 0, 0 }, { 16, 2.78, 0.29, 1.45, 22, 0, 0 } })
	SKOKI = {}
else -- pod planszami przechodzi w bok (6.0, 3.4), żeby tytan miał gdzie usiąść; uderzenie pudła podrzuca go na wieko (1.1, 2.2; siad na 6.1)
	dodaj(CIALO, {
		{ 10.20, 6.00, 3.40, 0.88, -16, 16, 0, 0, 90, -12, 22, 90, -12, 22, -6, 2, -16 },
		{ 10.52, 6.00, 3.40, 0.86, -16, 18, 0, 0, 94, -12, 16, 94, -12, 16, -6, 2, -18 },
		{ 10.80, 6.00, 3.40, 0.78, -16, 24, 0, 0, 84, -10, 30, 84, -10, 30, -6, 0, -20 },
		{ 11.00, 6.00, 3.30, 1.04, -16, -8, 0, 0, 70, 6, 92, 70, 6, 92, -6, 10, -10 }, -- przyciąga rękawice do brzucha razem z tytanem
		{ 11.17, 5.90, 3.30, 0.66, -14, 24, 0, 0, -40, 30, 20, -40, 30, 20, -4, 10, -16 }, -- przysiad
		{ 11.32, 4.90, 3.00, 4.00, -8, -6, 6, 0, 150, 30, 10, 150, 30, 10, 0, 4, -8 }, -- podrzut
		{ 11.47, 2.80, 2.60, 8.10, 0, 10, 0, 0, 124, 40, 20, 124, 40, 20, 0, -8, 4 },
		{ 11.63, 1.20, 2.20, 6.12, 8, 4, 0, 0, 98, 10, 4, 98, 10, 4, 0, 6, -18 }, -- siada na wieku
		{ 11.72, 1.10, 2.20, 5.98, 10, 10, 0, 0, 82, -4, 14, 82, -4, 14, 0, -2, -14 }, -- piłka w rękawicach
		{ 11.92, 1.10, 2.20, 6.20, 12, -5, 0, 0, 66, -4, 22, 66, -4, 22, 0, 8, 2 },
		{ 12.24, 1.10, 2.20, 6.10, 13, 1, 5, 0, 62, -4, 26, 62, -4, 26, 5, 4, 0 },
		{ 12.56, 1.10, 2.20, 6.13, 13, 1, -5, 0, 62, -4, 26, 62, -4, 26, -5, 4, 0 },
		{ 12.84, 1.10, 2.20, 6.04, 12, 6, 0, 0, 70, -4, 30, 70, -4, 30, 0, 0, -6 },
		{ 13.06, 1.10, 2.20, 6.24, 10, -8, 0, 0, 170, 0, 4, 170, 0, 4, 0, 12, 6 }, -- piłka nad głowę
		{ 13.32, 1.10, 2.20, 6.12, 10, -4, 4, 0, 164, 0, 10, 164, 0, 10, 0, 8, 2 },
		{ 13.58, 1.10, 2.20, 6.14, 6, -5, -4, 0, 168, 0, 6, 168, 0, 6, 0, 10, 4 },
		{ 13.88, 1.10, 2.20, 6.10, -4, 4, 0, 0, 112, -4, 26, 112, -4, 26, 0, 2, 0 },
		{ 14.14, 1.10, 2.15, 6.14, -14, -16, 0, 0, 204, -4, 30, 204, -4, 30, 0, 8, 0 },
		{ 14.35, 1.10, 2.25, 6.16, -16, 14, 0, 0, 132, -4, 4, 132, -4, 4, 0, 2, -8 }, -- wyrzut
		{ 14.50, 1.15, 2.20, 6.02, -14, 20, 0, 0, 66, 6, 10, 66, 6, 10, 0, 4, -4 },
		{ 14.64, 1.35, 2.00, 7.30, -8, -2, 0, 0, 120, 60, 20, 120, 60, 20, 0, 0, -10 }, -- zeskakuje, pudło rozkłada się pod nim
		{ 14.80, 1.70, 1.70, 5.00, -3, 4, 0, 0, 130, 62, 14, 130, 62, 14, 0, -8, 8 },
		{ 14.97, 2.00, 1.40, 0.92, 0, 14, 0, 0, 60, 60, 20, 60, 60, 20, 0, -4, 0 },
		{ 15.05, 2.00, 1.38, 0.74, 0, 24, 0, 0, 40, 50, 30, 40, 50, 30, 0, -4, -10 }, -- lądowanie na linii
		{ 15.28, 2.00, 1.32, 1.04, 0, 6, 0, 0, 22, 44, 30, 22, 44, 30, 0, 4, 2 },
		{ 15.56, 2.00, 1.30, 0.95, 0, 13, 2, 0, 26, 48, 32, 22, 44, 36, 0, 4, 0 },
		{ 16.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
	})
	dodaj(STOPY[1], { { 10.20, 5.22, 0.29, 3.65, -36, 0, 0 }, { 11.18, 5.22, 0.29, 3.65, -36, 0, 0 }, { 11.27, 5.1, 1.2, 3.6, -30, 1, 0 }, { 11.46, 2.2, 7.6, 2.9, 0, 1, 0.3 }, { 11.62, 0.5, 5.8, 2.9, 0, 1, 1 }, { 14.50, 0.5, 5.8, 2.9, 0, 1, 1 },
		{ 14.66, 0.8, 6.4, 2.2, -10, 1, 0 }, { 14.90, 1.22, 1.2, 1.55, -22, 1, 0 }, { 14.98, 1.22, 0.29, 1.55, -22, 0, 0 }, { 16, 1.22, 0.29, 1.55, -22, 0, 0 } })
	dodaj(STOPY[2], { { 10.20, 6.78, 0.29, 3.55, 8, 0, 0 }, { 11.20, 6.78, 0.29, 3.55, 8, 0, 0 }, { 11.29, 6.4, 1.2, 3.5, 8, 1, 0 }, { 11.46, 3.4, 7.6, 2.9, 8, 1, 0.3 }, { 11.62, 1.7, 5.8, 2.9, 8, 1, 1 }, { 14.50, 1.7, 5.8, 2.9, 8, 1, 1 },
		{ 14.66, 2.1, 6.4, 2.2, 12, 1, 0 }, { 14.90, 2.78, 1.2, 1.45, 22, 1, 0 }, { 14.98, 2.78, 0.29, 1.45, 22, 0, 0 }, { 16, 2.78, 0.29, 1.45, 22, 0, 0 } })
	SKOKI = {}
	WYD = { { 11.50, 0 }, { 11.70, 0.20 }, { 12.86, 0.18 }, { 13.06, 0.85 }, { 13.60, 0.85 }, { 13.88, 0.40 }, { 14.14, 0.60 }, { 14.35, 0.40 }, { 14.56, 0 } }
end

function P.nowy(dom, skala, wzor)
	local s = setmetatable(Kot.nowy(dom, skala, wzor, Dane), P)
	s.rekawy = {}
	for i = 1, if wzor then 0 else 2 do -- rękaw widoczny tylko przy wyciągniętych rękach
		local p = Instance.new("Part")
		p.Name, p.Material, p.Color, p.Transparency = "Rekaw", Enum.Material.SmoothPlastic, Color3.fromRGB(44, 148, 102), 1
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
	self.R = R -- pudło na głowie i włóczka na tułowiu (Obrona.luau) trzymają się tych kości
	self:_dodatki(R, t * 2 * Kot.DLUGOSC / Czas.D, k[17] + 16 * (P.trzes(t)), 0) -- dwa pełne przebiegi na pętlę, żeby ogon i uszy nie skoczyły na szwie
	do -- oczy: radość po obronie; przy pudle na głowie i otrząsaniu zaciśnięte na krzyż, potem obrażone
		local scisk = if Czas.GOL then gladko(Czas.PUDLO - 0.02, Czas.PUDLO + 0.03, t) * (1 - gladko(13.08, 13.18, t)) + gladko(OT - 0.05, OT + 0.05, t) * (1 - gladko(14.45, 14.60, t)) else 0
		local z = if Czas.GOL then max(scisk, 0.42 * gladko(14.40, 14.55, t) * (1 - gladko(15.0, 15.2, t))) else gladko(11.86, 11.98, t) * (1 - gladko(13.90, 14.02, t))
		z = max(z, if math.abs(t - 0.78) < 0.07 or math.abs(t - 15.6) < 0.07 then 0.5 else 0)
		for _, o in self.oczy do
			local h = 0.52 * z
			for _, p in { o.lid, o.a, o.b } do p.Transparency = if z < 0.03 then 1 else 0 end
			o.lid.Size = V3(0.42, max(0.02, h), 0.05) * K
			o.lid.CFrame = R.Head * CF(V3(o.x, 1.13 - h / 2, -0.825) * K)
			local st = if o.x > 0 then 1 else -1
			for q, p in { o.a, o.b } do
				local zn = if q == 1 then -1 else 1
				if scisk > 0.5 then -- „> <”: dwie kreski schodzą się przy nosie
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
