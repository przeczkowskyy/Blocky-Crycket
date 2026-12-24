--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Inkborn Dragon” według arkusza z 24.12.2026 (../../arkusz.jpg, sześć kadrów). Kopie kotek.
-- Kropla tuszu → świat staje się papierem → tusz zbiera się w piłce (obok plansza z nazwą) → kopnięcie jak jedno pociągnięcie pędzla
-- → pociągnięcie ożywa jako smok, robi pętlę i wpada do bramki → wracają kolory → pieczęć → kotek strzepuje tusz z łapy.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera. Nie ma emiterów.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Kot = require(script.Kot)
local Bramka = require(script.Bramka)
local Wstawka = require(script.Wstawka)
local Sceneria = require(script.Sceneria)
local Cielsko = require(script.Cielsko)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Smuga = L.Smuga

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 10.4
Atak.NAZWA, Atak.KOLEJNOSC = "Inkborn Dragon", 8 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 5.6, 24.5), Vector3.new(1.4, 5.3, 0), 43 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local X, Y, Z, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.zero
local U1, U2 = 3.7, 5.7 -- kopnięcie i gol
local PIEC, ZNIKA = U2 + 1.05, 8.75 -- pieczęć uderza i zaczyna schnąć
local STRZ = 7.44 -- kotek strzepuje tusz
local RP = 0.90 -- promień piłki
local HS = 4.3 -- wielkość głowy smoka
local LB = 27 -- długość ciała
local B0 = V3(-5.2, RP + 0.12, 3.2)
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Y)
local HIT = V3(0.3, 3.9, Bramka.tyl(3.9))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local O = V3(B0.X, 0, B0.Z) - R * (0.3 * Kot.SKALA) -- prawa łapa trafia w środek piłki
local IMP = BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2)
local ODC = BRAMA * V3(-3.4, 9.7, 3.4) -- pieczęć nad bramką, od strony boiska
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(rad(Atak.KAMERA[3] / 2))

---------------------------------------------------------------- tor piłki: łuk, pętla przez pół kadru i nurkowanie do bramki; mierzony długością
local TOR, NOR, KROK, DT = {}, {}, 0.25, 0
do
	local W = { B0 - F * 3, B0, V3(-0.9, 2.3, 1.2), V3(3.9, 5.0, -1.8), V3(7.0, 8.6, -2.8), V3(4.4, 12.1, -2.4), V3(-0.8, 11.9, -1.3), V3(-3.6, 9.1, -0.6), V3(-0.9, 6.9, -0.4), V3(4.0, 6.7, -1.6), V3(9.4, 5.9, -4.9), T, T + (T - V3(9.4, 5.9, -4.9)) }
	local surowe, dl = {}, { 0 }
	for i = 2, #W - 2 do
		local a, b, c, d = W[i - 1], W[i], W[i + 1], W[i + 2]
		for q = 0, 59 do
			local x = q / 60
			table.insert(surowe, 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3))
		end
	end
	table.insert(surowe, T)
	for i = 2, #surowe do dl[i] = dl[i - 1] + (surowe[i] - surowe[i - 1]).Magnitude end
	DT = dl[#dl]
	local i = 1
	for q = 0, DT // KROK do
		local s = q * KROK
		while dl[i + 1] < s do i += 1 end
		TOR[q] = surowe[i]:Lerp(surowe[i + 1], (s - dl[i]) / (dl[i + 1] - dl[i]))
	end
	TOR[#TOR + 1] = T
	for q = 0, #TOR do
		local st = TOR[min(#TOR, q + 2)] - TOR[max(0, q - 2)]
		NOR[q] = (KAM.Position - TOR[q]):Cross(st).Unit -- grzbiet smoka: po lewej stronie lotu, patrząc z kamery
	end
end
local function zTablicy(tab, s)
	local x = math.clamp(s / KROK, 0, #TOR)
	local i = min(#TOR - 1, x // 1)
	return tab[i]:Lerp(tab[i + 1], x - i)
end
local function tor(s) return zTablicy(TOR, s) end
local function kierunek(s) return (tor(min(DT, s + 0.4)) - tor(max(0, s - 0.4))).Unit end
local function lot(t) -- droga piłki: mocny start, wolniejsza pętla, przyspieszenie do bramki
	local x = udzial(U1, U2, t)
	return DT * mix(x, 0.5 + 0.5 * (2 * x - 1) ^ 3, 0.36)
end
local UGI = { { U2, 0 }, { U2 + 0.10, 1.45 }, { U2 + 0.28, 1.95 }, { U2 + 0.62, 0.10 }, { U2 + 0.90, 0.24 }, { U2 + 1.30, 0 } }
local function pilka(t)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.6, 3.0, t)), B0.Z)
	elseif t <= U2 then
		return tor(lot(t))
	elseif t < 9.2 then -- siatka łapie piłkę, potem opad i dwa niskie odbicia; na końcu piłka tonie w kałuży tuszu
		local q = t - U2
		local w = klucze(UGI, min(t, U2 + 0.28), 2)
		local z = HIT.Z + RP - w + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
		local y, vy, g, cz = HIT.Y, 0, 17, max(0, q - 0.26)
		for _ = 1, 4 do
			local l = (vy + sqrt(vy * vy + 2 * g * (y - RP))) / g
			if cz <= l then break end
			cz -= l
			vy, y = (g * l - vy) * 0.42, RP
			if vy < 0.7 then vy, cz = 0, 0 end
		end
		return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), max(RP, y + vy * cz - g / 2 * cz * cz) - 2.1 * gladko(8.45, 9.05, t), z)
	end
	return V3(B0.X, mix(-1.2, RP, sprezyscie(udzial(9.40, 10.0, t))), B0.Z)
end
local KONIEC = pilka(8.3) -- tu piłka zostaje w bramce
local OBR = { { 0, 0 }, { 1.4, 0 }, { 3.2, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { U2, 30 }, { U2 + 0.25, 32 }, { U2 + 1.4, 30 }, { U2 + 2.4, 10 * pi }, { D, 10 * pi } }

---------------------------------------------------------------- smok
local function ozywa(t) return gladko(U1 + 0.32, U1 + 0.95, t) end -- pociągnięcie pędzla zmienia się w smoka
local function kark(t) -- droga karku po torze; za piłką zostaje miejsce na głowę
	local za = mix(0.8, 1.02 * HS + 2.1, ozywa(t))
	if t <= U2 then return lot(t) - za end
	return DT - za + 40 * (t - U2)
end
local PEDZEL = { { 0, 0.42 }, { 0.10, 1.15 }, { 0.38, 1.95 }, { 0.72, 1.55 }, { 1, 0.75 } }
local SMOK = { { 0, 1.10 }, { 0.10, 1.26 }, { 0.32, 1.86 }, { 0.62, 1.40 }, { 0.88, 0.52 }, { 1, 0.06 } }
local function glowaCF(t)
	local s = kark(min(t, U2)) + 0.45 * HS + 26 * max(0, t - U2)
	local p = tor(min(s, DT - 0.6))
	local n = zTablicy(NOR, min(s, DT))
	p += n * (0.30 * sin(-t * 9 + 0.4) * ozywa(t) * (1 - gladko(U2 - 0.35, U2, t)))
	local cel = if t < U2 then pilka(t) else T + kierunek(DT) * 3
	return CFrame.lookAt(p, cel, n) * CFrame.Angles(rad(3 * sin(t * 6)), rad(-9), rad(4 * sin(t * 5 + 1)))
end

---------------------------------------------------------------- krople: numer i chwila → położenie, wielkość
local DLON = {}
local G = 15
local function kropla(i, t)
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	local function rzut(p0, v, d, zycie, w)
		if d <= 0 or d >= zycie then return nil end
		local p = p0 + v * ((1 - exp(-1.1 * d)) / 1.1) - V3(0, G / 2 * d * d, 0)
		if p.Y < 0.05 then return nil end
		return p, w * min(1, d * 16) * (1 - gladko(0.62 * zycie, zycie, d))
	end
	if i <= 8 then -- pierwsza kropla rozpryskuje się na piłce
		local f = (i + a) / 8 * TAU
		return rzut(B0 + V3(0, 0.9, 0), V3(cos(f) * (2 + 2 * b), 2.6 + 2.4 * c, sin(f) * (2 + 2 * b)), t - 1.0, 0.9, 0.16 + 0.12 * e)
	elseif i <= 36 then -- kopnięcie: wachlarz za pociągnięciem pędzla
		local n = (F * (0.55 + 0.7 * a) + Y * (0.35 + 1.0 * b) + R * (c - 0.45) * 0.9).Unit
		return rzut(B0 + n * 0.8, n * (9 + 14 * e), t - U1 - 0.05 * c, 0.75 + 0.55 * b, 0.26 + 0.46 * e * e)
	elseif i <= 62 then -- odrywają się od ciała w locie
		local t0 = U1 + 0.14 + (U2 - U1 - 0.22) * (i - 36.5) / 26
		local s = max(0, lot(t0) - 0.6 - 2.5 * a)
		local z = if i % 2 == 0 then 1 else -1
		return rzut(tor(s) + zTablicy(NOR, s) * (z * 1.3), kierunek(s) * (5 + 7 * b) + zTablicy(NOR, s) * (z * (3 + 5 * c)) + Z * (4 * (e - 0.3)), t - t0, 0.7 + 0.5 * e, 0.22 + 0.42 * los(i, 105) ^ 2)
	elseif i <= 100 then -- gol: wielki rozbryzg
		local f = c * TAU
		local n = (BRAMA.ZVector * (0.45 + 0.7 * a) + X * (cos(f) * 0.95) + Y * (sin(f) * 0.8 + 0.40)).Unit
		return rzut(IMP + n * 1.5, n * (8 + 15 * e), t - U2 - 0.10 * b, 0.95 + 0.6 * a, 0.28 + 0.62 * los(i, 105) ^ 2)
	elseif i <= 110 then -- strzepnięte z łapy
		local q = (i - 101) / 9
		return rzut(DLON[1 + q * 9 // 1] or B0, V3(-3.2 - 3.4 * q + a, 4.4 - 5.0 * q + 1.4 * b, 3.0 * (c - 0.2)), t - STRZ - 0.10 * q, 0.95, 0.15 + 0.17 * e)
	end
	local f = (i - 110 + a) / 14 * TAU -- czerwone spod pieczęci
	return rzut(ODC + V3(cos(f) * 3.6, sin(f) * 3.4, 0.2), V3(cos(f) * (3 + 4 * b), sin(f) * (3 + 4 * b) + 2, 2 * e), t - PIEC, 0.9 + 0.3 * c, 0.16 + 0.24 * e)
end
local NK = 124

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.90, 1, 0.90, 0 }, mieszaj = 0.30 }
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicInkborn"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local tlo = Instance.new("Folder")
	tlo.Name, tlo.Parent = "Sceneria", dom
	s.swiat = Sceneria.nowa(tlo, B0, T)
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(O, F, R)
	if #DLON == 0 then -- skąd lecą krople przy strzepnięciu
		for q = 0, 9 do
			s.kot:ustaw(STRZ + 0.010 * q)
			DLON[q + 1] = s.kot.dlon
		end
	end
	s.bramka = Bramka.nowa(dom, BRAMA)
	s.pilka, s.pilkaT, s.szwy = siatka(S.pilka(1), "Pilka"), siatka(S.pilka(2), "PilkaTusz"), siatka(S.pilka(3), "PilkaSzwy")

	s.cialo = Cielsko.nowe(dom)
	s.glowa = {}
	for nazwa, m in S.smok() do s.glowa[nazwa] = siatka(m, "Smok_" .. nazwa) end

	-- języki tuszu: jedna siatka, środek bliżej kamery niż ciało, więc rysują się na nim
	local CZ, SR, JA, CY, ZL = S.E(S.TUSZ), S.E(S.SREDNI), S.E(S.SZARY), S.E(S.CYNOBER), S.E(S.ZLOTO)
	local siec = L.Siec.nowa(100, V3(0, 0, 6))
	local function jezyki(n, pkt, a, b, koniec)
		local t = {}
		for i = 1, n do t[i] = siec:piorun(pkt, a, if i % 3 == 0 then b:Lerp(JA, 0.5) else b, false, PROFIL, koniec) end
		return t
	end
	s.jGol, s.jGolC = jezyki(20, 17, CZ, SR), jezyki(5, 17, CY, S.E(RGB(250, 120, 70)))
	s.jKop, s.jWir, s.jWlos = jezyki(16, 8, CZ, SR), jezyki(6, 18, CZ, SR), jezyki(30, 8, CZ, SR)
	s.jGrz = jezyki(26, 10, CZ, SR)
	s.jWas = jezyki(4, 18, CZ, CZ)
	s.jStrz = jezyki(2, 10, CZ, SR)
	s.zlote = jezyki(4, 22, ZL, S.E(RGB(255, 232, 150)))
	s.zygzak = jezyki(7, 12, ZL, S.E(RGB(255, 236, 170)))
	siec:gotowe("Tusz", dom)

	s.kregi = {}
	for i, d in { { 1.3, 0.34, 0.30 }, { 3.1, 0.22, 0.34 }, { 4.7, 0.30, 0.38 }, { 6.2, 0.18, 0.40 }, { 2.2, 0.40, 0.42 }, { 5.5, 0.30, 0.46 }, { 0.7, 0.26, 0.50 } } do s.kregi[i] = siatka(S.krag(d[1], d[2], S.TUSZ, d[3]), "Krag" .. i) end
	local kal = S.plama(S.TUSZ, 1, true)
	s.kaluza = { siatka(kal, "Kaluza1"), siatka(kal:Clone(), "Kaluza2") }
	local cien = S.plama(RGB(70, 58, 66), 0.42, false)
	s.cienie = { siatka(cien, "Cien1"), siatka(cien:Clone(), "Cien2"), siatka(cien:Clone(), "Cien3") }
	s.kleks = { siatka(S.kleks(2.3, S.CYNOBER), "KleksCzerwony"), siatka(S.kleks(5.9, S.TUSZ), "Kleks1"), siatka(S.kleks(8.1, S.TUSZ), "Kleks2") }
	s.mgly = {}
	for i = 1, 7 do s.mgly[i] = siatka(S.mgla(i * 1.7, RGB(92, 86, 92), 0.62), "Mgielka" .. i) end
	local cz, tl = S.pieczec()
	s.pieczec = { siatka(tl, "PieczecPapier"), siatka(cz, "PieczecCzerwien") }

	local wz = { S.kropla(RGB(22, 20, 25), RGB(236, 230, 236)), S.kropla(RGB(206, 44, 28), RGB(255, 196, 170)) }
	s.krople = {}
	for i = 1, NK do s.krople[i] = siatka(wz[if i > 110 or (i > 62 and i <= 100 and i % 6 == 0) then 2 else 1]:Clone(), "Kropla" .. i) end
	s.pierwsza = {}
	for i = 1, 4 do s.pierwsza[i] = siatka(wz[1]:Clone(), "Pierwsza" .. i) end
	for _, w in wz do w:Destroy() end

	s.blask = {}
	for i, c in { RGB(236, 64, 30), RGB(255, 120, 60), RGB(255, 236, 200), RGB(255, 90, 40), RGB(255, 214, 130) } do
		s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1)
		s.blask[i].b.LightEmission = 0.25 -- na jasnym tle samo dodawanie światła znika w bieli
	end
	s.lampy = {}
	for i = 1, 2 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(255, 90, 50), false, 0, 12, a
		s.lampy[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	s.wstawka = Wstawka.nowa(dom, s.kot)
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
-- język tuszu: gruby u nasady, zawinięty, fala biegnie ku czubkowi
local function jezyk(j, n, A, kier, dl, szer, kr, zwiniecie, faza, t, ku, opad)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local u = kier:Cross(ku)
	u = if u.Magnitude > 0.05 then u.Unit else X
	local pkt = {}
	for q = 0, n do
		local s = q / n
		pkt[q] = A + kier * (dl * (s - 0.18 * abs(zwiniecie) * s * s)) + u * (dl * (zwiniecie * s * s + 0.07 * s * sin(5 * s - t * 6 + faza))) - Y * ((opad or 0) * dl * s * s)
	end
	j:pokaz(pkt, szer, function(s) return kr * min(1, 0.4 + s * 6), (1 - s) ^ 0.75 * (0.8 + 0.5 * sin(pi * min(1, s * 1.5))) end)
end

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or KAM
	self.wstawka:ustaw(t - (U1 - Wstawka.PEKA), kcf, TG) -- plansza leci równolegle z zamachem i pęka w chwili kopnięcia
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local d1, d2 = t - U1, t - U2
	local p = pilka(t)
	local naKamere = CFrame.lookAlong(ZERO, -(kcf.Position - V3(0, 5, 0)).Unit) -- +Z patrzy w kamerę
	local tuszP = gladko(2.15, 2.95, t) * (1 - gladko(U2 + 0.9, U2 + 1.5, t)) -- piłka nasiąknięta tuszem

	-- 0. ŚWIAT: papier od piłki, kolory od bramki
	if t < 1.08 or t > U2 + 1.75 then
		self.swiat:ustaw(-20, -20)
	else
		self.swiat:ustaw(Sceneria.DALEKO * udzial(1.08, 2.75, t) ^ 2.1, if t < U2 + 0.12 then -20 else Sceneria.DALEKO * udzial(U2 + 0.22, U2 + 1.75, t) ^ 1.45)
	end

	-- 1. KOTEK, PIŁKA, BRAMKA, cienie
	self.kot:ustaw(t)
	do
		local cf = CF(p) * CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		local a, b, c = self.pilka, self.pilkaT, self.szwy
		a.m.Transparency = if tuszP > 0.995 then 1 else 0
		a.m.Size, a.m.CFrame = a.b * (2 * RP), cf
		b.m.Transparency = if tuszP < 0.005 then 1 else 1 - tuszP
		b.m.Size, b.m.CFrame = b.b * (2.012 * RP), cf
		local puls = 0.86 + 0.14 * sin(t * 9)
		if widac(c, tuszP ^ 2 * puls) then c.m.Size, c.m.CFrame = c.b * (2.012 * RP), cf end
		local kx = O + F * Kot.przod(t)
		for i, d in { { V3(kx.X, 0, kx.Z), 2.5, 1 }, { V3(p.X, 0, p.Z), 1.55, exp(-0.30 * max(0, p.Y - RP)) * (if p.Y < 0 then 0 else gladko(0, RP, p.Y)) }, { BRAMA * V3(0, 0, -1.6), 6.4, 0.55 } } do
			local k = self.cienie[i]
			if widac(k, d[3]) then
				k.m.Size = k.b * d[2] * V3(1.15, 1, if i == 3 then 0.55 else 0.8)
				k.m.CFrame = (if i == 3 then BRAMA.Rotation else CFrame.identity) + d[1] + V3(0, 0.030 + 0.002 * i, 0)
			end
		end
		self.bramka:ustaw(HIT, if d2 < 0 then 0 else klucze(UGI, t, 2), if d2 < 0 then 0 else 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)), d2 * 13)
		self.bramka:swiec(if d2 < 0 then 0 else 0.55 * gladko(0, 0.12, d2) * (1 - gladko(0.5, 1.5, d2)))
	end

	-- 2. PIERWSZA KROPLA, kałuża i kręgi na posadzce
	for i, k in self.pierwsza do
		local op = 0.05 * (i - 1)
		local r = gladko(0.12 + op, 0.50 + op, t)
		local y = max(0, (t - 0.50 - op) / 0.50)
		local h = 9.4 + 0.55 * (i - 1) - 7.5 * y * y
		if r < 0.02 or h < 1.75 then
			k.m.Transparency = 1
		else
			local w = ({ 0.92, 0.30, 0.20, 0.13 })[i] * r
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * w * (1 - 0.25 * min(1, y)), k.b.Y * w * (1 + 0.8 * min(1, y)), k.b.Z * w * (1 - 0.25 * min(1, y)))
			k.m.CFrame = CF(B0.X, h, B0.Z)
		end
	end
	do
		local sprysk = 1 + 0.35 * wyjscie(udzial(U1, U1 + 0.4, t), 3)
		local r1 = 2.0 * gladko(1.0, 3.1, t) * sprysk * (1 - gladko(U1 + 0.45, U1 + 1.35, t)) + 1.45 * gladko(9.05, 9.45, t) * (1 - gladko(9.75, 10.3, t))
		local r2 = 1.75 * gladko(8.0, 8.5, t) * (1 - gladko(8.95, 9.5, t))
		for i, d in { { B0, r1, 0.75 }, { KONIEC, r2, 0.75 } } do
			local k = self.kaluza[i]
			if widac(k, if d[2] < 0.03 then 0 else 0.97) then
				k.m.Size, k.m.CFrame = k.b * d[2] * V3(1, 1, d[3]), CF(d[1].X, 0.045, d[1].Z + 0.15) * CFrame.Angles(0, i, 0)
			end
		end
		for i, k in self.kregi do
			local st = ({ 1.02, 1.42, 1.92, 2.50, U1, U2 + 0.02, U2 + 0.18 })[i]
			local zy = if i <= 4 then 2.9 else ({ 1.5, 1.5, 1.7 })[i - 4]
			local y = (t - st) / zy
			local kr = if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.45, 1, y)) * (if i <= 4 then 1 - gladko(U1 + 0.1, U1 + 0.7, t) else 1)
			if widac(k, 0.95 * kr) then
				local r = if i <= 4 then 0.7 + (4.6 + 0.3 * i) * wyjscie(y, 1.9) else ({ 9.0, 10.5, 7.0 })[i - 4] * (0.10 + 0.90 * wyjscie(y, 3.2))
				k.m.Size = k.b * r * V3(1, 1, 0.80)
				k.m.CFrame = CF((if i <= 5 then B0 else T) * V3(1, 0, 1) + V3(0, 0.050 + 0.003 * i, 0)) * CFrame.Angles(0, i * 1.3 + 0.35 * t, 0)
			end
		end
	end

	-- 3. TUSZ SIĘ ZBIERA: wstęgi wstają z kałuży, okrążają nogę i wpadają w piłkę
	for i, j in self.jWir do
		local a, b = los(i, 21), los(i, 22)
		local y = (t - 1.62 - 0.27 * i) / 1.15 -- czoło wstęgi 0–1, ogon 0,6 za nim
		if y <= 0 or y >= 1.6 then
			j:schowaj()
		else
			local f0 = i * 2.4 + a
			local function Q(q)
				q = math.clamp(q, 0, 1)
				local f = f0 - 5.6 * q
				local r = (1.7 + 0.5 * b) * (1 - q) ^ 0.55 + 0.25
				local sr = B0 + F * (1.9 * sin(pi * min(1, 1.15 * q))) + Z * 0.5
				return V3(sr.X + cos(f) * r, 0.08 + (2.6 + 2.1 * a) * sin(pi * q ^ 0.85) + (B0.Y + 0.3) * q, sr.Z + sin(f) * r * 0.8)
			end
			local pkt = {}
			for q = 0, 18 do pkt[q] = Q(y - 0.6 * q / 18) end
			j:pokaz(pkt, 0.34 + 0.20 * b, function(s)
				local q = y - 0.6 * s
				return if q <= 0 or q >= 1 then 0 else min(1, q * 9) * min(1, (1 - q) * 9), 0.35 + 0.65 * sin(pi * min(1, 0.1 + 0.9 * s)) end)
		end
	end

	-- 4. JEDNO POCIĄGNIĘCIE → SMOK
	local oz = ozywa(t)
	local sK = kark(t)
	local dlug = min(LB, max(0.05, sK))
	local jest = if d1 <= 0.02 or sK - dlug > DT - 0.5 then 0 else gladko(0.02, 0.07, d1)
	local C = self.cialo
	if jest > 0 then
		local faza = t * 9
		C:licz(function(u)
			local a = sK - u * dlug
			local q = tor(math.clamp(a, 0, DT))
			local fala = 0.55 * oz * gladko(0, 0.22, u) * (1 - gladko(DT - 9, DT - 2, a)) * gladko(0, 5, a)
			return if fala > 0.001 then q + zTablicy(NOR, math.clamp(a, 0, DT)) * (fala * sin(u * 13 - faza)) else q
		end, function(u)
			local a = sK - u * dlug
			local w = mix(klucze(PEDZEL, u, 2) * min(1, dlug / 9 + 0.25), klucze(SMOK, u, 2), oz)
			return w * (0.30 + 0.70 * gladko(-0.5, 4, a)) * (1 - gladko(DT - 2.4, DT - 0.2, a)) + 0.001
		end, kcf.Position)
	end
	C:rysuj(jest, oz * (0.86 + 0.14 * sin(t * 6)))
	for i, j in self.jWlos do -- luźne włoski pędzla po obu brzegach, na smoku grzebień
		local a, b, c = los(i, 31), los(i, 32), los(i, 33)
		if jest < 0.01 then
			j:schowaj()
		else
			local z = if i % 3 == 0 then -1 else 1
			local u0 = 0.05 + 0.86 * (i - 0.5) / 30
			local du = (0.05 + 0.06 * b) * mix(3.4, 1, oz)
			local pkt = {}
			for q = 0, 8 do
				local s = q / 8
				pkt[q] = C:punkt(u0 + du * s, z * (0.80 + (0.35 + 0.75 * c) * mix(0.20, 1, oz) * s ^ 1.3 + 0.10 * sin(4 * s - t * 10 + a * 9) * s), 0.04)
			end
			local wid = 1 - gladko(DT - 3.5, DT - 1.0, sK - u0 * dlug)
			j:pokaz(pkt, (0.16 + 0.17 * b) * (1.2 - 0.6 * u0), function(s) return jest * wid * (if i % 2 == 0 then oz else 1) * min(1, s * 7), (1 - s) ^ 0.7 end)
		end
	end
	for i, j in self.zlote do -- złote żyłki w tuszu
		local a = los(i, 41)
		local kr = jest * gladko(0.05, 0.20, d1) * (1 - 0.85 * oz) * (1 - gladko(U2 - 0.2, U2, t))
		if kr < 0.01 then
			j:schowaj()
		else
			local pkt = {}
			local u0, u1 = 0.05 + 0.10 * a + 0.08 * i, 0.55 + 0.10 * i
			for q = 0, 22 do
				local s = q / 22
				pkt[q] = C:punkt(mix(u0, u1, s), -0.55 + 0.30 * i + 0.12 * L.szumPioruna(q, i * 3.7), 0.06)
			end
			j:pokaz(pkt, 0.055 + 0.045 * a, function(s) return kr * sin(pi * s) ^ 0.5, 0.35 + 0.65 * abs(sin(7 * s + i)) end)
		end
	end

	-- 5. GŁOWA: wyrasta z czoła pociągnięcia, rozwiera paszczę, grzywa i wąsy płyną za nią
	local gl = glowaCF(t)
	local hs = HS * sprezyscie(udzial(U1 + 0.42, U1 + 0.95, t)) * (1 - gladko(U2 + 0.03, U2 + 0.24, t))
	do
		local widoczna = hs > 0.05 and t > U1 and t < U2 + 0.3
		local kat = (6 + 27 * gladko(U1 + 0.75, U1 + 1.25, t) + 5 * sin(t * 7) * oz) * (1 - 0.70 * gladko(U2 - 0.16, U2 + 0.02, t))
		local zu = gl * CF(V3(0, -0.10, 0.18) * hs) * CFrame.Angles(rad(-kat), 0, 0) * CF(V3(0, 0.10, -0.18) * hs)
		for nazwa, k in self.glowa do
			k.m.Transparency = if widoczna then 0 else 1
			if widoczna then k.m.Size, k.m.CFrame = k.b * hs, if nazwa:find("zuchwa") then zu else gl end
		end
		for i, j in self.jGrz do
			if not widoczna or jest < 0.01 then
				j:schowaj()
			else
				local a, b, c = los(i, 51), los(i, 52), los(i, 53)
				local f = (i - 0.5) / 26 * TAU
				local w = V3(cos(f) * 0.27, 0.06 + sin(f) * 0.25, 0.24 + 0.22 * a) -- nasada wokół potylicy
				local dl = (0.55 + 0.75 * b) * (1 + 0.35 * max(0, sin(f)))
				local pkt = {}
				for q = 0, 10 do
					local s = q / 10
					local od = 1 + (0.9 + 0.7 * c) * s ^ 1.2
					local zg = gl * (V3(w.X * od, w.Y * od + 0.05 * sin(5 * s - t * 10 + a * 9) * s, w.Z + dl * s) * hs)
					local nc = C:punkt(0.24 * dl * s, math.clamp(w.Y * od * 3.0, -1.9, 1.9) + 0.14 * sin(5 * s - t * 10 + a * 9) * s, 0.35 * w.X * hs)
					pkt[q] = zg:Lerp(nc, 0.85 * gladko(0.15, 1, s))
				end
				j:pokaz(pkt, (0.052 + 0.050 * c) * hs, function(s) return min(1, 0.5 + s * 5) * gladko(0.35, 0.8, hs / HS), (1 - s) ^ 0.7 * (0.7 + 0.5 * sin(pi * min(1, s * 1.6))) end)
			end
		end
		for i, j in self.jWas do
			if not widoczna then
				j:schowaj()
			else
				local z = if i % 2 == 0 then 1 else -1
				local dol = i > 2
				local pkt = {}
				for q = 0, 18 do
					local s = q / 18
					local fa = sin(6.0 * s - t * 7 + i * 1.3) * s
					pkt[q] = if dol
						then zu * (V3(z * (0.10 + 0.22 * s), -0.18 - 0.30 * sin(2.4 * s) - 0.08 * fa, -0.46 + 1.15 * s) * hs)
						else gl * (V3(z * (0.13 + 0.34 * s ^ 0.7), 0.02 + 0.52 * sin(2.7 * s) + 0.12 * fa, -0.66 - 0.36 * sin(pi * min(1, 1.9 * s)) + 1.55 * s ^ 1.5) * hs)
				end
				j:pokaz(pkt, (if dol then 0.022 else 0.030) * hs, function(s) return gladko(0.35, 0.8, hs / HS), 1 - 0.65 * s end)
			end
		end
	end

	-- 6. KOPNIĘCIE: języki tuszu z kałuży
	do
		local ku = (kcf.Position - B0).Unit
		for i, j in self.jKop do
			local a, b, c = los(i, 61), los(i, 62), los(i, 63)
			local x = (i - 0.5) / 16 * 2 - 1
			local y = (d1 - 0.03 * a) / (0.62 + 0.35 * b)
			local m = if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.45, 1, y))
			local kier = (F * (x * 1.15) + Y * (0.55 + 0.5 * a) + R * (0.35 * (c - 0.3))).Unit
			jezyk(j, 8, V3(B0.X, 0.1, B0.Z) + F * (x * 1.3), kier, (1.8 + 3.2 * b) * wyjscie(math.clamp(y, 0, 1), 3) * m ^ 0.4, 0.42 + 0.35 * c, m, 0.22 * (if x > 0 then -1 else 1), a * 9, t, ku, 0.18 * max(0, y))
		end
	end

	-- 7. GOL: kleks na całą bramkę, języki tuszu, złote pęknięcia
	do
		local ku = (kcf.Position - IMP).Unit
		for i, k in self.kleks do
			local op = ({ 0.05, 0, 0.09 })[i]
			local y = d2 - op
			local kr = if y <= 0 then 0 else min(1, y * 22) * (1 - gladko(0.36 + 0.06 * i, 0.86 + 0.06 * i, y))
			if widac(k, kr) then
				local r = ({ 5.4, 9.2, 6.6 })[i] * (0.12 + 0.88 * wyjscie(udzial(0, 0.55, y), 4)) * (1 + 0.10 * y)
				k.m.Size = k.b * r
				k.m.CFrame = CF(IMP + ku * (-1.4 + 0.5 * i) + V3(({ 1.0, 0, -1.2 })[i], ({ 1.0, 0, 0.6 })[i] - 0.8 * y * y, 0)) * CFrame.lookAlong(ZERO, -ku) * CFrame.Angles(0, 0, i * 1.9 + 0.25 * wyjscie(udzial(0, 0.6, y), 3))
			end
		end
		local function wieniec(tab, n0, dl0, dl1, sz) -- korona rozbryzgu: strugi w górę i na boki, zawijają się i opadają
			local pkt = {}
			for i, j in tab do
				local a, b, c, e = los(i + n0, 71), los(i + n0, 72), los(i + n0, 73), los(i + n0, 74)
				local cz = d2 - 0.16 * a
				local y = cz / (0.95 + 0.45 * b)
				if y <= 0 or y >= 1 then
					j:schowaj()
					continue
				end
				local f = -0.45 + (pi + 0.90) * (i - 0.5 + 2.2 * (a - 0.5)) / #tab -- od prawej, przez górę, do lewej
				local kier = (prawo * (cos(f) * 1.25) + Y * (sin(f) * 0.95 + 0.10) + ku * (0.9 * (c - 0.2))).Unit
				local bok = kier:Cross(ku).Unit * (if cos(f) > 0 then 1 else -1) -- zawija się na zewnątrz i w dół
				local dl = (dl0 + dl1 * b) * wyjscie(y, 3.2)
				local skret = (0.9 + 2.8 * e) * (0.35 + 0.65 * y)
				local odr = 0.50 * gladko(0.30, 1, y) -- struga odrywa się od środka i leci dalej
				local P0, kat = IMP + kier * (dl * odr) + V3(0, -0.6, 0), 0.25 * sin(a * 9 + cz * 4)
				for q = 0, 17 do -- łuk o rosnącej krzywiźnie, więc koniec skręca się w haczyk
					local x = q / 17
					pkt[q] = P0 - Y * (4.2 * cz * cz * (0.2 + 0.8 * x))
					kat += skret * (0.25 + 2.0 * x * x) / 17
					P0 += (kier * cos(kat) + bok * sin(kat)) * (dl * (1 - odr) / 17)
				end
				local m = min(1, y * 12) * (1 - gladko(0.55, 1, y))
				local chud = 1 - 0.55 * gladko(0.2, 0.9, y)
				j:pokaz(pkt, sz * (0.55 + 0.9 * c), function(x)
					local kula = exp(-((x - 0.91) / 0.06) ^ 2)
					return m * min(1, 0.4 + x * 6), ((1 - x) ^ 0.8 * chud * (1 + 0.25 * sin(8 * x + a * 9)) + (0.35 + 0.35 * e) * kula) * min(1, (1 - x) * 16)
				end)
			end
		end
		wieniec(self.jGol, 0, 5.0, 8.5, 0.95)
		wieniec(self.jGolC, 50, 6.0, 7.0, 0.55)
		for i, j in self.zygzak do
			local a, b = los(i, 81), los(i, 82)
			local y = (d2 - 0.04 - 0.05 * a) / 0.62
			if y <= 0 or y >= 1 then
				j:schowaj()
			else
				local f = (i + 0.6 * a) / 7 * TAU
				local dl = (4.2 + 3.6 * b) * wyjscie(min(1, y * 2.4), 3)
				local A = IMP + ku * 1.2
				j:pokaz(L.zygzak(A, A + (prawo * cos(f) + Y * sin(f)) * dl, i * 5.3, 0.55, t, 12), 0.14, function(s) return zanik(y, 0.35) * (1 - 0.4 * s), 1 - 0.7 * s end)
			end
		end
	end
	for i, k in self.mgly do -- rozwodniony tusz
		local d = ({ { B0 + V3(1.5, 1.4, -1), U1 + 0.03, 1.5, 4.6 }, { V3(5, 9, -3.4), U1 + 0.75, 1.6, 4.4 }, { V3(-1, 11, -2.6), U1 + 1.05, 1.6, 4.0 }, { IMP + V3(-2, 2, 1), U2 + 0.02, 1.9, 8.0 }, { IMP + V3(2, 4, 0), U2 + 0.12, 2.2, 7.0 }, { IMP + V3(-5, 0.5, 2.5), U2 + 0.18, 2.0, 5.5 }, { ODC + V3(1.5, -2.5, -0.8), ZNIKA + 0.05, 1.2, 4.6 } })[i]
		local y = (t - d[2]) / d[3]
		if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 7) * (1 - gladko(0.25, 1, y)) * 0.85) then
			k.m.Size = k.b * (d[4] * (0.35 + 0.65 * wyjscie(y, 2.6)))
			k.m.CFrame = naKamere * CFrame.Angles(0, 0, i * 0.8 + 0.3 * y) + d[1] + V3(0.8 * y, 0.9 * y, 0)
		end
	end

	-- 8. PIECZĘĆ: spada na papier powietrza, drga i zostaje, potem schnie
	do
		local e = t - PIEC
		local kr = gladko(-0.13, -0.02, e) * (1 - gladko(ZNIKA, ZNIKA + 0.62, t))
		local sk = 4.15 * (1 + 0.85 * (1 - udzial(-0.15, 0, e)) ^ 1.5) * (1 + (if e > 0 then 0.06 * exp(-9 * e) * sin(34 * e) else 0)) * (1 + 0.05 * gladko(ZNIKA, ZNIKA + 0.62, t))
		local cf = CFrame.lookAt(ODC, KAM.Position) * CFrame.Angles(0, pi, 0) * CFrame.Angles(0, rad(-6), rad(6 + (if e > 0 then 3 * exp(-8 * e) * sin(30 * e) else 0) + 0.6 * sin(t * 1.6))) + V3(0, 0.10 * sin(t * 1.9), 0)
		for i, k in self.pieczec do
			if widac(k, kr * (if i == 1 then 0.92 else 1)) then
				k.m.Size = V3(k.b.X * sk, k.b.Y * sk, k.b.Z)
				k.m.CFrame = cf * CF(0, 0, 0.25 * i)
			end
		end
	end

	-- 9. KROPLE
	for i, k in self.krople do
		local q, w = kropla(i, t)
		local q2 = if q then kropla(i, t - 0.012) or kropla(i, t + 0.012) else nil
		if not q or w < 0.02 then
			k.m.Transparency = 1
		else
			local v = if q2 then (q - q2) else Y
			if kropla(i, t - 0.012) == nil then v = -v end
			local pr = v.Magnitude / 0.012
			local wyd = 1 + 0.045 * min(22, pr)
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * w, k.b.Y * w * wyd, k.b.Z * w)
			k.m.CFrame = wzdluz(q, if pr > 0.1 then -v.Unit else Y) -- czubek ciągnie się z tyłu
		end
	end
	for i, j in self.jStrz do -- smuga tuszu za łapą
		local y = (t - STRZ + 0.04 - 0.05 * i) / 0.42
		if y <= 0 or y >= 1 or not DLON[1] then
			j:schowaj()
		else
			local pkt = {}
			for q = 0, 10 do
				local s = q / 10
				local d = 0.46 * y * (1 - 0.75 * s)
				pkt[q] = DLON[3] + V3(-6.5 * d, (3.8 - 1.2 * i) * d - 5.5 * d * d, 1.4 * d)
			end
			j:pokaz(pkt, 0.17, function(s) return zanik(y, 0.35), 0.35 + 0.65 * sin(pi * s) end)
		end
	end

	-- 10. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local ku = (kcf.Position - p).Unit
	local wyb1 = if d1 < 0 then gladko(U1 - 0.05, U1, t) else exp(-d1 * 10)
	local wyb2 = if d2 < 0 then gladko(U2 - 0.05, U2, t) else exp(-d2 * 7)
	local leci = if d1 > 0 and d2 < 0.5 then 1 - gladko(0, 0.5, d2) else 0
	Q[1]:dysk(p - ku * 0.9, prawo, 1.75 + 0.10 * sin(t * 6), 0.52 * tuszP)
	Q[2]:dysk(gl * (V3(0.30, 0.15, -0.17) * hs), prawo, 0.24 * hs, if hs > 0.2 and t > U1 then 0.60 * oz else 0) -- żar oka
	Q[3]:dysk(B0 + F * 0.5 + ku * 1.2, prawo, 1.0 + 2.2 * wyb1, if d1 > -0.05 and d1 < 0.7 then 0.85 * wyb1 else 0)
	Q[4]:dysk(IMP + (kcf.Position - IMP).Unit * 1.6, prawo, 2.0 + 3.4 * wyb2, if d2 > -0.05 and d2 < 1 then 0.75 * wyb2 else 0)
	Q[5]:dysk(IMP + (kcf.Position - IMP).Unit * 1.9, prawo, 0.9 + 1.8 * wyb2, if d2 > -0.05 and d2 < 1 then 0.95 * wyb2 else 0)
	self.lampy[1].a.CFrame, self.lampy[1].l.Brightness = CF(p + V3(0, 0.3, 1.8)), 0.55 * tuszP
	self.lampy[2].a.CFrame, self.lampy[2].l.Brightness = CF(IMP + BRAMA.ZVector * 3), 1.4 * (if d2 > -0.05 then wyb2 else 0) * (if d2 < 1.2 then 1 else 0)
	local sila = max(if d1 > -0.05 then wyb1 else 0, 0.35 * leci, if d2 > -0.05 then wyb2 else 0)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.06 + 0.16 * sila, 16 + 8 * sila, 1.9
end

-- Kamera stoi; drga raz przy kopnięciu, golu i pieczęci, a w czasie lotu łagodnie dojeżdża do bramki. Działa tylko w Play.
local function drgania(t)
	local x, y = 0, 0
	for _, d in { { U1, 0.16 }, { U2, 0.34 }, { PIEC, 0.13 } } do
		local e = t - d[1]
		if e > 0 and e < 1.2 then
			x += d[2] * exp(-7 * e) * sin(38 * e)
			y += d[2] * exp(-6 * e) * sin(46 * e + 0.6) - d[2] * exp(-6 * e) * sin(0.6) * (1 - min(1, e * 20))
		end
	end
	return x, y
end
function Atak:pylDo(_, t)
	if not game:GetService("RunService"):IsRunning() then return end
	t %= D
	local x, y = drgania(t)
	local dj = gladko(U1 + 1.0, U2 + 0.05, t) * (1 - gladko(U2 + 0.5, 8.9, t))
	workspace.CurrentCamera.CFrame = CFrame.lookAt(Atak.KAMERA[1] + V3(1.5, 0.3, -2.0) * dj, Atak.KAMERA[2] + V3(1.7, 0.3, 0) * dj) * CF(x, y, 0) * CFrame.Angles(0, 0, 0.012 * x)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
